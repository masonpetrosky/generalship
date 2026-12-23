"""Bodart ratings v8: every usable land battle of the book, and the model that passed the test on unseen battles.

The design is docs/bodart-ratings-v8.md. `--prepare` builds the battle list, `--run` makes the single fit, `--write`
rewrites the report and table, and the default action recomputes every summary from the saved chains and repeats the
start of several chains.
"""

import csv
import io
import math
import random
import subprocess
from collections import Counter, defaultdict
from functools import partial
from itertools import pairwise
from pathlib import Path

from . import bodart_commander_robustness as rb
from . import bodart_common as bc
from . import bodart_final_test as ft
from . import bodart_graded as graded
from . import bodart_joint_commands as jc
from . import bodart_last_pages as lp
from . import bodart_nation_drift as nd
from . import bodart_ratings as v1
from . import bodart_ratings_v6 as v6
from . import bodart_ratings_v7 as v7
from . import bodart_spreads as sp
from . import bodart_tyw as tyw
from .parallel import pmap
from .sources import digest, read_csv, read_json

NAMES = 'data/bodart/ratings-v8/names.json'
COHORT = 'data/bodart/ratings-v8/cohort.json'
DESIGN = 'docs/bodart-ratings-v8.md'
RUN = 'artifacts/bodart-ratings-v8.json'
REPORT = 'artifacts/bodart-ratings-v8.md'
CSV_OUT = 'artifacts/bodart-ratings-v8.csv'

SIDES, SCHEMES, MIN_BATTLES = v6.SIDES, nd.SCHEMES, v6.MIN_BATTLES
FITS = {  # every fit to a whole list: (chains, (steps, dropped at the start), the spreads it holds fixed)
    'main': (8, (3000, 500), {}),
    'without_nation': (4, (2400, 400), dict.fromkeys(('nation', 'period'), ft.NONE)),
    'one_commander': (4, (2400, 400), {}),
    'without_napoleon': (4, (2400, 400), {}),
    'v7_model': (4, (1200, 200), ft.MODELS['v7']),
}
HELD_OUT = {'new': (1000, 200), 'nation': (1000, 200), 'v7': (500, 50), 'troops': (500, 50)}  # the test's models, one chain for each fold
SIMPLER = {'commanders': 'nation', 'against_v7': 'v7', 'whole': 'troops'}  # what the new model is compared with
THIN = 20  # every how many steps the numbers and ratings are saved
EARLY = 20  # every chain also saves its numbers after this many steps, so that a check can repeat its start
AGREE = 1.05  # chains whose ratio of Gelman and Rubin is above this do not agree well enough
IN_BOOK = {'missing_personnel', 'missing_commander', 'undecided'}  # reasons for leaving a battle out that no further reading can remove
TOP = 30  # commanders shown in the report's main table
TOLERANCE = 1e-6

require = partial(bc.require, prefix='Bodart v8')


# ---------- the battle list (no fitting) ----------

def everyone(row):
    """All commanders of a battle, side a first."""
    return [*sp.team(row, 'a'), *sp.team(row, 'b')]


def in_list(kind, row):
    """Whether one of the fits uses this battle. Two of them leave some out."""
    return {'one_commander': len(everyone(row)) == 2, 'without_napoleon': v7.NAPOLEON not in everyone(row)}.get(kind, True)


def networks(rows):
    """{commander: the number of his network}. Everyone in one battle is linked, whether he fought against the others or beside them."""
    return v1.components([{'a': u, 'b': v} for r in rows for u, v in pairwise(everyone(r))])


def records(rows):
    """{commander: his battles in order: (year, battle id, 1 if won, nation, the name printed for his side, whether he led it alone)}."""
    out = defaultdict(list)
    for r in rows:
        for s in SIDES:
            for u in sp.team(r, s):
                out[u].append((r['year'], r['id'], r['y'] if s == 'a' else 1 - r['y'], r['nation_' + s], r[s + '_raw'], sp.team(r, s) == [u]))
    return {u: sorted(own) for u, own in sorted(out.items())}


def ranked(rows):
    return [u for u, n in sorted(Counter(u for r in rows for u in everyone(r)).items()) if n >= MIN_BATTLES]


def summary_of(rows):
    network, own = Counter(networks(rows).values()), v6.summary_of(rows, v7.NAPOLEON)
    return {**own, 'commanders': sum(network.values()), 'ranked_commanders': len(ranked(rows)), 'networks': len(network),
            'largest_network_commanders': network[1], 'joint_commands': sum(len(everyone(r)) > 2 for r in rows),
            'without_napoleon': sum(in_list('without_napoleon', r) for r in rows)}


def battles_of(root):
    """v7's battles with every number checked, and the new ones of the final test."""
    rows = [*ft.old_battles(root), *read_json(root / ft.BATTLES)['rows']]
    require(len({r['id'] for r in rows}) == len(rows), 'a battle is listed twice')
    return [{k: v for k, v in r.items() if k != 'group'} for r in sorted(rows, key=lambda r: r['id'])]


def left_out(root, rows):
    """(every other land battle of the book with the reason, the number of land battles)."""
    listed, table = {r['id'] for r in rows}, {r['id']: r for r in read_csv(root / tyw.BULK_CSV)}
    frame, why = v7.land_battles(table) | {lp.MISSED}, {b['id']: b for b in read_json(root / v7.COHORT)['left_out']}
    for path in (jc.DECISIONS, lp.DECISIONS, ft.DECISIONS):
        why |= {b['id']: {'id': b['id'], 'page': v6.page_of(b['id']), **{k: b[k] for k in ('year', 'place', 'reason')}} for b in read_json(root / path)['left_out']}
    require(listed <= frame, 'a listed battle is not a land battle')
    out = [why[i] for i in sorted(frame - listed, key=lambda i: (v6.page_of(i), i))]
    require({b['reason'] for b in out} <= IN_BOOK, 'a battle is left out although its page could settle it')
    return out, len(frame)


