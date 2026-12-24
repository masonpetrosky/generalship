"""One ranking of generals from all periods of history, by the battles they won beyond what an average general would have won.

The battles come from data/world/battles-v1.csv, who the generals were from data/world/people-v1.json. The chance of
each side depends on the size of the armies, on who besieged whom, on the nation (always, and in that quarter century) and on
who was in charge.
How much each of these counts is worked out from the battles themselves.
For the score of a general, the army is judged only by how it did under others up to the general's last battle. So nobody
loses credit to an army for its victories under that same general, or for what heirs did with it later.
A large battle counts for more than a small one, and a crushing victory for more than one that was barely won. That goes for
how good somebody seems to be and for the score. It also goes for the side that lost.
Everybody in charge at least three times gets a place. So does everybody the owner asked for and everybody famous, if they
were in charge at all. Famous means an article in at least FAMOUS language editions of Wikipedia.
`--run` estimates all of this by random draws and saves the result, `--write` rewrites the list, and the default action
checks that the saved result belongs to the data and that a short new run agrees with it.
"""

import argparse
import bisect
import csv
import io
import json
import math
import random
import re
from collections import Counter, defaultdict
from functools import partial
from pathlib import Path
from types import SimpleNamespace
from typing import Any, NamedTuple
from urllib.parse import quote

from . import army_sizes
from . import bodart_common as bc
from .parallel import pmap
from .sources import digest, read_json
from .wikitext import fold
from .world_battles import DECISIONS, UNKNOWN

BATTLES = 'data/world/battles-v1.csv'
PEOPLE = 'data/world/people-v1.json'
STORIES = 'data/world/stories-v1.json'  # longer stories about the first of the greatest generals
SURPRISES = 'data/world/surprises-v1.json'  # the same for famous names further down
RESULT = 'artifacts/world-ranking-v1.json'
REPORT = 'artifacts/ranking.md'
TABLE = 'artifacts/ranking.csv'
WEBSITE = 'https://masonpetrosky.github.io/generalship/'

NEEDED = 3  # battles in charge for a place in the list
FAMOUS = 50  # language editions of Wikipedia with an article: enough for a place with fewer battles
LIMIT = math.log(10)  # an army more than ten times as large counts as ten times as large
SPAN = 25  # years for which the strength of a nation is taken to be the same
PARTS = ('nation', 'time', 'person')
FIXED = ('size', 'role')  # what an army twice as large and being the besieger are worth: a few weights that every battle shares
KINDS = ('land', 'siege', 'sea')
EARLIER = {'Britain': (1707, 'England'), 'Austria': (1648, 'Holy Roman Empire'), 'Germany': (1871, 'Prussia'), 'Italy': (1861, 'Savoy and Sardinia'), 'Iran': (1935, 'Persia'), 'North Vietnam': (1955, 'Viet Minh')}
START = {'size': 2.0, 'role': 2.0, 'nation': 0.7, 'time': 0.5, 'person': 0.8}  # the first two stay as they are and leave those weights wide open
LIGHTEST = 0.02  # no battle counts for less
WIDEST = 3.0  # before seeing the data, every spread between 0 and this is taken to be equally likely
CHAINS, SWEEPS, DROP, THIN = 8, 3000, 500, 10
JUDGE = 5  # every so many draws the scores are worked out, which takes longer than a draw
HIDE = 5  # parts of the battles for the test with hidden battles
TIMES = (500, 1500, 1650, 1789, 1816, 1870, 1914, 1939, 1946)  # a battle is large or small compared with the others between two of these years
AGES = (('ancient', 'Ancient world (before 500)', 500), ('medieval', 'Middle Ages (500 to 1500)', 1500), ('gunpowder', 'Pike and musket (1500 to 1788)', 1789),
        ('napoleonic', 'Age of Napoleon (1789 to 1815)', 1816), ('nineteenth', 'From Waterloo to 1913', 1914), ('world-wars', 'World wars (1914 to 1945)', 1946),
        ('modern', 'Since 1946', 10000))

require = partial(bc.require, prefix='World ranking')


class Side(NamedTuple):
    nation: str
    people: tuple  # those in charge; they share the credit equally
    size: float | None
    also: tuple = ()  # others who fought there under them
    guessed: bool = False  # the size is an estimate of ours
    line: float | None = None  # a fleet counted in ships of the line


