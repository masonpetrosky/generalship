"""How much do the ratings of v8 depend on exact army sizes?

The design is docs/bodart-army-sizes-v1.md. `--prepare` measures how far other sources differ from Bodart and tries the
method on invented winners, `--run` makes the single run on the real ones, `--write` rewrites the report and table, and
the default action recomputes every summary from the saved chains and repeats the start of several.
"""

import csv
import io
import math
import random
import statistics
import subprocess
from collections import Counter, defaultdict
from functools import partial
from itertools import product
from operator import mul
from pathlib import Path

from . import bodart_commander_robustness as rb
from . import bodart_common as bc
from . import bodart_forward_test as fw
from . import bodart_ratings_v7 as v7
from . import bodart_ratings_v8 as v8
from . import bodart_spreads as sp
from . import bodart_wins_above_average as waa
from . import harbottle_check as hc
from .parallel import pmap
from .sources import digest, read_csv, read_json

STRENGTHS = 'data/estimates/side-strength-v3.json'
LINKS, NUMBERED = 'data/raw/arnold-tables-v1/bodart1908_to_cwsac.json', 'data/raw/arnold-tables-v1/bodart1908_battles.csv'
SIMULATION = 'data/bodart/army-sizes-v1/simulation.json'
DESIGN = 'docs/bodart-army-sizes-v1.md'
RUN = 'artifacts/bodart-army-sizes-v1.json'
REPORT = 'artifacts/bodart-army-sizes-v1.md'
CSV_OUT = 'artifacts/bodart-army-sizes-v1.csv'
INPUTS = (v8.COHORT, v8.RUN, hc.BATTLES, hc.SOURCES, STRENGTHS, LINKS, NUMBERED)

SIDES, PARTS = v8.SIDES, ('nation', 'commander', 'rest')
LEVELS = {'third': 1 / 3, 'equal': 0.7, 'whole': 1.0}  # the share of the difference between the two books that is given to a list
LENGTH = (400, 100)  # steps of one chain, and how many of them are dropped at the start
START = {'nation': 1.44, 'period': 1.46, 'commander': 1.35, 'campaign': 0.24}, 16  # where the chains start: the middle of what v8 found
THIN = 10  # every how many steps the numbers are saved
EARLY = 10  # every chain also saves its numbers after this many steps, so that a check can repeat its start
WORLDS = 22  # invented worlds of the trial
REPEATS = 11  # fits to the same list in the trial, to measure the noise of a chain
TEN = 10
FACTORS = ('1.25', '1.5', '2')  # so many times larger than Bodart says are Napoleon's armies in the last fits, against the enemy's
FITS = {'same': 16, **dict.fromkeys(LEVELS, 40), 'other_books': 16, 'same_battles': 20, **{f'napoleon/{f}': 4 for f in FACTORS}}  # chains of the single run
TOLERANCE = 1e-6
DRAWS = 4000  # resamples of battles

require = partial(bc.require, prefix='Army sizes')


# ---------- how far other sources differ from Bodart ----------

def harbottle_sizes(root):
    """{battle: (army of side a, army of side b)} in Harbottle's book, for every battle in which he gives both."""
    data, _, _ = hc.load(root)
    return {data['in_bodart'][str(c['line'])]: tuple(map(sum, c['numbers'])) for c in data['compared'] if c['numbers']}


def civil_war_sizes(root, rows):
    """The same from the project's own estimates for the Civil War, which rest on other sources. Arnold's table links the battles."""
    strengths = {e['battle_id']: e['sides'] for e in read_json(root / STRENGTHS)['engagements']}
    printed, out = {int(b['battle_id']): b for b in read_csv(root / NUMBERED)}, {}
    for link in read_json(root / LINKS):
        if link['relation'] != 'eq' or len(link['battles_from']) != 1 or len(link['battles_to']) != 1 or link['battles_to'][0] not in strengths:
            continue
        b, sides = printed[link['battles_from'][0]], strengths[link['battles_to'][0]]
        name = b['battle_name'].replace('-', ' ').split()[0]
        own = [r for r in rows if r['year'] == int(b['start_date'][:4]) and r['place'].startswith(name) and abs(v8.v6.page_of(r['id']) - int(b['page'])) <= 1]
        points = {side: (sides[side]['estimate'] or {}).get('point') for side in ('US', 'Confederate')}
        if len(own) == 1 and all(points.values()):
            union, south = points['US'], points['Confederate']
            out[own[0]['id']] = (union, south) if own[0]['nation_a'] == 'usa_union' else (south, union)
    return out


def ratio(sizes):
    return math.log(sizes[0] / sizes[1])


def dot(u, v):
    """The sum of the products, up to the end of the shorter list."""
    return math.fsum(map(mul, u, v))


def differences(rows, sizes):
    """For every battle with other sizes: (its row, the other log ratio minus Bodart's), side a first."""
    return [(r, ratio(sizes[r['id']]) - r['x']) for r in rows if r['id'] in sizes]


def winner_first(pairs):
    return [d if r['y'] else -d for r, d in pairs]


def own_errors(pairs):
    """How much of the difference is each side's own error if the two err independently: what one varies beyond what both share. (Bodart's, the other's.)

    A minus sign means that he varies less than the two share."""
    bodart, other = [r['x'] if r['y'] else -r['x'] for r, _ in pairs], [(r['x'] + d) * (1 if r['y'] else -1) for r, d in pairs]
    shared = statistics.covariance(bodart, other)
    return tuple(math.copysign(math.sqrt(abs(v)), v) for v in (statistics.variance(own) - shared for own in (bodart, other)))


def compared(pairs, seed):
    """How far another source differs from Bodart."""
    first, size = winner_first(pairs), sorted(abs(d) for _, d in pairs)
    rng = random.Random(f'{rb.SEED}/army-sizes/{seed}')
    again = [own_errors(rng.choices(pairs, k=len(pairs))) for _ in range(DRAWS)]
    return {'battles': len(pairs), 'typical': statistics.median(size), 'nine_in_ten': size[int(0.9 * len(size))], 'sd': math.sqrt(statistics.fmean(d * d for d in size)),
            'lean': statistics.fmean(first), 'lean_error': statistics.stdev(first) / math.sqrt(len(first)),
            'own_errors': [{'estimate': own, 'range_95': sp.middle(draws)[::2]} for own, draws in zip(own_errors(pairs), zip(*again))]}