def changes(old_rows, rows):
    """What differs from v7, in numbers."""
    old, new, before = {r['id']: r for r in old_rows}, {r['id']: r for r in rows}, set(ranked(old_rows))
    shared, facts = [(old[i], new[i]) for i in old], ('a', 'b', 'year', 'y', 'nation_a', 'nation_b')
    require(all(a[k] == b[k] for a, b in shared for k in facts), 'a battle of v7 has other commanders, nations or results')
    return {'v7_battles': len(old), 'new_battles': len(new) - len(old), 'new_by_origin': dict(sorted(Counter(r['origin'] for i, r in new.items() if i not in old).items())),
            'newly_checked': sum(b['personnel_checked'] and not a['personnel_checked'] for a, b in shared),
            'troop_numbers_changed': [b['id'] for a, b in shared if any(a['personnel_' + s] != b['personnel_' + s] for s in SIDES)],
            'newly_ranked': [u for u in ranked(rows) if u not in before], 'v7_ranked': len(before)}


def prepare(root):
    root = Path(root)
    rows, old_rows, names = battles_of(root), read_json(root / v7.COHORT)['rows'], _names(root)
    require(sorted(names) == ranked(rows) and len(set(names.values())) == len(names), 'reading names of ranked commanders')
    require({r['nation_' + s] for r in rows for s in SIDES} == set(_nations(root)), 'unnamed or unused nation code')
    require(all(r['personnel_checked'] for r in rows), 'a troop number was not checked')
    out, frame = left_out(root, rows)
    years = sorted({r['year'] for r in rows})
    groups = [years[g::rb.YEAR_GROUPS] for g in range(rb.YEAR_GROUPS)]
    return {
        'kind': 'bodart-ratings-v8-cohort',
        'version': 8,
        'input_sha256': {p: digest(root / p) for p in (
            v7.COHORT, ft.BATTLES, lp.READINGS, lp.DECISIONS, jc.DECISIONS, ft.DECISIONS, v7.IDENTITIES, v7.INDEX, v7.NATIONS, tyw.BULK_CSV, NAMES, DESIGN)},
        'changes': changes(old_rows, rows),
        'ledger': {'land_battles': frame, 'listed': len(rows), **dict(sorted(Counter(b['reason'] for b in out).items()))},
        'summary': summary_of(rows),
        'left_out': out,
        'year_groups': groups,
        'rows': rb.with_year_groups(rows, groups),
    }


def _names(root):
    """{index entry: reading name} for every ranked commander."""
    return {**read_json(root / v7.IDENTITIES)['names'], **read_json(root / NAMES)['names']}


def _nations(root):
    return dict(sorted({**read_json(root / v7.NATIONS)['names'], **read_json(root / NAMES)['nations']}.items()))


def prepare_before_fit(root):
    cohort = prepare(root)
    if (Path(root) / RUN).exists():
        require(bc.cohort_matches(cohort, read_json(Path(root) / COHORT), approx=True), 'a fitted battle list cannot change')
    return cohort


# ---------- the chains ----------

def tasks_of(rows):
    """Every chain of the run, longest first: one task is (what it is for, which one)."""
    folds = [f'{scheme}/{k}' for scheme in SCHEMES for k in range(len(nd.folds_of(rows, scheme)))]
    return [(kind, str(i)) for kind, (count, _, _) in FITS.items() for i in range(count)] + [(model, fold) for model in HELD_OUT for fold in folds]


def lasting(model, places, unknowns, spreads, rng):
    """The lasting part of each commander's rating. The battles of a man seen in one year only cannot tell it from that year's part,
    so it is drawn given the sum of the two."""
    share = spreads['commander'] ** 2 / (spreads['commander'] ** 2 + spreads['campaign'] ** 2)
    loose = math.sqrt(share) * spreads['campaign']
    return [unknowns[i] if model.kinds[i] == 'commander' else share * unknowns[i] + loose * rng.gauss(0, 1) for i in places]


