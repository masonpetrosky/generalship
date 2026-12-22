"""Should a nation's rating be allowed to change over time? v7's model, with nation ratings that may drift.

The design is docs/bodart-nation-drift-v1.md. `--prepare` plays the test through with invented winners, `--run`
makes the single fit to the real ones and repeats the shuffled-name tests, `--write` rewrites the report and table,
and the default action fits everything again (apart from most draws and shuffles) and compares it with the saved run.
"""

import csv
import io
import math
import random
import subprocess
from collections import defaultdict
from functools import partial
from itertools import combinations
from operator import mul
from pathlib import Path

from . import bodart_commander_robustness as rb
from . import bodart_common as bc
from . import bodart_ratings as v1
from . import bodart_ratings_v6 as v6
from . import bodart_ratings_v7 as v7
from .parallel import pmap
from .sources import digest, read_json

SIMULATION = 'data/bodart/nation-drift-v1/simulation.json'
DESIGN = 'docs/bodart-nation-drift-v1.md'
RUN = 'artifacts/bodart-nation-drift-v1.json'
REPORT = 'artifacts/bodart-nation-drift-v1.md'
CSV_OUT = 'artifacts/bodart-nation-drift-v1.csv'

SIDES = v6.SIDES
SCHEMES = tuple(rb.FOLD_KEY)  # leave out one decade, or one of 20 groups of years
HALF_LIFE = 200  # years after which half of the link between two ratings of one nation is left
OTHER_HALF_LIVES = (50, 100)
WAR = 'Russia against the Ottomans, 1877–78'  # the war whose results prompted this test
PRIOR_SD = {'force': v6.FORCE_SD, 'nation': v6.RATING['nation_sd'], 'commander': v6.RATING['theta_sd']}
LASTING = 0.75  # in the 'partly' worlds: the share of the variance between nations that never changes
BOLD = 2.0  # in the 'bold' worlds, with constant nations: how much more commanders differ than v7 assumes
WORLDS = {'constant': 999, 'bold': 99, 'drift_50': 99, 'drift_100': 99, 'drift_200': 99, 'partly_100': 99}  # draws of each
SIZED = 48  # the first draws of each world also try the other half-lives; this is how HALF_LIFE was chosen
FIT_TOLERANCE, QUICK_TOLERANCE, TOLERANCE = 1e-7, 1e-4, 1e-5
RECHECKED = 2  # draws and shuffles that every check repeats

require = partial(bc.require, prefix='Bodart nation drift')


def dot(a, b):
    return sum(map(mul, a, b))


# ---------- the model ----------