class OneSided:
    """How much of the differences leans to one side for whole nations or commanders: restricted maximum likelihood for a model with
    normal parts for nations, commanders and the rest, and one lean for the winners."""

    def __init__(self, pairs):
        self.values, self.lean = [d for _, d in pairs], [1.0 if r['y'] else -1.0 for r, _ in pairs]
        shares = [sides_of(r) for r, _ in pairs]
        self.shared = {part: [[math.fsum(v * other[part].get(k, 0.0) for k, v in own[part].items()) for other in shares] for own in shares] for part in ('nation', 'commander')}

    def fit(self, spreads):
        """(log likelihood, lean, its standard error)"""
        nation, person, rest = (spreads[p] ** 2 for p in PARTS)
        lower, logs, solved = [], 0.0, ([], [])
        for i, (same_nation, same_person) in enumerate(zip(self.shared['nation'], self.shared['commander'])):
            row = []
            for j in range(i):
                row.append((nation * same_nation[j] + person * same_person[j] - dot(row, lower[j])) / lower[j][j])
            row.append(math.sqrt(nation * same_nation[i] + person * same_person[i] + rest - dot(row, row)))
            lower.append(row)
            logs += 2 * math.log(row[i])
            for own, values in zip(solved, (self.values, self.lean)):
                own.append((values[i] - dot(own, row)) / row[i])
        size = dot(solved[1], solved[1])
        lean = dot(*solved) / size
        misfit = math.fsum((a - lean * b) ** 2 for a, b in zip(*solved))
        return -(logs + misfit + math.log(size)) / 2, lean, 1 / math.sqrt(size)

    def best(self, held=None):
        """The best spreads, with those in `held` fixed: (log likelihood, spreads)."""
        held = held or {}
        spreads, step = {'nation': 0.2, 'commander': 0.2, 'rest': 0.4, **held}, 0.08
        now = self.fit(spreads)[0]
        while step > 0.002:
            tried = [{**spreads, p: max(0.05 if p == 'rest' else 0.0, spreads[p] + move)} for p, move in product(PARTS, (step, -step)) if p not in held]
            found = max(tried, key=lambda s: self.fit(s)[0])
            value = self.fit(found)[0]
            if value > now + 1e-9:
                now, spreads = value, found
            else:
                step /= 2
        return now, spreads


def nation_leans(pairs):
    """{nation: [battles, how much larger the other source makes its armies against the enemy's, on average, as a logarithm]}"""
    own = defaultdict(list)
    for r, d in pairs:
        if r['nation_a'] != r['nation_b']:
            own[r['nation_a']].append(d)
            own[r['nation_b']].append(-d)
    return {nation: [len(x), round(statistics.fmean(x), 4)] for nation, x in sorted(own.items(), key=lambda item: (-len(item[1]), item[0]))}


def sides_of(row):
    """What a one-sided error of a nation or a commander does to the log ratio of this battle: {part: {who: size}}."""
    out = {'nation': defaultdict(float), 'commander': defaultdict(float)}
    for s, sign in zip(SIDES, (1.0, -1.0)):
        people = sp.team(row, s)
        out['nation'][row['nation_' + s]] += sign
        for u in people:
            out['commander'][u] += sign / len(people)
    return out


def pattern_of(pairs, held=None):
    """The pattern of the differences: spreads of their parts (those in `held` are given), the lean towards outnumbered winners, and all differences
    without this lean, in both directions and in order of size."""
    model = OneSided(pairs)
    likelihood, spreads = model.best(held)
    _, lean, error = model.fit(spreads)
    left = [d - (lean if r['y'] else -lean) for r, d in pairs]
    return {**{p: round(s, 4) for p, s in spreads.items()}, 'lean': round(lean, 4), 'lean_error': round(error, 4), 'likelihood': round(likelihood, 4),
            'form': sorted(round(sign * d, 4) for d in left for sign in (1, -1))}


# ---------- other versions of the list ----------

def placed(z, form):
    """The measured difference that stands where z stands in a normal distribution."""
    place = sp.normal_below(z) * (len(form) - 1)
    low = min(int(place), len(form) - 2)
    return form[low] + (place - low) * (form[low + 1] - form[low])


def lean_of(pattern, rng):
    """How strongly a list leans against the winners: the first random number it uses."""
    return rng.gauss(pattern['lean'], pattern['lean_error'])


def version(rows, pattern, share, rng):
    """The same battles with the army sizes another book might give: Bodart's with errors of this pattern, times `share`.

    An error is the sum of a part for each nation, one for each commander and one of the battle alone, brought into the form of the measured
    differences. The lean depends on who won. How strong it is differs from list to list, as far as the measured lean is uncertain."""
    sided = {part: defaultdict(lambda spread=pattern[part]: rng.gauss(0, spread)) for part in ('nation', 'commander')}
    lean, usual, out = lean_of(pattern, rng), math.sqrt(2 * pattern['nation'] ** 2 + 2 * pattern['commander'] ** 2 + pattern['rest'] ** 2), []
    for r in rows:
        z = rng.gauss(0, pattern['rest']) + math.fsum(size * sided[part][who] for part, own in sides_of(r).items() for who, size in own.items())
        out.append({**r, 'x': r['x'] + share * (placed(z / usual, pattern['form']) + (lean if r['y'] else -lean))})
    return out


def errors(number, world=''):
    """The random numbers for one version. All levels use the same, so they differ only in the size of the errors."""
    return random.Random(f'{rb.SEED}/army-sizes/{world}errors/{number}')


def chain(rows, seed, length=None):
    """v8's model fitted to one list: {the first values, the saved numbers, the mean and mean square of every ranked commander's rating}.

    The sampler is v8's. At every step kept, a rating counts with the middle of its distribution at that step instead of one draw from it. The
    result is the same, with much less noise, so a chain can be shorter."""
    (steps, dropped), won = length or LENGTH, [r['y'] for r in rows]
    model, rng = sp.Model(sp.blind(rows)), random.Random(f'{rb.SEED}/army-sizes/{seed}')
    spots = [model.place['commander', u] for u in v8.ranked(rows)]
    state, early, draws, sums = ([0.0] * len(rows), *START), [], [], [[0.0, 0.0] for _ in spots]
    for n in range(1, steps + 1):
        weights, level, spreads, half_life = model.settle(state, won, rng)
        drawn, odds = model.draw(weights, level, won, rng)
        state, numbers = (odds, spreads, half_life), [drawn[0], *(spreads[p] for p in sp.PARTS), half_life]
        if n == EARLY:
            early = numbers
        if n <= dropped:
            continue
        middle = model.ratings(level, fw.Mean)
        share = spreads['commander'] ** 2 / (spreads['commander'] ** 2 + spreads['campaign'] ** 2)
        for total, i in zip(sums, spots):
            # The battles of a man seen in one year only cannot tell his lasting part from that year's, so he gets his share of the two together.
            part, loose = (1.0, 0.0) if model.kinds[i] == 'commander' else (share, share * spreads['campaign'] ** 2)
            total[0] += part * middle[i]
            total[1] += (part * middle[i]) ** 2 + (part * (drawn[i] - middle[i])) ** 2 + loose
        if (n - dropped) % THIN == 0:
            draws.append([round(v, 4) for v in numbers])
    kept = max(1, steps - dropped)
    return {'early': early, 'draws': draws, 'moments': [[round(x / kept, 5) for x in total] for total in sums]}