def chain(task, rows, length=None, watch=None):
    """One chain: its saved draws, the mean and mean square of every rating, and the chances of the battles whose winners it was not told.

    `watch(n, model, state, unknowns)` sees step number EARLY and every step that is kept. It cannot change the chain.
    """
    (kind, which), hidden = task, []
    (sweeps, dropped), held = FITS[kind][1:] if kind in FITS else (HELD_OUT[kind], ft.MODELS[kind])
    sweeps, dropped = length or (sweeps, dropped)
    rows = [r for r in rows if in_list(kind, r)]
    won = nd.winners(rows)
    if kind in HELD_OUT:
        scheme, k = which.split('/')
        hidden = nd.folds_of(rows, scheme)[int(k)]
        for i in hidden:
            won[i] = None
    model, rng = sp.Model(sp.blind(rows)), random.Random(f'{rb.SEED}/v8/{kind}/{which}')
    people = [model.place['commander', u] for u in ranked(rows)] if kind in FITS else []
    nations = [i for i, part in enumerate(model.kinds) if part == 'nation'] if kind == 'main' else []
    state = [0.0] * len(won), {**sp.START[0], **held}, sp.START[1]
    early, draws, ratings = [], [], []
    sums, chances = [[0.0, 0.0] for _ in (*people, *nations)], [[0.0, 0.0] for _ in hidden]
    for n in range(1, sweeps + 1):
        state, unknowns = model.sweep(state, won, rng, len(held) < len(sp.PARTS), held)
        odds, spreads, half_life = state
        numbers = [unknowns[0], *(spreads[p] for p in sp.PARTS), half_life]
        if n == EARLY:
            early = numbers
        if watch and (n == EARLY or n > dropped):
            watch(n, model, state, unknowns)
        if n <= dropped:
            continue
        for own, i in zip(chances, hidden):
            own[2 * n > sweeps + dropped] += bc.sigmoid(odds[i])
        own = lasting(model, people, unknowns, spreads, rng)
        for total, x in zip(sums, (*own, *(unknowns[i] for i in nations))):
            total[0] += x
            total[1] += x * x
        if (n - dropped) % THIN == 0:
            draws.append([round(v, 4) for v in numbers])
            ratings.append(' '.join(f'{x:.2f}' for x in own))
    kept = max(1, sweeps - dropped)
    return {'early': early, 'draws': draws, 'ratings': ratings, 'moments': [[round(x / kept, 6) for x in total] for total in sums],
            'chances': [[round(2 * c / kept, 6) for c in own] for own in chances]}


def make_chains(rows):
    """The raw material of the run: saved draws, means, held-out chances from each half of a chain, and the first values of every chain."""
    tasks = tasks_of(rows)
    done = dict(zip(tasks, pmap(chain, tasks, rows)))
    draws, moments = {}, {}
    for kind, (count, _, _) in FITS.items():
        own = [done[kind, str(i)] for i in range(count)]
        units = ranked([r for r in rows if in_list(kind, r)])
        draws[kind] = [c['draws'] for c in own]
        moments[kind] = {u: [c['moments'][n] for c in own] for n, u in enumerate(units)}
        if kind == 'main':
            nations = sorted({r['nation_' + s] for r in rows for s in SIDES})
            moments['nations'] = {name: [c['moments'][n] for c in own] for n, name in enumerate(nations, len(units))}
    halves = {m: {s: [[0.0] * len(rows) for _ in range(2)] for s in SCHEMES} for m in HELD_OUT}
    for m, by_scheme in halves.items():
        for scheme, own in by_scheme.items():
            for k, fold in enumerate(nd.folds_of(rows, scheme)):
                for i, pair in zip(fold, done[m, f'{scheme}/{k}']['chances']):
                    own[0][i], own[1][i] = pair
    return {'halves': halves, 'moments': moments, 'early': {'/'.join(t): done[t]['early'] for t in tasks}, 'draws': draws,
            'rating_draws': [line for i in range(FITS['main'][0]) for line in done['main', str(i)]['ratings']]}


# ---------- everything that follows from the chains ----------

def estimate(moments):
    """(mean, 95% half-width) of a rating over all chains."""
    mean, square = (math.fsum(m[k] for m in moments) / len(moments) for k in (0, 1))
    return mean, v1.Z95 * math.sqrt(square - mean * mean)


def ratio(moments):
    """Gelman and Rubin's ratio for a rating, from each chain's mean and mean square: 1 if the chains cannot be told apart."""
    means = [m for m, _ in moments]
    centre = math.fsum(means) / len(means)
    between = math.fsum((m - centre) ** 2 for m in means) / (len(means) - 1)
    return math.sqrt(1 + between / (math.fsum(square - m * m for m, square in moments) / len(moments)))


def places(theta, network):
    """{commander: his place within his network, best first}. Equal estimates share a place."""
    return {u: 1 + sum(network[o] == network[u] and round(theta[o], 6) > round(theta[u], 6) for o in theta) for u in theta}


def place_ranges(lines, people, network):
    """{commander: the places between which he stands in 95% of the draws}."""
    groups, out = defaultdict(list), {u: [] for u in people}
    for i, u in enumerate(people):
        groups[network[u]].append((i, u))
    for line in lines:
        draw = [float(x) for x in line.split()]
        for own in groups.values():
            for place, (_, u) in enumerate(sorted(own, key=lambda t: -draw[t[0]]), 1):
                out[u].append(place)
    return {u: sp.middle(own)[::2] for u, own in out.items()}


def estimates(rows, names, old_run, raw):
    """Every commander's record. Those with at least three battles also have an estimate, a rank and the range of ranks he may have."""
    network, moments = networks(rows), raw['moments']['main']
    before = {e['unit']: {k: e[k] for k in ('rank', 'network', 'battles', 'theta')} for e in old_run['estimates']}
    size = {u: estimate(own) for u, own in moments.items()}
    rank, likely = places({u: mean for u, (mean, _) in size.items()}, network), place_ranges(raw['rating_draws'], list(moments), network)
    out = []
    for u, battles in records(rows).items():
        years, ids, wins, nations, printed, alone = zip(*battles)
        name = names.get(u) or next((label for label, own in zip(printed, alone) if own), u.split(',')[0])
        entry = {'unit': u, 'name': name, 'network': network[u], 'battles': len(ids), 'wins': sum(wins), 'years': [years[0], years[-1]],
                 'nations': [n for n, _ in Counter(nations).most_common()], 'printed_labels': sorted(set(printed)),
                 'battle_ids': list(ids), 'rank': rank.get(u), 'v7': before.get(u)}
        if u in size:
            mean, width = size[u]
            entry |= {'theta': mean, 'interval_95': [mean - width, mean + width], 'ranks_95': likely[u]}
        out.append(entry)
    return out


