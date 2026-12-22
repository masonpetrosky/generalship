"""Do commander names help to predict a battle when only earlier years are known? v8's model, taken forward through time.

The design is docs/bodart-forward-test-v1.md. `--prepare` tries the test on invented winners, `--run` makes the single
run on the real ones, `--write` rewrites the report and table, and the default action recomputes every summary from the
saved chances and repeats the first years of several passes.
"""

import csv
import io
import math
import random
import statistics
import subprocess
from collections import Counter, defaultdict
from functools import partial
from heapq import heapify, heappop, heappush
from pathlib import Path

from . import bodart_commander_robustness as rb
from . import bodart_common as bc
from . import bodart_final_test as ft
from . import bodart_ratings_v6 as v6
from . import bodart_ratings_v7 as v7
from . import bodart_ratings_v8 as v8
from . import bodart_spreads as sp
from . import bodart_wins_above_average as waa
from .parallel import pmap
from .sources import digest, read_json

SIMULATION = 'data/bodart/forward-test-v1/simulation.json'
DESIGN = 'docs/bodart-forward-test-v1.md'
RUN = 'artifacts/bodart-forward-test-v1.json'
REPORT = 'artifacts/bodart-forward-test-v1.md'
CSV_OUT = 'artifacts/bodart-forward-test-v1.csv'

SIDES, KNOWN = v8.SIDES, v8.MIN_BATTLES  # a commander counts as rated once this many of his battles lie in earlier years
WARM_UP = 300  # steps before the first year
SETTLE = 10  # steps dropped whenever the winners of a year have been revealed
LEAST = 20  # steps kept for a year, at least
EFFORT = 365  # steps kept for a year: this times the root of its share of all battles so far
WORLDS = {'like_v8': 20, 'no_names': 20}  # invented worlds: one saved draw of v8 each, with commanders or without
EARLY = 20  # every invented world saves its first chances, so that a check can repeat its start
PASSES = {'new': 10, 'nation': 10, 'troops': 2, 'shuffled': 19}  # passes of each kind in the single run
FIRST_YEARS = 12  # so many years are repeated by every check
PERIODS = {'1619–1700': 1700, '1701–1788': 1788, '1789–1815': 1815, '1816–1905': 1905}  # each with its last year
USES = ('rated', 'rated_without_napoleon', 'all', 'all_without_napoleon')  # the sets of battles that have to pass
EDGE = 2  # a gain is called small or large if at most so many of the worlds in which v8 is right gained less or more
TOLERANCE = 2e-6
NODES = [(k / 4, math.exp(-(k / 4) ** 2 / 2)) for k in range(-24, 25)]  # points and weights for averages over a normal distribution

require = partial(bc.require, prefix='Bodart forward test')


# ---------- one pass through the years ----------

class Mean:
    """Stands in for the random numbers where the mean is wanted instead of a draw."""

    @staticmethod
    def gauss(mean, _spread):
        return mean


def in_time(rows):
    """The battle list by year. The order within a year does not matter: its winners are revealed together."""
    return sorted(rows, key=lambda r: (r['year'], r['id']))


def calendar(rows):
    """[(place of its first battle, place after its last)] for every year of a list in time order."""
    starts = [i for i, r in enumerate(rows) if i == 0 or r['year'] != rows[i - 1]['year']]
    return list(zip(starts, [*starts[1:], len(rows)]))


def steps_for(first, last):
    """How many steps are kept for the year with these battles."""
    return max(LEAST, round(EFFORT * math.sqrt((last - first) / last)))


def chance(mean, variance):
    """The chance of winning if this is what is known of the log-odds: a normal distribution."""
    spread = math.sqrt(variance)
    return math.fsum(w * bc.sigmoid(mean + spread * x) for x, w in NODES) / math.fsum(w for _, w in NODES)


def looseness(model, turn, level, own):
    """The variance that the known battles leave in a sum of unknowns. `turn` is each unknown's place in the order of elimination."""
    _, diagonal, rest, _, _ = level
    sizes, total = dict(own), 0.0
    waiting = [turn[i] for i in sizes]
    heapify(waiting)
    while waiting:
        i, links, later, _ = model.steps[heappop(waiting)]
        part = sizes[i] / diagonal[i]
        total += sizes[i] * part
        for link, j in zip(rest[links], later):
            if j not in sizes:
                sizes[j] = 0.0
                heappush(waiting, turn[j])
            sizes[j] -= part * link
    return total


def rated(rows, first, last):
    """[(battle, side, commander)] for every commander in these battles with enough battles before them."""
    before = Counter(u for r in rows[:first] for u in v8.everyone(r))
    return [(i, s, u) for i in range(first, last) for s in SIDES for u in sp.team(rows[i], s) if before[u] >= KNOWN]