# ---------- what other army sizes change ----------

def spearman(first, second):
    """How far the people of `first` stand in the same order in `second`: 1 if they do, 0 if the two orders have nothing in common."""
    place = [{u: i for i, u in enumerate(sorted(first, key=lambda u: (-own[u], u)))} for own in (first, second)]
    n = len(first)
    return 1 - 6 * sum((place[0][u] - place[1][u]) ** 2 for u in first) / (n * (n * n - 1))


def own_noise(fits):
    """The noise of one chain: the variance of its means between repeated fits to the same list, as a share of a rating's own variance."""
    return statistics.fmean(statistics.variance(m for m, _ in own) / statistics.fmean(square - m * m for m, square in own) for own in zip(*fits))


def spread(mean, square):
    return math.sqrt(square - mean * mean)


def first(ratings, count):
    """The best `count` people."""
    return set(sorted(ratings, key=lambda u: (-ratings[u], u))[:count])


# ---------- the trial on invented winners ----------

def invented(k, rows, draws):
    """A world in which v8 is right and Bodart's sizes are exact: (the list with its winners, the numbers behind it, {commander: true rating})."""
    rng = random.Random(f'{rb.SEED}/army-sizes/world/{k}')
    numbers = rng.choice(draws)
    force, *spreads, half_life = numbers
    won, _, parts = sp.imagine(rows, force, dict(zip(sp.PARTS, spreads)), half_life, rng)
    return [{**r, 'y': y} for r, y in zip(rows, won)], numbers, {who[1]: value for who, value in parts.items() if who[0] == 'commander'}


def world_chain(task, shared, length=None):
    """One invented world, rated with exact sizes ('same'), with errors of one level, or with the whole difference and all one-sided errors laid on commanders."""
    (k, level), (rows, draws, pattern, on_commanders) = task, shared
    own, _, _ = invented(k, rows, draws)
    if level != 'same':
        own = version(own, *((on_commanders, 1.0) if level == 'on_commanders' else (pattern, LEVELS[level])), errors(k, 'world/'))
    return chain(own, f'world/{k}/{level}', length)


def judged_world(truth, chains, people, network):
    """What one invented world shows, at every level: how well the ratings meet the true ones, and how far they move from those with exact sizes."""
    out, big = {}, [u for u in people if network[u] == 1]
    exact, spreads = ({u: f(*own) for u, own in zip(people, chains['same']['moments'])} for f in (lambda mean, _: mean, spread))
    for level, own in chains.items():
        means, wide = ({u: f(*x) for u, x in zip(people, own['moments'])} for f in (lambda mean, _: mean, spread))
        out[level] = {'slope': statistics.median(d[0] for d in own['draws']),
                      'error': math.sqrt(statistics.fmean((means[u] - truth[u]) ** 2 for u in people)),
                      'inside': statistics.fmean(abs(means[u] - truth[u]) <= v8.v1.Z95 * wide[u] for u in people),
                      'order': spearman({u: means[u] for u in big}, truth),
                      'moved': statistics.fmean(((means[u] - exact[u]) / spreads[u]) ** 2 for u in people),
                      'agreement': spearman({u: means[u] for u in big}, exact),
                      'first_ten': len(first({u: means[u] for u in big}, TEN) & first({u: exact[u] for u in big}, TEN))}
    return out


def outlook(worlds, noise):
    """Every measure over all worlds: [lowest, middle, highest]. The mean square of the moves loses the noise of the two chains compared."""
    out = {}
    for level in worlds[0]['levels']:
        own = {name: [w['levels'][level][name] for w in worlds] for name in worlds[0]['levels'][level]}
        own['moved'] = [math.sqrt(max(0.0, x - 2 * noise)) for x in own['moved']] if level != 'same' else [0.0] * len(worlds)
        own['slope'] = [w['levels'][level]['slope'] / w['levels']['same']['slope'] for w in worlds]
        out[level] = {name: [min(x), statistics.median(x), max(x)] for name, x in own.items()}
    return out


def _measured(root, rows):
    """How far the other sources differ from Bodart, and the pattern taken from Harbottle."""
    pairs = {'harbottle': differences(rows, harbottle_sizes(root)), 'civil_war': differences(rows, civil_war_sizes(root, rows))}
    model = OneSided(pairs['harbottle'])
    best = model.best()[0]
    return {'compared': {name: compared(own, name) for name, own in pairs.items()}, 'pattern': pattern_of(pairs['harbottle']),
            'on_commanders': pattern_of(pairs['harbottle'], {'nation': 0.0}), 'nations': nation_leans(pairs['harbottle']),
            'worse_without': {name: best - model.best(dict.fromkeys(parts, 0.0))[0] for name, parts in {'commander': ['commander'], 'nation': ['nation'], 'both': ['nation', 'commander']}.items()}}


def _shared(root, measured):
    """What an invented world may see: the battle list without its winners, v8's saved numbers, and the patterns of the errors."""
    rows = [{k: v for k, v in r.items() if k != 'y'} for r in read_json(root / v8.COHORT)['rows']]
    return rows, [d for own in read_json(root / v8.RUN)['draws']['main'] for d in own], measured['pattern'], measured['on_commanders']


def prepare(root):
    root = Path(root)
    measured = _measured(root, read_json(root / v8.COHORT)['rows'])
    shared = _shared(root, measured)
    people, network, levels = v8.ranked(shared[0]), v8.networks(shared[0]), ['same', *LEVELS, 'on_commanders']
    tasks = [(k, level) for k in range(WORLDS) for level in levels] + [(0, 'same', n) for n in range(REPEATS)]
    done = dict(zip(tasks, pmap(_trial, tasks, shared)))
    noise, worlds = own_noise([done[0, 'same', n]['moments'] for n in range(REPEATS)]), []
    for k in range(WORLDS):
        _, numbers, truth = invented(k, *shared[:2])
        worlds.append({'numbers': numbers, 'early': {level: done[k, level]['early'] for level in levels},
                       'levels': judged_world(truth, {level: done[k, level] for level in levels}, people, network)})
    return {'kind': 'bodart-army-sizes-simulation', 'version': 1, 'settings': _settings(), 'input_sha256': {p: digest(root / p) for p in INPUTS},
            **measured, 'noise': noise, 'outlook': outlook(worlds, noise), 'worlds': worlds}