class Battle(NamedTuple):
    id: str
    name: str
    year: int
    kind: str  # land, siege or sea
    a: Side
    b: Side
    unit: str  # men or ships
    result: str  # a, b or draw
    source: str  # wikipedia, bodart or both
    page: str  # Wikipedia article, if there is one
    war: str = ''
    besieger: str = ''  # a or b; empty if it was no siege or if nobody knows
    margin: float = 1.0  # how clear the victory was, from 0.5 to 1.5


def favour(weight):
    """The chance of the besieger, everything else being equal."""
    return 1 / (1 + math.exp(-weight))


def twice(weight):
    """The chance of winning with an army twice as large, everything else being equal."""
    return 2 ** weight / (1 + 2 ** weight)


def read_battles(root):
    out = []
    with (Path(root) / BATTLES).open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f):
            a, b = (Side(r[f'nation_{s}'], tuple(p if p != UNKNOWN else UNKNOWN + r['id'] + s for p in r[f'commander_{s}'].split(' | ')), float(r[f'size_{s}']) if r[f'size_{s}'] else None,
                         tuple(p for p in r[f'also_{s}'].split(' | ') if p), r[f'basis_{s}'] in army_sizes.GUESSED, float(r[f'line_{s}']) if r[f'line_{s}'] else None) for s in 'ab')
            out.append(Battle(r['id'], r['battle'], int(r['year']), r['kind'], a, b, r['unit'], r['result'], r['source'], r['page'], r['war'], r['besieger'], float(r['margin'])))
    return out


# ---------- the model ----------

def larger(battle):
    """(whose numbers these are, how much larger the army of side a was as a logarithm), or None where the sizes do not count.

    The lexicon's numbers come from one careful hand and say more about the winner than those in Wikipedia's tables. Our own
    estimates say less, and walls and ships change what numbers are worth. So each of these groups has a weight of its own.
    Before 1500 the loser's army was exaggerated most. Used here, those numbers would say that larger armies lose more often,
    so they only decide how much a battle counts.
    """
    if not battle.a.size or not battle.b.size or battle.year < army_sizes.OLD:
        return None
    group = 'lexicon' if battle.source != 'wikipedia' else 'estimated' if guessed(battle) else battle.kind
    return group, max(-LIMIT, min(LIMIT, math.log(power(battle.a) / power(battle.b))))


def power(side):
    """The size of an army, or of a fleet in ships of the line."""
    return side.line or side.size or 0


def guessed(battle):
    return battle.a.guessed or battle.b.guessed


def importance(battles):
    """How much each battle counts: from nearly 0 for the smallest of its time to nearly 2 for the largest, 1 for one in the middle."""
    def group(b):
        return bisect.bisect(TIMES, b.year), b.unit
    both, sizes = [power(b.a) + power(b.b) for b in battles], defaultdict(list)
    for b, size in zip(battles, both):
        sizes[group(b)].append(size)
    for values in sizes.values():
        values.sort()
    return [(bisect.bisect_left(own, size) + bisect.bisect_right(own, size)) / len(own) for own, size in ((sizes[group(b)], size) for b, size in zip(battles, both))]


def weights(battles):
    """What each battle tells about those in charge and adds to their scores: its size times how clear the victory was. 2 counts like two battles of weight 1."""
    return [max(LIGHTEST, size * b.margin) for b, size in zip(battles, importance(battles))]


def helper(weight, z, rng):
    """A draw close to the Polya-Gamma distribution PG(weight, z): a gamma distribution with the same mean and spread.

    The exact one takes far longer for weights that are not whole numbers. Every unknown adds up many of these draws or stays near its start, so the difference hardly shows."""
    z = abs(z)
    if z < 0.01:
        mean, variance = weight / 4, weight / 24
    else:
        t = math.tanh(z / 2)
        mean, variance = weight * t / (2 * z), weight * (2 * t - z * (1 - t * t)) / (4 * z ** 3)
    return rng.gammavariate(mean * mean / variance, variance / mean)


def attack(battle):
    """(which weight, +1 if side a besieged and -1 if side b did), or None. An army that comes to the rescue belongs to the besieged.

    Where the sizes are estimated or do not count, the besieger is worth more, because besiegers usually had more men.
    """
    if battle.kind != 'siege' or not battle.besieger:
        return None
    return 'besieger, sizes known' if larger(battle) and not guessed(battle) else 'besieger, sizes unknown', 1.0 if battle.besieger == 'a' else -1.0


