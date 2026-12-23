"""Wins above an average commander: what v8's ratings were worth in the battles each commander fought.

The design is docs/bodart-wins-above-average-v1.md. Nothing is fitted anew: v8's chains are repeated from their seeds
and watched. `--prepare` tries the method on invented winners, `--run` repeats the real chains once, `--write` rewrites
the report and table, and the default action recomputes every summary from the saved numbers and repeats the start of
several chains. The report also has a closer look that was worked out after the run; the saved run does not contain it.
"""

import csv
import io
import math
import random
import statistics
import subprocess
from collections import defaultdict
from functools import partial
from pathlib import Path

from . import bodart_commander_robustness as rb
from . import bodart_common as bc
from . import bodart_final_test as ft
from . import bodart_nation_drift as nd
from . import bodart_ratings_v6 as v6
from . import bodart_ratings_v7 as v7
from . import bodart_ratings_v8 as v8
from . import bodart_spreads as sp
from .parallel import pmap
from .sources import digest, read_json

SIMULATION = 'data/bodart/wins-above-average-v1/simulation.json'
DESIGN = 'docs/bodart-wins-above-average-v1.md'
RUN = 'artifacts/bodart-wins-above-average-v1.json'
REPORT = 'artifacts/bodart-wins-above-average-v1.md'
CSV_OUT = 'artifacts/bodart-wins-above-average-v1.csv'

FITS = ('main', 'without_nation', 'v7_model')  # the fits of v8 that are repeated
HIDDEN = 'new'  # and its chains that were not told the winners of some years
WORLDS = {'like_v8': 36, 'equally_likely': 18}  # invented worlds: their spreads are a saved draw of v8, or what its model takes to be equally likely
WORLD_LENGTH, WORLD_THIN = (500, 100), 2  # (steps, dropped at the start), every how many steps are saved
RESAMPLES = 2000
PRECISE = 0.1  # wins above average should be known to this many wins, as far as the length of the chains is concerned
TOP, BOTTOM = 20, 5  # commanders shown in the report's main table, and named from its other end
TOLERANCE = 1e-6

require = partial(bc.require, prefix='Bodart wins above average')


# ---------- watching a chain ----------

class Worth:
    """Watches a chain. For every battle of these commanders it adds up the chance of winning with each of them, and with an average
    commander in his place.

    An average commander has a rating of zero and an ordinary year. All else stays as it is: troops, nations, the opponent and the others on
    a shared side. If only `hidden` battles count, nothing is known of a commander's form in that year, so only his rating is replaced.
    """

    def __init__(self, rows, people, name, hidden=None, thin=None):
        number = {u: k for k, u in enumerate(people)}
        self.entries = [(i, sign, 1 / len(sp.team(r, s)), number[u]) for i, r in enumerate(rows) if hidden is None or i in hidden
                        for s, sign in zip(v8.SIDES, (1, -1)) for u in sp.team(r, s) if u in number]  # (battle, side, share of the command, commander)
        self.people, self.years, self.hidden = people, [r['year'] for r in rows], hidden
        self.thin, self.rng = thin or v8.THIN, random.Random(f'{rb.SEED}/wins/{name}')
        self.sums, self.kept, self.draws, self.early = [[0.0, 0.0] for _ in self.entries], 0, [], []

    def __call__(self, n, model, state, unknowns):
        odds, spreads, _ = state
        now = with_and_without(self.entries, odds, self.parts(model, odds, spreads, unknowns))
        if n == v8.EARLY:
            self.early = [math.fsum(column) for column in zip(*now)]
            return
        self.kept += 1
        for total, (own, average) in zip(self.sums, now):
            total[0] += own
            total[1] += average
        if self.kept % self.thin == 0:
            self.draws.append(self.above(now))

    def parts(self, model, odds, spreads, unknowns):
        """What each commander himself adds to his side's log-odds in each of his battles, at this step of the chain."""
        if self.hidden is not None:
            ratings = v8.lasting(model, [model.place['commander', u] for u in self.people], unknowns, spreads, self.rng)
            return [share * ratings[k] for _, _, share, k in self.entries]
        lasting, yearly, out = spreads['commander'] ** 2, spreads['campaign'] ** 2, []
        for i, sign, share, k in self.entries:
            at, year = model.place['commander', self.people[k]], model.place.get(('campaign', self.people[k], self.years[i]))
            own = share * (unknowns[at] + (0.0 if year is None else unknowns[year]))
            if year is None and model.kinds[at] == 'commander':  # his only battle of that year: his form is part of the battle's noise, so draw it given that noise
                known, alone, single = model.battles[i]
                noise, size = sign * (odds[i] - sum(x * unknowns[j] for j, x in known)), share * share * yearly
                part = size / (alone * (lasting + yearly) + single * yearly)
                own += part * noise + math.sqrt(max(0.0, size * (1 - part))) * self.rng.gauss(0, 1)
            out.append(own)
        return out

    def above(self, chances):
        """Every commander's wins above average, in the order of `people`."""
        out = [0.0] * len(self.people)
        for (_, _, _, k), (own, average) in zip(self.entries, chances):
            out[k] += own - average
        return out

    def means(self):
        """[chance with him, chance with an average commander] for every entry, over all steps kept."""
        return [[round(x / self.kept, 6) for x in total] for total in self.sums]


