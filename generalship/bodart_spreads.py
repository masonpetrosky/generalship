"""How much do commanders differ, and how much nations and single years? v7's model, with these spreads estimated.

The design is docs/bodart-spreads-v1.md. `--prepare` tries the method on invented winners, `--run` makes the single
run on the real ones, `--write` rewrites the report and table, and the default action recomputes every summary from
the saved draws and repeats the start of several chains.
"""

import csv
import io
import math
import random
import subprocess
from bisect import bisect_left
from collections import Counter, defaultdict
from functools import partial
from itertools import accumulate, combinations
from pathlib import Path

from . import bodart_commander_robustness as rb
from . import bodart_common as bc
from . import bodart_nation_drift as nd
from . import bodart_ratings as v1
from . import bodart_ratings_v6 as v6
from . import bodart_ratings_v7 as v7
from .parallel import pmap
from .sources import digest, read_json

SIMULATION = 'data/bodart/spreads-v1/simulation.json'
DESIGN = 'docs/bodart-spreads-v1.md'
RUN = 'artifacts/bodart-spreads-v1.json'
REPORT = 'artifacts/bodart-spreads-v1.md'
CSV_OUT = 'artifacts/bodart-spreads-v1.csv'

SIDES, SCHEMES = v6.SIDES, nd.SCHEMES
PARTS = ('nation', 'period', 'commander', 'campaign')
NUMBERS = ('force', *PARTS)
WIDEST = 2.0  # before seeing the results, every spread between 0 and this is taken to be equally likely
HALF_LIVES = (1, 2, 4, 8, 16, 32, 64)  # years, equally likely beforehand
START = dict(zip(PARTS, (1.0, 0.5, 0.5, 0.5))), 8
AS_V7 = dict(zip(PARTS, (v6.RATING['nation_sd'], 0.01, v6.RATING['theta_sd'], 0.01))), 8  # v7 has no parts for single years
STEP, TRIES = 0.2, 2  # size and number of the proposed changes to the spreads in one sweep
CUT = 0.64  # where Devroye's method switches between its two series
WORLDS = {'random': 64, 'no_lasting': 96, 'as_v7': 32}  # invented worlds of each kind
SWEEPS = {'world': (1200, 200), 'all': (3000, 500), 'without_napoleon': (2000, 400), 'held_out': (1000, 200), 'as_v7': (500, 50)}  # (all, dropped at the start)
CHAINS = {'all': 8, 'without_napoleon': 4}
THIN = 10  # every tenth draw of the spreads is saved
EARLY = 20  # every chain also saves its values after this many sweeps, so that a check can repeat its start
TRUE_SPREADS = (0, 0.5), (0.5, 1), (1, WIDEST)  # how the random worlds are grouped by the true lasting spread between commanders
SCEPTIC = 0.5  # for comparison: a starting point that favours small spreads (half-normal with this SD)
SMALL = 0.1  # the lasting spread between commanders is close to zero below this; the test counts such draws
V7_SLOPE = 1.1099  # v7's slope for troop numbers, to count its ratings in troops too; `verify` compares it with v7's run
TOLERANCE = 1e-6

require = partial(bc.require, prefix='Bodart spreads')


# ---------- the sampler ----------

def normal_below(x):
    return math.erfc(-x / math.sqrt(2)) / 2


def polya_gamma(z, rng):
    """A draw from the Polya-Gamma distribution PG(1, z). It turns the logistic model into a normal one (Polson, Scott and Windle, 2013)."""
    z = abs(z) / 2
    rate = math.pi ** 2 / 8 + z * z / 2
    root = math.sqrt(1 / CUT)
    left = 4 / math.pi * rate * math.exp(rate * CUT) * (
        math.exp(-z) * normal_below(root * (CUT * z - 1)) + math.exp(z) * normal_below(-root * (CUT * z + 1)))
    while True:
        if rng.random() * (1 + left) < 1:
            x = CUT + rng.expovariate(1.0) / rate
        else:
            x = _inverse_gaussian_below_cut(z, rng)
        total, n = _term(0, x), 0
        height = rng.random() * total
        while True:
            n += 1
            total += _term(n, x) if n % 2 == 0 else -_term(n, x)
            if n % 2 and height <= total:
                return x / 4
            if n % 2 == 0 and height > total:
                break


def _term(n, x):
    """Term n of the alternating series for the density at x."""
    k = n + 0.5
    if x > CUT:
        return math.pi * k * math.exp(-(k * math.pi) ** 2 * x / 2)
    return math.pi * k * (2 / (math.pi * x)) ** 1.5 * math.exp(-2 * k * k / x)


def _inverse_gaussian_below_cut(z, rng):
    """An inverse Gaussian draw with mean 1/z and shape 1, given that it lies below CUT."""
    if z * CUT < 1:
        while True:
            e, f = rng.expovariate(1.0), rng.expovariate(1.0)
            if e * e <= 2 * f / CUT:
                x = CUT / (1 + e * CUT) ** 2
                if rng.random() <= math.exp(-z * z * x / 2):
                    return x
    mean = 1 / z
    while True:
        y = mean * rng.gauss(0, 1) ** 2
        x = mean * (1 + (y - math.sqrt(4 * y + y * y)) / 2)
        if rng.random() * (mean + x) > mean:
            x = mean * mean / x
        if x <= CUT:
            return x


def team(row, side):
    """Everyone who commanded this side: one man in v7's list, several where 'joint_a' or 'joint_b' names a joint command."""
    return row.get('joint_' + side) or [row[side]]