class Model:
    """Log odds = weight times the size of the armies + weight of the besieger + nation (always + in that quarter century) + those in charge, side a minus side b.

    Battles in `hidden` take no part in the estimate; the chain predicts them.
    """

    def __init__(self, battles, hidden=(), parts=(*FIXED, *PARTS)):
        self.names, self.part, self.index = [], [], {}
        self.rows, self.hidden = [self.row(b, parts) for b in battles], [self.row(b, parts) for b in hidden]
        self.points = [{'a': 1.0, 'b': 0.0, 'draw': 0.5}[b.result] for b in battles]
        self.touch = [[] for _ in self.names]
        for n, row in enumerate(self.rows):
            for i, v in row:
                self.touch[i].append((n, v))
        self.kinds, self.worth = [b.kind for b in battles], weights(battles)
        side = [[(self.index['nation', self.names[i][0]], i, v) for i, v in row if self.part[i] == 'time'] if {'nation', 'time'} <= {*parts} else [] for row in self.rows]
        self.sides = side  # for each battle: both nations, with their part for that quarter century
        self.periods = defaultdict(list)
        for i, part in enumerate(self.part):
            if part == 'time' and 'nation' in parts:
                self.periods[self.index['nation', self.names[i][0]]].append(i)
        self.order = defaultdict(list)  # for each nation and quarter century: its battles by date
        for b in sorted(range(len(battles)), key=lambda b: battles[b].year):
            for _, period, _ in side[b]:
                self.order[period].append(b)
        self.led = {i: [(b, v, next((s for s in side[b] if s[2] * v > 0), None)) for b, v in self.touch[i]] for i, part in enumerate(self.part) if part == 'person'}
        dates = {period: [battles[b].year for b in fights] for period, fights in self.order.items()}
        self.until = {}  # for each general: how many of these battles were over by the end of the general's career
        for i, led in self.led.items():
            last = max((battles[b].year for b, *_ in led), default=0)
            self.until[i] = {period: bisect.bisect_right(dates[period], last) for nation in {s[0] for *_, s in led if s} for period in self.periods[nation] if period in dates}
        self.people, self.weights = ([i for i, part in enumerate(self.part) if part in k] for k in (('person',), FIXED))

    def row(self, battle, parts):
        """The unknowns that decide a battle, each with how much it counts for side a."""
        keys = [(part, *found) for part, found in (('size', larger(battle)), ('role', attack(battle))) if found]
        for side, sign in ((battle.a, 1.0), (battle.b, -1.0)):
            keys += [('person', p, sign / len(side.people)) for p in side.people]
            if side.nation:
                keys += [('nation', side.nation, sign), ('time', (side.nation, math.floor(battle.year / SPAN)), sign)]
        row = defaultdict(float)
        for part, name, value in keys:
            if part in parts:
                if (part, name) not in self.index:
                    self.index[part, name] = len(self.names)
                    self.names.append(name)
                    self.part.append(part)
                row[self.index[part, name]] += value
        return [(i, v) for i, v in row.items() if v]


def armies_under_others(model, x, eta, weight, prior, kappa, rng):
    """For every general and every battle: how much stronger the army would look, judged only by what others did with it before
    and during the general's career.

    One random draw of the two parts of the nation, everything else staying as it is in this draw. An army that nobody else
    had led by then comes out as an average one, give or take how much armies differ.
    """
    told = []  # what each battle says about each of its two armies
    for b, sides in enumerate(model.sides):
        own, w = {}, weight[b]
        for nation, period, v in sides:
            own[period] = w * v * v, v * (kappa[b] - w * (eta[b] - v * (x[nation] + x[period])))
        told.append(own)
    so_far = {}  # the same, added up battle after battle
    for period, fights in model.order.items():
        p = h = 0.0
        so_far[period] = sums = [(p, h)]
        for b in fights:
            p, h = p + told[b][period][0], h + told[b][period][1]
            sums.append((p, h))
    wide, narrow, out = prior['nation'], prior['time'], {}
    for i, led in model.led.items():
        known = {period: so_far[period][n] for period, n in model.until[i].items()}
        for b, _, side in led:
            if side:
                (p, h), (own_p, own_h) = known[side[1]], told[b][side[1]]
                known[side[1]] = max(p - own_p, 0.0), h - own_h
        strength, needed = {}, dict.fromkeys(side[1] for *_, side in led if side)
        for nation in dict.fromkeys(side[0] for *_, side in led if side):
            all_p, all_h = wide, 0.0
            for period in model.periods[nation]:
                p, h = known.get(period, (0.0, 0.0))
                share = narrow / (p + narrow)
                all_p += p * share
                all_h += h * share
            always = all_h / all_p + rng.gauss(0, 1) / math.sqrt(all_p)
            for period in model.periods[nation]:
                if period in needed:
                    p, h = known[period]
                    strength[period] = always + (h - p * always) / (p + narrow) + rng.gauss(0, 1) / math.sqrt(p + narrow)
        for b, _, side in led:
            out[i, b] = side[2] * (strength[side[1]] - x[side[0]] - x[side[1]]) if side else 0.0
    return out