def other_estimates(rows, moments):
    """The same commanders' estimates and ranks from one of the other fits."""
    network, theta = networks(rows), {u: estimate(own)[0] for u, own in moments.items()}
    rank = places(theta, network)
    return [{'unit': u, 'network': network[u], 'rank': rank[u], 'theta': theta[u]} for u in theta]


def grades(rows):
    """v5's model of how decisive each result was, on the battles with one commander a side and both losses."""
    own = [r for r in rows if r['g_comp'] is not None and in_list('one_commander', r)]
    out = graded.run_target(own, 'g_comp')
    people = {e['unit']: e for e in out['estimates'] if e['appearances'] >= MIN_BATTLES}
    rank = places({u: e['theta'] for u, e in people.items()}, {u: e['component'] for u, e in people.items()})
    return {'battles': len(own), 'errors': {m: x['rmse'] for m, x in out['metrics']['battle_weighted'].items()},
            'estimates': [{'unit': u, 'network': e['component'], 'rank': rank[u], 'theta': e['theta'], 'interval_95': [e['ci95_low'], e['ci95_high']]}
                          for u, e in sorted(people.items())]}


def analyse(rows, names, old_run, raw):
    """Everything that follows from the chains and the battle list."""
    lists = {kind: [r for r in rows if in_list(kind, r)] for kind in FITS}
    chances = {s: {m: [(a + b) / 2 for a, b in zip(*own[s])] for m, own in raw['halves'].items()} for s in SCHEMES}
    contrasts = {name: {s: rb.contrast(rows, chances[s]['new'], chances[s][simpler]) for s in SCHEMES} for name, simpler in SIMPLER.items()}
    battles = summary_of(rows)['nation_battles']
    spreads = {kind: sp.summary(raw['draws'][kind], lists[kind]) for kind in ('main', 'without_napoleon')}
    return {
        'spreads': spreads,
        'agreement': {'numbers': max(max(own['disagreement'].values()) for own in spreads.values()),
                      'ratings': max(ratio(own) for own in raw['moments']['main'].values())},
        'scores': {s: {m: v6.score(rows, p) for m, p in own.items()} for s, own in chances.items()},
        'changes_in_loss': contrasts,
        'by_half': {s: [rb.loss(rows, new) - rb.loss(rows, simple) for new, simple in zip(raw['halves']['new'][s], raw['halves']['nation'][s])] for s in SCHEMES},
        'estimates': estimates(rows, names, old_run, raw),
        'nations': [{'nation': n, 'battles': battles[n], 'theta': mean, 'interval_95': [mean - width, mean + width]}
                    for n, own in raw['moments']['nations'].items() for mean, width in [estimate(own)]],
        'sensitivities': {kind: {'battles': len(lists[kind]), 'estimates': other_estimates(lists[kind], raw['moments'][kind])} for kind in FITS if kind != 'main'},
        'graded': grades(rows),
    }


# ---------- run and check ----------

def _inputs(root):
    cohort, test = read_json(root / COHORT), read_json(root / ft.RUN)
    require(bc.cohort_matches(prepare(root), cohort, approx=True), 'the battle list no longer matches its sources')
    require(test['v8'] == 'new', 'the final test chose another model')
    return cohort, _names(root), read_json(root / v7.RUN), {
        'verdict': ft.verdict(test), 'scores': {name: {'battles': own['battles'], 'models': {m: own['models'][m] for m in HELD_OUT}} for name, own in test['scores'].items()}}


def _bindings(root, cohort):
    return {**cohort['input_sha256'], **{p: digest(root / p) for p in (COHORT, v7.RUN, ft.RUN)}}


def _settings():
    return {'fits': {k: [count, list(length), held] for k, (count, length, held) in FITS.items()}, 'held_out': {k: list(v) for k, v in HELD_OUT.items()}, 'thin': THIN}


def run_experiment(root):
    """The single fit. It needs a clean commit of the design, code, tests and battle list."""
    root = Path(root)
    require(not (root / RUN).exists(), 'the single v8 run already exists; preserve it')
    git = partial(subprocess.check_output, cwd=root, text=True)
    require(not git(['git', 'status', '--porcelain']), 'commit the design, code, tests and battle list first')
    revision = git(['git', 'rev-parse', 'HEAD']).strip()
    cohort, names, old_run, test = _inputs(root)
    raw = make_chains(cohort['rows'])
    return assemble(root, revision, cohort, names, old_run, test, raw)


def assemble(root, revision, cohort, names, old_run, test, raw):
    return {
        'kind': 'bodart-ratings-v8',
        'version': 8,
        'status': 'primary_verified_exploratory',
        'git_rev': revision,
        'input_sha256': _bindings(root, cohort),
        'settings': _settings(),
        **{k: cohort[k] for k in ('changes', 'ledger', 'summary')},
        'nation_names': _nations(root),
        'final_test': test,
        **analyse(cohort['rows'], names, old_run, raw),
        **raw,
    }


def check_starts(rows, run):
    """Repeat the start of the first chain of each kind, and of each kind of fold. The first sweeps are thrown away, as in the fit:
    keeping one takes random numbers for the men seen in one year only, and the chain would go another way."""
    tasks = tasks_of(rows)
    require(list(run['early']) == ['/'.join(t) for t in tasks], 'number of chains')
    first = {(kind, which.split('/')[0] if '/' in which else ''): (kind, which) for kind, which in reversed(tasks)}
    for task in first.values():
        require(bc.approx_equal(chain(task, rows, (EARLY, EARLY))['early'], run['early']['/'.join(task)], TOLERANCE), 'the start of chain ' + '/'.join(task))