class Model:
    """A battle list as one system of unknowns: troop numbers, nations, nations by year, commanders, commanders by year.

    A commander seen in one year only has a single unknown, 'both', because the battles cannot tell his lasting part from
    that year's. A part that touches one battle only is no unknown at all: it adds noise to that battle. A side under joint
    command counts as the average of its commanders.
    """

    def __init__(self, rows):
        battles = Counter(u for r in rows for s in SIDES for u in team(r, s))
        in_year = Counter((u, r['year']) for r in rows for s in SIDES for u in team(r, s))
        years, active = defaultdict(set), defaultdict(set)
        for r in rows:
            for s in SIDES:
                for u in team(r, s):
                    years[u].add(r['year'])
                active[r['nation_' + s]].add(r['year'])
        self.place, self.kinds = {}, ['force']
        for nation in sorted(active):
            self._add('nation', nation)
        gaps = []
        for nation, own in sorted(active.items()):
            spots = [(self._add('period', nation, y), y) for y in sorted(own)]
            gaps += [(i, j, z - y) for (i, y), (j, z) in zip(spots, spots[1:])]
        for u in sorted(battles):
            if battles[u] > 1:
                self._add('both' if len(years[u]) == 1 else 'commander', u)
        for u, y in sorted(in_year):
            if in_year[u, y] > 1 and len(years[u]) > 1:
                self._add('campaign', u, y)
        self.battles = []  # (its unknowns with their size, one-battle commanders, other one-battle years)
        for r in rows:
            own, alone, single = defaultdict(float, {0: r['x']}), 0.0, 0.0
            for s, sign in zip(SIDES, (1.0, -1.0)):
                people, nation, year = team(r, s), r['nation_' + s], r['year']
                share = 1 / len(people)
                parts = [(('nation', nation), sign), (('period', nation, year), sign)]
                parts += [(key, sign * share) for u in people for key in (('commander', u), ('campaign', u, year))]
                for key, size in parts:
                    if key in self.place:
                        own[self.place[key]] += size
                alone += share * share * sum(battles[u] == 1 for u in people)
                single += share * share * sum(battles[u] > 1 and in_year[u, year] == 1 for u in people)
            self.battles.append(([(i, size) for i, size in own.items() if size], alone, single))
        self._plan(gaps)

    def _add(self, kind, *who):
        self.place['commander' if kind == 'both' else kind, *who] = len(self.kinds)
        self.kinds.append(kind)
        return len(self.kinds) - 1

    def _plan(self, gaps):
        """The order of elimination (fewest links first), and where every product of the factorisation goes."""
        linked = [set() for _ in self.kinds]
        for group in [[i for i, _ in own] for own, _, _ in self.battles] + [(i, j) for i, j, _ in gaps]:
            for i in group:
                linked[i].update(group)
        waiting, order = {i: own - {i} for i, own in enumerate(linked)}, []
        while waiting:
            i = min(waiting, key=lambda k: (len(waiting[k]), k))
            own = waiting.pop(i)
            order.append((i, own))
            for j in own:
                waiting[j] |= own
                waiting[j] -= {i, j}
        rank, slot = {i: n for n, (i, _) in enumerate(order)}, {}
        self.steps, self.size = [], 0  # (unknown, its slots, the later unknowns it is linked to, where their products go)
        for i, own in order:
            later = sorted(own, key=rank.__getitem__)
            for n, j in enumerate(later, self.size):
                slot[i, j] = slot[j, i] = n
            self.steps.append((i, slice(self.size, self.size + len(later)), later, []))
            self.size += len(later)
        for _, _, later, targets in self.steps:
            for k, j in enumerate(later):
                to = [slot[j, other] for other in later[k + 1:]]
                together = len(to) > 5 and to[-1] - to[0] == len(to) - 1
                targets.append((j, k + 1, slice(to[0], to[-1] + 1) if together else None, to))
        self.pairs = [[(slot[i, j], u * v) for (i, u), (j, v) in combinations(own, 2)] for own, _, _ in self.battles]
        self.links = [(slot[i, j], i, j, gap) for i, j, gap in gaps]

    def level(self, weights, won, spreads, half_life):
        """How well these spreads fit, with all ratings integrated out: (log density, and what `ratings` needs to draw them)."""
        nation, period, commander, campaign = (spreads[p] ** 2 for p in PARTS)
        prior = {'force': v6.FORCE_SD ** -2, 'nation': 1 / nation, 'period': 1 / period, 'commander': 1 / commander, 'campaign': 1 / campaign,
                 'both': 1 / (commander + campaign)}
        diagonal, rest, x = [prior[k] for k in self.kinds], [0.0] * self.size, [0.0] * len(self.kinds)
        total, noise = math.fsum(map(math.log, diagonal)), []
        for n, i, j, gap in self.links:
            kept = 0.5 ** (gap / half_life)
            free = 1 - kept * kept
            diagonal[i] += prior['period'] * kept * kept / free
            diagonal[j] += prior['period'] * (1 / free - 1)
            rest[n] = -prior['period'] * kept / free
            total -= math.log(free)
        for w, y, (own, alone, single), pairs in zip(weights, won, self.battles, self.pairs):
            extra = alone * (commander + campaign) + single * campaign
            noise.append(extra)
            if y is None:
                continue
            push = y - 0.5
            if extra:
                shrink = 1 + w * extra
                total += push * push * extra / shrink - math.log(shrink)
                w, push = w / shrink, push / shrink
            for i, size in own:
                diagonal[i] += w * size * size
                x[i] += push * size
            for n, product in pairs:
                rest[n] += w * product
        for i, own, _, targets in self.steps:
            links, pivot = rest[own], diagonal[i]
            step = x[i] / pivot
            total += step * x[i] - math.log(pivot)
            for link, (j, k, block, to) in zip(links, targets):
                share = link / pivot
                diagonal[j] -= share * link
                x[j] -= step * link
                if block:
                    rest[block] = [old - share * size for old, size in zip(rest[block], links[k:])]
                else:
                    for n, size in zip(to, links[k:]):
                        rest[n] -= share * size
        return total / 2, diagonal, rest, x, noise

    def ratings(self, level, rng):
        """All unknowns, drawn at once."""
        _, diagonal, rest, x, _ = level
        x = x[:]
        for i, own, later, _ in reversed(self.steps):
            x[i] = (x[i] - sum(link * x[j] for link, j in zip(rest[own], later))) / diagonal[i] + rng.gauss(0, 1) / math.sqrt(diagonal[i])
        return x

    def settle(self, state, won, rng, estimate=True, held=()):
        """The first half of a step: new weights, then spreads that suit them, with all ratings integrated out: (weights, level, spreads, half-life)."""
        odds, spreads, half_life = state
        weights = [0.0 if y is None else polya_gamma(z, rng) for z, y in zip(odds, won)]
        level = self.level(weights, won, spreads, half_life)
        for _ in range(TRIES if estimate else 0):
            moved, years = nearby(spreads, half_life, rng)
            proposed = {**moved, **{p: spreads[p] for p in held}}, years
            other = self.level(weights, won, *proposed)
            if math.log(1 - rng.random()) < other[0] - level[0]:
                (spreads, half_life), level = proposed, other
        return weights, level, spreads, half_life

    def draw(self, weights, level, won, rng):
        """The second half of a step: all unknowns, and the log-odds of every battle."""
        ratings, odds = self.ratings(level, rng), []
        for w, y, (own, _, _), extra in zip(weights, won, self.battles, level[4]):
            z = sum(size * ratings[i] for i, size in own)
            if extra:
                shrink = 1 + w * extra
                z += extra * (0.0 if y is None else y - 0.5 - w * z) / shrink + math.sqrt(extra / shrink) * rng.gauss(0, 1)
            odds.append(z)
        return ratings, odds

    def sweep(self, state, won, rng, estimate=True, held=()):
        """One step of the sampler: (log-odds of every battle, spreads, half-life) -> the next such state, and all unknowns.

        `won` holds 1 if side a won, 0 if it lost, and None if the winner is to be predicted. Without `estimate`, the
        spreads stay as they are; otherwise only those of the parts in `held` do.
        """
        weights, level, spreads, half_life = self.settle(state, won, rng, estimate, held)
        ratings, odds = self.draw(weights, level, won, rng)
        return (odds, spreads, half_life), ratings