def with_and_without(entries, odds, parts):
    """(chance of his side with him, chance with an average commander in his place) for every entry."""
    return [(bc.sigmoid(sign * odds[i]), bc.sigmoid(sign * odds[i] - part)) for (i, sign, _, _), part in zip(entries, parts)]


# ---------- the method on invented winners ----------

def world(task, shared, length=WORLD_LENGTH):
    """What the method makes of invented winners, beside the truth."""
    (kind, k), (rows, draws) = task, shared
    name = f'world/{kind}/{k}'
    rng = random.Random(f'{rb.SEED}/wins/{name}')
    if kind == 'like_v8':
        force, *own, half_life = rng.choice(draws)
        spreads = dict(zip(sp.PARTS, own))
    else:
        force, spreads, half_life = sp.world_truth('random', rng)
    winners, odds, parts = sp.imagine(rows, force, spreads, half_life, rng)
    people, network = v8.ranked(rows), v8.networks(rows)
    watch = Worth(rows, people, name, thin=WORLD_THIN)
    early = v8.chain(('main', name), [{**r, 'y': y} for r, y in zip(rows, winners)], length, watch)['early']
    out = {'numbers': [force, *(spreads[p] for p in sp.PARTS), half_life], 'early': [*early, *watch.early]}
    if not watch.kept:
        return out
    truth = watch.above(with_and_without(watch.entries, odds, [share * (parts['commander', people[j]] + parts['campaign', people[j], rows[i]['year']])
                                                               for i, _, share, j in watch.entries]))
    estimate, plain = watch.above(watch.means()), [0.0] * len(people)
    for (i, sign, _, j), (_, average) in zip(watch.entries, watch.means()):
        plain[j] += (winners[i] if sign == 1 else 1 - winners[i]) - average
    ranges, largest = [sp.middle(column) for column in zip(*watch.draws)], [j for j, u in enumerate(people) if network[u] == 1]
    return out | {
        'commanders': len(people),
        'inside': sum(low <= x <= high for x, (low, _, high) in zip(truth, ranges)),
        'size': math.fsum(x * x for x in truth),
        'error': math.fsum((e - x) ** 2 for e, x in zip(estimate, truth)),
        'plain_error': math.fsum((e - x) ** 2 for e, x in zip(plain, truth)),
        'together': math.fsum(e * x for e, x in zip(estimate, truth)),
        'estimated': math.fsum(e * e for e in estimate),
        'order': agreement({j: estimate[j] for j in largest}, {j: truth[j] for j in largest}),
    }


def agreement(one, other):
    """The rank correlation of two sets of values for the same commanders."""
    first, second = ({u: place for place, u in enumerate(sorted(size, key=lambda u: (-size[u], u)))} for size in (one, other))
    n = len(first)
    return 1 - 6 * sum((first[u] - second[u]) ** 2 for u in first) / (n * (n * n - 1))


def reliability(worlds):
    """For each kind of world: how often the 95% range held the truth, the typical true number, the typical errors of the estimate and of the
    plain difference in wins, how many true wins came for each estimated one, and how well the order was found."""
    out = {}
    for kind, own in worlds.items():
        count, sums = sum(w['commanders'] for w in own), {k: math.fsum(w[k] for w in own) for k in ('size', 'error', 'plain_error', 'together', 'estimated')}
        out[kind] = {'worlds': len(own), 'cases': count, 'inside': sum(w['inside'] for w in own) / count, **{k: math.sqrt(sums[k] / count) for k in ('size', 'error', 'plain_error')},
                     'true_per_estimated': sums['together'] / sums['estimated'], 'order': statistics.median(w['order'] for w in own)}
    return out


def _shared(rows, old):
    """What an invented world may see: the battle list without winners and losses, and v8's saved draws of the spreads."""
    return sp.blind(rows), [d for own in old['draws']['main'] for d in own]


def prepare(root):
    root = Path(root)
    rows, old = read_json(root / v8.COHORT)['rows'], read_json(root / v8.RUN)
    tasks = [(kind, k) for kind, count in WORLDS.items() for k in range(count)]
    done = dict(zip(tasks, pmap(world, tasks, _shared(rows, old))))
    worlds = {kind: [done[kind, k] for k in range(count)] for kind, count in WORLDS.items()}
    return {'kind': 'bodart-wins-above-average-simulation', 'version': 1, 'settings': _settings(),
            'input_sha256': {p: digest(root / p) for p in (v8.COHORT, v8.RUN)}, 'reliability': reliability(worlds), 'worlds': worlds}


def prepare_before_run(root):
    require(not (Path(root) / RUN).exists(), 'the single run exists, so its simulation is fixed')
    return prepare(root)


# ---------- v8's chains, repeated ----------

def tasks_of(rows):
    """The chains of v8 that are repeated, longest first."""
    return [t for t in v8.tasks_of(rows) if t[0] in (*FITS, HIDDEN)]