def verify(root):
    """Recompute every summary from the saved chains, repeat the start of several, and compare the printed files."""
    root = Path(root)
    cohort, names, old_run, test = _inputs(root)
    run = read_json(root / RUN)
    bc.verify_input_bindings(root, run['input_sha256'], _bindings(root, cohort), prefix='Bodart v8')
    require(run['settings'] == _settings() and all(run[k] == cohort[k] for k in ('changes', 'ledger', 'summary')), 'settings or battle list')
    require(bc.approx_equal(test, run['final_test']) and run['nation_names'] == _nations(root), 'final test or names')
    again = analyse(cohort['rows'], names, old_run, run)
    require(bc.approx_equal(again, {k: run[k] for k in again}, TOLERANCE), 'summaries differ')
    check_starts(cohort['rows'], run)
    require((root / REPORT).read_text(encoding='utf-8') == render_report(run), 'report differs')
    require((root / CSV_OUT).read_text(encoding='utf-8') == render_csv(run), 'table differs')


# ---------- report ----------

FAR = {  # the second sentence of the report, by a rule fixed in the design
    'clear': 'They also help to predict decades the model was not told about.',
    'unsure': 'Whether they help to predict decades the model was not told about is not certain.',
    'no': 'They do not help to predict decades the model was not told about.',
}
SETTING_NAMES = {
    'v7_model': "v7's assumptions about how much commanders and nations differ",
    'without_nation': 'Without nations',
    'one_commander': 'Without the battles in which several commanders shared a side',
    'without_napoleon': "Without Napoleon's battles",
}
LEDGER = {
    'listed': '**In v8**',
    'missing_personnel': 'No troop number for one side',
    'missing_commander': 'No commander named for one side',
    'undecided': 'Bodart calls it undecided',
}
ORIGINS = {
    'bodart-final-test-v1': 'battles of 1814 and 1815 that had been kept back for the final test',
    'bodart-last-pages-v8': 'on the last pages without a scan',
    'bodart-joint-commands-v8': 'in which several commanders shared a side',
}

SURPRISES = [  # written after the fit; a test compares these facts with the battle list
    '**Some places need a word.** Bianchi is third after three victories, two of them over armies more than twice the size of his. With so few battles he could stand almost anywhere. '
    'Alvinczy won only two of his four battles, but all four were against Napoleon. Wellington won all of his 18 battles, and without nations he comes before Napoleon.',
]


LATER_LOOK = 'Part of this gain comes from a hint found later.'  # in the opening, after the rule on distant years
LATER_LOOK_AT = 'bodart-wins-above-average-v1.md#the-same-hint-in-v8s-tests'
LATER_TEST = 'A test without this hint, which predicts every battle from earlier years only, confirms that commander names help.'  # after LATER_LOOK; the tests of bodart_forward_test compare it with the result
LATER_TEST_AT = 'bodart-forward-test-v1.md'
LATER_SIZES = 'A later test shows that the ratings hardly depend on exact army sizes.'  # in the explorer; the tests of bodart_army_sizes compare both texts with the result
LATER_SIZES_AT = 'bodart-army-sizes-v1.md'
LATER_SIZES_WHY = (
    f"**Army sizes, tested later.** The model takes Bodart's troop numbers as exact. A [later test]({LATER_SIZES_AT}) gave all battles other sizes, which differ from his as much as another book's do. "
    "The ratings hardly change, and the order changes less than with v7's assumptions. But troop numbers then count for much less.")
LATER_LOOK_WHY = (  # both texts were written after the fit; the tests of bodart_wins_above_average compare them with its numbers
    '**A hint found later.** A commander who loses a battle is often not given another, so one who fought again in a later year had probably won. Models that know the commanders profit from this when they '
    'predict other years and decades. In the battles without this hint the gain from commander names is smaller, and its interval includes zero. In the final test the gain is as large without it '
    f'([numbers]({LATER_LOOK_AT})). A [later test]({LATER_TEST_AT}) predicts every battle from earlier years only, so it has no such hint. There commander names help clearly, but nearly the whole gain comes '
    'from battles since 1789.')


def test_line(run):
    """What the opening says about the final test. The sentence after it is about distant years."""
    return (f"That is the result of one test, fixed in advance, on {run['final_test']['scores']['all']['battles']} battles. Commander names had an easier task there, because each battle was "
            'fought within two years of one the model knew.')


def far_line(run):
    """What the opening says about distant years, and whether the new model does worse than v7's on this list."""
    change = run['changes_in_loss']['commanders']['decade']['battle']
    worse = [f'other {s}s' for s in SCHEMES if run['changes_in_loss']['against_v7'][s]['battle']['change'] >= 0]
    equal = run['changes_in_loss']['commanders']['decade']['decade']
    return (FAR['no' if change['change'] >= 0 else 'clear' if change['high'] < 0 else 'unsure']
            + (' If every decade counts the same, this gain is not clear.' if change['high'] < 0 <= equal['high'] else '')
            + (f" On this list the new model predicts {' and '.join(worse)} less well than v7's." if worse else ''))


def _range(own):
    return f'{own[0]}–{own[1]}'


def span(run, network=1):
    """The first and last year in which a member of the network fought."""
    years = [e['years'] for e in run['estimates'] if e['network'] == network]
    return f'{min(y for y, _ in years)}–{max(y for _, y in years)}'