class Model:
    """v7's model of one battle list, with one rating per nation, or one per decade it fought in when they may drift.

    Each rating has v7's prior. With a half-life, two ratings of one nation are correlated, and the correlation halves
    with every `half_life` years between them. The unknowns are one list: troop numbers, nations, commanders.
    """

    def __init__(self, rows, half_life=None, commanders=True):
        def decade(r):
            return r['decade'] if half_life else None

        fought = defaultdict(set)
        for r in rows:
            for s in SIDES:
                fought[r['nation_' + s]].add(decade(r))
        self.place, self.precision, self.links = {}, [PRIOR_SD['force'] ** -2], []  # links: (i, j, the prior's entry for the pair)
        free = PRIOR_SD['nation'] ** -2
        for nation, decades in sorted(fought.items()):
            own, first = sorted(decades), len(self.precision)
            for d in own:
                self.place[nation, d] = len(self.precision)
                self.precision.append(free)
            for i, (d, e) in enumerate(zip(own, own[1:]), first):
                kept = 0.5 ** ((e - d) / half_life)
                tight = free / (1 - kept * kept)
                self.precision[i] += tight * kept * kept
                self.precision[i + 1] += tight - free
                self.links.append((i, i + 1, -tight * kept))
        for u in sorted({r[s] for r in rows for s in SIDES}) if commanders else ():
            self.place[u] = len(self.precision)
            self.precision.append(PRIOR_SD['commander'] ** -2)
        self.nobody = len(self.precision)  # always zero: stands in for commanders the model leaves out
        self.battles = [(r['x'], *(self.place[r['nation_' + s], decade(r)] for s in SIDES),
                         *(self.place.get(r[s], self.nobody) for s in SIDES)) for r in rows]
        self.order = self._order()

    def _order(self):
        """[(unknown, the later unknowns it is linked to)]: always eliminate the one with the fewest links left."""
        linked = [set() for _ in range(self.nobody + 1)]
        for group in [(0, *own) for _, *own in self.battles] + [(i, j) for i, j, _ in self.links]:
            for i in group:
                linked[i].update(group)
        waiting, order = {i: own - {i, self.nobody} for i, own in enumerate(linked[:-1])}, []
        while waiting:
            i = min(waiting, key=lambda k: (len(waiting[k]), k))
            own = waiting.pop(i)
            order.append((i, sorted(own)))
            for j in own:
                waiting[j] |= own
                waiting[j] -= {i, j}
        return order

    def prior(self, v):
        """The prior's precision matrix times v."""
        out = [*map(mul, self.precision, v), 0.0]
        for i, j, link in self.links:
            out[i] += link * v[j]
            out[j] += link * v[i]
        return out

    def log_odds(self, ratings, battles=None):
        force = ratings[0]
        return [force * x + ratings[na] - ratings[nb] + ratings[a] - ratings[b] for x, na, nb, a, b in battles or self.battles]

    def _state(self, ratings, battles, won):
        """(penalised loss, its gradient, the curvature each battle adds)"""
        slope = self.prior(ratings)
        total, force, weights = dot(slope, ratings) / 2, 0.0, []
        for (x, na, nb, a, b), y, z in zip(battles, won, self.log_odds(ratings, battles)):
            tail = math.exp(-abs(z))
            p = (1 if z > 0 else tail) / (1 + tail)
            total += math.log1p(tail) + max(z, 0.0) - y * z
            weights.append(p * (1 - p))
            d = p - y
            force += d * x
            slope[na] += d
            slope[nb] -= d
            slope[a] += d
            slope[b] -= d
        slope[0] += force
        slope[self.nobody] = 0.0
        return total, slope, weights

    def curvature(self, weights, battles):
        """The curvature at a point, factorised: [(unknown, pivot, [(later unknown, factor)])] in the order of elimination."""
        diagonal, rest = [*self.precision, 0.0], [defaultdict(float) for _ in range(self.nobody + 1)]
        pairs = list(self.links)
        for w, (x, *who) in zip(weights, battles):
            own = defaultdict(float)
            for i, size in zip((0, *who), (x, 1.0, -1.0, 1.0, -1.0)):
                own[i] += size
            for i, size in own.items():
                diagonal[i] += w * size * size
            pairs += [(i, j, w * u * v) for (i, u), (j, v) in combinations(own.items(), 2)]
        for i, j, link in pairs:
            rest[i][j] += link
            rest[j][i] += link
        out = []
        for i, later in self.order:
            links, pivot = [(j, rest[i][j]) for j in later], diagonal[i]
            for k, (j, link) in enumerate(links):
                share, own = link / pivot, rest[j]
                diagonal[j] -= share * link
                for other, size in links[k + 1:]:
                    own[other] -= share * size
                    rest[other][j] -= share * size
            out.append((i, pivot, [(j, link / pivot) for j, link in links]))
        return out

    def solve(self, curvature, target):
        """The step whose product with the curvature is `target`."""
        step = [*target[:self.nobody], 0.0]
        for i, _, links in curvature:
            for j, factor in links:
                step[j] -= factor * step[i]
        for i, pivot, links in reversed(curvature):
            step[i] = step[i] / pivot - sum(factor * step[j] for j, factor in links)
        return step

    def fit(self, won, kept=None, start=None, tol=FIT_TOLERANCE):
        """The most likely ratings, from all battles or only the `kept` ones."""
        battles = self.battles
        if kept is not None:
            battles, won = [battles[i] for i in kept], [won[i] for i in kept]
        ratings = start or [0.0] * (self.nobody + 1)
        total, slope, weights = self._state(ratings, battles, won)
        for _ in range(40):
            steepest = max(map(abs, slope))
            if steepest < tol:
                return ratings
            step, scale = self.solve(self.curvature(weights, battles), [-g for g in slope]), 1.0
            expected = dot(slope, step)
            while True:
                new = [r + scale * s for r, s in zip(ratings, step)]
                state = self._state(new, battles, won)
                if state[0] <= total + 1e-4 * scale * expected or max(map(abs, state[1])) < steepest:
                    break
                scale /= 2
                require(scale > 1e-8, 'no step lowers the loss')
            ratings, (total, slope, weights) = new, state
        raise ValueError('Bodart nation drift: the fit did not converge')

    def held_out(self, won, folds, start=None, tol=FIT_TOLERANCE):
        """The chance that side a wins each battle, from the battles of the other folds."""
        whole, chances = self.fit(won, start=start, tol=tol), [0.0] * len(won)
        for held in folds:
            gone = set(held)
            ratings = self.fit(won, [i for i in range(len(won)) if i not in gone], whole, tol)
            for i, z in zip(held, self.log_odds(ratings, [self.battles[i] for i in held])):
                chances[i] = bc.sigmoid(z)
        return chances


def folds_of(rows, scheme):
    return list(rb.folds_of(rows, scheme).values())


def loss(chances, won):
    return -sum(math.log(p if y else 1 - p) for p, y in zip(chances, won)) / len(won)


