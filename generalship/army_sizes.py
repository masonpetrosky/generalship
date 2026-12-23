"""A best estimate for the size of every army and fleet in the table of battles.

A number from a source stays as it is, with one exception: before OLD the large armies come from chroniclers who exaggerated,
so large numbers are shrunk, the more the larger they are. Where no source gives a number, it comes from data/world/sizes-v1.json
if we made an estimate by hand, and otherwise from the sizes that are known: the other side, the other battles of the same
war, period, nation and general, and the losses. The table says for each side which of these it is (BASES).
"""

import bisect
import math
import re
from collections import defaultdict
from pathlib import Path

from .sources import read_json

HAND = 'data/world/sizes-v1.json'
BASES = {'table': 'a source gives the number', 'units': 'worked out from the units a source names', 'shrunk': 'the number of a chronicler, made smaller',
         'ours': 'our own estimate, made by hand', 'estimate': 'our own estimate, worked out from other battles'}
GUESSED = ('ours', 'estimate')
OLD = 1500
CLAIMED, UNSAID = 20000, 60000  # up to here a number from before OLD is believed: if the table calls it a claim, and if it says nothing about it
MODERN = re.compile(r'\bmodern\b', re.I)
CLAIM = re.compile(r'ancient|primary|medieval|contemporary|chronic|exaggerat|traditional|claim|according to|herodotus|livy|plutarch|arrian|diodorus|appian|polybius|xenophon|procopius|tabari', re.I)
PERIODS = (-600, -300, 1, 500, 900, 1100, 1300, 1500, 1600, 1700, 1789, 1816, 1860, 1870, 1914, 1930, 1946, 1975)
# How far each cause moves the logarithm of a size, chosen by hiding known sizes (docs/world-ranking-v1.md).
SPREAD = {'period': 1.0, 'war': 0.8, 'kind': 0.4, 'nation': 0.45, 'leader': 0.7, 'battle': 1.1}
REST, FROM_UNITS = 0.65, 0.4
START = {'men': math.log(10000), 'ships': math.log(20)}  # only used if a table holds no size at all
ROUNDS, ENOUGH = 40, 100


def shrink(size, year, text=''):
    """The size we believe. In 25 armies for which a table gives both, the chronicler's number was about four times the modern one."""
    modern, claim = MODERN.search(text), CLAIM.search(text)
    if year >= OLD or modern and not claim:
        return size
    believed = CLAIMED if claim and not modern else UNSAID  # a table with both kinds of numbers was read as something in between
    return size if size <= believed else math.sqrt(size * believed)


def rounded(size):
    """Two digits are all that an estimate deserves."""
    size = max(1.0, size)
    digits = 1 - math.floor(math.log10(size))
    return float(round(size, digits)) if digits < 0 else float(round(size))