def chain(job, model):
    """One series of random draws (Gibbs sampling): its averages, and every tenth draw of each score."""
    seed, sweeps, drop = job
    rng, other = random.Random(seed), random.Random(f'{seed}-armies')
    gauss, sqrt, exp = rng.gauss, math.sqrt, math.exp
    n = len(model.names)
    x, eta, spread = [0.0] * n, [0.0] * len(model.rows), dict(START)
    member = {k: [i for i in range(n) if model.part[i] == k] for k in PARTS}
    kappa = [w * (y - 0.5) for w, y in zip(model.worth, model.points)]
    rating, expected, gained, hidden = [0.0] * n, defaultdict(float), defaultdict(float), [0.0] * len(model.hidden)
    spreads, draws, kept, judged = [], [], 0, 0
    for t in range(sweeps):
        weight = [helper(w, z, rng) for w, z in zip(model.worth, eta)]
        prior = {k: s ** -2 for k, s in spread.items()}
        for i, touch in enumerate(model.touch):
            old, precision, total = x[i], prior[model.part[i]], 0.0
            for b, v in touch:
                w = weight[b] * v
                precision += w * v
                total += v * kappa[b] - w * (eta[b] - v * old)
            x[i] = total / precision + gauss(0, 1) / sqrt(precision)
            step = x[i] - old
            for b, v in touch:
                eta[b] += v * step
        for k in (k for k in PARTS if len(member[k]) > 1):
            squares, shape = sum(x[i] ** 2 for i in member[k]), (len(member[k]) - 1) / 2
            for _ in range(50):
                value = sqrt(squares / 2 / rng.gammavariate(shape, 1))
                if value < WIDEST:
                    spread[k] = value
                    break
        if t < drop:
            continue
        kept += 1
        for i in model.people:
            rating[i] += x[i]
        for i in model.weights:
            rating[i] += x[i]
        for b, row in enumerate(model.hidden):
            hidden[b] += 1 / (1 + exp(-sum(v * x[i] for i, v in row)))
        spreads.append([spread[k] for k in PARTS])
        if model.hidden or kept % JUDGE:
            continue
        judged += 1
        now, change = [], armies_under_others(model, x, eta, weight, prior, kappa, other)
        for i in model.people:
            total = 0.0
            for b, v in model.touch[i]:
                sign = 1 if v > 0 else -1
                chance, without = 1 / (1 + exp(-sign * eta[b])), 1 / (1 + exp(-sign * (eta[b] - v * x[i] + change[i, b])))
                gain = model.worth[b] * (chance - without)
                total += gain
                expected[i, b] += without
                gained[i, model.kinds[b]] += gain
            now.append(total)
        if kept % THIN == 0:
            draws.append(now)
    judged = max(judged, 1)
    return {'rating': [rating[i] / kept for i in model.people], 'score': [math.fsum(gained[i, k] for k in KINDS) / judged for i in model.people],
            'by_kind': {k: v / judged for k, v in gained.items()}, 'expected': {k: v / judged for k, v in expected.items()},
            'spreads': [sum(c) / kept for c in zip(*spreads)], 'weights': [rating[i] / kept for i in model.weights], 'hidden': [p / kept for p in hidden], 'draws': draws}


def quantile(values, q):
    values = sorted(values)
    at = q * (len(values) - 1)
    low = math.floor(at)
    return values[low] + (at - low) * (values[min(low + 1, len(values) - 1)] - values[low])


def likely_places(draws, listed):
    """The places between which each general falls in nine of ten draws."""
    found = defaultdict(list)
    for draw in draws:
        for place, n in enumerate(sorted(listed, key=lambda n: -draw[n]), 1):
            found[n].append(place)
    return {n: [round(quantile(v, 0.05)), round(quantile(v, 0.95))] for n, v in found.items()}