def watcher(task, rows):
    """In a chain that was not told some winners, only those battles count, and only commanders with enough other battles to be ranked."""
    (kind, which), hidden, told = task, None, rows
    if kind == HIDDEN:
        scheme, k = which.split('/')
        hidden = set(nd.folds_of(rows, scheme)[int(k)])
        told = [r for i, r in enumerate(rows) if i not in hidden]
    return Worth(rows, v8.ranked(told), f'{kind}/{which}', hidden)


def replay(task, rows, length=None):
    """(what v8 saved of this chain, the watcher that has seen it once more)"""
    watch = watcher(task, rows)
    return v8.chain(task, rows, length, watch), watch


def repeats(task, chain, rows, old):
    """Whether a repeated chain is exactly the one v8 saved."""
    kind, which = task
    if kind == HIDDEN:
        scheme, k = which.split('/')
        return chain['chances'] == [[half[i] for half in old['halves'][kind][scheme]] for i in nd.folds_of(rows, scheme)[int(k)]]
    n, people = int(which), v8.ranked(rows)
    return chain['draws'] == old['draws'][kind][n] and chain['moments'][:len(people)] == [old['moments'][kind][u][n] for u in people]


def make_chains(rows, old):
    """The raw material: both chances for every battle of a ranked commander, his totals in each chain, the saved draws, and the hidden battles."""
    tasks = tasks_of(rows)
    done = dict(zip(tasks, pmap(replay, tasks, rows)))
    for task, (chain, _) in done.items():
        require(repeats(task, chain, rows, old), 'the repeated chain ' + '/'.join(task) + ' is not the one v8 saved')
    by_chain, main = {}, [done['main', str(n)][1] for n in range(v8.FITS['main'][0])]
    for kind in FITS:
        by_chain[kind] = {u: [] for u in v8.ranked(rows)}
        for n in range(v8.FITS[kind][0]):
            watch = done[kind, str(n)][1]
            totals = [[0.0, 0.0] for _ in watch.people]
            for (_, _, _, k), pair in zip(watch.entries, watch.means()):
                for j in (0, 1):
                    totals[k][j] += pair[j]
            for u, total in zip(watch.people, totals):
                by_chain[kind][u].append([round(x, 6) for x in total])
    every = [[round(math.fsum(column) / len(column), 6) for column in zip(*pairs)] for pairs in zip(*(w.means() for w in main))]
    hidden = {scheme: [] for scheme in v8.SCHEMES}
    for (kind, which), (_, watch) in done.items():
        if kind == HIDDEN:
            hidden[which.split('/')[0]] += _named(rows, watch, watch.means())
    return {
        'chances': _named(rows, main[0], every),
        'by_chain': by_chain,
        'draws': [' '.join(f'{x:.2f}' for x in draw) for w in main for draw in w.draws],
        'hidden': hidden,
        'early': {'/'.join(t): [*chain['early'], *watch.early] for t, (chain, watch) in done.items()},
    }


def _named(rows, watch, chances):
    """[battle, commander, chance with him, chance with an average commander]"""
    return [[rows[i]['id'], watch.people[k], *pair] for (i, _, _, k), pair in zip(watch.entries, chances)]


# ---------- everything that follows from them ----------

def commanders(rows, old, raw):
    """Every ranked commander: his wins, those of an average commander in his place, what he adds himself, and his place by that."""
    network, facts = v8.networks(rows), {e['unit']: e for e in old['estimates']}
    size = {u: [own - average for own, average in chains] for u, chains in raw['by_chain']['main'].items()}
    above = {u: math.fsum(own) / len(own) for u, own in size.items()}
    place, likely = v8.places(above, network), v8.place_ranges(raw['draws'], list(above), network)
    columns = zip(*([float(x) for x in line.split()] for line in raw['draws']))
    out = []
    for (u, mean), column in zip(above.items(), columns):
        average = math.fsum(own for _, own in raw['by_chain']['main'][u]) / len(size[u])
        low, _, high = sp.middle(column)
        out.append({**{k: facts[u][k] for k in ('unit', 'name', 'network', 'battles', 'wins', 'years', 'nations')},
                    'average': average, 'above': mean, 'range_95': [low, high], 'rest': facts[u]['wins'] - average - mean,
                    'rank': place[u], 'ranks_95': likely[u], 'rating': facts[u]['theta'], 'rating_rank': facts[u]['rank'],
                    'error': statistics.stdev(size[u]) / math.sqrt(len(size[u]))})
    return out


def other_fits(rows, raw):
    """Wins above average in v8's other two fits, and how well their order in the largest network agrees with the main one."""
    network = v8.networks(rows)
    above = {kind: {u: math.fsum(own - average for own, average in chains) / len(chains) for u, chains in raw['by_chain'][kind].items()} for kind in FITS}
    largest = [{u: x for u, x in above[kind].items() if network[u] == 1} for kind in FITS]
    return {kind: {'agreement': agreement(largest[0], largest[n]), 'above': above[kind]} for n, kind in enumerate(FITS) if n}


def won(row, unit):
    """Whether this commander's side won."""
    return row['y'] if unit in sp.team(row, 'a') else 1 - row['y']