def changes_with_drift(rows, won, scheme, half_lives, tol):
    """How much the held-out loss changes when nation ratings may drift, for each half-life."""
    folds = folds_of(rows, scheme)
    still, *drift = (loss(Model(rows, h).held_out(won, folds, tol=tol), won) for h in (None, *half_lives))
    return [round(d - still, 7) for d in drift]


# ---------- the test played through with invented winners ----------

def blind(rows):
    """What the simulation may see of the battle list: no winners and no losses."""
    return [{k: r[k] for k in ('x', 'decade', 'year_group', 'a', 'b', 'nation_a', 'nation_b')} for r in rows]


def from_v7(model, saved):
    """v7's published ratings, in the order of a model without drift."""
    ratings = [0.0] * (model.nobody + 1)
    ratings[0] = saved['beta']
    for key, i in model.place.items():
        ratings[i] = saved['gamma'][key[0]] if isinstance(key, tuple) else saved['theta'][key]
    return ratings


def uncertain(model, ratings, rng):
    """The ratings plus an error drawn from their own uncertainty (the inverse curvature is its covariance)."""
    weights = [p * (1 - p) for p in map(bc.sigmoid, model.log_odds(ratings))]
    push = [math.sqrt(p) * rng.gauss(0, 1) for p in model.precision] + [0.0]
    for (x, na, nb, a, b), w in zip(model.battles, weights):
        e = math.sqrt(w) * rng.gauss(0, 1)
        for i, size in ((0, e * x), (na, e), (nb, -e), (a, e), (b, -e)):
            push[i] += size
    push[model.nobody] = 0.0
    return [r + d for r, d in zip(ratings, model.solve(model.curvature(weights, model.battles), push))]


def invented(model, half_life, force, rng, lasting=0.0):
    """Ratings drawn from the priors; a share `lasting` of the variance between nations never changes."""
    ratings, before, level, moving = [force] + [0.0] * model.nobody, (None, 0), 0.0, 0.0
    for key, i in model.place.items():
        if not isinstance(key, tuple):
            ratings[i] = rng.gauss(0, PRIOR_SD['commander'])
            continue
        if key[0] != before[0]:
            level, moving = rng.gauss(0, math.sqrt(lasting)), rng.gauss(0, 1)
        else:
            kept = 0.5 ** ((key[1] - before[1]) / half_life)
            moving = kept * moving + math.sqrt(1 - kept * kept) * rng.gauss(0, 1)
        ratings[i], before = PRIOR_SD['nation'] * (level + math.sqrt(1 - lasting) * moving), key
    return ratings


def _draw(task, shared):
    """The change in held-out loss under both schemes when the winners are drawn in an invented world, HALF_LIFE first."""
    (world, number), (rows, saved) = task, shared
    kind, _, years = world.partition('_')
    rng, model = random.Random(f'{rb.SEED}/nation-drift/{world}/{number}'), Model(rows, int(years) if years else None)
    if years:
        ratings = invented(model, int(years), saved['beta'], rng, LASTING if kind == 'partly' else 0.0)
    else:
        ratings = uncertain(model, from_v7(model, saved), rng)
    if kind == 'bold':
        for key, i in model.place.items():
            if isinstance(key, str):
                ratings[i] = rng.gauss(0, BOLD * PRIOR_SD['commander'])
    won = [int(rng.random() < bc.sigmoid(z)) for z in model.log_odds(ratings)]
    half_lives = (HALF_LIFE, *OTHER_HALF_LIVES) if number < SIZED else (HALF_LIFE,)
    return {s: changes_with_drift(rows, won, s, half_lives, QUICK_TOLERANCE) for s in SCHEMES}


def judge(real, constant):
    """Drift passes if it lowers the loss, and by more than in 95% of the invented worlds with constant nations."""
    beaten = sum(c > real for c in constant) / len(constant)
    return {'draws': len(constant), 'change': real, 'constant_mean': math.fsum(constant) / len(constant), 'beaten': beaten,
            'pass': beaten >= rb.PASS_MARK and real < 0}


def pass_rates(changes):
    """How often each invented world passes, under each scheme and under both."""
    out = {}
    for world, own in changes.items():
        passed = {s: [judge(c, changes['constant'][s])['pass'] for c in own[s]] for s in SCHEMES}
        draws = len(passed[SCHEMES[0]])
        out[world] = {**{s: sum(p) / draws for s, p in passed.items()}, 'both': sum(map(all, zip(*passed.values()))) / draws}
    return out