def ranking_lines(run):
    out = ['| Rank | 95% range of ranks | Commander | Nation | Won–lost | Estimate (95% interval) | Rank without nations | v7 rank |', '|---:|:---:|---|---|:---:|---|---:|---:|']
    bare = {e['unit']: e['rank'] for e in run['sensitivities']['without_nation']['estimates']}
    for e in v6.ranking(run)[:TOP]:
        old = e['v7']['rank'] if e['v7'] and e['v7']['rank'] is not None and e['v7']['network'] == 1 else '—'
        out.append(f"| {e['rank']} | {_range(e['ranks_95'])} | {e['name']} | {v6._nations(e, run['nation_names'])} | {v6._record(e)} | {v6._estimate(e)} | {bare[e['unit']]} | {old} |")
    return out


def network_lines(run):
    """One table row for each smaller network with ranked commanders."""
    return ['| Network | Years | Ranked commanders, best first |', '|---:|---|---|'] + [
        f'| {n} | {span(run, n)} | ' + '; '.join(f"{e['name']} `{e['theta']:+.2f}`" for e in own) + ' |'
        for n in range(2, run['summary']['networks'] + 1) if (own := v6.ranking(run, n))]


def newcomer_lines(run):
    """The commanders v7 did not rank."""
    new = sorted((e for e in run['estimates'] if e['unit'] in run['changes']['newly_ranked']), key=lambda e: (e['network'], e['rank'], e['unit']))
    return ['| Commander | Nation | Won–lost | Estimate (95% interval) | Rank |', '|---|---|:---:|---|---|'] + [
        f"| {e['name']} | {v6._nations(e, run['nation_names'])} | {v6._record(e)} | {v6._estimate(e)} | {e['rank']} of {len(v6.ranking(run, e['network']))}"
        f"{'' if e['network'] == 1 else ' in network ' + str(e['network'])} |" for e in new]


def three_orders(run):
    """The commanders ranked in the largest network of both versions, with their places among themselves: in v7, with v7's model on the new list, and in v8."""
    both = [e for e in v6.ranking(run) if e['v7'] and e['v7']['rank'] is not None and e['v7']['network'] == 1]
    between = {e['unit']: e['theta'] for e in run['sensitivities']['v7_model']['estimates']}

    def order(size):
        return {e['unit']: place for place, e in enumerate(sorted(both, key=lambda e: (-size(e), e['unit'])), 1)}

    return both, order(lambda e: e['v7']['theta']), order(lambda e: between[e['unit']]), order(lambda e: e['theta'])


def moved_lines(run, count=10):
    both, before, between, after = three_orders(run)
    far = sorted(both, key=lambda e: (-abs(after[e['unit']] - before[e['unit']]), after[e['unit']]))[:count]
    return ["| Commander | Battles in v7 | Battles in v8 | Place in v7 | v7's model, all battles | Place in v8 |", '|---|---:|---:|---:|---:|---:|'] + [
        f"| {e['name']} | {e['v7']['battles']} | {e['battles']} | {before[e['unit']]} | {between[e['unit']]} | {after[e['unit']]} |" for e in far]


def spread_lines(run):
    s = run['spreads']['main']
    return ['| Differences between | Spread, log-odds (95% range) | One step is worth, in troops | Share of all differences |', '|---|---|---|---|',
            f"| {sp.PART_NAMES['force']} | | | {sp._troops(s['shares']['force'])} |",
            *(f"| {sp.PART_NAMES[p]} | {sp._range(s['range_95'][p])} | {sp._troops(s['in_troops'][p])} | {sp._troops(s['shares'][p])} |" for p in sp.PARTS)]


def nation_lines(run, least=10):
    own = sorted((n for n in run['nations'] if n['battles'] >= least), key=lambda n: (-n['theta'], n['nation']))
    return ['| Nation | Battles | Estimate (95% interval) |', '|---|---:|---|'] + [f"| {run['nation_names'][n['nation']]} | {n['battles']} | {v6._estimate(n)} |" for n in own]


def test_lines(run):
    every, without = (run['final_test']['scores'][name] for name in ('all', 'without_napoleon'))
    return [f"| Model | Called right, of {every['battles']} | Log loss | Called right, of {without['battles']} without Napoleon | Log loss without Napoleon |", '|---|---:|---:|---:|---:|',
            *(f"| {name} | " + ' | '.join(f"{own['models'][m]['called_right']} | `{own['models'][m]['battle_log_loss']:.4f}`" for own in (every, without)) + ' |'
              for m, name in ft.MODEL_NAMES.items())]


def prediction_lines(run):
    return ['| Predicted from | Model | Log loss | Brier | Log loss, decades equal | Brier, decades equal |', '|---|---|---:|---:|---:|---:|'] + [
        v6._score_row(f'other {s}s | {name}', run['scores'][s][m]) for s in SCHEMES for m, name in ft.MODEL_NAMES.items()]


def change_lines(run):
    labels = {'commanders': 'Adding commanders to troop numbers and nations', 'against_v7': "The new model instead of v7's", 'whole': 'The whole model instead of troop numbers alone'}
    return ['| Change in log loss per battle | Other decades | Other years |', '|---|---|---|'] + [
        f"| {label} | {' | '.join(v6._change(run['changes_in_loss'][name][s]['battle']) for s in SCHEMES)} |" for name, label in labels.items()]


def sensitivity_lines(run):
    out = ['| Changed setting | Battles | Commanders compared | Agreement |', '|---|---:|---:|---:|']
    for kind, label in SETTING_NAMES.items():
        n, rho = v6.rank_agreement(run, kind)
        out.append(f"| {label} | {run['sensitivities'][kind]['battles']} | {n} | `{rho:.3f}` |")
    return out