def _trial(task, shared):
    """One chain of the trial. A third entry in the task marks a repeated fit to the same list, which shows how much noise a chain has."""
    if len(task) == 3:
        return chain(invented(task[0], *shared[:2])[0], f'world/{task[0]}/{task[1]}/{task[2]}')
    return world_chain(task, shared)


def prepare_before_run(root):
    require(not (Path(root) / RUN).exists(), 'the single run exists, so its trial is fixed')
    return prepare(root)


def _settings():
    return {'levels': LEVELS, 'length': list(LENGTH), 'start': list(START), 'worlds': WORLDS, 'repeats': REPEATS, 'thin': THIN}


# ---------- the single run on the real winners ----------

def other_sizes(root, rows):
    """{battle: (army of side a, army of side b)} from other sources, where they give both: our own estimates for the Civil War, else Harbottle."""
    return {**harbottle_sizes(root), **civil_war_sizes(root, rows)}


def changed(task, rows, pattern, others):
    """The battle list to which one chain of the run is fitted."""
    kind, k = task
    if kind in LEVELS:
        return version(rows, pattern, LEVELS[kind], errors(k))
    if kind == 'other_books':
        return [{**r, 'x': ratio(others[r['id']])} if r['id'] in others else r for r in rows]
    if kind == 'same_battles':
        return [new if r['id'] in others else r for r, new in zip(rows, version(rows, pattern, 1.0, errors(k)))]
    if kind.startswith('napoleon/'):
        more = math.log(float(kind.split('/')[1]))
        return [{**r, 'x': r['x'] + more * sum(sign for s, sign in zip(SIDES, (1, -1)) if v7.NAPOLEON in sp.team(r, s))} for r in rows]
    require(kind == 'same', f'unknown fit: {kind}')
    return rows


def real_chain(task, shared, length=None):
    return chain(changed(task, *shared), '/'.join(map(str, task)), length)


def tasks_of():
    return [(kind, k) for kind, count in FITS.items() for k in range(count)]


def make_chains(rows, pattern, others):
    """The raw material: the first values, saved numbers and ratings of every chain."""
    tasks = tasks_of()
    done = dict(zip(tasks, pmap(real_chain, tasks, (rows, pattern, others))))
    return {name: {kind: [done[kind, k][name] for k in range(count)] for kind, count in FITS.items()} for name in ('early', 'draws', 'moments')}


def places_of(ratings, network):
    """{commander: his place in his network, best first}"""
    groups = defaultdict(list)
    for u in sorted(ratings, key=lambda u: (-ratings[u], u)):
        groups[network[u]].append(u)
    return {u: n for own in groups.values() for n, u in enumerate(own, 1)}


def published(old):
    """v8's ratings: {commander: (rating, its spread)}."""
    return {e['unit']: (e['theta'], (e['interval_95'][1] - e['interval_95'][0]) / (2 * v8.v1.Z95)) for e in old['estimates'] if e['rank'] is not None}


def by_commander(moments, before, network, noise):
    """What the ratings of a set of lists say about every commander, against v8's. The moves lose the noise of a single chain."""
    people = list(before)
    tables = [dict(zip(people, (m for m, _ in own))) for own in moments]
    places, out = [places_of(t, network) for t in tables], {}
    for n, u in enumerate(people):
        means, within = [t[u] for t in tables], statistics.fmean(own[n][1] - own[n][0] ** 2 for own in moments)
        middle, wide = statistics.fmean(means), math.sqrt(within + max(0.0, statistics.variance(means) - noise * within))
        out[u] = {'theta': middle, 'interval_95': [middle - v8.v1.Z95 * wide, middle + v8.v1.Z95 * wide],
                  'moved': math.sqrt(max(0.0, statistics.fmean((m - before[u][0]) ** 2 for m in means) - noise * within)),
                  'range_90': sp.middle(means, 0.9)[::2], 'places_90': sp.middle((p[u] for p in places), 0.9)[::2], 'first_ten': sum(p[u] <= TEN for p in places)}
    for u, place in places_of({u: own['theta'] for u, own in out.items()}, network).items():
        out[u]['place'] = place
    return out


def refitted(moments, before, network):
    """The ratings from repeated fits to one list."""
    size = {u: v8.estimate([own[n] for own in moments]) for n, u in enumerate(before)}
    places = places_of({u: middle for u, (middle, _) in size.items()}, network)
    return {u: {'theta': middle, 'interval_95': [middle - wide, middle + wide], 'place': places[u]} for u, (middle, wide) in size.items()}


def overall(moments, draws, before, network, noise, repeats=1):
    """What a set of lists says about all commanders together. `repeats` fits to the same list count as one."""
    people, big = list(before), [u for u in before if network[u] == 1]
    groups = [moments[i:i + repeats] for i in range(0, len(moments), repeats)]
    tables = [{u: statistics.fmean(own[n][0] for own in group) for n, u in enumerate(people)} for group in groups]
    theta, ten = {u: before[u][0] for u in people}, first({u: before[u][0] for u in big}, TEN)
    moves = [math.sqrt(max(0.0, statistics.fmean(((t[u] - theta[u]) / before[u][1]) ** 2 for u in people) - noise / repeats)) for t in tables]
    return {'lists': len(tables), 'moved': math.sqrt(statistics.fmean(m * m for m in moves)), 'moves': [min(moves), statistics.median(moves), max(moves)],
            'agreement': [f(spearman({u: t[u] for u in big}, theta) for t in tables) for f in (min, statistics.median, max)],
            'first_ten': statistics.fmean(len(ten & first({u: t[u] for u in big}, TEN)) for t in tables),
            'best': dict(Counter(max(big, key=t.__getitem__) for t in tables).most_common()),
            'slope': sp.middle(d[0] for own in draws for d in own), 'commander_spread': sp.middle(d[1 + sp.PARTS.index('commander')] for own in draws for d in own)}


def without_lean(draws, pattern):
    """What the slope for troop numbers would be with the whole difference but without its lean against the winner: from a straight line through the lists,
    each of which had its own lean."""
    leans = [lean_of(pattern, errors(k)) for k in range(len(draws))]
    return statistics.linear_regression(leans, [statistics.fmean(d[0] for d in own) for own in draws]).intercept