def held_up(rows, chances):
    """What ratings from other years promised in the hidden battles, and what came.

    Each battle of a commander promises a difference: his chance minus that of an average commander in his place. What came is his result
    (1 or 0) minus the same chance of an average commander. For commanders below average both count the other way round.
    """
    battles, by_decade, by_group = {r['id']: r for r in rows}, defaultdict(list), {'above': [], 'below': []}
    for i, u, own, average in chances:
        way = 1 if own > average else -1
        pair = way * (own - average), way * (won(battles[i], u) - average)
        by_decade[battles[i]['decade']].append(pair)
        by_group['above' if way == 1 else 'below'].append(pair)

    def total(pairs):
        return [math.fsum(column) for column in zip(*pairs)]

    sums, rng, ratios = [total(own) for _, own in sorted(by_decade.items())], random.Random(f'{rb.SEED}/wins/resampling'), []
    for _ in range(RESAMPLES):
        promised, came = total(rng.choice(sums) for _ in sums)
        ratios.append(came / promised)
    promised, came = total(sums)
    return {'battles': len({i for i, *_ in chances}), 'commanders': len({u for _, u, *_ in chances}), 'promised': promised, 'came': came,
            'ratio': came / promised, 'interval_95': sp.middle(ratios)[::2],
            'groups': {k: dict(zip(('cases', 'promised', 'came'), (len(own), *(total(own) or (0.0, 0.0))))) for k, own in by_group.items()}}


def without_napoleon(rows, chances):
    his = {r['id'] for r in rows if v7.NAPOLEON in v8.everyone(r)}
    return [entry for entry in chances if entry[0] not in his]


def analyse(rows, old, raw):
    """Everything that follows from the repeated chains and v8's records."""
    own = commanders(rows, old, raw)
    return {
        'commanders': own,
        'other_fits': other_fits(rows, raw),
        'held_up': {s: {'all': held_up(rows, chances), 'without_napoleon': held_up(rows, without_napoleon(rows, chances))} for s, chances in raw['hidden'].items()},
        'largest_error': max(e['error'] for e in own),
        'together': math.fsum(e['above'] for e in own),
    }


# ---------- a closer look, worked out after the run ----------

def careers(rows):
    """The years of every commander's battles."""
    years = defaultdict(list)
    for r in rows:
        for u in v8.everyone(r):
            years[u].append(r['year'])
    return dict(years)


def known_careers(rows, scheme):
    """For every battle: the careers as far as the model knew them when it predicted this battle."""
    out = {}
    for fold in nd.folds_of(rows, scheme):
        hidden = set(fold)
        known = careers(r for i, r in enumerate(rows) if i not in hidden)
        out |= {i: known for i in fold}
    return [out[i] for i in range(len(rows))]


def fought_on(row, side, known):
    """Whether a commander of this side is known from a later year."""
    return any(year > row['year'] for u in sp.team(row, side) for year in known.get(u, ()))


def by_hint(rows, new, simple, known):
    """What commander names change in the log loss: in all battles, in those where only one side's commander is known to have fought again, and in the rest."""
    hint = [fought_on(r, 'a', k) != fought_on(r, 'b', k) for r, k in zip(rows, known)]
    out = {}
    for name, use in {'all': range(len(rows)), 'hint': [i for i, x in enumerate(hint) if x], 'no_hint': [i for i, x in enumerate(hint) if not x]}.items():
        out[name] = {'battles': len(use), **rb.contrast(*([own[i] for i in use] for own in (rows, new, simple)))['battle']}
    return out


def closer_look(rows, old, test, hidden):
    """The check on hidden years without a hint that the design overlooked, and what this hint is worth in v8's own tests.

    A commander who loses a battle is often not given another. So whoever is known from later years has probably won the hidden battle. `enough_before` keeps
    the cases in which the model knew enough of a commander's battles from earlier years to rate him. `needs_later` adds up the other cases.
    """
    battles, everything, out = {r['id']: (i, r) for i, r in enumerate(rows)}, careers(rows), {'enough_before': {}, 'needs_later': {}, 'names': {}}
    one = [r for r in rows if fought_on(r, 'a', everything) != fought_on(r, 'b', everything)]
    out['one_fought_on'] = {'battles': len(one), 'won': sum(fought_on(r, 'a', everything) == (r['y'] == 1) for r in one)}
    for scheme in v8.SCHEMES:
        known, early, later = known_careers(rows, scheme), [], []
        for entry in hidden[scheme]:
            i, r = battles[entry[0]]
            (early if sum(year < r['year'] for year in known[i][entry[1]]) >= v8.MIN_BATTLES else later).append(entry)
        out['enough_before'][scheme] = {'all': held_up(rows, early), 'without_napoleon': held_up(rows, without_napoleon(rows, early))}
        out['needs_later'][scheme] = {'cases': len(later), 'promised': math.fsum(own - average for *_, own, average in later),
                                      'came': math.fsum(won(battles[i][1], u) - average for i, u, _, average in later)}
        out['names'][scheme] = by_hint(rows, *([(a + b) / 2 for a, b in zip(*old['halves'][m][scheme])] for m in ('new', 'nation')), known)
    unseen = {b['id']: b for b in test['battles']}
    own, known = [r for r in rows if r['id'] in unseen], careers(r for r in rows if r['id'] not in unseen)
    out['names']['unseen'] = by_hint(own, *([p if r['y'] else 1 - p for r in own for p in [unseen[r['id']]['chance_of_winner'][m]]] for m in ('new', 'nation')), [known] * len(own))
    return out