def prepare(root):
    root = Path(root)
    tasks = [(world, i) for world, draws in WORLDS.items() for i in range(draws)]
    shared = blind(read_json(root / v7.COHORT)['rows']), read_json(root / v7.RUN)['model']
    drawn = dict(zip(tasks, pmap(_draw, tasks, shared)))
    changes = {world: {s: [drawn[world, i][s][0] for i in range(draws)] for s in SCHEMES} for world, draws in WORLDS.items()}
    sizing = {world: {s: {str(h): round(math.fsum(drawn[world, i][s][k] for i in range(SIZED)) / SIZED, 7)
                          for k, h in enumerate((HALF_LIFE, *OTHER_HALF_LIVES))} for s in SCHEMES} for world in WORLDS}
    return {'kind': 'bodart-nation-drift-simulation', 'version': 1, 'half_life': HALF_LIFE, 'battles': len(shared[0]), 'draws': WORLDS,
            'input_sha256': {p: digest(root / p) for p in (v7.COHORT, v7.RUN)}, 'pass_rates': pass_rates(changes),
            'mean_change_by_half_life': {'draws': SIZED, **sizing}, 'changes': changes}


def prepare_before_fit(root):
    require(not (Path(root) / RUN).exists(), 'the single run exists, so its simulation is fixed')
    return prepare(root)


# ---------- the real winners ----------

def in_the_war(row):
    return row['year'] in (1877, 1878) and {row['nation_a'], row['nation_b']} == {'ottoman', 'russia'}


def winners(rows):
    return [r['y'] for r in rows]


def chances(rows, half_life: int | None = HALF_LIFE, commanders=True):
    """{left-out periods: the chance that side a wins each battle}"""
    model = Model(rows, half_life, commanders)
    return {s: model.held_out(winners(rows), folds_of(rows, s)) for s in SCHEMES}


def by_war(rows, new, old):
    """The summed change in log loss for each two nations in each decade, largest gain first."""
    totals = defaultdict(lambda: [0, 0.0])
    for r, n, o in zip(rows, new, old):
        own = totals[(r['decade'], *sorted((r['nation_a'], r['nation_b'])))]
        own[0] += 1
        own[1] += math.log(o / n if r['y'] else (1 - o) / (1 - n))
    return [{'decade': d, 'nations': [a, b], 'battles': n, 'change': c}
            for (d, a, b), (n, c) in sorted(totals.items(), key=lambda t: (t[1][1], t[0]))]


def intervals(model, ratings):
    """95% interval of each rating, from the curvature at the fit, as in v6 and v7."""
    weights = [p * (1 - p) for p in map(bc.sigmoid, model.log_odds(ratings))]
    curvature, out = model.curvature(weights, model.battles), []
    for i, rating in enumerate(ratings[:model.nobody]):
        width = v1.Z95 * math.sqrt(model.solve(curvature, [float(j == i) for j in range(model.nobody)])[i])
        out.append([rating - width, rating + width])
    return out


def ratings_with_drift(rows, published):
    """The fit to all battles: every nation's rating by decade, and every ranked commander beside v7's estimate."""
    model = Model(rows, HALF_LIFE)
    ratings = model.fit(winners(rows))
    ranges, fought = intervals(model, ratings), defaultdict(list)
    for r in rows:
        for s in SIDES:
            fought[r['nation_' + s], r['decade']].append(r['y'] if s == 'a' else 1 - r['y'])
    nations = [{'nation': key[0], 'decade': key[1], 'battles': len(fought[key]), 'wins': sum(fought[key]), 'rating': ratings[i],
                'interval_95': ranges[i]} for key, i in model.place.items() if isinstance(key, tuple)]
    ranks = {e['unit']: e for e in v6.estimates(rows, {'theta': {u: ratings[i] for u, i in model.place.items() if isinstance(u, str)}})}
    commanders = [{**{k: e[k] for k in ('unit', 'name', 'network', 'battles', 'wins', 'nations')}, 'v7': {k: e[k] for k in ('rank', 'theta')},
                   'rank': ranks[e['unit']]['rank'], 'theta': ranks[e['unit']]['theta'],
                   'interval_95': ranges[model.place[e['unit']]]}
                  for e in published['estimates'] if e['rank'] is not None]
    return {'beta': ratings[0], 'nations': nations, 'commanders': commanders}


def analyse(rows, published):
    """Everything computed from the real winners except the shuffled names."""
    still = published['held_out']
    held_out = {'drift_nation': chances(rows, commanders=False), 'drift': chances(rows)}
    again = chances(rows, None)
    require(bc.approx_equal(again, {s: still[s]['tight'] for s in SCHEMES}, TOLERANCE), 'without drift, the model is not v7')
    old = {s: {'force': still[s]['force'], 'nation': still[s]['nation'], 'v7': still[s]['tight']} for s in SCHEMES}
    everything = {s: {**old[s], **{m: p[s] for m, p in held_out.items()}} for s in SCHEMES}
    peaceful = [r for r in rows if not in_the_war(r)]
    without = {h: chances(peaceful, h) for h in (HALF_LIFE, None)}
    return {
        'held_out': {s: {m: p[s] for m, p in held_out.items()} for s in SCHEMES},
        'scores': {s: {m: v6.score(rows, p) for m, p in everything[s].items()} for s in SCHEMES},
        'drift_change': {s: rb.contrast(rows, everything[s]['drift'], everything[s]['v7']) for s in SCHEMES},
        'commander_change': {s: rb.contrast(rows, everything[s]['drift'], everything[s]['drift_nation']) for s in SCHEMES},
        'by_war': {s: by_war(rows, everything[s]['drift'], everything[s]['v7']) for s in SCHEMES},
        'without_war': {s: rb.contrast(peaceful, without[HALF_LIFE][s], without[None][s]) for s in SCHEMES},
        'other_half_lives': {str(h): {s: rb.contrast(rows, other[s], everything[s]['v7']) for s in SCHEMES}
                             for h in OTHER_HALF_LIVES for other in [chances(rows, h)]},
        **ratings_with_drift(rows, published),
    }