def nearby(spreads, half_life, rng):
    """Spreads and a half-life close to the given ones; going there is as likely as coming back."""
    moved = {p: abs(s + STEP * rng.gauss(0, 1)) for p, s in spreads.items()}
    place = HALF_LIVES.index(half_life) + rng.choice((-1, 0, 1))
    return {p: min(s, 2 * WIDEST - s) for p, s in moved.items()}, HALF_LIVES[place] if 0 <= place < len(HALF_LIVES) else half_life


def explore(model, won, seed, length, estimate=True, people=()):
    """One chain: every draw of (force, spreads, half-life), the chance of every unknown winner, and the `people`'s ratings.

    Each chance is given twice, from the first and from the second half of the chain, to show how far chance draws matter.
    """
    rng, (sweeps, dropped) = random.Random(f'{rb.SEED}/spreads/{seed}'), length
    state, early = ([0.0] * len(won), *(START if estimate else AS_V7)), None
    draws, unknown = [], [i for i, y in enumerate(won) if y is None]
    chances, spots = [[0.0, 0.0] for _ in unknown], [model.place['commander', u] for u in people]
    first, second = [0.0] * len(people), [0.0] * len(people)
    for n in range(1, sweeps + 1):
        state, ratings = model.sweep(state, won, rng, estimate)
        odds, spreads, half_life = state
        values = [ratings[0], *(spreads[p] for p in PARTS), half_life]
        if n == EARLY:
            early = values
        if n <= dropped:
            continue
        draws.append(values)
        for k, i in enumerate(unknown):
            chances[k][2 * n > sweeps + dropped] += bc.sigmoid(odds[i])
        lasting = spreads['commander'] ** 2 / (spreads['commander'] ** 2 + spreads['campaign'] ** 2)
        for k, i in enumerate(spots):
            alone = model.kinds[i] == 'both'
            rating = ratings[i] * (lasting if alone else 1.0)
            first[k] += rating
            second[k] += rating * rating + (lasting * spreads['campaign'] ** 2 if alone else 0.0)
    kept = max(1, sweeps - dropped)
    return {'early': early, 'draws': draws, 'chances': [[2 * c / kept for c in own] for own in chances], 'ratings': [[a / kept, b / kept] for a, b in zip(first, second)]}


# ---------- the method tried on invented winners ----------

def blind(rows):
    """What the simulation may see of the battle list: no winners and no losses."""
    return [{k: r[k] for k in ('x', 'year', 'a', 'b', 'nation_a', 'nation_b', 'joint_a', 'joint_b') if k in r} for r in rows]


def invent(rows, force, spreads, half_life, rng):
    """Winners drawn in a world with these spreads."""
    return imagine(rows, force, spreads, half_life, rng)[0]


def imagine(rows, force, spreads, half_life, rng):
    """A world with these spreads: (winners, log-odds of every battle, {part: its value} for commanders and lasting nations)."""
    active, period, others = defaultdict(set), {}, {}
    for r in rows:
        for s in SIDES:
            active[r['nation_' + s]].add(r['year'])
    for nation, years in sorted(active.items()):
        before, z = None, 0.0
        for y in sorted(years):
            kept = 0.0 if before is None else 0.5 ** ((y - before) / half_life)
            z = kept * z + math.sqrt(1 - kept * kept) * rng.gauss(0, 1)
            period[nation, y], before = spreads['period'] * z, y

    def part(kind, *who):
        if (kind, *who) not in others:
            others[kind, *who] = rng.gauss(0, spreads[kind])
        return others[kind, *who]

    won, odds = [], []
    for r in rows:
        z = force * r['x']
        for s, sign in zip(SIDES, (1, -1)):
            nation, people = r['nation_' + s], team(r, s)
            side = part('nation', nation) + period[nation, r['year']]
            for u in people:
                side += part('commander', u) / len(people)
                side += part('campaign', u, r['year']) / len(people)
            z += sign * side
        odds.append(z)
        won.append(int(rng.random() < bc.sigmoid(z)))
    return won, odds, others