def go_forward(rows, won, held, rng, years=None):
    """One pass: predict every year from the winners of the years before it, then reveal its own.

    Returns the chance that side a wins each battle, and [battle, commander, chance of his side, chance with an average commander in his place]
    for everyone rated by then. At each step the ratings are integrated out, so only the spreads and the sampler's weights vary by chance.
    """
    chances, compared, estimate = [], [], len(held) < len(sp.PARTS)
    odds, spreads, half_life = [], {**sp.START[0], **held}, sp.START[1]
    for first, last in calendar(rows)[:years]:
        model, told = sp.Model(rows[:last]), won[:first] + [None] * (last - first)
        turn = {i: n for n, (i, *_) in enumerate(model.steps)}
        cases = [(i, model.battles[i][0]) for i in range(first, last)]
        known = rated(rows, first, last) if held.get('commander') != ft.NONE else []
        cases += [(i, [(j, size) for j, size in model.battles[i][0] if j != model.place['commander', u]]) for i, _, u in known]
        sums, kept, dropped = [0.0] * len(cases), steps_for(first, last), SETTLE if first else WARM_UP
        odds = odds + [0.0] * (last - first)
        for n in range(dropped + kept):
            weights, level, spreads, half_life = model.settle((odds, spreads, half_life), told, rng, estimate, held)
            if n >= dropped:
                mean = model.ratings(level, Mean)
                for k, (i, own) in enumerate(cases):
                    sums[k] += chance(math.fsum(size * mean[j] for j, size in own), looseness(model, turn, level, own) + level[4][i])
            _, odds = model.draw(weights, level, told, rng)
        means = [x / kept for x in sums]
        chances += means[:last - first]
        for (i, s, u), average in zip(known, means[last - first:]):
            own = means[i - first]
            compared.append([i, u, own, average] if s == 'a' else [i, u, 1 - own, 1 - average])
    return chances, compared