def _shuffled(task, rows):
    """Held-out loss with drifting nations and v7's shuffle number `number` of the commander names."""
    scheme, number = task
    shuffled = rb.shuffle_names(rows, 'decade', '/'.join(map(str, (rb.SEED, *v6.SHUFFLE_TESTS[scheme], number))))
    return loss(Model(shuffled, HALF_LIFE).held_out(winners(rows), folds_of(rows, scheme), tol=QUICK_TOLERANCE), winners(rows))


def commander_gain(rows, scheme):
    """(held-out loss with drifting nations only, the change when the real commanders are added)"""
    nation, both = (loss(Model(rows, HALF_LIFE, c).held_out(winners(rows), folds_of(rows, scheme)), winners(rows)) for c in (False, True))
    return nation, both - nation


def name_tests(rows, shuffles=v6.SHUFFLES):
    """v7's two shuffled-name tests, with drifting nations. `rows` are the battles without Napoleon."""
    losses, out = pmap(_shuffled, [(s, i) for s in SCHEMES for i in range(shuffles)], rows), {}
    for n, scheme in enumerate(SCHEMES):
        nation, real = commander_gain(rows, scheme)
        shuffled = [x - nation for x in losses[n * shuffles:(n + 1) * shuffles]]
        out[scheme] = {'battles': len(rows), 'real': real, 'shuffled': shuffled,
                       'result': v6.shuffle_result(v6.SHUFFLE_TESTS[scheme], rows, real, shuffled)}
    return out


def verdict(tests, without_war):
    """The rule fixed in the design."""
    passed = [tests[s]['pass'] for s in SCHEMES]
    if all(passed) and all(without_war[s]['battle']['change'] < 0 for s in SCHEMES):
        return 'supported'
    return 'mixed' if any(passed) else 'not_supported'


def judged(analysis, simulation):
    tests = {s: judge(analysis['drift_change'][s]['battle']['change'], simulation['changes']['constant'][s]) for s in SCHEMES}
    return {'tests': tests, 'verdict': verdict(tests, analysis['without_war'])}


# ---------- run and check ----------

def _inputs(root):
    simulation = read_json(root / SIMULATION)
    require((simulation['half_life'], simulation['draws']) == (HALF_LIFE, WORLDS), 'the simulation has other settings')
    require(simulation['input_sha256'] == {p: digest(root / p) for p in (v7.COHORT, v7.RUN)}, 'the simulation used other battles or ratings')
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
    names = name_tests(v6.without_napoleon(rows, v7.NAPOLEON))
    analysis = analyse(rows, published)
    return {
        'kind': 'bodart-nation-drift-run',
        'version': 1,
        'status': 'primary_verified_exploratory',
        'git_rev': git(['git', 'rev-parse', 'HEAD']).strip(),
        'input_sha256': _bindings(root),
        'priors_sd': PRIOR_SD,
        'half_life': HALF_LIFE,
        'battles': len(rows),
        'war_battles': sum(map(in_the_war, rows)),
        'nation_names': published['nation_names'],
        'v7_nations': published['model']['gamma'],
        **judged(analysis, simulation),
        'pass_rates': simulation['pass_rates'],
        **analysis,
        'name_tests': names,
        'standing': v6.standing(names),
    }


def check_draws(rows, published, simulation):
    """Repeat the first draws with constant nations and recompute the pass rates."""
    shared, constant = (blind(rows), published['model']), simulation['changes']['constant']
    for i in range(SIZED, SIZED + RECHECKED):
        require(bc.approx_equal(_draw(('constant', i), shared), {s: [constant[s][i]] for s in SCHEMES}, TOLERANCE), 'simulated draws')
    require({w: len(own[s]) for w, own in simulation['changes'].items() for s in SCHEMES} == WORLDS, 'number of draws')
    require(pass_rates(simulation['changes']) == simulation['pass_rates'], 'simulated pass rates')