class Sizes:
    """The logarithm of a size as a sum of causes, each drawn towards zero, fitted to the known sizes."""

    def __init__(self, rows, known):
        self.rows, self.effect = rows, defaultdict(float)
        self.middle = {u: math.fsum(v) / len(v) if (v := [y for (n, _), (y, _) in known.items() if rows[n]['unit'] == u]) else START[u] for u in START}
        seen = [(y - self.middle[rows[n]['unit']], 1 / (REST ** 2 + extra ** 2), self.causes(n, s)) for (n, s), (y, extra) in known.items()]
        seen += self.losses(known)
        touch, left = defaultdict(list), [y for y, _, _ in seen]
        for i, (_, _, causes) in enumerate(seen):
            for cause, share in causes:
                touch[cause].append((i, share))
        for _ in range(ROUNDS):
            for cause, where in touch.items():
                old, precision, total = self.effect[cause], SPREAD[cause[0]] ** -2, 0.0
                for i, share in where:
                    pull = seen[i][1] * share
                    precision += pull * share
                    total += pull * (left[i] + share * old)
                step = total / precision - old
                self.effect[cause] = old + step
                for i, share in where:
                    left[i] -= share * step

    def causes(self, n, side):
        r = self.rows[n]
        unit, leaders = r['unit'], [p for p in r['commander_' + side] if not p.startswith('?')]
        out = [(('period', bisect.bisect(PERIODS, r['year']), r['kind'], unit), 1.0), (('battle', n), 1.0)]
        if r['nation_' + side]:
            out.append((('nation', r['nation_' + side], r['year'] // 50, unit), 1.0))
        if r['war']:
            out += [(('war', r['war'], unit), 1.0), (('kind', r['war'], r['kind'], unit), 1.0)]
        return out + [(('leader', p, unit), 1 / len(leaders)) for p in leaders]

    def losses(self, known):
        """Killed, wounded and captured say something about the size of a battle, which counts for the average of both sides."""
        rows = [(n, math.log(r['losses'])) for n, r in enumerate(self.rows) if r['unit'] == 'men' and (r.get('losses') or 0) >= 5]
        pairs = [((known[n, 'a'][0] + known[n, 'b'][0]) / 2, y) for n, y in rows if (n, 'a') in known and (n, 'b') in known]
        if len(pairs) < ENOUGH:
            return []
        mx, my = (math.fsum(c) / len(pairs) for c in zip(*pairs))
        slope = math.fsum((x - mx) * (y - my) for x, y in pairs) / math.fsum((x - mx) ** 2 for x, _ in pairs)
        spread = math.sqrt(math.fsum((y - my - slope * (x - mx)) ** 2 for x, y in pairs) / len(pairs)) / slope
        out = []
        for n, y in rows:
            shares = defaultdict(float)
            for side in 'ab':
                for cause, share in self.causes(n, side):
                    shares[cause] += share / 2
            out.append(((y - my) / slope + mx - self.middle['men'], spread ** -2, list(shares.items())))
        return out

    def guess(self, n, side):
        return math.exp(self.middle[self.rows[n]['unit']] + math.fsum(share * self.effect.get(cause, 0.0) for cause, share in self.causes(n, side)))


def known_sizes(rows):
    """{(row, side): (logarithm of the size, how unsure it is by itself)} for every size that does not need a guess."""
    return {(n, s): (math.log(r['size_' + s]), FROM_UNITS if r['basis_' + s] == 'units' else 0.0) for n, r in enumerate(rows) for s in 'ab' if r['size_' + s]}


def fill(rows, hand):
    """Give both sides of every row a size and say where it comes from. Before this, a size is (number, 'men' or 'ships', from units) or None."""
    for r in rows:
        given = [r['size_' + s] for s in 'ab']
        units = {g[1] for g in given if g}
        r['unit'] = units.pop() if all(given) and len(units) == 1 else 'ships' if r['kind'] == 'sea' else 'men'
        for s, size in zip('ab', given):
            text = r.get('strength_' + s, '')
            number = size[0] if size and size[1] == r['unit'] and size[0] > 0 else None
            believed = number and (shrink(number, r['year'], text) if r['unit'] == 'men' else number)
            basis = '' if not number else 'shrunk' if believed != number else 'units' if size[2] else 'table'
            ours = hand.get(r['page'], {}).get(s)
            r['size_' + s], r['basis_' + s] = (float(ours), 'ours') if ours else (rounded(believed) if basis == 'shrunk' else believed, basis)
    sizes = Sizes(rows, known_sizes(rows))
    for n, r in enumerate(rows):
        for s in 'ab':
            if not r['size_' + s]:
                r['size_' + s], r['basis_' + s] = rounded(sizes.guess(n, s)), 'estimate'


def by_hand(root):
    path = Path(root) / HAND
    return read_json(path)['estimates'] if path.exists() else {}


def hidden_sizes(rows, parts=4):
    """How far off are the estimates? Known sizes are hidden, some with and some without the enemy's, and estimated from the rest.

    Returns, for both cases, the factor that half of the estimates stay within and the number of sizes tested."""
    known = {k: v for k, v in known_sizes(rows).items() if rows[k[0]]['basis_' + k[1]] in ('table', 'units', 'shrunk')}
    both = [n for n in range(len(rows)) if (n, 'a') in known and (n, 'b') in known]
    off = {'enemy known': [], 'enemy unknown': []}
    for part in range(parts):
        alone, pairs = both[part::2 * parts], both[part + parts::2 * parts]
        hidden = {(n, 'ab'[i % 2]): 'enemy known' for i, n in enumerate(alone)} | {(n, s): 'enemy unknown' for n in pairs for s in 'ab'}
        sizes = Sizes(rows, {k: v for k, v in known.items() if k not in hidden})
        for (n, s), case in hidden.items():
            off[case].append(abs(math.log(sizes.guess(n, s)) - known[n, s][0]))
    return {case: {'sizes': len(v), 'factor': round(math.exp(sorted(v)[len(v) // 2]), 2)} for case, v in off.items() if v}