def analyse(rows, old, pattern, raw):
    """Everything that follows from the saved chains."""
    before, network = published(old), v8.networks(rows)
    require(list(before) == v8.ranked(rows), 'v8 ranks other commanders')
    noise = own_noise(raw['moments']['same'])
    levels = {kind: overall(raw['moments'][kind], raw['draws'][kind], before, network, noise, FITS[kind] if kind == 'other_books' else 1)
              for kind in ('same', *LEVELS, 'other_books', 'same_battles')}
    people = {kind: by_commander(raw['moments'][kind], before, network, noise) for kind in LEVELS}
    for kind in LEVELS:
        levels[kind]['wider'] = statistics.median((own['interval_95'][1] - own['interval_95'][0]) / (2 * v8.v1.Z95 * before[u][1]) for u, own in people[kind].items())
        levels[kind]['clear'] = [u for u, own in people[kind].items() if own['interval_95'][0] > 0 or own['interval_95'][1] < 0]
    levels['whole']['slope_without_lean'] = without_lean(raw['draws']['whole'], pattern)
    return {'noise': noise, 'levels': levels, 'commanders': people, 'other_books': refitted(raw['moments']['other_books'], before, network),
            'napoleon': {f: refitted(raw['moments'][f'napoleon/{f}'], before, network)[v7.NAPOLEON] for f in FACTORS}}


# ---------- run and check ----------

def _bindings(root):
    return {p: digest(root / p) for p in (DESIGN, SIMULATION, *INPUTS)}


def _inputs(root):
    simulation = read_json(root / SIMULATION)
    require(simulation['settings'] == _settings(), 'the trial has other settings')
    require(simulation['input_sha256'] == {p: digest(root / p) for p in INPUTS}, 'the trial used other sources')
    rows = read_json(root / v8.COHORT)['rows']
    return rows, read_json(root / v8.RUN), simulation, other_sizes(root, rows)


def run_experiment(root):
    """The single run. It needs a clean commit of the design, code, tests and trial."""
    root = Path(root)
    require(not (root / RUN).exists(), 'the single run already exists; preserve it')
    git = partial(subprocess.check_output, cwd=root, text=True)
    require(not git(['git', 'status', '--porcelain']), 'commit the design, code, tests and trial first')
    revision = git(['git', 'rev-parse', 'HEAD']).strip()
    rows, old, simulation, others = _inputs(root)
    return assemble(root, revision, rows, old, simulation, others, make_chains(rows, simulation['pattern'], others))


def assemble(root, revision, rows, old, simulation, others, raw):
    return {
        'kind': 'bodart-army-sizes',
        'version': 1,
        'status': 'primary_verified_exploratory',
        'git_rev': revision,
        'input_sha256': _bindings(root),
        'settings': {**_settings(), 'fits': FITS},
        'compared': simulation['compared'],
        'outlook': simulation['outlook'],
        'other_sizes': {i: list(own) for i, own in sorted(others.items())},
        'ratings': [{**{k: e[k] for k in ('unit', 'name', 'network', 'battles', 'wins', 'rank', 'theta', 'interval_95')}, **armies(rows, e['unit'], others)}
                    for e in old['estimates'] if e['rank'] is not None],
        'v8': {'slope': old['spreads']['main']['range_95']['force'], 'agreement': {kind: v8.v6.rank_agreement(old, kind)[1] for kind in old['sensitivities']}},
        **analyse(rows, old, simulation['pattern'], raw),
        **raw,
    }


def armies(rows, who, others):
    """How large a commander's armies were against the enemy's in a typical battle of his, and in how many another source gives other sizes."""
    own = [(r['id'], r['x'] if who in sp.team(r, 'a') else -r['x']) for r in rows if who in v8.everyone(r)]
    return {'army_ratio': math.exp(statistics.fmean(x for _, x in own)), 'other_sizes': sum(i in others for i, _ in own)}


def check_starts(root, rows, simulation, others, run):
    """Repeat the start of the first chain of every kind, in the trial and in the run."""
    shared, starts = _shared(root, simulation), simulation['worlds'][0]['early']
    for level in ('same', 'whole', 'on_commanders'):
        early = starts[level]
        require(bc.approx_equal(world_chain((0, level), shared, (EARLY, EARLY))['early'], early, TOLERANCE), 'the start of a chain of the trial: ' + level)
    for kind in FITS:
        require(bc.approx_equal(real_chain((kind, 0), (rows, simulation['pattern'], others), (EARLY, EARLY))['early'], run['early'][kind][0], TOLERANCE), 'the start of a chain: ' + kind)


def verify(root):
    """Measure the differences again, recompute every summary from the saved chains, repeat the start of several, and compare the printed files."""
    root = Path(root)
    rows, old, simulation, others = _inputs(root)
    run = read_json(root / RUN)
    bc.verify_input_bindings(root, run['input_sha256'], _bindings(root), prefix='Army sizes')
    measured = _measured(root, rows)
    require(bc.approx_equal(measured, {k: simulation[k] for k in measured}, TOLERANCE), 'the measured differences')
    require(len(simulation['worlds']) == WORLDS and bc.approx_equal(outlook(simulation['worlds'], simulation['noise']), simulation['outlook'], TOLERANCE), 'what the invented worlds add up to')
    require({kind: len(own) for kind, own in run['moments'].items()} == FITS, 'number of chains')
    again = assemble(root, run['git_rev'], rows, old, simulation, others, {k: run[k] for k in ('early', 'draws', 'moments')})
    require(bc.approx_equal(again, run, TOLERANCE), 'summaries differ')
    check_starts(root, rows, simulation, others, run)
    require((root / REPORT).read_text(encoding='utf-8') == render_report(run), 'report differs')
    require((root / CSV_OUT).read_text(encoding='utf-8') == render_csv(run), 'table differs')


# ---------- report ----------

MOVES = {  # the first sentence of the report, by how far a typical rating moves with the whole difference, in units of its own uncertainty
    'hardly': '**The ratings hardly depend on exact army sizes.**',
    'somewhat': '**The ratings depend somewhat on exact army sizes.**',
    'strongly': '**The ratings depend strongly on exact army sizes.**',
}
ORDER = {  # by the agreement with v8's order, against that of v8's other choices
    'less': "The order changes less than with v7's assumptions.",
    'alike': 'The order changes about as much as with the other choices that were tried for v8.',
    'more': 'The order changes more than with any other choice that was tried for v8.',
}
WORTH = {  # by what is left of the slope for troop numbers
    'hardly': '**What troop numbers count for hardly depends on them.**',
    'somewhat': '**What troop numbers count for depends on them somewhat.**',
    'strongly': '**What troop numbers count for depends on them strongly.**',
}
LEVEL_NAMES = {'same': "Bodart's sizes, fitted again", 'third': 'a third of the difference between the books', 'equal': '0.7 of it: both books equally wrong', 'whole': '**the whole difference**'}
MOST = 10  # commanders in the table of those who depend most on exact sizes