def check_names(rows, run):
    for scheme, saved in run['name_tests'].items():
        nation, real = commander_gain(rows, scheme)
        again = [_shuffled((scheme, i), rows) - nation for i in range(RECHECKED)]
        require(len(saved['shuffled']) == v6.SHUFFLES
                and bc.approx_equal([real, *again], [saved['real'], *saved['shuffled'][:RECHECKED]], TOLERANCE), 'shuffled names: ' + scheme)
        require(bc.approx_equal(v6.shuffle_result(v6.SHUFFLE_TESTS[scheme], rows, saved['real'], saved['shuffled']), saved['result']),
                'shuffled-name summary: ' + scheme)
    require(run['standing'] == v6.standing(run['name_tests']), 'standing')


def verify(root):
    """Fit everything again, repeat a few draws and shuffles, and compare with the saved run and its printed files."""
    root = Path(root)
    rows, published, simulation = _inputs(root)
    run = read_json(root / RUN)
    bc.verify_input_bindings(root, run['input_sha256'], _bindings(root), prefix='Bodart nation drift')
    analysis = analyse(rows, published)
    analysis |= judged(analysis, simulation)
    require(bc.approx_equal(analysis, {k: run[k] for k in analysis}, TOLERANCE), 'fits, scores or tests differ')
    require(run['pass_rates'] == simulation['pass_rates'], 'simulated pass rates in the run')
    check_draws(rows, published, simulation)
    check_names(v6.without_napoleon(rows, v7.NAPOLEON), run)
    require((root / REPORT).read_text(encoding='utf-8') == render_report(run), 'report differs')
    require((root / CSV_OUT).read_text(encoding='utf-8') == render_csv(run), 'table differs')


# ---------- report ----------

VERDICT = {
    'supported': "**Supported: a nation's rating should be allowed to change over time.** A model that lets it drift predicts other decades and "
                 'other years better than v7, by more than chance would explain, and still does without the war that prompted this test. '
                 'The next version of the ratings should use it.',
    'mixed': "**Mixed: no clear case for letting a nation's rating drift over time.**",
    'not_supported': "**Not supported: letting a nation's rating change over time does not predict better.** Drift fails the test fixed in "
                     'advance, both for other decades and for other years, so one rating per nation stays.',
}
# Worked out from the saved run and simulation after the fit. A test repeats every number.
WHY_THEY_DIFFER = (
    'Drift gains where the model can still see the rest of the war. In 703 battles the same two nations also met in other years of that decade. '
    'Predicting these from other years, drift lowers log loss by `0.0273` per battle. In the other 185 battles it raises it by `0.0211`. Two wars '
    'supply 70% of the total gain for other years: France against Prussia in 1870–71 (`-6.37` over 32 battles) and Russia against the Ottomans in 1877–78 '
    '(`-4.39` over 23).',
    '',
    'The invented worlds almost never look like this. A gain at least this large for other years, with none for other decades, came up in 1 of 1,494 '
    'draws. So one rating per nation does not describe these results well, and neither does a slow drift. It is more likely that the strength of '
    "a nation's army changes from war to war. That needs a test of its own. (This section was worked out after the run.)",
)
NAMES_STANDING = {
    'other_years_only': 'With drifting nations, the names help when predicting other years but are not shown to help across decades.',
    'unsettled_across_decades': 'With drifting nations, the names still pass both tests, as in v7.',
    'unsupported': 'With drifting nations, the names are no longer shown to help, even when predicting other years.',
}
MODEL_NAMES = {'force': 'Troop numbers only', 'nation': '+ one rating per nation', 'v7': '+ one rating per nation, and commander (v7)',
               'drift_nation': '+ drifting nation ratings', 'drift': '**+ drifting nation ratings, and commander**'}
SHOWN_NATIONS = 30  # battles a nation needs to appear in the report; the table has them all


def in_network(run, network=1):
    return sorted((e for e in run['commanders'] if e['network'] == network), key=lambda e: (e['rank'], e['unit']))


def agreement(run):
    """(commanders, rank correlation with v7) in the largest network."""
    order = in_network(run)
    place = {e['unit']: i for i, e in enumerate(sorted(order, key=lambda e: (e['v7']['rank'], e['unit'])))}
    n = len(order)
    return n, 1 - 6 * sum((i - place[e['unit']]) ** 2 for i, e in enumerate(order)) / (n * (n * n - 1))


def nation_lines(run):
    """For each much-fought nation: v7's one rating, and its lowest and highest decade with drift."""
    names, fought, old = run['nation_names'], defaultdict(list), run['v7_nations']
    for n in run['nations']:
        fought[n['nation']].append(n)
    shown = sorted((-sum(n['battles'] for n in own), nation) for nation, own in fought.items())
    out = ['| Nation | Battles | One rating (v7) | Lowest with drift | Highest with drift |', '|---|---:|---:|---|---|']
    for battles, nation in shown:
        if -battles >= SHOWN_NATIONS:
            low, high = (f(fought[nation], key=lambda n: n['rating']) for f in (min, max))
            ends = (f"`{n['rating']:+.2f}` ({n['decade']}s: won {n['wins']} of {n['battles']})" for n in (low, high))
            out.append(f"| {names[nation]} | {-battles} | `{old[nation]:+.2f}` | {' | '.join(ends)} |")
    return out