def complete(root, run):
    """The run with what the report shows beside it."""
    rows, old, test = read_json(root / v8.COHORT)['rows'], read_json(root / v8.RUN), read_json(root / ft.RUN)
    return run | {'closer_look': closer_look(rows, old, test, run['hidden'])}


# ---------- run and check ----------

def _settings():
    return {'fits': {k: [v8.FITS[k][0], list(v8.FITS[k][1])] for k in FITS}, 'hidden': list(v8.HELD_OUT[HIDDEN]), 'thin': v8.THIN,
            'worlds': WORLDS, 'world_length': [*WORLD_LENGTH, WORLD_THIN], 'resamples': RESAMPLES}


def _inputs(root):
    simulation = read_json(root / SIMULATION)
    require(simulation['settings'] == _settings(), 'the simulation has other settings')
    require(simulation['input_sha256'] == {p: digest(root / p) for p in (v8.COHORT, v8.RUN)}, 'the simulation used other battles or ratings')
    return read_json(root / v8.COHORT)['rows'], read_json(root / v8.RUN), simulation


def _bindings(root):
    return {p: digest(root / p) for p in (DESIGN, SIMULATION, v8.COHORT, v8.RUN)}


def run_experiment(root):
    """Repeats v8's chains once. It needs a clean commit of the design, code, tests and simulation."""
    root = Path(root)
    require(not (root / RUN).exists(), 'the single run already exists; preserve it')
    git = partial(subprocess.check_output, cwd=root, text=True)
    require(not git(['git', 'status', '--porcelain']), 'commit the design, code, tests and simulation first')
    revision = git(['git', 'rev-parse', 'HEAD']).strip()
    rows, old, simulation = _inputs(root)
    return assemble(root, revision, rows, old, simulation, make_chains(rows, old))


def assemble(root, revision, rows, old, simulation, raw):
    return {
        'kind': 'bodart-wins-above-average',
        'version': 1,
        'status': 'primary_verified_exploratory',
        'git_rev': revision,
        'input_sha256': _bindings(root),
        'settings': _settings(),
        'battles': len(rows),
        'networks': old['summary']['networks'],
        'nation_names': old['nation_names'],
        'reliability': simulation['reliability'],
        **analyse(rows, old, raw),
        **raw,
    }


def check_starts(rows, old, run, simulation):
    """Repeat the start of the first chain of each kind, of each kind of fold, and of one invented world of each kind."""
    tasks = tasks_of(rows)
    require(list(run['early']) == ['/'.join(t) for t in tasks], 'number of chains')
    for task in {(kind, which.split('/')[0] if '/' in which else ''): (kind, which) for kind, which in reversed(tasks)}.values():
        chain, watch = replay(task, rows, (v8.EARLY, v8.EARLY))
        require(bc.approx_equal([*chain['early'], *watch.early], run['early']['/'.join(task)], TOLERANCE), 'the start of chain ' + '/'.join(task))
    for kind in WORLDS:
        start = world((kind, 0), _shared(rows, old), (v8.EARLY, v8.EARLY))
        require(bc.approx_equal(start, {k: simulation['worlds'][kind][0][k] for k in start}, TOLERANCE), 'an invented world: ' + kind)


def verify(root):
    """Recompute every summary from the saved numbers, repeat the start of several chains, and compare the printed files."""
    root = Path(root)
    rows, old, simulation = _inputs(root)
    run = read_json(root / RUN)
    bc.verify_input_bindings(root, run['input_sha256'], _bindings(root), prefix='Bodart wins above average')
    require(run['settings'] == _settings() and run['nation_names'] == old['nation_names'], 'settings or names')
    require({kind: len(own) for kind, own in simulation['worlds'].items()} == WORLDS, 'number of invented worlds')
    require(bc.approx_equal(reliability(simulation['worlds']), simulation['reliability']), 'what the invented worlds add up to')
    require(run['reliability'] == simulation['reliability'], 'the reliability in the run')
    again = analyse(rows, old, run)
    require(bc.approx_equal(again, {k: run[k] for k in again}, TOLERANCE), 'summaries differ')
    check_starts(rows, old, run, simulation)
    require((root / REPORT).read_text(encoding='utf-8') == render_report(complete(root, run)), 'report differs')
    require((root / CSV_OUT).read_text(encoding='utf-8') == render_csv(run), 'table differs')


# ---------- report ----------