def shuffled(rows, seed):
    """The list with its commanders dealt out anew among the sides of the same nation in the same decade. A joint command moves as one."""
    rng, places = random.Random(seed), defaultdict(list)
    for i, r in enumerate(rows):
        for s in SIDES:
            places[r['nation_' + s], r['year'] // 10].append((i, s))
    out = [{k: v for k, v in r.items() if k not in ('joint_a', 'joint_b')} for r in rows]
    for _, own in sorted(places.items()):
        for (i, s), (j, t) in zip(own, rng.sample(own, len(own))):
            out[i][s] = rows[j][t]
            if 'joint_' + t in rows[j]:
                out[i]['joint_' + s] = rows[j]['joint_' + t]
    return out


def one_pass(name, kind, rows, won, years=None):
    """One pass of a model over these winners. 'shuffled' is the whole model with the commanders dealt out anew. The rows' own winners are not used."""
    rows = sp.blind(rows)
    if kind == 'shuffled':
        rows, kind = shuffled(rows, f'{rb.SEED}/forward/{name}/names'), 'new'
    return go_forward(rows, won, ft.MODELS[kind], random.Random(f'{rb.SEED}/forward/{name}'), years)


# ---------- what follows from the chances ----------

def log_scores(rows, chances):
    """The log of the chance that was given to each winner."""
    return [math.log(p if r['y'] else 1 - p) for r, p in zip(rows, chances)]


def earlier_battles(rows):
    """For both sides of every battle: how many battles of earlier years its best-known commander has."""
    out = []
    for first, last in calendar(rows):
        before = Counter(u for r in rows[:first] for u in v8.everyone(r))
        out += [[max(before[u] for u in sp.team(r, s)) for s in SIDES] for r in rows[first:last]]
    return out


def uses(rows):
    """The sets of battles that have to pass: those with a rated commander, all of them, and both without the battles Napoleon led."""
    met, others = [i for i, own in enumerate(earlier_battles(rows)) if max(own) >= KNOWN], set(ft.without_napoleon(rows))
    return {'rated': met, 'rated_without_napoleon': [i for i in met if i in others], 'all': list(range(len(rows))), 'all_without_napoleon': sorted(others)}


def total(rows, chances, use):
    """The log score of these battles: the sum of the logs of the chances that were given to the winners."""
    scores = log_scores(rows, chances)
    return math.fsum(scores[i] for i in use)


def change(rows, new, simple, use):
    """What commander names change in the log loss per battle, with its 95% interval."""
    return rb.contrast(*([x[i] for i in use] for x in (rows, new, simple)))['battle']


def named(rows, compared):
    """The comparison with average commanders, with the battle's id in place of its number."""
    return [[rows[i]['id'], u, own, average] for i, u, own, average in compared]


# ---------- the test tried on invented winners ----------

def invented(world, rows, draws):
    """(the numbers of an invented world, its winners). They are one saved draw of v8; without commanders their two spreads are zero."""
    rng = random.Random(f'{rb.SEED}/forward/{world}')
    force, *own, half_life = rng.choice(draws)
    spreads = dict(zip(sp.PARTS, own)) | (dict.fromkeys(('commander', 'campaign'), 0.0) if world.startswith('no_names') else {})
    return [force, *spreads.values(), half_life], sp.imagine(sp.blind(rows), force, spreads, half_life, rng)[0]


def world_pass(task, shared, years=None):
    (world, kind), (rows, draws) = task, shared
    return one_pass(f'{world}/{kind}', kind, rows, invented(world, rows, draws)[1], years)


def world_tasks():
    """One pass with names and one without for every invented world, and a third with shuffled names if v8 is right in it."""
    return [(f'{kind}/{k}', model) for kind, count in WORLDS.items() for k in range(count) for model in ('new', 'nation', 'shuffled')[:3 if kind == 'like_v8' else 2]]


def judged_world(rows, numbers, winners, passes):
    """What the test makes of one invented world. `passes` holds the result of each pass."""
    own = [{**r, 'y': y} for r, y in zip(rows, winners)]
    chances, check = {kind: result[0] for kind, result in passes.items()}, waa.held_up(own, named(own, passes['new'][1]))
    out = {'numbers': numbers, 'early': [round(p, 6) for p in chances['new'][:EARLY]], 'held_up': {k: check[k] for k in ('promised', 'came', 'ratio', 'interval_95')}}
    for name, use in uses(own).items():
        simple = total(own, chances['nation'], use)
        out[name] = {'gain': total(own, chances['new'], use) - simple, **change(own, chances['new'], chances['nation'], use),
                     **({'shuffled': total(own, chances['shuffled'], use) - simple} if 'shuffled' in chances else {})}
    return out


def spread_of(values):
    """(lowest, median, highest)"""
    return [min(values), statistics.median(values), max(values)]


def outlook(worlds):
    """What the test can show. For each set of battles: the mark, which is the largest gain in a world without real commanders, and in the worlds like v8 the
    gains, how many lie above the mark, and how many shuffled lists did worse than the real names. Then what became of the ratings' promises, and in how many
    worlds without real commanders their interval alone would have spoken for them."""
    out = {'worlds': {kind: len(own) for kind, own in worlds.items()}}
    for name in USES:
        empty, real = ([w[name] for w in worlds[kind]] for kind in ('no_names', 'like_v8'))
        mark = max(0.0, *(r['gain'] for r in empty))
        out[name] = {'mark': mark, 'empty': spread_of([r['gain'] for r in empty]), 'real': spread_of([r['gain'] for r in real]), 'above': sum(r['gain'] > mark for r in real),
                     'steady': sum(r['high'] < 0 for r in real), 'shuffled': spread_of([r['shuffled'] for r in real]), 'worse': sum(r['shuffled'] < r['gain'] for r in real)}
    real = worlds['like_v8']
    holds = Counter(promise({'rated': {'pass': w['rated']['gain'] > max(out['rated']['mark'], w['rated']['shuffled'])}}, w['held_up']) for w in real)
    return out | {'ratio': spread_of([w['held_up']['ratio'] for w in real]), 'holds': dict(sorted(holds.items())), 'false_promises': sum(waa.outcome(w['held_up']) != 'unsure' for w in worlds['no_names'])}


def _shared(root):
    """What an invented world may see: the battle list without its winners, and v8's saved draws of the spreads."""
    rows = [{k: v for k, v in r.items() if k != 'y'} for r in in_time(read_json(root / v8.COHORT)['rows'])]
    return rows, [d for own in read_json(root / v8.RUN)['draws']['main'] for d in own]


def prepare(root):
    root = Path(root)
    rows, draws = shared = _shared(root)
    tasks = world_tasks()
    done = dict(zip(tasks, pmap(world_pass, tasks, shared)))
    worlds = {kind: [] for kind in WORLDS}
    for kind, count in WORLDS.items():
        for k in range(count):
            world = f'{kind}/{k}'
            worlds[kind].append(judged_world(rows, *invented(world, rows, draws), {model: result for (name, model), result in done.items() if name == world}))
    return {'kind': 'bodart-forward-test-simulation', 'version': 1, 'settings': _settings(), 'input_sha256': {p: digest(root / p) for p in (v8.COHORT, v8.RUN)},
            'outlook': outlook(worlds), 'worlds': worlds}


def prepare_before_run(root):
    require(not (Path(root) / RUN).exists(), 'the single run exists, so its simulation is fixed')
    return prepare(root)


# ---------- the single run on the real winners ----------

def real_pass(task, rows, years=None):
    kind, number = task
    return one_pass(f'{kind}/{number}', kind, rows, [r['y'] for r in rows], years)


def make_passes(rows):
    """The raw material: the chances from every pass, and the comparison with average commanders, averaged over the passes of the whole model."""
    tasks = [(kind, n) for kind, count in PASSES.items() for n in range(count)]
    done = dict(zip(tasks, pmap(real_pass, tasks, rows)))
    return {'passes': {kind: [_line(done[kind, n][0]) for n in range(count)] for kind, count in PASSES.items()},
            'compared': averaged(rows, [done['new', n][1] for n in range(PASSES['new'])])}


def averaged(rows, passes):
    """The comparison with average commanders, averaged over passes."""
    return [[*own[0][:2], *(round(math.fsum(x[k] for x in own) / len(own), 6) for k in (2, 3))] for own in zip(*(named(rows, own) for own in passes))]


def _line(chances):
    return ' '.join(f'{p:.6f}' for p in chances)


def _numbers(line):
    return [float(x) for x in line.split()]


def answer(rows, passes, chances, use, mark):
    """How the names did in these battles, by the two conditions of the design. The gain is that of a single pass, on average, because every invented
    world and every shuffled list had one pass only."""
    totals = {kind: [total(rows, p, use) for p in each] for kind, each in passes.items()}
    mean = {kind: math.fsum(own) / len(own) for kind, own in totals.items()}
    gain, shuffled = mean['new'] - mean['nation'], [x - mean['nation'] for x in totals['shuffled']]
    conditions = {'chance': gain > mark, 'names': gain > max(shuffled)}
    return {'battles': len(use), 'gain': gain, 'error': math.sqrt(sum(statistics.variance(totals[kind]) / len(totals[kind]) for kind in ('new', 'nation'))), 'mark': mark,
            'shuffled': shuffled, 'conditions': conditions, 'pass': all(conditions.values()), 'change': change(rows, chances['new'], chances['nation'], use)}


def size_of(gain, gains):
    """How a gain compares with those of the invented worlds in which v8 is right: how many of them gained more, and which sentence of `SIZE` applies."""
    more = sum(x > gain for x in gains)
    return {'more': more, 'lists': len(gains), 'size': 'smallest' if more == len(gains) else 'small' if more >= len(gains) - EDGE else 'large' if more <= EDGE else 'expected'}


def promise(answers, check):
    """Which sentence of `HOLDS` applies. As long as names do not pass on battles with a rated commander, it is the last one: in worlds in which commanders do
    not matter the interval alone excludes zero too often."""
    return waa.outcome(check) if answers['rated']['pass'] else 'unsure'


def calibration(rows, chances):
    """How often the favourite won, by the chance it was given."""
    groups = defaultdict(list)
    for r, p in zip(rows, chances):
        favourite = max(p, 1 - p)
        groups[min(9, int(favourite * 10))].append((favourite, r['y'] == (p >= 0.5)))
    return [{'from': k / 10, 'battles': len(own), 'expected': math.fsum(p for p, _ in own), 'won': sum(w for _, w in own)} for k, own in sorted(groups.items())]


def by_commander(rows, compared):
    """For every rated commander: his battles from then on, the wins an average commander should have had, and what was promised and came beyond them."""
    battles, out = {r['id']: r for r in rows}, {}
    for i, u, own, average in compared:
        entry = out.setdefault(u, {'unit': u, 'battles': 0, 'won': 0, 'expected': 0.0, 'average': 0.0})
        entry['battles'] += 1
        entry['won'] += waa.won(battles[i], u)
        entry['expected'] += own
        entry['average'] += average
    return sorted(out.values(), key=lambda e: (-e['battles'], e['unit']))


def listed(rows, chances):
    """The facts of every battle, with the chance that each model gave to the side that won."""
    return [{**{k: r[k] for k in ('id', 'year', 'place', 'nation_a', 'nation_b', 'personnel_a', 'personnel_b', 'y')}, 'commanders': [sp.team(r, s) for s in SIDES], 'earlier': known,
             'chance_of_winner': {kind: round(p[i] if r['y'] else 1 - p[i], 6) for kind, p in chances.items()}}
            for i, (r, known) in enumerate(zip(rows, earlier_battles(rows)))]


def earlier_tests(root, rows, old):
    """What commander names changed for the same battles in v8's own tests, in which one year or one decade was hidden and all others were known."""
    place, use, out = {r['id']: i for i, r in enumerate(read_json(root / v8.COHORT)['rows'])}, uses(rows), {}
    for scheme in v8.SCHEMES:
        new, simple = ([(first[i] + second[i]) / 2 for i in (place[r['id']] for r in rows)] for first, second in (old['halves'][kind][scheme] for kind in ('new', 'nation')))
        out[scheme] = {name: change(rows, new, simple, use[name]) for name in USES}
    return out


def analyse(rows, raw, simulation):
    """Everything that follows from the saved chances."""
    passes = {kind: [_numbers(line) for line in own] for kind, own in raw['passes'].items()}
    chances = {kind: [math.fsum(own) / len(own) for own in zip(*each)] for kind, each in passes.items() if kind != 'shuffled'}
    use, known = uses(rows), ['rated' if max(own) >= KNOWN else 'met' if max(own) else 'new' for own in earlier_battles(rows)]
    period = [next(name for name, last in PERIODS.items() if r['year'] <= last) for r in rows]

    def groups(labels, order):
        """The change from names, and each model's scores, in every group of battles."""
        own = {str(label): [i for i, x in enumerate(labels) if x == label] for label in order}
        return {label: {'change': change(rows, chances['new'], chances['nation'], chosen), 'scores': ft.scores(rows, chances, chosen)} for label, chosen in own.items() if chosen}

    answers = {name: answer(rows, passes, chances, use[name], simulation['outlook'][name]['mark']) for name in USES}
    return {
        'answers': answers,
        'size': size_of(answers['rated']['gain'], [w['rated']['gain'] for w in simulation['worlds']['like_v8']]),
        'scores': {name: ft.scores(rows, {**chances, 'equal': [0.5] * len(rows)}, use[name]) for name in USES},
        'by_known': groups(known, KNOWN_NAMES),
        'by_period': groups(period, PERIODS),
        'held_up': {'all': waa.held_up(rows, raw['compared']), 'without_napoleon': waa.held_up(rows, waa.without_napoleon(rows, raw['compared']))},
        'calibration': {kind: calibration(rows, chances[kind]) for kind in ('new', 'nation')},
        'commanders': by_commander(rows, raw['compared']),
        'battles': listed(rows, chances),
    }


# ---------- run and check ----------

def _settings():
    return {'worlds': WORLDS, 'passes': PASSES, 'steps': [WARM_UP, SETTLE, LEAST, EFFORT], 'known': KNOWN, 'periods': PERIODS}


def _inputs(root):
    simulation = read_json(root / SIMULATION)
    require(simulation['settings'] == _settings(), 'the simulation has other settings')
    require(simulation['input_sha256'] == {p: digest(root / p) for p in (v8.COHORT, v8.RUN)}, 'the simulation used other battles or ratings')
    return in_time(read_json(root / v8.COHORT)['rows']), read_json(root / v8.RUN), simulation


def _bindings(root):
    return {p: digest(root / p) for p in (DESIGN, SIMULATION, v8.COHORT, v8.RUN)}


def run_experiment(root):
    """The single run. It needs a clean commit of the design, code, tests and simulation."""
    root = Path(root)
    require(not (root / RUN).exists(), 'the single run already exists; preserve it')
    git = partial(subprocess.check_output, cwd=root, text=True)
    require(not git(['git', 'status', '--porcelain']), 'commit the design, code, tests and simulation first')
    revision = git(['git', 'rev-parse', 'HEAD']).strip()
    rows, old, simulation = _inputs(root)
    return assemble(root, revision, rows, old, simulation, make_passes(rows))


def assemble(root, revision, rows, old, simulation, raw):
    return {
        'kind': 'bodart-forward-test',
        'version': 1,
        'status': 'primary_verified_exploratory',
        'git_rev': revision,
        'input_sha256': _bindings(root),
        'settings': _settings(),
        'years': len(calendar(rows)),
        'names': {e['unit']: e['name'] for e in old['estimates']},
        'nation_names': old['nation_names'],
        'outlook': simulation['outlook'],
        'earlier_tests': earlier_tests(root, rows, old),
        **analyse(rows, raw, simulation),
        **raw,
    }


def check_starts(root, rows, run, simulation):
    """Repeat the first years of every pass with names, of one pass of each other kind, and of one invented world of each kind."""
    battles = calendar(rows)[FIRST_YEARS - 1][1]
    repeated = {kind: [real_pass((kind, n), rows, FIRST_YEARS) for n in range(count if kind == 'new' else 1)] for kind, count in PASSES.items()}
    for kind, own in repeated.items():
        for (again, _), saved in zip(own, run['passes'][kind]):
            require(len(again) == battles and bc.approx_equal(again, _numbers(saved)[:battles], TOLERANCE), 'the first years of a pass: ' + kind)
    compared = averaged(rows, [own for _, own in repeated['new']])
    require(bc.approx_equal(compared, run['compared'][:len(compared)], TOLERANCE), 'the first comparisons with average commanders')
    shared = _shared(root)
    for kind, own in simulation['worlds'].items():
        again = world_pass((f'{kind}/0', 'new'), shared, FIRST_YEARS)[0][:EARLY]
        require(bc.approx_equal(again, own[0]['early'][:len(again)], TOLERANCE), 'the first years of an invented world: ' + kind)


def verify(root):
    """Recompute every summary from the saved chances, repeat the first years of several passes, and compare the printed files."""
    root = Path(root)
    rows, old, simulation = _inputs(root)
    run = read_json(root / RUN)
    bc.verify_input_bindings(root, run['input_sha256'], _bindings(root), prefix='Bodart forward test')
    require({kind: len(own) for kind, own in simulation['worlds'].items()} == WORLDS, 'number of invented worlds')
    require(bc.approx_equal(outlook(simulation['worlds']), simulation['outlook'], TOLERANCE), 'what the invented worlds add up to')
    require({kind: len(own) for kind, own in run['passes'].items()} == PASSES, 'number of passes')
    again = assemble(root, run['git_rev'], rows, old, simulation, {k: run[k] for k in ('passes', 'compared')})
    require(bc.approx_equal(again, run, TOLERANCE), 'summaries differ')
    check_starts(root, rows, run, simulation)
    require((root / REPORT).read_text(encoding='utf-8') == render_report(complete(root, run)), 'report differs')
    require((root / CSV_OUT).read_text(encoding='utf-8') == render_csv(run), 'table differs')


# ---------- a closer look, worked out after the run ----------

def complete(root, run):
    """The run with what the report shows beside it. The saved run stays as it is."""
    return run | {'closer_look': closer_look(in_time(read_json(Path(root) / v8.COHORT)['rows']), run)}


def closer_look(rows, run):
    """On which battles with a rated commander the gain rests, and what came of ratings below average."""
    scores = {kind: [log_scores(rows, _numbers(line)) for line in run['passes'][kind]] for kind in ('new', 'nation', 'shuffled')}
    use, battles = uses(rows), {r['id']: r for r in rows}

    def part(chosen):
        sums = {kind: [math.fsum(own[i] for i in chosen) for own in each] for kind, each in scores.items()}
        without = math.fsum(sums['nation']) / len(sums['nation'])
        gain = math.fsum(sums['new']) / len(sums['new']) - without
        return {'battles': len(chosen), 'gain': gain, 'beaten': sum(x - without < gain for x in sums['shuffled'])}

    below = [(battles[i], u, own, average) for i, u, own, average in run['compared'] if own <= average]
    others = sorted({u for _, u, *_ in run['compared']} - {v7.NAPOLEON})
    return {
        'periods': {name: part([i for i in use['rated'] if start < rows[i]['year'] <= end]) for start, (name, end) in zip((0, *PERIODS.values()), PERIODS.items())},
        'before_1789': part([i for i in use['rated'] if rows[i]['year'] < 1789]),
        'with_napoleon': part([i for i in use['rated'] if v7.NAPOLEON in v8.everyone(rows[i])]),
        'one_more_left_out': {u: part([i for i in use['rated_without_napoleon'] if u not in v8.everyone(rows[i])]) for u in others},
        'below': {'cases': len(below), 'of': len(run['compared']), 'commanders': len({u for _, u, *_ in below}), 'won': sum(waa.won(r, u) for r, u, *_ in below), 'expected': math.fsum(own for *_, own, _ in below),
                  'average': math.fsum(average for *_, average in below), 'luck': math.sqrt(math.fsum(own * (1 - own) for *_, own, _ in below))},
    }


# ---------- report ----------

VERDICTS = {  # the first sentences of the report; the design fixes them all
    'rated': "**A commander's earlier battles help to predict his next ones, and not only in Napoleon's case.**",
    'napoleon': "**A commander's earlier battles help to predict his next ones.** Without Napoleon's battles this is not shown.",
    'indirect': "**This test does not show that a commander's earlier battles help to predict his next ones.** Commander names do improve the predictions of all battles together. That can come "
                'from knowing better which wins to credit to a nation.',
    'none': '**This test does not show that commander names help to predict a battle when only earlier years are known.**',
}
SIZE = {
    'expected': "The gain is about as large as expected if v8 is right: {more} of {lists} lists with winners invented by v8's rules gained more.",
    'small': "The gain is smaller than expected if v8 is right: {more} of {lists} lists with winners invented by v8's rules gained more.",
    'smallest': "The gain is smaller than for all {lists} lists with winners invented by v8's rules, so v8 probably makes too much of names.",
    'large': "The gain is larger than expected if v8 is right: {more} of {lists} lists with winners invented by v8's rules gained more.",
}
HOLDS = {
    'as_promised': 'Ratings from earlier years alone keep their promise in later battles.',
    'less': 'Ratings from earlier years alone are worth something in later battles, but less than they promise.',
    'more': 'Ratings from earlier years alone are worth even more in later battles than they promise.',
    'unsure': 'Whether ratings from earlier years alone keep their promise in later battles is not certain.',
}
MODEL_NAMES = {'equal': 'Equal chances', 'troops': 'Troop numbers only', 'nation': '+ nations', 'new': '**+ commanders: the whole model**'}
SET_NAMES = {'rated': 'with a rated commander', 'rated_without_napoleon': "the same without Napoleon's", 'all': 'all', 'all_without_napoleon': "all without Napoleon's"}
KNOWN_NAMES = {'rated': f'A commander with at least {KNOWN} earlier battles', 'met': 'Only commanders with one or two earlier battles', 'new': 'Nobody known yet'}
OFTEN = 10  # rated battles a commander needs to appear in the report


def verdict(run):
    """Which of the first sentences applies."""
    passed = {name: run['answers'][name]['pass'] for name in USES}
    return VERDICTS['rated' if passed['rated'] and passed['rated_without_napoleon'] else 'napoleon' if passed['rated'] else 'indirect' if passed['all'] else 'none']


def answer_lines(run):
    out = [f"| Battles | Number | Gain from names | Largest gain in {run['outlook']['worlds']['no_names']} worlds in which commanders do not matter | Largest gain with {PASSES['shuffled']} shuffled lists | Passes |",
           '|---|---:|---:|---:|---:|---|']
    for name, label in SET_NAMES.items():
        a = run['answers'][name]
        out.append(f"| {label} | {a['battles']} | **{a['gain']:+.1f}** | {run['outlook'][name]['empty'][2]:+.1f} | {max(a['shuffled']):+.1f} | {'**yes**' if a['pass'] else 'no'} |")
    return out


def score_lines(run):
    rated_ones, every = (run['scores'][name] for name in ('rated', 'all'))
    out = [f"| Model | Winners named, of {rated_ones['battles']} with a rated commander | Log loss | Brier | Winners named, of all {every['battles']} | Log loss | Brier |", '|---|---:|---:|---:|---:|---:|---:|']
    for m, label in MODEL_NAMES.items():
        cells = [cell for own in (rated_ones, every) for s in [own['models'][m]] for cell in (str(s['called_right']) if m != 'equal' else '—', f"`{s['battle_log_loss']:.4f}`", f"`{s['battle_brier']:.4f}`")]
        out.append(f'| {label} | ' + ' | '.join(cells) + ' |')
    return out


def group_lines(groups, names):
    out = ['| Battles | Number | Winners named without names | With names | Change from names, log loss per battle (95% interval) |', '|---|---:|---:|---:|---|']
    for key, label in names.items():
        if key in groups:
            s = groups[key]['scores']
            out.append(f"| {label} | {s['battles']} | {s['models']['nation']['called_right']} | {s['models']['new']['called_right']} | {v6._change(groups[key]['change'])} |")
    return out


def earlier_lines(run):
    """The same battles in this test and in v8's own ones."""
    out = ['| Battles | Number | Only earlier years known | All other years known (v8) | All other decades known (v8) |', '|---|---:|---|---|---|']
    for name, label in SET_NAMES.items():
        own = run['answers'][name]
        out.append(f"| {label} | {own['battles']} | " + ' | '.join(v6._change(c) for c in (own['change'], *(run['earlier_tests'][scheme][name] for scheme in ('year', 'decade')))) + ' |')
    return out


def held_up_lines(checks):
    out = ['| Battles | Number | Commanders | Promised | Came | Came for each promised (95% interval) |', '|---|---:|---:|---:|---:|---|']
    for name, label in (('all', 'all'), ('without_napoleon', "without Napoleon's")):
        c = checks[name]
        out.append(f"| {label} | {c['battles']} | {c['commanders']} | {c['promised']:.1f} | {c['came']:.1f} | {c['ratio']:.2f} ({c['interval_95'][0]:.2f} to {c['interval_95'][1]:.2f}) |")
    return out


def commander_lines(run):
    return ['| Commander | Battles once rated | Won | Expected with him | Expected with an average commander |', '|---|---:|---:|---:|---:|'] + [
        f"| {run['names'][e['unit']]} | {e['battles']} | {e['won']} | {e['expected']:.1f} | {e['average']:.1f} |" for e in run['commanders'] if e['battles'] >= OFTEN]


def calibration_lines(run):
    return ["| Favourite's chance | Battles | Favourites that should win | Favourites that won |", '|---|---:|---:|---:|'] + [
        f"| {e['from']:.0%} to {e['from'] + 0.1:.0%} | {e['battles']} | {e['expected']:.0f} | {e['won']} |" for e in run['calibration']['new']]


def sides(run, battle):
    """(the winning commanders, the losing ones), and the keys of the two sides."""
    names = [' & '.join(run['names'][u] for u in people) for people in battle['commanders']]
    return (names, SIDES) if battle['y'] else (names[::-1], SIDES[::-1])


def battle_lines(run, count=5):
    order = sorted(run['battles'], key=lambda b: (-math.log(b['chance_of_winner']['new'] / b['chance_of_winner']['nation']), b['id']))
    out = ['| Battle | Winner | Loser | Troops, winner : loser | Earlier battles known, winner : loser | Without names | With names |', '|---|---|---|---:|---:|---:|---:|']
    for b in order[:count] + order[-count:]:
        ((winner, loser), (w, l)), c, earlier = sides(run, b), b['chance_of_winner'], dict(zip(SIDES, b['earlier']))
        out.append(f"| {b['place']} ({b['year']}) | {winner} | {loser} | {b['personnel_' + w]:,} : {b['personnel_' + l]:,} | {earlier[w]} : {earlier[l]} | {c['nation']:.0%} | {c['new']:.0%} |")
    return out


def trial_lines(run):
    ahead = run['outlook']
    out = [f"| Battles | Commanders do not matter ({ahead['worlds']['no_names']} worlds): gain | v8 is right ({ahead['worlds']['like_v8']} worlds): gain | Above every world in which commanders do not matter | Shuffled lists that did worse than the real names |",
           '|---|---|---|---:|---:|']
    for name, label in SET_NAMES.items():
        a = ahead[name]
        out.append(f"| {label} | {_spread(a['empty'])} | {_spread(a['real'])} | {a['above']} of {ahead['worlds']['like_v8']} | {a['worse']} of {ahead['worlds']['like_v8']} |")
    return out


def closer_lines(run):
    """The part of the report that was worked out after the run."""
    look, answers = run['closer_look'], run['answers']
    early, one, below, lists = look['before_1789'], look['with_napoleon'], look['below'], PASSES['shuffled']
    unit, least = min(look['one_more_left_out'].items(), key=lambda x: x[1]['gain'])
    return [
        'This part was worked out after the run.',
        '',
        '**Mostly since 1789.** The battles with a rated commander by period:',
        '',
        '| Period | Number | Gain from names | Shuffled lists that did worse |',
        '|---|---:|---:|---:|',
        *(f"| {name} | {p['battles']} | {p['gain']:+.1f} | {p['beaten']} of {lists} |" for name, p in look['periods'].items()),
        '',
        f"In the {early['battles']} battles before 1789 the gain is only {early['gain']:+.1f}, and {lists - early['beaten']} of {lists} shuffled lists gained more. That is no evidence against names, because so few battles could not show "
        'much. But for commanders such as Turenne, Eugene of Savoy or Frederick the Great the test leaves the question open.',
        '',
        f"**Not one man's work, but Napoleon counts most.** He commanded in {one['battles']} of the {answers['rated']['battles']} battles, and they bring {one['gain']:+.1f} of the {answers['rated']['gain']:+.1f}. If one more commander is left out with him, whoever he is, the names still "
        f"gain more than all {lists} shuffled lists. The gain is then smallest without {run['names'][unit]} ({least['gain']:+.1f}).",
        '',
        f"**Ratings below average show nothing.** Earlier years put a commander below average in only {below['cases']} of {below['of']} cases, and mostly by little. If results had no influence on who fights again, it would be about half, as in the "
        f"invented worlds. So men with a poor record rarely got another battle, as the [check on hidden years](bodart-wins-above-average-v1.md#why-men-below-average-did-better-than-promised) had shown before. Those {below['cases']} cases should have brought {below['expected']:.1f} wins with these commanders and {below['average']:.1f} with average ones. They won "
        f"{below['won']}. Luck alone moves such a number by about {below['luck']:.0f}, so this may be chance. It is no evidence that a rating below average means anything.",
    ]


def _spread(own):
    return f'{own[1]:+.1f} ({own[0]:+.1f} to {own[2]:+.1f})'


def render_report(run):
    main, holds, ahead = run['answers']['rated'], run['held_up']['all'], run['outlook']
    models = run['scores']['rated']['models']
    lines = [
        '# Do commander names help when only earlier years are known?',
        '',
        f"{verdict(run)} {SIZE[run['size']['size']].format(**run['size'])}",
        '',
        f"The model went through {run['years']} years in order of time and predicted every battle from the winners of earlier years alone. In {main['battles']} of {run['scores']['all']['battles']} battles at least one "
        f"commander was rated: he had {KNOWN} or more battles in earlier years. There the model named {models['new']['called_right']} winners with commander names, {models['nation']['called_right']} with nations and troop "
        f"numbers only, and {models['troops']['called_right']} with troop numbers alone. Names change the log loss, a measure of how far the chances were from what happened, by {v6._change(main['change'])} per battle. "
        f"A minus sign is a gain. Nearly the whole gain comes from battles since 1789, and the {run['closer_look']['before_1789']['battles']} earlier ones are too few to tell "
        '([closer look](#a-closer-look), worked out after the run).',
        '',
        f"**{HOLDS[promise(run['answers'], holds)]}** A rating promises how many more wins a commander brings than an average one in his place, or how many fewer. In the same battles these differences should add up to "
        f"{holds['promised']:.0f} wins, and they came to {holds['came']:.0f}.",
        '',
        "The tests of [v8](bodart-ratings-v8.md) hid some years and used all others, later ones too. That gave the names a [hint](bodart-wins-above-average-v1.md#the-same-hint-in-v8s-tests): a commander "
        "who loses a battle is often not given another, so one known from later years had probably won. Here nothing later is known. The model is v8's, and it estimates everything from the past, "
        f'anew for each year. The [design](../{DESIGN}), with the rule and these sentences, was fixed before any real battle was predicted in this way. Primary-verified and exploratory.',
        '',
        '## The result',
        '',
        *answer_lines(run),
        '',
        "The gain is the difference in log score, added up over the battles. At +3 the real winners are 20 times as probable with names as without. Names pass if they gain more than chance and the model's form can "
        f"explain: more than in every one of {ahead['worlds']['no_names']} invented worlds in which commanders do not matter, and more than with each of {PASSES['shuffled']} lists in which the names were dealt out at random "
        'among the sides of the same nation in the same decade.',
        '',
        '## Where the gain comes from',
        '',
        *group_lines(run['by_known'], KNOWN_NAMES),
        '',
        'Where nobody is known yet, names can only help indirectly: the model knows which earlier wins to credit to a commander and which to his nation. Therefore the first line decides. '
        'Intervals come from resampling whole decades. All battles by period:',
        '',
        *group_lines(run['by_period'], {name: name for name in PERIODS}),
        '',
        '## How well each model predicted',
        '',
        *score_lines(run),
        '',
        'A winner counts as named if he had been given more than an even chance. For log loss and Brier score, lower is better.',
        '',
        "## Compared with v8's own tests",
        '',
        'The change from names in the same battles, in log loss per battle, with 95% intervals. A minus sign is a gain.',
        '',
        *earlier_lines(run),
        '',
        "v8's own tests also knew later years. That gives names the hint, but it also tells both models more about everyone. So the columns differ for both reasons.",
        '',
        '## Do ratings from earlier years hold?',
        '',
        "Every battle of a rated commander counts. Promised is his chance minus that of an average commander in his place. Came is his result, 1 or 0, minus the same chance of an "
        'average commander. If he is rated below average, both count the other way round. If the ratings are worth what they promise, one win comes for each one promised. If they are worth nothing, none does.',
        '',
        *held_up_lines(run['held_up']),
        '',
        'The first line, split by how a commander was rated, in wins more or fewer than with average commanders in the same places:',
        '',
        '| Rated by earlier years | Cases | Promised | Came |',
        '|---|---:|---:|---:|',
        *(f"| {k} average | {g['cases']} | {waa._wins(way * g['promised'])} | {waa._wins(way * g['came'])} |" for k, way in (('above', 1), ('below', -1)) for g in [holds['groups'][k]]),
        '',
        f'The commanders with at least {OFTEN} such battles:',
        '',
        *commander_lines(run),
        '',
        '## A closer look',
        '',
        *closer_lines(run),
        '',
        '## Are the chances right?',
        '',
        *calibration_lines(run),
        '',
        '## Where the names helped and hurt most',
        '',
        'The chance given to the side that won.',
        '',
        *battle_lines(run),
        '',
        f'All battles are in the [table](../{CSV_OUT}).',
        '',
        '## What the test could show',
        '',
        'The test was tried on invented winners before the design was fixed. The table gives the middle gain, with the lowest and highest.',
        '',
        *trial_lines(run),
        '',
        f"In worlds in which v8 is right, {ahead['ratio'][1]:.2f} wins came for each one promised ({ahead['ratio'][0]:.2f} to {ahead['ratio'][2]:.2f}). "
        f"The real gains are averages over {PASSES['new']} passes for each model. More passes would move the first one by about {main['error']:.1f}.",
        '',
        '## Limits',
        '',
        '- A name also stands for an army, a staff and the opponents a man met. The test shows whether names carry information, not why.',
        '- The form of the model was chosen with all battles in view. Only its numbers come from the past alone.',
        '- In the early years the model knows little. One that knows all other years can do better.',
        "- Battles of the same year are hidden together, because Bodart's dates have not all been checked. So the model does not use what happened a month earlier.",
        '- Bodart (1908) is the only source. He chose his battles knowing how they had ended. If he listed small victories of famous commanders more readily than their small defeats, that favours names here too.',
        '',
        '## Provenance',
        '',
        f'- Design: [`{DESIGN}`](../{DESIGN})',
        f'- Battles: [`{v8.COHORT}`](../{v8.COHORT}); names: [`{v8.RUN}`](../{v8.RUN})',
        f'- Invented worlds: [`{SIMULATION}`](../{SIMULATION})',
        f'- Every battle: [`{CSV_OUT}`](../{CSV_OUT}); full run, with the chances of every pass: [`{RUN}`](../{RUN})',
        f"- Base Git commit before the run: `{run['git_rev']}`",
        '',
    ]
    return '\n'.join(lines)


def render_csv(run):
    """Every battle in order of time, with the chance each model gave to the side that won."""
    out = io.StringIO()
    writer = csv.writer(out, lineterminator='\n')
    kinds = [k for k in MODEL_NAMES if k != 'equal']
    writer.writerow(['id', 'year', 'place', 'winner', 'loser', 'winner_nation', 'loser_nation', 'winner_troops', 'loser_troops', 'winner_earlier_battles', 'loser_earlier_battles',
                     *(f'chance_of_winner_{k}' for k in kinds)])
    for b in run['battles']:
        ((winner, loser), (w, l)), earlier = sides(run, b), dict(zip(SIDES, b['earlier']))
        writer.writerow([b['id'], b['year'], b['place'], winner, loser, *(run['nation_names'].get(b['nation_' + s], b['nation_' + s]) for s in (w, l)), b['personnel_' + w], b['personnel_' + l],
                         earlier[w], earlier[l], *(f"{b['chance_of_winner'][k]:.4f}" for k in kinds)])
    return out.getvalue()


def main(argv=None):
    return bc.run_experiment_cli(__doc__, prepare_fn=prepare_before_run, run_fn=run_experiment, render_md_fn=render_report, render_csv_fn=render_csv, verify_fn=verify,
                                 cohort_path=SIMULATION, run_path=RUN, report_path=REPORT, csv_path=CSV_OUT, complete_fn=complete, argv=argv)


if __name__ == '__main__':
    main()