def estimate(battles, asked=(), chains=CHAINS, sweeps=SWEEPS, drop=DROP, seed=2026, workers=None):
    """Scores of everybody who was in charge: in full for those who get a place in the list, only the score for the others."""
    model = Model(battles)
    runs = pmap(chain, [(f'{seed}-{c}', sweeps, drop) for c in range(chains)], model, workers)
    fought = Counter(p for b in battles for s in (b.a, b.b) for p in s.people)
    people, others = {}, {}
    listed = [n for n, i in enumerate(model.people) if not model.names[i].startswith(UNKNOWN) and (fought[model.names[i]] >= NEEDED or model.names[i] in asked)]
    places = likely_places([d for r in runs for d in r['draws']], listed)
    for n, i in enumerate(model.people):
        name, means = model.names[i], [r['score'][n] for r in runs]
        if name.startswith(UNKNOWN):
            continue
        if fought[name] < NEEDED and name not in asked:
            others[name] = round(sum(means) / chains, 2)
            continue
        draws = [d[n] for r in runs for d in r['draws']]
        people[name] = {
            'score': round(sum(means) / chains, 3), 'low': round(quantile(draws, 0.05), 2), 'high': round(quantile(draws, 0.95), 2),
            'places': places[n],
            'rating': round(sum(r['rating'][n] for r in runs) / chains, 3), 'noise': round(math.dist(means, [sum(means) / chains] * chains) / chains, 4),
            'by_kind': {k: round(math.fsum(r['by_kind'][i, k] for r in runs) / chains, 3) for k in KINDS if (i, k) in runs[0]['by_kind']},
            'expected': {battles[b].id: round(sum(r['expected'][i, b] for r in runs) / chains, 3) for b, _ in model.touch[i]}}
    return {'spreads': {k: round(sum(r['spreads'][j] for r in runs) / chains, 3) for j, k in enumerate(PARTS)},
            'weights': {model.names[i]: round(sum(r['weights'][j] for r in runs) / chains, 3) for j, i in enumerate(model.weights)},
            'battles': len(battles), 'unknowns': len(model.names), 'people': people, 'others': others}


def predict_part(job, battles):
    """The chances of side a in one part of the battles, worked out from all the others."""
    parts, part, sweeps, drop, seed = job
    hidden = split(battles)[part]
    model = Model([b for n, b in enumerate(battles) if n not in hidden], [battles[n] for n in hidden], parts)
    return dict(zip(hidden, chain((f'{seed}-{parts}-{part}', sweeps, drop), model)['hidden']))


def split(battles):
    """The battles in HIDE random parts, always the same ones."""
    order = list(range(len(battles)))
    random.Random(5).shuffle(order)
    return [dict.fromkeys(sorted(order[k::HIDE])) for k in range(HIDE)]


def hidden_battles(battles, sweeps=600, drop=120, seed=2026, workers=None):
    """Does it help to know who was in charge, and who besieged whom? Every fifth of the battles is hidden once and predicted from the others."""
    versions = {'with_names': (*FIXED, *PARTS), 'without_names': (*FIXED, 'nation', 'time'), 'without_besieger': ('size', *PARTS)}
    jobs = [(parts, part, sweeps, drop, seed) for parts in versions.values() for part in range(HIDE)]
    found = pmap(predict_part, jobs, battles, workers)
    fought = Counter(p for b in battles for s in (b.a, b.b) for p in s.people)
    decided = [n for n, b in enumerate(battles) if b.result != 'draw']
    experienced = [n for n in decided if all(max(fought[p] for p in s.people) >= 5 for s in (battles[n].a, battles[n].b))]
    sieges = [n for n in decided if battles[n].kind == 'siege']
    out: dict[str, Any] = {}
    for group, members in (('all', decided), ('experienced', experienced), ('sieges', sieges)):  # the second: on both sides somebody with at least five battles
        out[group] = {'battles': len(members)}
        if not members:
            continue
        for v, name in enumerate(versions):
            chance = {n: p for part in found[v * HIDE:(v + 1) * HIDE] for n, p in part.items()}
            given = [chance[n] if battles[n].result == 'a' else 1 - chance[n] for n in members]  # what the winner was given
            out[group][name] = {'right': round(sum((p > 0.5) + 0.5 * (p == 0.5) for p in given) / len(given), 4), 'log_loss': round(-sum(map(math.log, given)) / len(given), 4)}
    return out


# ---------- the list ----------

def welcome(root):
    """Those who get a place with fewer battles: the names the owner asked for, and the famous ones."""
    about = read_json(Path(root) / PEOPLE)
    return {*about['asked_for'], *(p for p, languages in about['famous'].items() if languages >= FAMOUS)}