def moves(share):
    return MOVES['hardly' if share <= 1 / 3 else 'somewhat' if share <= 2 / 3 else 'strongly']


def order(agreement, others):
    return ORDER['less' if agreement >= others['v7_model'] else 'alike' if agreement >= min(others.values()) else 'more']


def worth(share):
    return WORTH['hardly' if share >= 0.9 else 'somewhat' if share >= 2 / 3 else 'strongly']


def twice(slope):
    """The chance of an army twice as large as the other, if everything else is even."""
    return bc.sigmoid(slope * math.log(2))


def times(log_ratio):
    return f'{math.exp(log_ratio):.2f} times'


def typical_uncertainty(run):
    return statistics.median((e['interval_95'][1] - e['interval_95'][0]) / (2 * v8.v1.Z95) for e in run['ratings'])


def typical_move(run, level):
    """In points, for the middle commander."""
    return statistics.median(own['moved'] for own in run['commanders'][level].values())


def ranking(run, network=1):
    return sorted((e for e in run['ratings'] if e['network'] == network), key=lambda e: e['rank'])


def level_lines(run):
    out = ["| Army sizes | A typical rating moves by | in units of its own uncertainty | Agreement of the order with v8's | v8's first ten that stay among the first ten | Napoleon first | What troop numbers count for (95% range) |",
           '|---|---:|---:|---:|---:|---:|---|']
    for level, label in LEVEL_NAMES.items():
        own = run['levels'][level]
        (low, middle, high), move = own['slope'], ('—', '—') if level == 'same' else (f'{typical_move(run, level):.2f}', f"{own['moved']:.2f}")
        out.append(f"| {label} | {move[0]} | {move[1]} | `{own['agreement'][1]:.3f}` | {own['first_ten']:.1f} | {own['best'].get(v7.NAPOLEON, 0)} of {own['lists']} | {middle:.2f} ({low:.2f} to {high:.2f}) |")
    return out


def top_lines(run, count=15):
    """The first commanders of v8 and where they stand in the lists with other sizes."""
    whole, lists = run['commanders']['whole'], run['levels']['whole']['lists']
    low, _, high = sp.middle(range(lists), 0.9)  # the ranges leave out what lies outside these places: the lowest and the highest of 40
    most = f'{high - low + 1} of {lists} lists'
    out = [f'| Rank in v8 | Commander | v8 | Rating in {most} | Rank in {most} | Among the first ten | With the sizes of other books |', '|---:|---|---:|---|:---:|---:|---|']
    for e in ranking(run)[:count]:
        own, books = whole[e['unit']], run['other_books'][e['unit']]
        out.append(f"| {e['rank']} | {e['name']} | `{e['theta']:+.2f}` | {own['range_90'][0]:+.2f} to {own['range_90'][1]:+.2f} | {own['places_90'][0]}–{own['places_90'][1]} | {own['first_ten']} of {lists} | "
                   f"{books['theta']:+.2f}, rank {books['place']}{'' if e['other_sizes'] else ' (none of his battles)'} |")
    return out


def most_lines(run):
    """The commanders whose ratings move most with the whole difference."""
    whole, by_unit = run['commanders']['whole'], {e['unit']: e for e in run['ratings']}
    out = ['| Commander | Network | Battles | His armies against the enemy\'s, typically | v8 | Average over the lists | Typical move |', '|---|---:|---:|---:|---:|---:|---:|']
    for u in sorted(whole, key=lambda u: -whole[u]['moved'])[:MOST]:
        e, own = by_unit[u], whole[u]
        out.append(f"| {e['name']} | {e['network']} | {e['battles']} | {e['army_ratio']:.2f} | `{e['theta']:+.2f}` | `{own['theta']:+.2f}` | {own['moved']:.2f} |")
    return out


def compared_lines(run):
    out = ['| | Harbottle (1904) | Our own estimates for the Civil War |', '|---|---:|---:|']
    both = [run['compared'][name] for name in ('harbottle', 'civil_war')]
    for label, cell in (('Battles of v8 with both sizes', lambda c: str(c['battles'])),
                        ('The ratio of the armies typically differs', lambda c: times(c['typical'])),
                        ('In one battle of ten it differs at least', lambda c: times(c['nine_in_ten'])),
                        ('Spread of the difference, as a logarithm', lambda c: f"{c['sd']:.2f}"),
                        ("The winner's army against the loser's, compared with Bodart", lambda c: f"{math.exp(c['lean']):.2f} times (95% range {math.exp(c['lean'] - v8.v1.Z95 * c['lean_error']):.2f} to {math.exp(c['lean'] + v8.v1.Z95 * c['lean_error']):.2f})"),
                        ("Bodart's own error, if the two err independently", lambda c: own_error(c['own_errors'][0])),
                        ("The other's own error", lambda c: own_error(c['own_errors'][1]))):
        out.append(f'| {label} | ' + ' | '.join(cell(c) for c in both) + ' |')
    return out


def own_error(own):
    low, high = own['range_95']
    return f"{own['estimate']:.2f} (95% range {max(0.0, low):.2f} to {high:.2f})"


TRIAL_NAMES = {'same': 'exact', 'third': 'a third of the difference', 'equal': '0.7 of it', 'whole': 'the whole difference', 'on_commanders': 'the same, all one-sided errors with the commanders'}


def trial_lines(ahead):
    """What the invented worlds showed: middle values, with the lowest and highest for the last two columns."""
    out = ['| Army sizes | Distance of a rating from the true one | True ratings within the 95% interval | Agreement with the true order | A rating moves, in units of its own uncertainty | Agreement with the order for exact sizes | Slope for troop numbers, against exact sizes |',
           '|---|---:|---:|---:|---|---|---|']
    for level, label in TRIAL_NAMES.items():
        own = ahead[level]
        rest = [f'{own[k][1]:.2f} ({own[k][0]:.2f} to {own[k][2]:.2f})' if level != 'same' else '—' for k in ('moved', 'agreement', 'slope')]
        out.append(f"| {label} | {own['error'][1]:.2f} | {100 * own['inside'][1]:.0f}% | {own['order'][1]:.2f} | " + ' | '.join(rest) + ' |')
    return out