def world_truth(kind, rng):
    """(force, spreads, half-life) of an invented world: drawn from what the model takes to be equally likely, or v7's assumptions."""
    force, spreads, half_life = rng.uniform(0.5, 2.0), {p: rng.uniform(0, WIDEST) for p in PARTS}, rng.choice(HALF_LIVES)
    if kind == 'no_lasting':
        spreads['commander'] = 0.0
    if kind == 'as_v7':
        spreads = {**START[0], 'nation': v6.RATING['nation_sd'], 'period': 0.0, 'commander': v6.RATING['theta_sd'], 'campaign': 0.0}
    return force, spreads, half_life


def middle(values, share=0.95):
    """[low, median, high]: the median and the range that holds the middle `share` of the draws."""
    own = sorted(values)
    return [own[min(len(own) - 1, int(q * len(own)))] for q in ((1 - share) / 2, 0.5, (1 + share) / 2)]


def world_chain(task, rows, length):
    """(the truth of an invented world, what the method makes of its winners)"""
    kind, number = task
    rng = random.Random(f'{rb.SEED}/spreads/world/{kind}/{number}')
    truth = world_truth(kind, rng)
    return truth, explore(Model(rows), invent(rows, *truth, rng), f'world/{kind}/{number}/chain', length)


def _world(task, rows):
    (force, spreads, half_life), chain = world_chain(task, rows, SWEEPS['world'])
    columns = dict(zip(NUMBERS, zip(*chain['draws'])))
    return {'truth': {'force': force, **spreads}, 'half_life': half_life, 'early': chain['early'], 'small': near_zero(columns['commander']),
            'range_95': {k: middle(c) for k, c in columns.items()}, 'range_50': {k: middle(c, 0.5)[::2] for k, c in columns.items()}}


def near_zero(draws):
    return sum(s < SMALL for s in draws) / len(draws)


def beaten(small, worlds):
    """The share of the invented worlds without lasting differences in which more draws came close to zero."""
    return sum(w['small'] > small for w in worlds['no_lasting']) / len(worlds['no_lasting'])


def shown(small, worlds):
    """Lasting differences between commanders count as shown if fewer draws come close to zero than in 95% of the worlds without them."""
    return beaten(small, worlds) >= rb.PASS_MARK


def reliability(worlds):
    """How often the ranges held the truth, how wide they were, and how often a lasting spread between commanders was shown."""
    random_worlds, out = worlds['random'], {}
    for name in NUMBERS:
        own = [(w['truth'][name], *w['range_95'][name], *w['range_50'][name]) for w in random_worlds]
        out[name] = {'in_95': sum(low <= t <= high for t, low, _, high, _, _ in own) / len(own),
                     'in_50': sum(low <= t <= high for t, _, _, _, low, high in own) / len(own),
                     'width_95': middle(high - low for _, low, _, high, _, _ in own)[1],
                     'error': math.sqrt(math.fsum((mid - t) ** 2 for t, _, mid, _, _, _ in own) / len(own))}
    found = {kind: [shown(w['small'], worlds) for w in own] for kind, own in worlds.items()}
    for low, high in TRUE_SPREADS:
        found[f'{low:g} to {high:g}'] = [shown(w['small'], worlds) for w in random_worlds if low <= w['truth']['commander'] < high]
    return {'ranges': out, 'lasting_shown': {k: {'worlds': len(own), 'shown': sum(own)} for k, own in found.items()},
            'as_v7_median': {p: middle(w['range_95'][p][1] for w in worlds['as_v7'])[1] for p in PARTS}}


def _settings():
    return {'worlds': WORLDS, 'sweeps': {k: list(v) for k, v in SWEEPS.items()}, 'widest': WIDEST, 'half_lives': list(HALF_LIVES)}


def prepare(root):
    root = Path(root)
    tasks = [(kind, i) for kind, count in WORLDS.items() for i in range(count)]
    rows = blind(read_json(root / v7.COHORT)['rows'])
    results = dict(zip(tasks, pmap(_world, tasks, rows)))
    worlds = {kind: [results[kind, i] for i in range(count)] for kind, count in WORLDS.items()}
    return {'kind': 'bodart-spreads-simulation', 'version': 1, 'battles': len(rows), 'settings': _settings(),
            'input_sha256': {v7.COHORT: digest(root / v7.COHORT)}, 'reliability': reliability(worlds), 'worlds': worlds}


def prepare_before_fit(root):
    require(not (Path(root) / RUN).exists(), 'the single run exists, so its simulation is fixed')
    return prepare(root)


# ---------- the real winners ----------

def tasks_of(rows):
    """Every chain of the single run, longest first: one task is (what it is for, which one)."""
    folds = [f'{scheme}/{k}' for scheme in SCHEMES for k in range(len(nd.folds_of(rows, scheme)))]
    return [(kind, str(i)) for kind, count in CHAINS.items() for i in range(count)] + [(kind, f) for kind in ('held_out', 'as_v7') for f in folds]


def chain(task, shared, length=None):
    """One chain on the real winners. The kinds 'held_out' and 'as_v7' hide the winners of one fold and predict them."""
    (kind, which), (rows, people) = task, shared
    if kind == 'without_napoleon':
        rows = v6.without_napoleon(rows, v7.NAPOLEON)
    won = nd.winners(rows)
    if kind in ('held_out', 'as_v7'):
        scheme, k = which.split('/')
        for i in nd.folds_of(rows, scheme)[int(k)]:
            won[i] = None
    return explore(Model(rows), won, f'{kind}/{which}', length or SWEEPS[kind], kind != 'as_v7', people if kind == 'all' else ())


def ranked(published):
    return [e['unit'] for e in published['estimates'] if e['rank'] is not None]