HOLDS = {  # the second paragraph of the report, by a rule fixed in the design
    'as_promised': 'The ratings keep their worth in years they were not estimated from.',
    'less': 'In years they were not estimated from, the ratings are worth something, but less than they promise.',
    'more': 'In years they were not estimated from, the ratings are worth even more than they promise.',
    'unsure': 'Whether the ratings are worth anything in years they were not estimated from is not certain.',
}
SCHEME_NAMES = {'year': 'other years', 'decade': 'other decades'}
PLACES = (  # written after the run; a test compares these facts with the run and the battle list
    '**Some places need a word.** Archduke Karl is fourth, although he won only half of his 22 battles. He met Napoleon six times and led Austrian armies, which the model rates below French ones. '
    'So it expects only 8 wins from an average commander in his place. Masséna is last with 13 of 24 battles won, because the model expects 14 from an average commander of French troops. '
    'His range includes zero, and without nations he is above average. Bianchi, third by rating, is 20th here, because he has only three battles.')
FIT_NAMES = {'without_nation': 'Without nations', 'v7_model': "v7's assumptions"}


def outcome(check):
    """Which sentence of `HOLDS` applies: does the interval of the ratio exclude 0, and does it hold 1?"""
    low, high = check['interval_95']
    return 'unsure' if low <= 0 else 'less' if high < 1 else 'more' if low > 1 else 'as_promised'


def ranking(run, network=1):
    return sorted((e for e in run['commanders'] if e['network'] == network), key=lambda e: (e['rank'], e['unit']))


def _wins(x):
    return f'{x:+.1f}'.replace('-0.0', '+0.0')


def _range(own):
    return f'{_wins(own[0])} to {_wins(own[1])}'


def _listed(names):
    return ' and '.join(filter(None, (', '.join(names[:-1]), names[-1]))) if names else 'nobody'


def leader_line(run):
    """The first sentence of the report."""
    e = ranking(run)[0]
    low, high = sorted(run['other_fits'][k]['above'][e['unit']] for k in FIT_NAMES)
    return (f"**{e['name']} comes first: he was worth about {e['above']:.0f} wins more than an average commander in his {e['battles']} battles** (95% range {e['range_95'][0]:.0f} to {e['range_95'][1]:.0f}). "
            f"He won {e['wins']} of them. With an average commander in his place, the model expects {e['average']:.0f}. Under other assumptions he was worth {low:.0f} or {high:.0f} wins more.")


def holds_line(run):
    check = run['held_up']['year']['all']
    return (f"**{HOLDS[outcome(check)]}** Rated only by his other years, each commander should win more battles than an average one, or fewer if he is below average. "
            f"Over {check['battles']} battles these differences should add up to {check['promised']:.0f} wins, and they came to {check['came']:.0f}."
            + (' This holds for commanders above average. Those below did better than promised, so the list shows who stood out, not who was worse than average.'
               if check['groups']['above']['came'] > 0 > check['groups']['below']['came'] else ''))


def ranking_lines(run):
    out = ['| Rank | 95% range of ranks | Commander | Nation | Battles | Won | Average commander | **Wins above average** (95% range) | Rest | Rank by rating |',
           '|---:|:---:|---|---|---:|---:|---:|---|---:|---:|']
    return out + [f"| {e['rank']} | {e['ranks_95'][0]}–{e['ranks_95'][1]} | {e['name']} | {v6._nations(e, run['nation_names'])} | {e['battles']} | {e['wins']} | {e['average']:.1f} "
                  f"| **{_wins(e['above'])}** ({_range(e['range_95'])}) | {_wins(e['rest'])} | {e['rating_rank']} |" for e in ranking(run)[:TOP]]


def network_lines(run):
    return ['| Network | Years | Ranked commanders, most wins above average first |', '|---:|---|---|'] + [
        f"| {n} | {min(e['years'][0] for e in own)}–{max(e['years'][1] for e in own)} | " + '; '.join(f"{e['name']} `{_wins(e['above'])}`" for e in own) + ' |'
        for n in range(2, run['networks'] + 1) if (own := ranking(run, n))]


def held_up_lines(checks):
    out = ['| Winners hidden | Battles | Commanders | Promised | Came | Came for each promised (95% interval) |', '|---|---:|---:|---:|---:|---|']
    for scheme in ('year', 'decade'):
        for name, label in (('all', ''), ('without_napoleon', ", without Napoleon's battles")):
            c = checks[scheme][name]
            low, high = c['interval_95']
            out.append(f"| {SCHEME_NAMES[scheme]}{label} | {c['battles']} | {c['commanders']} | {c['promised']:.1f} | {c['came']:.1f} | {c['ratio']:.2f} ({low:.2f} to {high:.2f}) |")
    return out


def group_lines(checks):
    """The first line of the table once more, split by how the other years rate a commander. Here fewer wins than with an average commander have a minus sign."""
    groups = checks['year']['all']['groups']
    return ["The first line, split by how a commander's other years rate him, in wins more or fewer than with average commanders in the same places:", '',
            '| Rated by his other years | Cases | Promised | Came |', '|---|---:|---:|---:|',
            *(f"| {k} average | {groups[k]['cases']} | {_wins(way * groups[k]['promised'])} | {_wins(way * groups[k]['came'])} |" for k, way in (('above', 1), ('below', -1)))]