def books_line(run):
    """What the real sizes of other books change, against invented errors in the same battles."""
    books, invented_ones = run['levels']['other_books'], run['levels']['same_battles']
    (low, middle, high), moved = invented_ones['moves'], books['moved']
    return (f"With these sizes instead of Bodart's, a typical rating moves by {moved:.2f} of its own uncertainty, and the order agrees with v8's to `{books['agreement'][1]:.3f}`. Invented errors in the same "
            f"{len(run['other_sizes'])} battles move it by {middle:.2f} ({low:.2f} to {high:.2f} in {invented_ones['lists']} lists). So the real differences change the ratings "
            f"{'more than' if moved > high else 'less than' if moved < low else 'about as much as'} invented ones.")


def farthest_lines(run, count=5):
    """The commanders whose ratings move most with the real sizes of other books."""
    own = run['other_books']
    out = ['| Commander | Network | Battles | of them with other sizes | v8 | With the other sizes |', '|---|---:|---:|---:|---|---|']
    for e in sorted(run['ratings'], key=lambda e: -abs(own[e['unit']]['theta'] - e['theta']))[:count]:
        new = own[e['unit']]
        out.append(f"| {e['name']} | {e['network']} | {e['battles']} | {e['other_sizes']} | `{e['theta']:+.2f}`, rank {e['rank']} | `{new['theta']:+.2f}`, rank {new['place']} |")
    return out


def napoleon_lines(run):
    main = next(e for e in run['ratings'] if e['unit'] == v7.NAPOLEON)
    out = ['| His armies are | Rating (95% interval) | Rank |', '|---|---|---:|', f"| as large as Bodart says | `{main['theta']:+.2f}` ({main['interval_95'][0]:+.2f} to {main['interval_95'][1]:+.2f}) | {main['rank']} |"]
    for f, own in run['napoleon'].items():
        out.append(f"| {f} times as large | `{own['theta']:+.2f}` ({own['interval_95'][0]:+.2f} to {own['interval_95'][1]:+.2f}) | {own['place']} |")
    return out


def opening(run):
    """The first two paragraphs. The design fixes the sentences and the rules that choose them."""
    whole = run['levels']['whole']
    return [
        f"{moves(whole['moved'])} If the armies in all battles differed from Bodart's numbers as much as another book's do, a typical rating would move by {typical_move(run, 'whole'):.2f} points. Its own uncertainty, "
        f"which comes from the small number of battles, is {typical_uncertainty(run):.1f} points. {order(whole['agreement'][1], run['v8']['agreement'])} Napoleon stays first in {whole['best'].get(v7.NAPOLEON, 0)} of {whole['lists']} lists.",
        '',
        f"{worth(whole['slope'][1] / run['v8']['slope'][1])} By v8, an army twice as large as the other wins {100 * twice(run['v8']['slope'][1]):.0f}% of battles that are otherwise even. With such differences "
        f"it would be {100 * twice(whole['slope'][1]):.0f}%.",
    ]


NOT_INDEPENDENT = "In 6 of the 34 Civil War battles our estimate also uses Bodart's own number, so there it differs a little less than another book would."  # a test counts them


def width_line(run):
    wider = run['levels']['whole']['wider']
    return f"An interval that also allows for the whole difference would typically be {'just as wide as' if abs(wider - 1) < 0.01 else f'{wider:.2f} times as wide as'} v8's."


def clear_line(run):
    """Who has an interval that excludes zero, with the whole difference and in v8."""
    clear, old = run['levels']['whole']['clear'], [e['unit'] for e in run['ratings'] if e['interval_95'][0] > 0 or e['interval_95'][1] < 0]
    names = {e['unit']: e['name'] for e in run['ratings']}
    line = f"With the whole difference, the {'interval of ' if len(clear) == 1 else 'intervals of '}{waa._listed([names[u] for u in clear])} {'exclude' if len(clear) != 1 else 'excludes'} zero, in v8 only that of {waa._listed([names[u] for u in old])}."
    new = [u for u in clear if u not in old]
    if new:
        ends = [min(map(abs, run['commanders']['whole'][u]['interval_95'])) for u in new]
        line += f' The new ones only just do: they end {min(ends):.2f} to {max(ends):.2f} from zero. The reason is that less of a victory is then credited to troop numbers.'
    return line


def first_ten_line(run):
    """v8's first ten against the first ten by the average over the lists."""
    whole, own = run['commanders']['whole'], ranking(run)
    now = sorted(own, key=lambda e: whole[e['unit']]['place'])[:TEN]
    came, went = [e for e in now if e['rank'] > TEN], [e for e in own[:TEN] if e not in now]
    line = f"By the average over the {run['levels']['whole']['lists']} lists, the first ten are {waa._listed([e['name'] for e in now])}."
    if came:
        line += ' ' + ' '.join(f"{e['name']} rises from rank {e['rank']} to {whole[e['unit']]['place']}." for e in came) + ' ' + ' '.join(f"{e['name']} falls from {e['rank']} to {whole[e['unit']]['place']}." for e in went)
    return line


LARGE, SMALL = 1.25, 0.8  # armies clearly larger or smaller than the enemy's


def large_armies(run):
    """How the ratings of the largest network change with the whole difference, by the size of a commander's armies. Worked out after the run."""
    whole, own = run['commanders']['whole'], ranking(run)
    change = {e['unit']: whole[e['unit']]['theta'] - e['theta'] for e in own}
    groups = [[change[e['unit']] for e in own if keep(e['army_ratio'])] for keep in (lambda x: x > LARGE, lambda x: x < SMALL)]
    return {'correlation': statistics.correlation([math.log(e['army_ratio']) for e in own], list(change.values())),
            **{name: [len(group), statistics.fmean(group or [0.0])] for name, group in zip(('large', 'small'), groups)}}


def large_armies_line(run):
    own = large_armies(run)
    return (f"**Worked out after the run:** if troop numbers count for less, a commander with the larger army gets more credit for a victory and less blame for a defeat. In the largest network the ratings of the {own['large'][0]} commanders "
            f"whose armies were typically more than {LARGE} times the enemy's change by {own['large'][1]:+.2f} on average, and those of the {own['small'][0]} with less than {SMALL} times by {own['small'][1]:+.2f} "
            f"(correlation of the change with the size of the armies: {own['correlation']:.2f}).")


def napoleon_line(run):
    """At which size of his armies Napoleon stops being first, and clearly above average."""
    second, unclear = (next((f for f, own in run['napoleon'].items() if test(own)), None) for test in (lambda own: own['place'] > 1, lambda own: own['interval_95'][0] <= 0))
    most = list(run['napoleon'])[-1]
    return (f"So he would {f'no longer be first if they were {second} times as large' if second else f'stay first even if they were {most} times as large'}, "
            + ('and' if bool(second) == bool(unclear) else 'but') + (f' his interval would include zero at {unclear} times.' if unclear else f' his interval would exclude zero even at {most} times.'))