def make_chains(rows, published):
    """The raw material of the run: the saved draws, every held-out chance, and the first values of every chain."""
    tasks, people = tasks_of(rows), ranked(published)
    done = dict(zip(tasks, pmap(chain, tasks, (rows, people))))
    draws = {kind: [[[round(v, 5) for v in d] for d in done[kind, str(i)]['draws'][THIN - 1::THIN]] for i in range(count)] for kind, count in CHAINS.items()}
    halves = {kind: {scheme: [[0.0] * len(rows) for _ in range(2)] for scheme in SCHEMES} for kind in ('held_out', 'as_v7')}
    for kind, chances in halves.items():
        for scheme, own in chances.items():
            for k, fold in enumerate(nd.folds_of(rows, scheme)):
                for i, pair in zip(fold, done[kind, f'{scheme}/{k}']['chances']):
                    own[0][i], own[1][i] = pair
    moments = {u: [done['all', str(i)]['ratings'][n] for i in range(CHAINS['all'])] for n, u in enumerate(people)}
    return {'draws': draws, 'halves': halves, 'moments': moments, 'early': {'/'.join(t): done[t]['early'] for t in tasks}}


def weighted_middle(values, weights, share=0.95):
    """`middle` with a weight for every draw."""
    own = sorted(zip(values, weights))
    reached = list(accumulate(w for _, w in own))
    return [own[bisect_left(reached, q * reached[-1])][0] for q in ((1 - share) / 2, 0.5, (1 + share) / 2)]


def summary(chains, rows):
    """What the saved draws say about the spreads."""
    draws = [d for own in chains for d in own]
    columns = dict(zip((*NUMBERS, 'half_life'), zip(*draws)))
    numbers = math.fsum(r['x'] ** 2 for r in rows) / len(rows)
    shares = []
    for d in draws:
        sizes = [d[0] ** 2 * numbers, *(2 * s * s for s in d[1:5])]
        shares.append([s / math.fsum(sizes) for s in sizes])
    sceptic = [math.exp(-math.fsum(s * s for s in d[1:5]) / (2 * SCEPTIC ** 2)) for d in draws]
    return {
        'range_95': {k: middle(columns[k]) for k in NUMBERS},
        'in_troops': {k: middle(math.expm1(s / f) for s, f in zip(columns[k], columns['force'])) for k in PARTS},
        'shares': {k: middle(own) for k, own in zip(NUMBERS, zip(*shares))},
        'near_zero': {k: near_zero(columns[k]) for k in PARTS},
        'half_life': {str(h): columns['half_life'].count(h) / len(draws) for h in HALF_LIVES},
        'sceptic': {k: weighted_middle(columns[k], sceptic) for k in NUMBERS},
        'disagreement': {k: disagreement([[d[n] for d in own] for own in chains]) for n, k in enumerate(NUMBERS)},
    }


def disagreement(chains):
    """Gelman and Rubin's ratio: 1 if the chains cannot be told apart."""
    n, means = len(chains[0]), [math.fsum(c) / len(c) for c in chains]
    centre = math.fsum(means) / len(means)
    between = math.fsum((m - centre) ** 2 for m in means) / (len(means) - 1)
    within = math.fsum((v - m) ** 2 for c, m in zip(chains, means) for v in c) / (len(chains) * (n - 1))
    return math.sqrt((n - 1) / n + between / within)


def commanders_of(published, moments):
    """Every ranked commander's lasting rating beside v7's: the mean of the draws, with a 95% interval."""
    out = []
    for e in published['estimates']:
        if e['rank'] is not None:
            mean, square = (math.fsum(m[k] for m in moments[e['unit']]) / len(moments[e['unit']]) for k in (0, 1))
            width = v1.Z95 * math.sqrt(square - mean * mean)
            out.append({**{k: e[k] for k in ('unit', 'name', 'network', 'battles', 'wins', 'nations')}, 'v7': {k: e[k] for k in ('rank', 'theta')},
                        'theta': mean, 'interval_95': [mean - width, mean + width]})
    for e in out:
        e['rank'] = 1 + sum(o['network'] == e['network'] and round(o['theta'], 6) > round(e['theta'], 6) for o in out)
    return out


def analyse(rows, published, raw, worlds):
    """Everything that follows from the chains. `worlds` are the invented ones, for the test of lasting differences."""
    old, halves = published['held_out'], raw['halves']
    models = {s: {'force': old[s]['force'], 'nation': old[s]['nation'], 'v7': old[s]['tight'],
                  **{name: [(a + b) / 2 for a, b in zip(*halves[kind][s])] for name, kind in (('as_v7', 'as_v7'), ('estimated', 'held_out'))}} for s in SCHEMES}
    lists = {'all': rows, 'without_napoleon': v6.without_napoleon(rows, v7.NAPOLEON)}
    changes = {name: {s: rb.contrast(rows, models[s][new], models[s][ref]) for s in SCHEMES}
               for name, new, ref in (('against_v7', 'estimated', 'v7'), ('averaging', 'as_v7', 'v7'), ('estimating', 'estimated', 'as_v7'))}
    spreads = {kind: summary(raw['draws'][kind], own) for kind, own in lists.items()}
    small = spreads['all']['near_zero']['commander']
    return {
        'spreads': spreads,
        'lasting': {'near_zero': small, 'worlds': len(worlds['no_lasting']), 'beaten': beaten(small, worlds), 'shown': shown(small, worlds)},
        'scores': {s: {m: v6.score(rows, p) for m, p in models[s].items()} for s in SCHEMES},
        'changes': changes,
        'by_half': {s: [rb.loss(rows, half) - rb.loss(rows, models[s]['v7']) for half in halves['held_out'][s]] for s in SCHEMES},
        'next_version': 'estimated' if all(changes['against_v7'][s]['battle']['change'] < 0 for s in SCHEMES) else 'as_v7',
        'by_war': {s: nd.by_war(rows, models[s]['estimated'], models[s]['v7']) for s in SCHEMES},
        'commanders': commanders_of(published, raw['moments']),
    }


# ---------- run and check ----------

def _inputs(root):
    simulation = read_json(root / SIMULATION)
    require(simulation['settings'] == _settings(), 'the simulation has other settings')
    require(simulation['input_sha256'] == {v7.COHORT: digest(root / v7.COHORT)}, 'the simulation used other battles')
    return read_json(root / v7.COHORT)['rows'], read_json(root / v7.RUN), simulation