def closer_lines(run):
    """The part of the report that was worked out after the run."""
    look = run['closer_look']
    one, later, fair = look['one_fought_on'], look['needs_later']['year'], look['enough_before']
    out = [
        '### Why men below average did better than promised',
        '',
        f"This part was worked out after the run. A commander who loses a battle is often not given another. In {one['battles']} battles only one side's commander fought again in a later year, and that side had won "
        f"{one['won']} of them ({one['won'] / one['battles']:.0%}). So a battle known from later years hints that he won the hidden one. In {later['cases']} cases of the first line a commander "
        f"counts only because of such battles. There {_wins(later['promised'])} wins were promised, and {_wins(later['came'])} came.",
        '',
        'The next table keeps only the cases in which the model knew at least three of his battles from earlier years:',
        '',
        *held_up_lines(fair),
        '',
        *group_lines(fair),
        '',
        "The answer stays the same: the ratings are worth something for commanders above average, while those below again did no worse than average ones. For other decades without Napoleon's "
        'battles, both checks leave open whether the ratings are worth anything.',
        '',
        "### The same hint in v8's tests",
        '',
        'v8 was tested on hidden years and decades too, and there the hint helps commander names. The table shows by how much names change the log loss per battle. A minus sign is a gain.',
        '',
        "| Battles predicted | All | Only one side's commander is known to have fought again | Both or neither: no hint |",
        '|---|---|---|---|',
    ]
    for key, label in {**SCHEME_NAMES, 'unseen': 'the battles never seen before'}.items():
        out.append(f'| {label} | ' + ' | '.join(f"{v6._change(c)}, {c['battles']} battles" for c in look['names'][key].values()) + ' |')
    return [*out, '', "Without the hint the gain in other years and decades is smaller, and its interval includes zero. In the one test on battles never seen before the gain is as large without the hint, "
                      f"but {look['names']['unseen']['no_hint']['battles']} battles are too few to settle it alone. The checks of earlier versions on hidden years and decades have the same weakness. "
                      f'A [later test]({v8.LATER_TEST_AT}) predicts every battle from earlier years only, so it has no such hint, and there commander names help clearly.']


def choice_lines(run):
    own = ranking(run)[:10]
    out = ['| Commander | v8 | ' + ' | '.join(FIT_NAMES.values()) + ' |', '|---|---:|' + '---:|' * len(FIT_NAMES)]
    out += [f"| {e['name']} | {_wins(e['above'])} | " + ' | '.join(_wins(run['other_fits'][k]['above'][e['unit']]) for k in FIT_NAMES) + ' |' for e in own]
    return [*out, '| Agreement of the whole order | 1 | ' + ' | '.join(f"{run['other_fits'][k]['agreement']:.3f}" for k in FIT_NAMES) + ' |']


def precision_line(run):
    if run['largest_error'] <= PRECISE:
        return f"The chains are long enough: a longer run would move no commander's number by much more than {run['largest_error']:.2f} wins."
    return f"**The chains are too short for some commanders:** a longer run could move a number by more than {PRECISE:g} wins (largest standard error {run['largest_error']:.2f})."