def war_lines(run, count=5):
    """The nations and decades that gain and lose most from drift, when predicted from other decades."""
    names, wars = run['nation_names'], run['by_war']['decade']
    return ['| Decade | Nations | Battles | Change in log loss, summed |', '|---|---|---:|---:|'] + [
        f"| {w['decade']}s | {' – '.join(names[n] for n in w['nations'])} | {w['battles']} | `{w['change']:+.2f}` |" for w in wars[:count] + wars[-count:]]


def moved_lines(run, count=10):
    order = sorted(run['commanders'], key=lambda e: (-abs(e['theta'] - e['v7']['theta']), e['unit']))
    return ['| Commander | Nation | Won–lost | Estimate in v7 | With drift |', '|---|---|:---:|---:|---:|'] + [
        f"| {e['name']} | {v6._nations(e, run['nation_names'])} | {v6._record(e)} | `{e['v7']['theta']:+.2f}` | `{e['theta']:+.2f}` |"
        for e in order[:count]]


def _worlds(run):
    """What the simulations made before the fit say about the test."""
    r = {w: f"{x['both']:.0%}" for w, x in run['pass_rates'].items()}
    return (f"The same simulations show how strong the test is. If nations did drift, both parts would pass in {r['drift_50']} of invented worlds "
            f"with a half-life of 50 years, {r['drift_100']} with 100 and {r['drift_200']} with 200. If only a quarter of the differences between "
            f"nations drifted (half-life 100), it would be {r['partly_100']}. If nations never changed, it would be {r['constant']}, and {r['bold']} if "
            f"commanders also differed {BOLD:g} times as much as v7 assumes.")


def verdict_line(run):
    """The verdict, and for a mixed one what passed and what did not."""
    if run['verdict'] != 'mixed':
        return VERDICT[run['verdict']]
    passed = [scheme for scheme in SCHEMES if run['tests'][scheme]['pass']]
    other = [scheme for scheme in SCHEMES if scheme not in passed]
    why = (f'Drift helps to predict other {passed[0]}s, by more than chance would explain, but not other {other[0]}s.' if other else
           'Drift helps to predict other decades and other years, but not without the war that prompted this test.')
    return f"{VERDICT['mixed']} {why} By the rule fixed in advance, one rating per nation stays."