def agreement_line(run):
    worst = max(run['agreement'].values())
    return (f"The chains agree: the largest ratio of Gelman and Rubin is `{worst:.3f}`, where 1 means that they cannot be told apart." if worst <= AGREE else
            f'**The chains do not agree well enough** (ratio of Gelman and Rubin `{worst:.3f}`, above {AGREE:g}), so the numbers could shift in a longer run.')


def render_report(run):
    s, c, order, spreads = run['summary'], run['changes'], v6.ranking(run), run['spreads']
    first, slope = order[0], spreads['main']['range_95']['force'][1]
    new = sorted((e for e in run['estimates'] if e['unit'] in c['newly_ranked']), key=lambda e: (-e['battles'], e['name']))
    lines = [
        '# Bodart ratings v8',
        '',
        run['final_test']['verdict'],
        '',
        test_line(run).replace('one test', '[one test](bodart-final-test-v1.md)') + ' ' + far_line(run) + ' ' + LATER_LOOK.replace('a hint', f'[a hint]({LATER_LOOK_AT})') + ' '
        + LATER_TEST.replace('A test without this hint', f'[A test without this hint]({LATER_TEST_AT})'),
        '',
        f"v8 ranks {s['ranked_commanders']} commanders with at least {MIN_BATTLES} battles, from {s['battles']} battles fought between {s['years'][0]} and {s['years'][1]}. "
        'These are all the land battles we found in Gaston Bodart\'s lexicon (1908) for which he names a winner and gives the troops and commanders of both sides. '
        f'v8 replaces [v7](bodart-ratings-v7.md) as the current ratings. The [design](../{DESIGN}) and battle list were fixed before the single fit. '
        'Primary-verified and exploratory: this is prediction from one source, not a causal effect or wins above replacement.',
        '',
        '## The ranking',
        '',
        f"Commanders are ranked only against others they are linked to through battles. The largest such network covers {span(run)} and has {s['largest_network_commanders']} commanders, "
        f'{len(order)} of them ranked. An estimate of zero is an average commander, given his nation and time. An estimate of +1 turns an even battle into a '
        f'{bc.sigmoid(1):.0%} chance of winning, +2 into {bc.sigmoid(2):.0%}.',
        '',
        f'**Nearby ranks mean little:** {v6.interval_note(run)}. The second column shows the places between which a commander stands in 95% of the draws from the model.',
        '',
        *ranking_lines(run),
        '',
        f'The other {len(order) - TOP} are in the [table](../{CSV_OUT}) and the interactive explorer. A dash means that v7 did not rank the commander in its largest network. '
        'Where several nations are shown, he led allied armies, which take the nation Bodart names first, or served more than one state.',
        '',
        *SURPRISES,
        '',
        '### Smaller networks',
        '',
        'No battle links these to the list above or to one another, so comparing them would be a guess. [The full ranking](ranking.md) makes this guess and puts all of them into one list.',
        '',
        *network_lines(run),
        '',
        '## What is new',
        '',
        '- **How much commanders and nations differ is estimated from the battles.** v7 assumed it. Two parts are new: a nation can be stronger for a time, and a commander can have '
        "a good or bad year. The [spreads study](bodart-spreads-v1.md) introduced this model, and in the final test it did clearly better than v7's.",
        f"- **{c['new_battles']} more battles:** " + '; '.join(f"{c['new_by_origin'][k]} {label}" for k, label in ORIGINS.items()) + '.',
        f"- **Shared commands count.** In {s['joint_commands']} battles several commanders led one side. Such a side counts as the average of its commanders. So Marlborough and Eugene now have "
        'Höchstädt (Blenheim), and Soubise has Rossbach.',
        f"- **{len(new)} more ranked commanders,** among them {', '.join(e['name'] for e in new[:6])}.",
        f"- **All troop numbers are checked against the page.** v7 had {c['newly_checked']} battles from machine-read text, with {len(c['troop_numbers_changed'])} wrong number.",
        '- **Every land battle we found in the book is accounted for.** What is missing now is missing in the book:',
        '',
        f"| Land battles found in the book | {run['ledger']['land_battles']:,} |",
        '|---|---:|',
        *(f"| {label} | {run['ledger'][key]} |" for key, label in LEDGER.items()),
        '',
        f'The [battle list](../{COHORT}) names every battle left out and why.',
        '',
        '### Commanders v7 did not rank',
        '',
        *newcomer_lines(run),
        '',
        '### Whose place changed most',
        '',
        f'Places among the {len(three_orders(run)[0])} commanders whom both versions rank in the largest network. The middle column uses all battles but v7\'s model. A change before it comes '
        'from the new battles, a change after it from the new model.',
        '',
        *moved_lines(run),
        '',
        '## How much commanders and nations differ',
        '',
        *spread_lines(run),
        '',
        'A spread is the standard deviation of the ratings, called one step here. The last column takes two sides at random and gives each part\'s share of the variance of their log-odds. '
        f"Without Napoleon's battles the lasting spread between commanders is {sp._range(spreads['without_napoleon']['range_95']['commander'])}. "
        f"Counted in troops, {first['name']}'s estimate is worth about {math.exp(first['theta'] / slope):.1f} times his numbers.",
        '',
        agreement_line(run),
        '',
        '### Nations',
        '',
        f"The lasting part of each nation with at least 10 battles, over the whole period. Troop numbers have slope {sp._range(spreads['main']['range_95']['force'])} per unit of log ratio.",
        '',
        *nation_lines(run),
        '',
        '## How well it predicts',
        '',
        f"**The final test.** The model was fitted to v7's battles and predicted {run['final_test']['scores']['all']['battles']} battles it had never seen. These battles are now part of v8, so no unseen "
        'battle is left. Lower log loss is better; equal odds score `0.6931`.',
        '',
        *test_lines(run),
        '',
        '**Other decades and years.** Each battle of v8 is predicted by a model that was not told the winners of its decade, or of its year. This is no fresh evidence, because all these battles '
        'were known when the model was chosen.',
        '',
        *prediction_lines(run),
        '',
        *change_lines(run),
        '',
        'Brackets are 95% intervals from resampling whole decades. In this table every battle counts the same. If every decade counts the same, adding commanders changes the log loss by '
        f"{v6._change(run['changes_in_loss']['commanders']['decade']['decade'])} for other decades and {v6._change(run['changes_in_loss']['commanders']['year']['decade'])} for other years.",
        '',
        LATER_LOOK_WHY,
        '',
        '## Does the order depend on our choices?',
        '',
        'Agreement is the rank correlation with the main order in the largest network; 1 means the same order.',
        '',
        *sensitivity_lines(run),
        '',
        LATER_SIZES_WHY,
        '',
        '## How decisive the victories were',
        '',
        f"In {run['graded']['battles']} battles each side had one commander and Bodart gives both sides' losses. A second model grades these results by the losses as well as the winner, from -1 for a "
        "crushing defeat to +1 for a crushing victory. It keeps v5's method: troop numbers and commander, without nations. Predicting other years, its typical error (RMSE) is "
        f"`{run['graded']['errors']['commander']:.4f}`, against `{run['graded']['errors']['force_only']:.4f}` from troop numbers alone. The table and explorer show its ranks beside the main ones.",
        '',
        '## Limits',
        '',
        "- **Nation and commander cannot be fully separated.** A commander's results also move his nation's estimate, most of all where he led a large share of its battles: "
        f"{v6.leaders(run)}. Some of what such men did is counted as their nation's.",
        '- An estimate also holds the army, subordinates and opponents that stayed with a commander. It is not a measure of skill or a causal effect.',
        f'- Beforehand, every spread from 0 to {sp.WIDEST:g} was taken to be equally likely. The ranges for nations and for commanders end close to this limit, so the true spreads could be larger. A check after the fit '
        'with a limit of 4 stretched the estimates by about 10% and left the order almost unchanged ([log](../docs/research-log.md#bodart-ratings-v8-every-usable-battle-of-the-book-2026-12-22)).',
        '- Several commanders on one side get equal shares of the result, because Bodart does not say who did what.',
        "- **Bodart's totals are used, not the troops that fought.** Where he prints both, the larger side can change.",
        '- Bodart lists only battles he judged important, and he is the only source.',
        '',
        '## Provenance',
        '',
        f'- Design: [`{DESIGN}`](../{DESIGN})',
        f'- Battle list and ledger: [`{COHORT}`](../{COHORT}), built from [`{v7.COHORT}`](../{v7.COHORT}), [`{ft.BATTLES}`](../{ft.BATTLES}) and [`{lp.READINGS}`](../{lp.READINGS}); '
        f'reading names: [`{NAMES}`](../{NAMES})',
        f'- All ranked commanders: [`{CSV_OUT}`](../{CSV_OUT}); full run, with the saved draws: [`{RUN}`](../{RUN})',
        f"- Base Git commit before the fit: `{run['git_rev']}`",
        '',
    ]
    return '\n'.join(lines)