def _bindings(root):
    return {p: digest(root / p) for p in (DESIGN, SIMULATION, v7.COHORT, v7.RUN)}


def run_experiment(root):
    """The single run on real winners. It needs a clean commit of the design, code, tests and simulation."""
    root = Path(root)
    require(not (root / RUN).exists(), 'the single run already exists; preserve it')
    git = partial(subprocess.check_output, cwd=root, text=True)
    require(not git(['git', 'status', '--porcelain']), 'commit the design, code, tests and simulation first')
    rows, published, simulation = _inputs(root)
    raw = make_chains(rows, published)
    return {
        'kind': 'bodart-spreads-run',
        'version': 1,
        'status': 'primary_verified_exploratory',
        'git_rev': git(['git', 'rev-parse', 'HEAD']).strip(),
        'input_sha256': _bindings(root),
        'settings': _settings(),
        'battles': len(rows),
        'nation_names': published['nation_names'],
        'reliability': simulation['reliability'],
        **analyse(rows, published, raw, simulation['worlds']),
        **raw,
    }


def check_simulation(rows, simulation):
    """Repeat the start of one invented world of each kind, and recompute what the worlds add up to."""
    worlds = simulation['worlds']
    require({kind: len(own) for kind, own in worlds.items()} == WORLDS, 'number of worlds')
    require(bc.approx_equal(reliability(worlds), simulation['reliability']), 'what the worlds add up to')
    for kind, own in worlds.items():
        (force, spreads, half_life), start = world_chain((kind, 0), blind(rows), (EARLY, 0))
        require(bc.approx_equal([{'force': force, **spreads}, half_life, start['early']], [own[0][k] for k in ('truth', 'half_life', 'early')], TOLERANCE),
                'an invented world: ' + kind)


def check_starts(rows, published, run):
    """Repeat the start of the first chain of each kind, and of each kind of fold."""
    tasks = tasks_of(rows)
    require(list(run['early']) == ['/'.join(t) for t in tasks], 'number of chains')
    first = {(kind, which.split('/')[0] if '/' in which else ''): (kind, which) for kind, which in reversed(tasks)}
    for task in first.values():
        require(bc.approx_equal(chain(task, (rows, ()), (EARLY, 0))['early'], run['early']['/'.join(task)], TOLERANCE), 'the start of chain ' + '/'.join(task))


def verify(root):
    """Recompute every summary from the saved draws, repeat the start of several chains, and compare the printed files."""
    root = Path(root)
    rows, published, simulation = _inputs(root)
    run = read_json(root / RUN)
    bc.verify_input_bindings(root, run['input_sha256'], _bindings(root), prefix='Bodart spreads')
    require(run['settings'] == _settings(), 'settings')
    require(round(published['model']['beta'], 4) == V7_SLOPE, "v7's slope")
    again = analyse(rows, published, run, simulation['worlds'])
    require(bc.approx_equal(again, {k: run[k] for k in again}), 'summaries differ')
    require(run['reliability'] == simulation['reliability'], 'simulated reliability in the run')
    check_simulation(rows, simulation)
    check_starts(rows, published, run)
    require((root / REPORT).read_text(encoding='utf-8') == render_report(run), 'report differs')
    require((root / CSV_OUT).read_text(encoding='utf-8') == render_csv(run), 'table differs')


# ---------- report ----------

PART_NAMES = {'force': 'Troop numbers', 'nation': 'Nations, lasting', 'period': 'Nations, at the time', 'commander': 'Commanders, lasting',
              'campaign': 'Commanders, in one year'}
MODEL_NAMES = {'force': 'Troop numbers only', 'nation': '+ nation', 'v7': '+ nation and commander (v7)',
               'as_v7': "v7's spreads, averaged over what is uncertain", 'estimated': '**Estimated spreads**'}
ASSUMED = {'nation': v6.RATING['nation_sd'], 'commander': v6.RATING['theta_sd']}  # v7's spreads


def _range(numbers, form='.2f'):
    low, mid, high = (format(v, form) for v in numbers)
    return f'`{mid}` ({low} to {high})'


def _troops(numbers):
    low, mid, high = (f'{v:.0%}' for v in numbers)
    return f'`{mid}` ({low} to {high})'


def _place(value, numbers):
    low, _, high = numbers
    return 'inside' if low <= value <= high else 'below' if value < low else 'above'


def verdict_lines(run):
    """What the run says about commanders, and which model the next version uses. Both follow rules fixed in the design."""
    s, assumed = run['spreads']['all'], ASSUMED['commander']
    (low, mid, high), step, before = s['range_95']['commander'], s['in_troops']['commander'], math.expm1(assumed / V7_SLOPE)
    head = ('**Commanders differ in a lasting way.**' if run['lasting']['shown'] else
            '**Lasting differences between commanders are not shown: they may be close to zero.**')
    where = {'inside': 'lies inside that range', 'below': 'is too low for this model', 'above': 'is too high for this model'}[_place(assumed, (low, mid, high))]
    change = {scheme: run['changes']['against_v7'][scheme]['battle'] for scheme in SCHEMES}
    better = {scheme: change[scheme]['change'] < 0 for scheme in SCHEMES}
    if all(better.values()):
        rule = 'With estimated spreads the model predicts battles of other decades and of other years better than v7.'
    elif any(better.values()):
        good, bad = sorted(SCHEMES, key=lambda scheme: not better[scheme])
        rule = f'With estimated spreads the model predicts battles of other {good}s better than v7, but not battles of other {bad}s.'
    else:
        rule = 'With estimated spreads the model predicts neither battles of other decades nor of other years better than v7.'
    unsure = [f'other {scheme}s' for scheme in SCHEMES if change[scheme]['low'] <= 0 <= change[scheme]['high']]
    if unsure:
        rule += ' This is not certain: ' + ('both 95% intervals include zero.' if len(unsure) == 2 else f'the 95% interval for {unsure[0]} includes zero.')
    rule += (' By the rule fixed in advance, the next version of the ratings ' +
             ('estimates its spreads.' if run['next_version'] == 'estimated' else "keeps v7's assumptions."))
    return [f'{head} The best estimate of their spread is `{mid:.2f}` in log-odds, with a 95% range of {low:.2f} to {high:.2f}. At this spread, a commander one '
            f'step above the average is worth as much as {step[1]:.0%} more troops (range {step[0]:.0%} to {step[2]:.0%}).', '',
            f"v7 assumed a spread of {assumed:g}, which {where}. But the two models do not measure on the same scale. The slope for troop numbers is "
            f"`{s['range_95']['force'][1]:.2f}` here and `{V7_SLOPE:.2f}` in v7, and all ratings grow or shrink with it. Counted in troops, one step in v7 was worth "
            f"{before:.0%}, which is {_place(before, step)} the new range. (This comparison was worked out after the run.)", '', rule]