def slug(name):
    return re.sub(r'[^a-z0-9]+', '-', fold(name)).strip('-')


def number(size, unit):
    if size is None:
        return ''
    return f'{size:,.0f} ship{"" if round(size) == 1 else "s"}' if unit == 'ships' else f'{round(size, -int(math.log10(size)) + 2) if size >= 1000 else size:,.0f}'


def sized(side, unit):
    """The size as the pages show it: our own estimates as 'about'."""
    return ('about ' if side.guessed else '') + number(side.size, unit)


def country(nation, year):
    """What readers call a nation in that year. The table keeps one name for all of its history, so that its strength carries over."""
    before, name = EARLIER.get(nation, (0, ''))
    return name if name and year < before else plain_name(nation)


def age_of(years):
    middle = sorted(years)[len(years) // 2]
    return next(key for key, _, end in AGES if middle < end)


def load(root):
    """Everything the pages need, in the order of the ranking."""
    root = Path(root)
    battles, saved, about = {b.id: b for b in read_battles(root)}, read_json(root / RESULT), read_json(root / PEOPLE)
    people, asked = about['people'], about['asked_for']
    surprises = read_json(root / SURPRISES)['stories']
    stories = {key: [p['text'] for p in story] for key, story in (read_json(root / STORIES)['stories'] | surprises).items()}

    def named(keys):
        return [(p, 'unknown' if p.startswith(UNKNOWN) else people.get(p, {}).get('name') or plain_name(p)) for p in keys]
    own, below = defaultdict(list), defaultdict(list)
    worth = dict(zip(battles, weights(list(battles.values()))))
    for b in sorted(battles.values(), key=lambda b: (b.year, battles_order(b))):
        for side, other, letter in ((b.a, b.b, 'a'), (b.b, b.a, 'b')):
            outcome = 'undecided' if b.result == 'draw' else 'won' if b.result == letter else 'lost'
            for p in side.people:
                own[p].append((b, side, other, outcome))
            for p in side.also:
                below[p].append(SimpleNamespace(name=battle_name(b), year=b.year, result=outcome, url=article(b.page), leaders=named(side.people)))
    names = defaultdict(list)  # what else somebody is called, for the search
    for name, key in read_json(root / DECISIONS)['links'].items():
        names[key].append(plain_name(name))
    order = sorted(saved['people'], key=lambda p: (-saved['people'][p]['score'], -saved['people'][p]['rating'], p))
    generals, used = [], set()
    for place, key in enumerate(order, 1):
        result, person = saved['people'][key], people.get(key, {})
        fights = []
        for b, side, other, outcome in own[key]:
            fights.append(SimpleNamespace(
                name=battle_name(b), year=b.year, kind=b.kind, result=outcome, chance=result['expected'][b.id], own=side.size, enemy=other.size, own_text=sized(side, b.unit),
                enemy_text=sized(other, b.unit), worth=worth[b.id], url=article(b.page), foes=named(other.people), nation=country(side.nation, b.year),
                besieged=bool(b.besieger) and (side is b.a) != (b.besieger == 'a')))
        name = person.get('name') or plain_name(key)
        short = slug(name)
        short = short if short and short not in used else next(s for s in (f'{short}-{n}' for n in range(2, 99)) if s not in used)
        used.add(short)
        count, years = Counter(f.result for f in fights), [f.year for f in fights]
        nations = [n for n, _ in Counter(f.nation for f in fights if f.nation).most_common()]
        nations += sorted({plain_name(side.nation) for _, side, *_ in own[key] if side.nation} - {*nations})  # somebody may look for Germany and mean Prussia
        if home := person.get('country'):  # the table names a coalition, a party in a civil war or an ally
            nations = [home, *(n for n in nations if n != home)]
        wars = [w for w, _ in Counter(b.war for b, *_ in own[key] if b.war).most_common()]
        generals.append(SimpleNamespace(
            key=key, slug=short, name=name, who=person.get('who', ''), story=person.get('story', ''), long=stories.get(key, []), life=person.get('life', ''), linked=not key.startswith('~'),
            place=place, score=result['score'], places=result['places'], more=math.fsum(f.worth * ({'won': 1.0, 'lost': 0.0, 'undecided': 0.5}[f.result] - f.chance) for f in fights), worth=math.fsum(f.worth for f in fights) / len(fights), low=result['low'], high=result['high'], rating=result['rating'], battles=len(fights), won=count['won'], lost=count['lost'], drawn=count['undecided'],
            expected=math.fsum(f.chance for f in fights), first=min(years), last=max(years), age=age_of(years), nation=nations[0] if nations else '', nations=nations, aliases=sorted(set(names[key])), wars=wars, fights=fights, below=below.get(key, []),
            kinds=by_kind(fights, result['by_kind'])))
    ranked = rank_kinds(generals)
    away = {*read_json(root / DECISIONS)['not_in_charge']}  # rulers and ministers who gave orders from home
    short = {*(p for p in saved['others'] if not p.startswith('~')), *(p for p in asked if p not in saved['people'] and (p in below or p in away))}
    others = [short_record(key, named([key])[0][1], people.get(key, {}).get('who', ''), own.get(key, []), below.get(key, []), saved['others'].get(key, 0.0)) for key in short]
    others.sort(key=lambda g: (slug(g.name), g.key))
    unlisted = sum(p.startswith('~') for p in saved['others'])  # without an article there is nothing more to say about them
    values = list(battles.values())
    sources = Counter(b.source for b in values)
    summary = {'unlisted': unlisted, 'from_wikipedia': sources['wikipedia'] + sources['both'], 'from_bodart': sources['bodart'] + sources['both'], 'in_both': sources['both'],
               'size_guessed_share': sum(map(guessed, values)) / len(values), 'within_one': sum(abs(g.score) < 1 for g in generals),
               'asked': len(asked), 'asked_ranked': sum(p in saved['people'] for p in asked), 'few': sum(g.battles < NEEDED for g in generals),
               'asked_never_in_charge': sum(p in below and p not in saved['people'] for p in asked), 'asked_away': sorted(named([p])[0][1] for p in asked if p in away and p not in saved['people']),
               'asked_missing': sorted(plain_name(p) for p in asked if p not in below and p not in away and p not in saved['people'])}
    return SimpleNamespace(generals=generals, others=others, battles=values, battle_count=len(values), first_year=min(b.year for b in values), last_year=max(b.year for b in values), summary=summary,
                           weights=saved['weights'], test=saved['test'], ranked=ranked, surprises=list(surprises))


def by_kind(fights, scores):
    """The same score for field battles, sieges and sea battles alone, for each kind with enough battles."""
    out = {}
    for kind in KINDS:
        count = Counter(f.result for f in fights if f.kind == kind)
        if sum(count.values()) >= NEEDED:
            out[kind] = SimpleNamespace(score=scores[kind], battles=sum(count.values()), won=count['won'], lost=count['lost'], drawn=count['undecided'], place=0)
    return out


def rank_kinds(generals):
    """The generals in order for each kind of battle; everybody gets the place in it."""
    ranked = {}
    for kind in KINDS:
        ranked[kind] = sorted((g for g in generals if kind in g.kinds), key=lambda g: (-g.kinds[kind].score, g.place))
        for place, g in enumerate(ranked[kind], 1):
            g.kinds[kind].place = place
    return ranked


def battles_order(b):
    """Battles of one year keep the order of the table, which follows their dates."""
    return int(re.sub(r'\D', '', b.id) or 0)


def plain_name(key):
    return re.sub(r'\s*\([^)]*\)$', '', key.lstrip('~'))


def battle_name(b):
    """The name without a year in brackets, which the pages show anyway."""
    return re.sub(r'\s*\([^()]*\d[^()]*\)$', '', b.name)


def article(page):
    return f'https://en.wikipedia.org/wiki/{quote(page.replace(" ", "_"), safe="/#")}' if page else ''


def short_record(key, name, who, own, below, score):
    """Somebody with too few battles for a place in the list, or none at all."""
    count, all_years = Counter(outcome for *_, outcome in own), [b.year for b, *_ in own] + [f.year for f in below]
    return SimpleNamespace(key=key, name=name, who=who, linked=not key.startswith('~'), score=score, battles=len(own), won=count['won'], lost=count['lost'], drawn=count['undecided'], below=len(below),
                           first=min(all_years, default=None), last=max(all_years, default=None), nation=next((country(side.nation, b.year) for b, side, *_ in own if side.nation), ''))


# ---------- what is saved ----------

def settings():
    return {'needed': NEEDED, 'famous': FAMOUS, 'old': army_sizes.OLD, 'times': list(TIMES), 'span': SPAN, 'judge': JUDGE, 'army': 'as it did under others until the last battle of the general', 'widest': WIDEST, 'chains': CHAINS, 'sweeps': SWEEPS, 'drop': DROP}


def run(root):
    battles = read_battles(root)
    result = {'battles_sha256': digest(Path(root) / BATTLES), 'settings': settings(), 'test': hidden_battles(battles)} | estimate(battles, welcome(root))
    (Path(root) / RESULT).write_text(json.dumps(result, ensure_ascii=False, indent=0, sort_keys=True) + '\n', encoding='utf-8')
    return result


def span(g):
    first, last = (f'{-y} BC' if y < 0 else f'AD {y}' if y < 100 else str(y) for y in (g.first, g.last))
    return first if first == last else f'{first}–{last}'


def signed(x):
    text = f'{x:+.1f}'
    return ('0.0' if text in ('+0.0', '-0.0') else text).replace('-', '−')


def table(generals):
    """The ranking as a Markdown table."""
    lines = ['| Place | General | Who was that? | Score | Won–lost–undecided | Years |', '|---:|---|---|---:|:---:|---|']
    for g in generals:
        lines.append(f'| {g.place:,} | {g.name} | {g.who.replace("|", "/")} | {signed(g.score)} | {g.won}–{g.lost}–{g.drawn} | {span(g)} |')
    return '\n'.join(lines)


def render_report(world):
    first = world.generals[0]
    return (f'# All {len(world.generals):,} generals, ranked\n\n'
            f'[On the website]({WEBSITE}ranking.html) you can search this list, and every general has a page with all battles.\n\n'
            f'The score is the number of battles a general won beyond what an average general would have won in the same place. {first.name} won {first.won} of {first.battles} battles. '
            f'With the same armies and the same enemies, an average general would have won about {first.expected:.0f}. Two things then change the score. Some of the difference was probably luck, which we take off. And large battles count more than small ones, up to twice as much, compared with other battles of the time. That gives {signed(first.score)}. '
            f'The list holds everyone who was in charge in at least {NEEDED} of our {world.battle_count:,} battles, and {world.summary["few"]} well-known ones with fewer. '
            f'[How it works]({WEBSITE}how-it-works.html)\n\n{table(world.generals)}\n')


def render_table(world):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow('place general who life likely_place_first likely_place_last score low_90 high_90 rating battles won lost undecided average_general_would_have_won first_year last_year nation wikipedia_article'.split()
                    + [f'{kind}_{what}' for kind in ('field', 'siege', 'sea') for what in ('place', 'score', 'battles')])
    for g in world.generals:
        writer.writerow([g.place, g.name, g.who, g.life, *g.places, f'{g.score:.2f}', f'{g.low:.2f}', f'{g.high:.2f}', f'{g.rating:.2f}', g.battles, g.won, g.lost, g.drawn, f'{g.expected:.1f}', g.first, g.last, g.nation, g.key if g.linked else '',
                         *(x for k in KINDS for x in ((g.kinds[k].place, f'{g.kinds[k].score:.2f}', g.kinds[k].battles) if k in g.kinds else ('', '', sum(f.kind == k for f in g.fights))))])
    return out.getvalue()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--run', action='store_true')
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args(argv)
    root = args.root
    if args.run:
        run(root)
    saved = read_json(root / RESULT)
    require(saved['battles_sha256'] == digest(root / BATTLES), 'the saved result belongs to another table of battles')
    require(saved['settings'] == settings(), 'the saved result was computed with other settings')
    world = load(root)
    for path, text in ((REPORT, render_report(world)), (TABLE, render_table(world))):
        if args.write:
            (root / path).write_text(text, encoding='utf-8')
        require((root / path).read_text(encoding='utf-8') == text, 'out of date: ' + path)
    short = estimate(read_battles(root), welcome(root), chains=8, sweeps=500, drop=150, seed=7)
    gaps = sorted(abs(short['people'][p]['score'] - r['score']) / (0.25 + 0.05 * abs(r['score'])) for p, r in saved['people'].items())
    require(short['people'].keys() == saved['people'].keys() and short['others'].keys() == saved['others'].keys(), 'the saved result has other people in it')
    require(gaps[-1] < 3 and gaps[len(gaps) // 2] < 0.5, f'a new short run disagrees with the saved result: {gaps[-1]:.1f}')
    require(all(abs(short['weights'][k] - w) < 0.25 for k, w in saved['weights'].items()), 'a new short run gives the army sizes another weight')
    print(f'World ranking: {len(world.generals):,} generals from {world.battle_count:,} battles, led by ' + ', '.join(f'{g.name} ({signed(g.score)})' for g in world.generals[:5]))


if __name__ == '__main__':
    main()