def render_csv(run):
    """One line per ranked commander."""
    others = {kind: {e['unit']: e['rank'] for e in own['estimates']} for kind, own in run['sensitivities'].items()}
    graded_by = {e['unit']: e for e in run['graded']['estimates']}
    out = io.StringIO()
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(['network', 'rank', 'rank_low_95', 'rank_high_95', 'commander', 'bodart_label', 'nations', 'first_year', 'last_year', 'battles', 'wins', 'estimate', 'ci95_low', 'ci95_high',
                     *(f'rank_{kind}' for kind in others), 'grade_network', 'grade_rank', 'grade_estimate', 'v7_network', 'v7_rank', 'v7_estimate'])
    for n in range(1, run['summary']['networks'] + 1):
        for e in v6.ranking(run, n):
            grade, old = graded_by.get(e['unit']), e['v7'] if e['v7'] and e['v7']['rank'] is not None else None
            writer.writerow([n, e['rank'], *e['ranks_95'], e['name'], e['unit'], v6._nations(e, run['nation_names']), *e['years'], e['battles'], e['wins'],
                             *(f'{x:.4f}' for x in (e['theta'], *e['interval_95'])), *(own.get(e['unit'], '') for own in others.values()),
                             *((grade['network'], grade['rank'], f"{grade['theta']:.4f}") if grade else ('', '', '')),
                             *((old['network'], old['rank'], f"{old['theta']:.4f}") if old else ('', '', ''))])
    return out.getvalue()


def main(argv=None):
    return bc.run_experiment_cli(
        __doc__, prepare_fn=prepare_before_fit, run_fn=run_experiment, render_md_fn=render_report, render_csv_fn=render_csv,
        verify_fn=verify, cohort_path=COHORT, run_path=RUN, report_path=REPORT, csv_path=CSV_OUT, argv=argv)


if __name__ == '__main__':
    main()