def spread_lines(run):
    s = run['spreads']['all']
    old = {p: (f'`{ASSUMED[p]:.2f}`', f'`{math.expm1(ASSUMED[p] / V7_SLOPE):.0%}`') if p in ASSUMED else ('none', 'none') for p in PARTS}
    return ['| Differences between | Spread, log-odds (95% range) | v7 assumed | One step is worth, in troops | v7, in troops | Share of the differences |', '|---|---|---:|---|---:|---|',
            f"| {PART_NAMES['force']} | | | | | {_troops(s['shares']['force'])} |",
            *(f"| {PART_NAMES[p]} | {_range(s['range_95'][p])} | {old[p][0]} | {_troops(s['in_troops'][p])} | {old[p][1]} | {_troops(s['shares'][p])} |" for p in PARTS)]


def reliability_lines(run):
    r, count = run['reliability'], WORLDS
    found = {k: f"{v['shown']} of {v['worlds']}" for k, v in r['lasting_shown'].items()}
    return [f"The method was first tried on {sum(count.values())} invented worlds whose true spreads are known. In {count['random']} of them the spreads were drawn at "
            'random. The table shows how often the ranges held the truth.', '',
            '| Differences between | 95% range held the truth | 50% range held the truth | Typical width of the 95% range |', '|---|---:|---:|---:|',
            *(f"| {PART_NAMES[p]} | {r['ranges'][p]['in_95']:.0%} | {r['ranges'][p]['in_50']:.0%} | `{r['ranges'][p]['width_95']:.2f}` |" for p in PARTS), '',
            f"Lasting differences between commanders count as shown if fewer draws put their spread below {SMALL:g} than in {rb.PASS_MARK:.0%} of the {count['no_lasting']} "
            'worlds without such differences. How often other worlds passed:', '',
            '| Invented world | Lasting differences shown |', '|---|---:|',
            f"| v7's assumptions are right: spread {v6.RATING['theta_sd']:g} | {found['as_v7']} |",
            *(f'| other spreads at random, this one from {low:g} to {high:g} | {found[f"{low:g} to {high:g}"]} |' for low, high in TRUE_SPREADS)]


def war_lines(run, count=4):
    names = run['nation_names']
    out = ['| Predicted from | Decade | Nations | Battles | Change in log loss, summed |', '|---|---|---|---:|---:|']
    for scheme in SCHEMES:
        wars = run['by_war'][scheme]
        out += [f"| other {scheme}s | {w['decade']}s | {' – '.join(names[n] for n in w['nations'])} | {w['battles']} | `{w['change']:+.2f}` |"
                for w in wars[:count] + wars[-count:]]
    return out


def without_the_best(run, scheme):
    """The change per battle if the nations and decade that gain most are left out."""
    first, *others = run['by_war'][scheme]
    require(first['change'] <= min(w['change'] for w in others), 'order of the wars')
    return math.fsum(w['change'] for w in others) / sum(w['battles'] for w in others)