def render_report(run):
    order, sure, everyone = ranking(run), run['reliability']['like_v8'], sorted(run['commanders'], key=lambda e: -abs(e['above']))
    clear, below = [e['name'] for e in everyone if e['range_95'][0] > 0], [e['name'] for e in everyone if e['range_95'][1] < 0]
    lines = [
        '# Wins above an average commander',
        '',
        leader_line(run),
        '',
        holds_line(run),
        '',
        "[Bodart ratings v8](bodart-ratings-v8.md) says how much a commander improves his side's chances. This report turns that into wins. For each of his battles the model gives two chances of "
        'winning: with him, and with an average commander in his place. Troops, nations, opponent and fellow commanders stay the same. The differences, added up over his battles, are his '
        f'**wins above average**. Nothing was fitted anew: v8\'s own chains were repeated, from {run["battles"]} battles. The [design](../{DESIGN}) was fixed before any of these numbers was computed. '
        "Primary-verified and exploratory: this is one model's reckoning from one source, not a causal effect and not wins above replacement.",
        '',
        '## The list',
        '',
        '- **Average commander:** how many of the same battles the model expects an average commander to win. He has a rating of zero, from which the model starts for everyone, and an ordinary year.',
        "- **Wins above average:** what the commander himself adds to that, through his rating and his good or bad years.",
        '- **Rest:** what is left of his real wins. It is luck, and everything the model does not see.',
        '',
        'The three add up to the battles he won. The number grows with the number of battles, so it measures a career, as far as Bodart lists it. The rating measures how good a commander looks per battle.',
        '',
        *ranking_lines(run),
        '',
        f"This is the largest network of commanders linked by battles, with {len(order)} ranked. At its other end stand " + ', '.join(f"{e['name']} ({_wins(e['above'])})" for e in order[:-BOTTOM - 1:-1])
        + f'. All {len(everyone)} ranked commanders are in the [table](../{CSV_OUT}) and the interactive explorer.',
        '',
        f"**Most numbers are small and uncertain.** {sum(abs(e['above']) < 1 for e in everyone)} of the {len(everyone)} commanders are within one win of average. The 95% range lies wholly above zero for "
        f"{_listed(clear)}, and wholly below zero for {_listed(below)}.",
        '',
        PLACES,
        '',
        '### Smaller networks',
        '',
        'No battle links these to the list above or to one another, so comparing them would be a guess. [The full ranking](ranking.md) makes this guess and puts all of them into one list.',
        '',
        *network_lines(run),
        '',
        '## Do the wins hold up in other years?',
        '',
        'The winners of some years were hidden from the model, and each commander was rated by his other years only, if these had at least three of his battles. For every hidden battle '
        'the model then promises a difference: his chance minus that of an average commander in his place. What came is his result, 1 or 0, minus the same chance of an average commander. '
        'If the ratings are worth what they promise, one win comes for each one promised. If they are worth nothing, none does.',
        '',
        *held_up_lines(run['held_up']),
        '',
        *group_lines(run['held_up']),
        '',
        'Intervals come from resampling whole decades. These battles were known when the model was chosen, so this is no fresh evidence.',
        '',
        *closer_lines(run),
        '',
        '## Does it depend on our choices?',
        '',
        "v8's report has two other views. Without nations, a strong army's record goes to its commanders. v7's assumptions pull every commander harder toward the average.",
        '',
        *choice_lines(run),
        '',
        '## Can the numbers be trusted if the model is right?',
        '',
        f"The method was tried on {sure['worlds']} worlds like v8's with invented winners, where the true number is known. The 95% range held it in {sure['inside']:.0%} of {sure['cases']:,} cases. "
        f"The true numbers were {sure['size']:.1f} wins from average and the estimates {sure['error']:.1f} wins from the truth (both as a root mean square). So most numbers are rough, and so is the order "
        f"(rank correlation with the true one `{sure['order']:.2f}`). The plain difference between a commander's wins and those of an average one would do "
        f"worse: it missed by {sure['plain_error']:.1f}, because it takes luck for merit. "
        + precision_line(run),
        '',
        '## Limits',
        '',
        '- **The same troops.** A commander gets no credit for bringing more men to the field, although that was often his work.',
        '- **Every battle counts the same,** whatever its size or consequences. Campaigns and sieges are not counted.',
        "- **Only battles in the list count.** A commander whom Bodart covers thinly has fewer wins to show.",
        '- **Numbers below average are not confirmed.** In hidden years such men did no worse than average.',
        "- **Part of what he did may be counted as his nation's,** most of all where he led a large share of its battles.",
        f"- **An average commander is not the average opponent.** Those who fought often are mostly above average, so the numbers do not add up to zero: the {len(run['commanders'])} ranked commanders "
        f"together have {_wins(run['together'])}.",
        '- Several commanders on one side share its result equally, because Bodart does not say who did what.',
        "- The limits of v8 remain: one source, his choice of battles, and ratings that also hold a good staff, a well-trained army or easy opponents.",
        '',
        '## Provenance',
        '',
        f'- Design: [`{DESIGN}`](../{DESIGN})',
        f'- Battles and ratings: [`{v8.COHORT}`](../{v8.COHORT}) and [`{v8.RUN}`](../{v8.RUN}); for the part worked out after the run also [`{ft.RUN}`](../{ft.RUN})',
        f'- Invented worlds: [`{SIMULATION}`](../{SIMULATION})',
        f'- All ranked commanders: [`{CSV_OUT}`](../{CSV_OUT}); full run, with both chances for every battle: [`{RUN}`](../{RUN})',
        f"- Base Git commit before the run: `{run['git_rev']}`",
        '',
    ]
    return '\n'.join(lines)


def render_csv(run):
    """One line per ranked commander."""
    out = io.StringIO()
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(['network', 'rank', 'rank_low_95', 'rank_high_95', 'commander', 'bodart_label', 'nations', 'first_year', 'last_year', 'battles', 'wins', 'wins_average_commander',
                     'wins_above_average', 'low_95', 'high_95', 'rest', 'rating_rank', 'rating', *(f'wins_above_average_{k}' for k in FIT_NAMES)])
    for n in range(1, run['networks'] + 1):
        for e in ranking(run, n):
            writer.writerow([n, e['rank'], *e['ranks_95'], e['name'], e['unit'], v6._nations(e, run['nation_names']), *e['years'], e['battles'], e['wins'],
                             *(f'{x:.3f}' for x in (e['average'], e['above'], *e['range_95'], e['rest'])), e['rating_rank'], f"{e['rating']:.4f}",
                             *(f"{run['other_fits'][k]['above'][e['unit']]:.3f}" for k in FIT_NAMES)])
    return out.getvalue()


def main(argv=None):
    return bc.run_experiment_cli(
        __doc__, prepare_fn=prepare_before_run, run_fn=run_experiment, render_md_fn=render_report, render_csv_fn=render_csv,
        verify_fn=verify, complete_fn=complete, cohort_path=SIMULATION, run_path=RUN, report_path=REPORT, csv_path=CSV_OUT, argv=argv)


if __name__ == '__main__':
    main()