def render_report(run):
    whole, ahead = run['levels']['whole'], run['outlook']
    lines = [
        '# How much do the ratings depend on exact army sizes?',
        '',
        *opening(run),
        '',
        f"[v8](bodart-ratings-v8.md) takes Bodart's army sizes as exact. In {run['compared']['harbottle']['battles']} of its battles Harbottle's *Dictionary of Battles* (1904) gives both armies too, and the ratio of the armies "
        f"typically differs {times(run['compared']['harbottle']['typical'])}. For this test all 995 battles got other sizes, with invented errors that follow these differences. v8's model was fitted anew to {whole['lists']} such lists. "
        f'The [design](../{DESIGN}), with the rules and the sentences above, was fixed before. v8 does not change. Primary-verified and exploratory.',
        '',
        '## The result',
        '',
        *level_lines(run),
        '',
        "A move is the distance from v8's rating, as a root mean square over the lists. The first number is that of the middle commander. The second takes all commanders together and counts in units of each rating's own "
        f"uncertainty. Agreement is the rank correlation among the {len(ranking(run))} ranked commanders of the largest network; v8's other choices give between `{min(run['v8']['agreement'].values()):.3f}` and "
        f"`{max(run['v8']['agreement'].values()):.3f}`. " + width_line(run),
        '',
        clear_line(run),
        '',
        '## The first commanders of v8',
        '',
        *top_lines(run),
        '',
        first_ten_line(run),
        '',
        f'The lists are the {whole["lists"]} with the whole difference. The last column uses the [real sizes of other books](#the-real-sizes-of-other-books). All {len(run["ratings"])} ranked commanders are in the '
        f'[table](../{CSV_OUT}).',
        '',
        '## Who depends most on exact sizes',
        '',
        *most_lines(run),
        '',
        large_armies_line(run),
        '',
        '## The real sizes of other books',
        '',
        f"In {len(run['other_sizes'])} battles Harbottle or our own [estimates for the Civil War](../docs/strength-estimates.md) give both armies. {books_line(run)}",
        '',
        'These ratings change most:',
        '',
        *farthest_lines(run),
        '',
        "## How wrong would the sizes of Napoleon's armies have to be?",
        '',
        "Napoleon's is the only rating in v8 whose interval excludes zero. Here his armies are larger than Bodart says in all his battles at once, against the same enemies.",
        '',
        *napoleon_lines(run),
        '',
        napoleon_line(run),
        '',
        '## What troop numbers count for',
        '',
        f"The whole difference lowers their slope from {run['v8']['slope'][1]:.2f} to {whole['slope'][1]:.2f}. Part of this comes from the lean against the winners, which is itself uncertain. Without it the slope would be about {whole['slope_without_lean']:.2f}.",
        '',
        "Bodart's own numbers have errors too, and this test does not take them out. Random ones hide a part of what troop numbers count for, so it could be more than v8 says. If his numbers make the winners look stronger than they were, it could be less.",
        '',
        '## How far other sources differ from Bodart',
        '',
        *compared_lines(run),
        '',
        NOT_INDEPENDENT + ' Errors that two sources took from the same older book do not show at all.',
        '',
        '## What the test could show',
        '',
        f"The test was tried on {WORLDS} lists of winners invented by v8's rules before the design was fixed. There the true ratings are known. The table gives middle values, and for the last three columns the lowest and highest.",
        '',
        *trial_lines(ahead),
        '',
        '## Limits',
        '',
        "- The invented errors come on top of Bodart's own. The test shows how strongly the ratings react to errors of this size, not what they would be with exact sizes.",
        '- Errors that all books share do not show, and nobody knows which book is right.',
        f"- Harbottle's {run['compared']['harbottle']['battles']} battles are a selection, probably of better known ones. Sizes in the others may be less certain.",
        '- Only the ratio of the armies changes. Whether the men counted were present, available or engaged is a question of its own.',
        '- [Wins above average](bodart-wins-above-average-v1.md) also rest on what troop numbers count for. How they would change was not tested.',
        "- The [limits of v8](bodart-ratings-v8.md#limits) remain.",
        '',
        '## Provenance',
        '',
        f'- Design: [`{DESIGN}`](../{DESIGN})',
        f'- Battles and ratings: [`{v8.COHORT}`](../{v8.COHORT}), [`{v8.RUN}`](../{v8.RUN})',
        f'- Other sizes: [`{hc.BATTLES}`](../{hc.BATTLES}), [`{STRENGTHS}`](../{STRENGTHS})',
        f'- Measured differences and invented worlds: [`{SIMULATION}`](../{SIMULATION})',
        f'- Every commander: [`{CSV_OUT}`](../{CSV_OUT}); full run: [`{RUN}`](../{RUN})',
        f"- Base Git commit before the run: `{run['git_rev']}`",
        '',
    ]
    return '\n'.join(lines)


def render_csv(run):
    """Every ranked commander: his rating in v8 and with other army sizes."""
    out = io.StringIO()
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(['commander', 'network', 'rank', 'battles', 'wins', 'army_ratio', 'v8_rating', 'v8_low', 'v8_high',
                     *(f'{level}_{name}' for level in LEVELS for name in ('rating', 'low', 'high', 'move')), 'whole_rank', 'whole_rank_low', 'whole_rank_high', 'whole_among_first_ten',
                     'battles_with_other_sizes', 'other_books_rating', 'other_books_rank'])
    for e in sorted(run['ratings'], key=lambda e: (e['network'], e['rank'], e['unit'])):
        u, whole, books = e['unit'], run['commanders']['whole'][e['unit']], run['other_books'][e['unit']]
        levels = [x for level in LEVELS for own in [run['commanders'][level][u]] for x in (own['theta'], *own['interval_95'], own['moved'])]
        writer.writerow([e['name'], e['network'], e['rank'], e['battles'], e['wins'], f"{e['army_ratio']:.3f}", *(f'{x:.3f}' for x in (e['theta'], *e['interval_95'], *levels)),
                         whole['place'], *whole['places_90'], whole['first_ten'], e['other_sizes'], f"{books['theta']:.3f}", books['place']])
    return out.getvalue()


def main(argv=None):
    return bc.run_experiment_cli(__doc__, prepare_fn=prepare_before_run, run_fn=run_experiment, render_md_fn=render_report, render_csv_fn=render_csv, verify_fn=verify,
                                 cohort_path=SIMULATION, run_path=RUN, report_path=REPORT, csv_path=CSV_OUT, argv=argv)


if __name__ == '__main__':
    main()