def render_report(run):
    s, order, war = run['scores'], in_network(run), run['without_war']
    n, rho = agreement(run)
    clear = [e['name'] for e in run['commanders'] if e['interval_95'][0] > 0 or e['interval_95'][1] < 0]
    lines = [
        "# May a nation's rating change over time?",
        '',
        verdict_line(run),
        '',
        f"v7 gives each nation one rating for three centuries. Here the rating may drift from decade to decade, and nothing else changes: the same "
        f"{run['battles']} battles, the same model, the same priors. Two ratings of one nation are linked, and the link halves with every "
        f"{run['half_life']} years between them. The [design](../{DESIGN}) was pushed before the model was fitted to any real winner. "
        'Primary-verified and exploratory. [v7](bodart-ratings-v7.md) stays the current ratings; this page does not change them.',
        '',
        '## Does drift predict better?',
        '',
        'Each battle is predicted by a model that never saw its decade, or its year. Lower is better; equal odds score `0.6931`.',
        '',
        '| Predicted from | Model | Log loss | Brier | Log loss, decades equal | Brier, decades equal |',
        '|---|---|---:|---:|---:|---:|',
        *(v6._score_row(f'other {scheme}s | {name}', s[scheme][m]) for scheme in SCHEMES for m, name in MODEL_NAMES.items()),
        '',
        *(f"- **Other {scheme}s:** drift changes v7's log loss by {v6._change(c['battle'])} per battle, and by {v6._change(c['decade'])} with decades "
          'weighted equally.' for scheme, c in run['drift_change'].items()),
        '',
        'Brackets are 95% intervals from resampling whole decades.',
        '',
        '### Is that more than chance?',
        '',
        f"The rule was fixed in advance. We invented {run['tests']['decade']['draws']} worlds in which v7 is right and nations never change, and made "
        f"the same comparison in each. Drift passes if it lowers the loss, and by more than in {rb.PASS_MARK:.0%} of those worlds.",
        '',
        '| Predicted from | Change, real battles | Average change, constant nations | Worlds beaten | Result |',
        '|---|---:|---:|---:|---|',
        *(f"| other {scheme}s | `{t['change']:+.4f}` | `{t['constant_mean']:+.4f}` | {round(t['beaten'] * t['draws'])} of {t['draws']} "
          f"| {'pass' if t['pass'] else 'not shown'} |" for scheme, t in run['tests'].items()),
        '',
        _worlds(run),
        '',
        '### Without the war that prompted the test',
        '',
        f"The idea came from one war, {WAR}, in which v7 did badly. Without its {run['war_battles']} battles, drift changes log loss by "
        f"{v6._change(war['decade']['battle'])} per battle for other decades and {v6._change(war['year']['battle'])} for other years.",
        '',
        '### Where the difference comes from',
        '',
        f"The five largest gains and the five largest losses, predicting from other decades. Over all battles the changes sum to "
        f"`{sum(w['change'] for w in run['by_war']['decade']):+.2f}`.",
        '',
        *war_lines(run),
        '',
        '### Why the two answers differ',
        '',
        *WHY_THEY_DIFFER,
        '',
        '### Faster drift',
        '',
        'These were computed for comparison and decide nothing.',
        '',
        '| Half-life of the link | Change, other decades | Change, other years |',
        '|---|---|---|',
        *(f"| {h} years | {v6._change(c['decade']['battle'])} | {v6._change(c['year']['battle'])} |" for h, c in run['other_half_lives'].items()),
        '',
        "## How the nations' ratings move",
        '',
        f'Nations with at least {SHOWN_NATIONS} battles. Zero is an average nation. A rating also takes in what the nation\'s commanders did, because '
        f'the two cannot be fully separated. Every nation and decade, with intervals, is in the [table](../{CSV_OUT}).',
        '',
        *nation_lines(run),
        '',
        '## What it would do to the commanders',
        '',
        f'A preview, not a new ranking. With drift, a commander is judged against his nation in his own time. In the largest network ({n} ranked '
        f"commanders) the rank correlation with v7 is `{rho:.2f}`. "
        + (f"Only {' and '.join(clear)} {'has' if len(clear) == 1 else 'have'} an interval that excludes zero." if clear else 'No interval excludes zero.'),
        '',
        '| Rank with drift | Commander | Nation | Won–lost | Estimate with drift (95% interval) | Estimate in v7 | v7 rank |',
        '|---:|---|---|:---:|---|---:|---:|',
        *(f"| {e['rank']} | {e['name']} | {v6._nations(e, run['nation_names'])} | {v6._record(e)} | {v6._estimate(e)} | `{e['v7']['theta']:+.2f}` "
          f"| {e['v7']['rank']} |" for e in order[:15]),
        '',
        'The estimates that change most, in any network:',
        '',
        *moved_lines(run),
        '',
        '### Do commander names still beat shuffled ones?',
        '',
        f"v7's two tests, repeated with drifting nations on the {run['name_tests']['year']['battles']} battles without Napoleon.",
        '',
        *v6.shuffle_lines({'shuffle_tests': {scheme: run['name_tests'][scheme] for scheme in ('year', 'decade')}}),
        '',
        NAMES_STANDING[run['standing']],
        '',
        '## Limits',
        '',
        '- The speed of drift is an assumption, chosen by simulation. It was not estimated from the results.',
        '- These are the battles v7 was fitted to, so this is a test of the model on known data, not on new battles.',
        '- A decade is the smallest step. A change inside a decade, such as a reform between two wars, is blurred.',
        '- Some labels cover several states or change their meaning, such as "Austria / Empire" and "Prussia / Germany".',
        '- Bodart (1908) is the only source, and he lists only battles he judged important.',
        '',
        '## Provenance',
        '',
        f'- Design: [`{DESIGN}`](../{DESIGN})',
        f'- Simulation made before the fit: [`{SIMULATION}`](../{SIMULATION})',
        f'- Battle list and ratings compared: [`{v7.COHORT}`](../{v7.COHORT}), [`{v7.RUN}`](../{v7.RUN})',
        f"- All nations by decade: [`{CSV_OUT}`](../{CSV_OUT}); full run, with every ranked commander: [`{RUN}`](../{RUN})",
        f"- Base Git commit before the fit: `{run['git_rev']}`",
        '',
    ]
    return '\n'.join(lines)


def render_csv(run):
    """Every nation's rating in every decade it fought."""
    out = io.StringIO()
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(['nation', 'decade', 'battles', 'wins', 'rating', 'low_95', 'high_95'])
    for n in run['nations']:
        writer.writerow([run['nation_names'].get(n['nation'], n['nation']), n['decade'], n['battles'], n['wins'],
                         f"{n['rating']:.4f}", *(f'{x:.4f}' for x in n['interval_95'])])
    return out.getvalue()


def main(argv=None):
    return bc.run_experiment_cli(
        __doc__, prepare_fn=prepare_before_fit, run_fn=run_experiment, render_md_fn=render_report, render_csv_fn=render_csv,
        verify_fn=verify, cohort_path=SIMULATION, run_path=RUN, report_path=REPORT, csv_path=CSV_OUT, argv=argv)


if __name__ == '__main__':
    main()