def render_report(run):
    s, order, changes = run['spreads'], nd.in_network(run), run['changes']
    every, without = s['all'], s['without_napoleon']
    (n, rho), first = nd.agreement(run), order[0]
    clear = [e['name'] for e in run['commanders'] if e['interval_95'][0] > 0 or e['interval_95'][1] < 0]
    likely = [f"{h} year{'s' if h != '1' else ''} ({p:.0%})" for h, p in sorted(every['half_life'].items(), key=lambda t: (-t[1], int(t[0])))[:3]]
    lines = [
        '# How much do commanders differ, and how much do nations?',
        '',
        *verdict_lines(run),
        '',
        f"v7 decides in advance how far apart nations and commanders can be. Here the results of the same {run['battles']} battles decide. The model also "
        'gets two parts that v7 lacks: a nation can be stronger or weaker for a time, and a commander can have a good or bad year, for example because of the '
        f'army he led. The [design](../{DESIGN}) was pushed before the model was fitted to any real winner. Primary-verified and exploratory. '
        '[v7](bodart-ratings-v7.md) stays the current ratings; this page does not change them.',
        '',
        '## The estimated spreads',
        '',
        *spread_lines(run),
        '',
        'A spread is the standard deviation of the ratings, called one step here. About one in six is at least one step above the average. The last column takes '
        "two sides at random: it is each part's share of the variance of their log-odds. Ranges hold 95% of the draws. The shares are a summary of the "
        'model and not of causes.',
        '',
        f"A nation's strength at the time fades. The likeliest half-lives of its link to earlier years are {', '.join(likely)}.",
        '',
        f"- **Could it be zero?** {run['lasting']['near_zero']:.1%} of the draws put the lasting spread between commanders below {SMALL:g}. That is fewer than in "
        f"{round(run['lasting']['beaten'] * run['lasting']['worlds'])} of {run['lasting']['worlds']} invented worlds without lasting differences. The mark set in advance is "
        f'{rb.PASS_MARK:.0%}.',
        f"- **Without Napoleon's battles** the lasting spread between commanders is {_range(without['range_95']['commander'])}.",
        f"- **If small spreads are thought likelier beforehand** (half-normal with SD {SCEPTIC:g} instead of flat up to {WIDEST:g}), it is "
        f"{_range(every['sceptic']['commander'])}.",
        f"- **Do the chains agree?** The largest ratio of Gelman and Rubin is `{max(max(own['disagreement'].values()) for own in s.values()):.3f}`; "
        '1 means that the chains cannot be told apart.',
        '',
        '### How far can the method be trusted?',
        '',
        *reliability_lines(run),
        '',
        '## Does it predict better?',
        '',
        'Each battle is predicted by a model that never saw its decade, or its year. The spreads are estimated again each time, without the battles to be '
        'predicted. Lower is better; equal odds score `0.6931`.',
        '',
        '| Predicted from | Model | Log loss | Brier | Log loss, decades equal | Brier, decades equal |',
        '|---|---|---:|---:|---:|---:|',
        *(v6._score_row(f'other {scheme}s | {name}', run['scores'][scheme][m]) for scheme in SCHEMES for m, name in MODEL_NAMES.items()),
        '',
        '| Change in log loss per battle | Other decades | Other years |',
        '|---|---|---|',
        *(f"| {label} | {' | '.join(v6._change(changes[name][scheme]['battle']) for scheme in SCHEMES)} |" for name, label in (
            ('against_v7', '**Estimated spreads against v7**'), ('averaging', "of which: v7's spreads, but averaged over what is uncertain"),
            ('estimating', 'of which: estimating the spreads, with the two new parts'))),
        '',
        'The ranges in parentheses are 95% intervals from resampling whole decades. The rule for the next version looks only at the first row and asks whether '
        'both changes are below zero. It picks the model that predicts better. It is not a test of significance.',
        '',
        'The chances are averages over random draws. Each half of the draws alone gives changes of '
        + ' and '.join(f"`{a:+.4f}` and `{b:+.4f}` for other {scheme}s" for scheme, (a, b) in run['by_half'].items()) + '.',
        '',
        '### Where the difference comes from',
        '',
        'The largest gains and losses against v7, by nations and decade.',
        '',
        *war_lines(run),
        '',
        'Without the nations and decade that gain most, the change per battle would be '
        + ' and '.join(f'`{without_the_best(run, scheme):+.4f}` for other {scheme}s' for scheme in SCHEMES) + '.',
        '',
        '## What it would do to the commanders',
        '',
        f'A preview, not a new ranking. The estimates are the lasting part only: what a commander shows year after year. In the largest network ({n} ranked '
        f'commanders) the rank correlation with v7 is `{rho:.2f}`. '
        + (f"Only {' and '.join(clear)} {'has' if len(clear) == 1 else 'have'} an interval that excludes zero." if clear else 'No interval excludes zero.'),
        '',
        f"The new estimates are on the scale of this model and cannot be compared with v7's directly. Counted in troops, {first['name']} is worth about "
        f"{math.exp(first['theta'] / every['range_95']['force'][1]):.1f} times his numbers here and {math.exp(first['v7']['theta'] / V7_SLOPE):.1f} times in v7.",
        '',
        '| New rank | Commander | Nation | Won–lost | New estimate (95% interval) | Estimate in v7 | v7 rank |',
        '|---:|---|---|:---:|---|---:|---:|',
        *(f"| {e['rank']} | {e['name']} | {v6._nations(e, run['nation_names'])} | {v6._record(e)} | {v6._estimate(e)} | `{e['v7']['theta']:+.2f}` "
          f"| {e['v7']['rank']} |" for e in order[:15]),
        '',
        f"All {len(run['commanders'])} ranked commanders are in the [table](../{CSV_OUT}).",
        '',
        '## Limits',
        '',
        "- A commander's lasting part is what stays after troop numbers, his nation, his nation's strength at the time and his single years. It still holds "
        'everything else that stayed with him, such as a good staff, a well-trained army or easy opponents. It is not a measure of skill.',
        '- These are the battles v7 was fitted to, so the predictions test the model on known data, not on new battles.',
        '- All commanders share one spread, whatever their nation or century, and so do all nations.',
        f'- Every spread from 0 to {WIDEST:g} was taken to be equally likely beforehand. With so few battles per commander, this choice still matters a little. '
        'Where a range ends close to this limit, the true value could be higher.',
        '- Bodart (1908) is the only source, and he lists only battles he judged important.',
        '',
        '## Provenance',
        '',
        f'- Design: [`{DESIGN}`](../{DESIGN})',
        f'- Simulation made before the fit: [`{SIMULATION}`](../{SIMULATION})',
        f'- Battle list and ratings compared: [`{v7.COHORT}`](../{v7.COHORT}), [`{v7.RUN}`](../{v7.RUN})',
        f'- All ranked commanders: [`{CSV_OUT}`](../{CSV_OUT}); full run, with the saved draws: [`{RUN}`](../{RUN})',
        f"- Base Git commit before the fit: `{run['git_rev']}`",
        '',
    ]
    return '\n'.join(lines)


def render_csv(run):
    """Every ranked commander's lasting rating with estimated spreads, beside v7's."""
    out = io.StringIO()
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(['commander', 'nations', 'network', 'battles', 'wins', 'rank', 'estimate', 'low_95', 'high_95', 'v7_rank', 'v7_estimate'])
    for e in sorted(run['commanders'], key=lambda e: (e['network'], e['rank'], e['unit'])):
        writer.writerow([e['name'], v6._nations(e, run['nation_names']), e['network'], e['battles'], e['wins'], e['rank'], f"{e['theta']:.4f}",
                         *(f'{x:.4f}' for x in e['interval_95']), e['v7']['rank'], f"{e['v7']['theta']:.4f}"])
    return out.getvalue()


def main(argv=None):
    return bc.run_experiment_cli(
        __doc__, prepare_fn=prepare_before_fit, run_fn=run_experiment, render_md_fn=render_report, render_csv_fn=render_csv,
        verify_fn=verify, cohort_path=SIMULATION, run_path=RUN, report_path=REPORT, csv_path=CSV_OUT, argv=argv)


if __name__ == '__main__':
    main()
