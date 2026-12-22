"""Commander robustness test: do the Bodart commander and nation gains hold without Napoleon or the Ottomans?

The design is docs/bodart-commander-robustness-v1.md. `--prepare` writes the outcome-free list of versions,
`--run` does every fit (about an hour of CPU time, spread over processes), and the default action checks
the saved run: it recomputes every summary from the saved fits and repeats a fixed sample of them.
"""

import csv
import io
import math
import random
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

from . import bodart_common as bc
from . import bodart_nation_confounding as nc
from .parallel import pmap
from .sources import digest, read_json

PARENT = nc.COHORT
PUBLISHED = nc.RUN
SCENARIOS = 'data/bodart/commander-robustness-v1/scenarios.json'
SIMULATION = 'data/bodart/commander-robustness-v1/simulation.json'
DESIGN = 'docs/bodart-commander-robustness-v1.md'
RUN = 'artifacts/bodart-commander-robustness-v1.json'
REPORT = 'artifacts/bodart-commander-robustness-v1.md'
CSV_OUT = 'artifacts/bodart-commander-robustness-v1.csv'
PREFIX = 'Bodart commander robustness'

NAPOLEON = 'napoleon i'
OTTOMANS = 'ottoman'
MAJOR_MIN_BATTLES = 10
YEAR_GROUPS = 20
PASS_MARK = 0.95  # share of shuffles the real names must beat
KEEP_SHARE = 0.5  # share of the advantage that must remain after removing one more commander
BOOT_REPS = 2000
SEED = 20261221
FOLD_KEY = {'decade': 'decade', 'year': 'year_group'}
WEIGHTINGS = ('battle', 'decade')
MAIN = ('all', 'no_napoleon', 'no_ottoman')
SIDES = ('a', 'b')

SPECS = {
    'force': {},
    'nation': {'include_nation': True, 'nation_sd': 1.0},
    'command': {'include_command': True, 'theta_sd': 1.0},
    'joint': {'include_nation': True, 'include_command': True, 'nation_sd': 1.0, 'theta_sd': 1.0},
    'tight': {'include_nation': True, 'include_command': True, 'nation_sd': 1.0, 'theta_sd': 0.5},
}
MODELS = tuple(SPECS)
PUBLISHED_NAMES = {
    'force': 'force_only',
    'nation': 'force_plus_nation',
    'command': 'force_plus_command',
    'joint': 'force_plus_nation_plus_command',
}
# A shuffle test is (version, folds, kind of shuffle). 'decade' and 'year' shuffle commander names among the
# sides one nation fought in the same decade or year; 'sides' swaps a battle's two nation names at random.
COMMANDER_TEST = ('no_napoleon', 'year', 'decade')
COMMANDER_REACH = ('no_napoleon', 'decade', 'decade')
NATION_TEST = ('no_ottoman', 'decade', 'sides')
SHUFFLES = {
    COMMANDER_TEST: 999,
    COMMANDER_REACH: 999,
    NATION_TEST: 999,
    ('no_napoleon', 'year', 'year'): 399,
    ('all', 'year', 'decade'): 399,
    ('all', 'decade', 'sides'): 399,
}
SHUFFLES_ONE_MORE = 99
# For each kind of shuffle: the model that uses the shuffled names, and the same model without them.
COMPARED = {'decade': ('tight', 'nation'), 'year': ('tight', 'nation'), 'sides': ('joint', 'command')}
# Reading names for Bodart's printed labels, for display only.
NAMES = {
    'napoleon i': 'Napoleon',
    'masséna': 'Masséna',
    'erzhz karl v österreich': 'Archduke Karl',
    'moreau': 'Moreau',
    'soult': 'Soult',
    'suchet': 'Suchet',
    'fh v kray': 'Kray',
    'gouvion st cyr': 'Gouvion Saint-Cyr',
    'lord wellington': 'Wellington',
}


# ---------- versions of the cohort (no outcome is read here) ----------

def testable(rows, scheme):
    """Per battle: did at least one of its commanders also fight in another fold?"""
    key, folds = FOLD_KEY[scheme], defaultdict(set)
    for r in rows:
        for side in SIDES:
            folds[r[side]].add(r[key])
    return [any(folds[r[side]] - {r[key]} for side in SIDES) for r in rows]


def with_year_groups(rows, groups):
    group_of = {year: g for g, years in enumerate(groups) for year in years}
    return [{**r, 'year_group': group_of[r['year']]} for r in rows]


def _scenario(rows, name, label, commanders=(), nations=()):
    commanders, nations = set(commanders), set(nations)
    removed = [r['id'] for r in rows
               if {r['a'], r['b']} & commanders or {r['nation_a'], r['nation_b']} & nations]
    gone = set(removed)
    kept = [r for r in rows if r['id'] not in gone]
    return {
        'id': name,
        'label': label,
        'removed_commanders': sorted(commanders),
        'removed_nations': sorted(nations),
        'battles': len(kept),
        'folds': {scheme: len({r[key] for r in kept}) for scheme, key in FOLD_KEY.items()},
        'testable': {scheme: sum(testable(kept, scheme)) for scheme in FOLD_KEY},
        'removed_ids': removed,
    }


def one_more(commander):
    """Version id for removing Napoleon and one other major commander."""
    return f'no_napoleon+{commander}'


def prepare_scenarios(root):
    root = Path(root)
    rows = read_json(root / PARENT)['rows']
    bc.require(len({r['id'] for r in rows}) == len(rows), 'duplicate battle id in parent cohort', prefix=PREFIX)
    years = sorted({r['year'] for r in rows})
    groups = [years[g::YEAR_GROUPS] for g in range(YEAR_GROUPS)]
    rows = with_year_groups(rows, groups)
    battles = Counter(r[side] for r in rows for side in SIDES)
    major = sorted((c for c, n in battles.items() if n >= MAJOR_MIN_BATTLES), key=lambda c: (-battles[c], c))
    bc.require(major[0] == NAPOLEON and set(major) == set(NAMES), 'unexpected major commanders', prefix=PREFIX)
    scenarios = [
        _scenario(rows, 'all', 'All battles'),
        _scenario(rows, 'no_napoleon', 'Without Napoleon', commanders=[NAPOLEON]),
        _scenario(rows, 'no_ottoman', 'Without the Ottomans', nations=[OTTOMANS]),
    ]
    scenarios += [
        _scenario(rows, one_more(c), f'Without Napoleon and {NAMES[c]}', commanders=[NAPOLEON, c])
        for c in major[1:]
    ]
    return {
        'kind': 'bodart-commander-robustness-scenarios',
        'version': 1,
        'parent_battles': len(rows),
        'major_commander_min_battles': MAJOR_MIN_BATTLES,
        'major_commanders': [{'commander': c, 'battles': battles[c]} for c in major],
        'year_groups': groups,
        'scenarios': scenarios,
        'input_sha256': {PARENT: digest(root / PARENT)},
    }


def version_rows(rows, scenarios):
    """{version id: its battles, in parent order}, each with its year group."""
    rows, out = with_year_groups(rows, scenarios['year_groups']), {}
    for s in scenarios['scenarios']:
        gone = set(s['removed_ids'])
        out[s['id']] = [r for r in rows if r['id'] not in gone]
    return out


# ---------- held-out predictions and shuffled names ----------

def folds_of(rows, scheme):
    folds = defaultdict(list)
    for i, r in enumerate(rows):
        folds[r[FOLD_KEY[scheme]]].append(i)
    return folds


def held_out(rows, scheme, model, tol=None):
    """Held-out probability that side a won, for each battle.

    With `tol`, fits stop at that looser tolerance and begin from the all-battle fit, which is faster.
    """
    options = dict(SPECS[model])
    if tol is not None:
        options |= {'tol': tol, 'start': bc.fit_regularized_logistic(rows, tol=tol, **SPECS[model])}
    probs = [0.0] * len(rows)
    for held in folds_of(rows, scheme).values():
        out = set(held)
        fit = bc.fit_regularized_logistic([r for i, r in enumerate(rows) if i not in out], **options)
        for i in held:
            probs[i] = bc.predict_regularized_logistic(fit, rows[i])
    return probs


def loss(rows, probs):
    return bc.score_binary_predictions(rows, probs)['battle_log_loss']


def shuffle_names(rows, within, seed):
    """Shuffle commander names among the sides fought by the same nation in the same `within` period.

    Outcomes, forces and nations stay put, and each name keeps its number of battles in the period.
    """
    rng, places = random.Random(seed), defaultdict(list)
    for i, r in enumerate(rows):
        for side in SIDES:
            places[r[f'nation_{side}'], r[within]].append((i, side))
    out = [dict(r) for r in rows]
    for group in sorted(places):
        own = places[group]
        keys = [rng.random() for _ in own]
        for (i, side), j in zip(own, sorted(range(len(own)), key=keys.__getitem__)):
            source, source_side = own[j]
            out[i][side] = rows[source][source_side]
    return out


def swap_nations(rows, seed):
    """Swap the two nation names of a battle with probability one half; everything else stays put."""
    rng = random.Random(seed)
    return [{**r, 'nation_a': r['nation_b'], 'nation_b': r['nation_a']} if rng.random() < 0.5 else r for r in rows]


def shuffled_loss(rows, test, index, tol=1e-6):
    """Held-out log loss per battle after shuffle number `index` of the test's names."""
    _, scheme, kind = test
    seed = '/'.join(map(str, (SEED, *test, index)))
    shuffled = swap_nations(rows, seed) if kind == 'sides' else shuffle_names(rows, kind, seed)
    return loss(shuffled, held_out(shuffled, scheme, COMPARED[kind][0], tol))


def _work(task, versions):
    job, version, scheme, what, *index = task
    if job == 'fit':
        return held_out(versions[version], scheme, what)
    return shuffled_loss(versions[version], (version, scheme, what), *index)


def shuffle_plan(major):
    return {**SHUFFLES, **{(one_more(c), *COMMANDER_TEST[1:]): SHUFFLES_ONE_MORE for c in major if c != NAPOLEON}}


def compute(versions, major, workers=None):
    """Every fit of the experiment: held-out predictions with real names, and losses with shuffled names."""
    plan = shuffle_plan(major)
    fits = [('fit', v, scheme, m) for v in MAIN for scheme in FOLD_KEY for m in MODELS]
    fits += [('fit', v, scheme, m) for v, scheme, kind in plan if v not in MAIN for m in COMPARED[kind]]
    shuffles = [('shuffle', *test, i) for test, n in plan.items() for i in range(n)]
    done = dict(zip(fits + shuffles, pmap(_work, fits + shuffles, versions, workers)))
    predictions = {v: {scheme: {m: done['fit', v, scheme, m] for m in MODELS} for scheme in FOLD_KEY} for v in MAIN}
    tests = []
    for (v, scheme, kind), n in plan.items():
        real, base = (loss(versions[v], done['fit', v, scheme, m]) for m in COMPARED[kind])
        tests.append({
            'version': v, 'folds': scheme, 'shuffle': kind, 'battles': len(versions[v]), 'real': real - base,
            'shuffled': [done['shuffle', v, scheme, kind, i] - base for i in range(n)],
        })
    return predictions, tests


# ---------- summary and verdict ----------

def contrast(rows, new, ref):
    """Observed change in held-out log loss (new minus ref) and its decade-resampling interval."""
    after, before = bc.score_binary_predictions(rows, new), bc.score_binary_predictions(rows, ref)
    boot = bc.bootstrap_cluster_diff(rows, new, ref, reps=BOOT_REPS, seed=SEED)
    parts = {w: {
        'change': after[f'{w}_log_loss'] - before[f'{w}_log_loss'],
        'low': boot[f'{w}_log_loss_delta']['ci95_low'],
        'high': boot[f'{w}_log_loss_delta']['ci95_high'],
    } for w in WEIGHTINGS}
    return {'battles': len(rows), **parts}


def shuffle_result(test):
    """Compare the change with real names with its distribution over shuffled names."""
    real, shuffled = test['real'], test['shuffled']
    mean = math.fsum(shuffled) / len(shuffled)
    worse = sum(s > real for s in shuffled)
    return {
        **{k: test[k] for k in ('version', 'folds', 'shuffle', 'battles')},
        'shuffles': len(shuffled),
        'change': real,
        'shuffled_mean': mean,
        'advantage': mean - real,
        'beaten': worse / len(shuffled),
    }


def gain_shares(rows, new, ref, commanders):
    """How much of the total change in log loss falls in battles involving each commander."""
    def cost(p, y):
        return -math.log(p if y else 1.0 - p)

    changes = [cost(n, r['y']) - cost(o, r['y']) for r, n, o in zip(rows, new, ref)]
    total, out = math.fsum(changes), []
    for c in commanders:
        own = [d for r, d in zip(rows, changes) if c in (r['a'], r['b'])]
        out.append({'commander': c, 'battles': len(own), 'share': math.fsum(own) / total})
    return out


def summarise(versions, predictions, tests, major):
    """Every reported number, from the saved predictions and shuffled losses alone."""
    log_loss, commanders, nation = {}, {}, {}
    for v in MAIN:
        rows = versions[v]
        for scheme in FOLD_KEY:
            p = predictions[v][scheme]
            scores = {m: bc.score_binary_predictions(rows, p[m]) for m in MODELS}
            log_loss.setdefault(v, {})[scheme] = {
                m: {w: s[f'{w}_log_loss'] for w in WEIGHTINGS} for m, s in scores.items()}
            commanders.setdefault(v, {})[scheme] = {m: contrast(rows, p[m], p['nation']) for m in ('joint', 'tight')}
            nation.setdefault(v, {})[scheme] = contrast(rows, p['joint'], p['command'])
    results = [shuffle_result(t) for t in tests]
    whole = _find(results, COMMANDER_TEST)['advantage']
    for r in results:
        if '+' in r['version']:
            r['share_kept'] = r['advantage'] / whole if whole > 0 else None
    return {
        'log_loss': log_loss,
        'commander_change': commanders,
        'nation_change': nation,
        'shuffle_results': results,
        'gain_shares': {scheme: gain_shares(versions['all'], predictions['all'][scheme]['joint'],
                                            predictions['all'][scheme]['nation'], major) for scheme in FOLD_KEY},
        'verdict': decide(results),
    }


def _find(results, test):
    return next(r for r in results if (r['version'], r['folds'], r['shuffle']) == test)


def decide(results):
    """The fixed decision rules, applied to the shuffle results."""
    def names_help(r):
        return {'real_names_beat_shuffles': r['beaten'] >= PASS_MARK and r['advantage'] > 0, 'lowers_loss': r['change'] < 0}

    commanders, nation = names_help(_find(results, COMMANDER_TEST)), names_help(_find(results, NATION_TEST))
    leaning = [r['version'] for r in results if r.get('share_kept') is not None and r['share_kept'] < KEEP_SHARE]
    return {
        'commanders': {**commanders, 'versions_below_half': leaning, 'pass': all(commanders.values()) and not leaning,
                       'reach_other_decades': _find(results, COMMANDER_REACH)['beaten'] >= PASS_MARK},
        'nation': {**nation, 'pass': all(nation.values())},
    }


def check_published(published, log_loss):
    """The decade folds on all battles must reproduce the published nation-confounding losses."""
    for model, name in PUBLISHED_NAMES.items():
        for w in WEIGHTINGS:
            bc.require(
                math.isclose(published['metrics'][name][f'{w}_log_loss'], log_loss['all']['decade'][model][w],
                             rel_tol=0.0, abs_tol=1e-6),
                f'{name} does not reproduce its published {w} log loss', prefix=PREFIX)


def _bindings(root):
    return {path: digest(root / path) for path in (PARENT, SCENARIOS, SIMULATION, DESIGN, PUBLISHED)}


def _inputs(root):
    rows, scenarios = read_json(root / PARENT)['rows'], read_json(root / SCENARIOS)
    return rows, scenarios, version_rows(rows, scenarios), [m['commander'] for m in scenarios['major_commanders']]


def run_experiment(root):
    root = Path(root)
    rows, scenarios, versions, major = _inputs(root)
    predictions, tests = compute(versions, major)
    summary = summarise(versions, predictions, tests, major)
    check_published(read_json(root / PUBLISHED), summary['log_loss'])
    return {
        'kind': 'bodart-commander-robustness-run',
        'version': 1,
        'git_rev': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip(),
        'input_sha256': _bindings(root),
        'seed': SEED,
        'bootstrap_reps': BOOT_REPS,
        'pass_mark': PASS_MARK,
        'scenarios': scenarios['scenarios'],
        **summary,
        'battles': [{k: r[k] for k in ROW_FIELDS} for r in version_rows(rows, scenarios)['all']],
        'predictions': predictions,
        'shuffle_tests': tests,
    }


# ---------- report ----------

ROW_FIELDS = ('id', 'year', 'year_group', 'decade', 'place', 'a', 'b', 'nation_a', 'nation_b', 'x', 'y')


def _interval(part):
    return f"`{part['change']:+.4f}` [`{part['low']:+.4f}`, `{part['high']:+.4f}`]"


def _change_row(label, c):
    return f"| {label} | {c['battles']} | {_interval(c['battle'])} | {_interval(c['decade'])} |"


def _beaten(r):
    """Share of shuffles beaten, rounded down so that a near miss never reads as reaching the pass mark."""
    return f"`{math.floor(r['beaten'] * 1000) / 10:.1f}%`"


def _count(r):
    return f"{round(r['beaten'] * r['shuffles'])} of {r['shuffles']}"


def _shuffle_row(label, r):
    return (f"| {label} | {r['battles']} | `{r['change']:+.4f}` | `{r['shuffled_mean']:+.4f}` "
            f"| `{r['advantage']:+.4f}` | {_beaten(r)} ({_count(r)}) |")


def _second(version):
    return NAMES[version.split('+', 1)[1]]


def _reasons(verdict, what, mark):
    out = []
    if not verdict['real_names_beat_shuffles']:
        out.append(f'the real names did not beat {mark * 100:g}% of shuffles')
    if not verdict['lowers_loss']:
        out.append(f'adding {what} did not lower held-out loss')
    if verdict.get('versions_below_half'):
        out.append('less than half of the advantage remained without '
                   + ' or without '.join(_second(v) for v in verdict['versions_below_half']))
    return f"The test failed because {'; and '.join(out)}."


def verdict_lines(run):
    """The two verdicts and what each means for v6, for every outcome the design allows."""
    results, commanders, nation = run['shuffle_results'], run['verdict']['commanders'], run['verdict']['nation']
    main, reach, swaps = (_find(results, t) for t in (COMMANDER_TEST, COMMANDER_REACH, NATION_TEST))
    facts = (f"Without Napoleon, predicting each battle from other years, the real commander names did better than "
             f"{_beaten(main)} of shuffles ({_count(main)}), and adding commanders changed log loss by `{main['change']:+.4f}` per battle.")
    if commanders['pass']:
        carries = commanders['reach_other_decades']
        lines = [
            f"- **Commanders pass{'' if carries else ', for other years but not across decades'}.** {facts} At least half "
            f"of the advantage remained whichever second commander was removed. Predicting from other decades, the real "
            f"names beat {_beaten(reach)} of shuffles, so the ratings {'also carry' if carries else 'are not shown to carry'} "
            f"across decades.",
            '  - Recommendation for v6: rank commanders on top of force + nation, with prior SD 0.5'
            + ('.' if carries else ', and say the ratings are supported for other years but not across decades.'),
        ]
    else:
        lines = [
            f"- **Commanders fail.** {facts} {_reasons(commanders, 'commanders', run['pass_mark'])}",
            '  - Recommendation for v6: do not rank commanders; keep their numbers as description only.',
        ]
    facts = (f"Without the Ottoman battles, predicting each battle from other decades, the real nation names did better "
             f"than {_beaten(swaps)} of shuffles ({_count(swaps)}), and adding nation changed log loss by `{swaps['change']:+.4f}` per battle.")
    if nation['pass']:
        lines += [f'- **Nation passes.** {facts}', '  - Recommendation for v6: include nation.']
    else:
        lines += [f"- **Nation fails.** {facts} {_reasons(nation, 'nation', run['pass_mark'])}",
                  "  - Recommendation for v6: nation's place goes back to the owner."]
    return lines


def render_report(run):
    by_id = {s['id']: s for s in run['scenarios']}
    results, change, nation = run['shuffle_results'], run['commander_change'], run['nation_change']
    within_year = _find(results, ('no_napoleon', 'year', 'year'))
    interval_head = ['| Battles scored | N | Per battle [95% interval] | Decades equal [95% interval] |',
                     '|---|---:|---|---|']
    lines = [
        '# Bodart commander robustness test (`bodart-commander-robustness-v1`)',
        '',
        'Primary-verified test of two published gains from '
        '[`bodart-nation-confounding-v1`](bodart-nation-confounding-v1.md): whether commanders other than Napoleon '
        'improve held-out predictions, and whether nation does without the Ottoman battles. The '
        f'[design](../{DESIGN}) and its pass rules were committed before fitting.',
        '',
        '## Verdict',
        '',
        *verdict_lines(run),
        '',
        'Admission to v6 remains an owner decision. Changes are in held-out log loss, so negative means the added '
        'term helps.',
        '',
        '## Do commander names matter?',
        '',
        'Commander names are shuffled among the battles one nation fought in the same decade, and the model is refitted. '
        'If who commanded matters, the real names should predict better than almost every shuffle.',
        '',
        '| Test | N | Change, real names | Average change, shuffled | Advantage of real names | Shuffles beaten |',
        '|---|---:|---:|---:|---:|---:|',
        _shuffle_row('**Without Napoleon, from other years (deciding)**', _find(results, COMMANDER_TEST)),
        _shuffle_row('Without Napoleon, from other decades', _find(results, COMMANDER_REACH)),
        _shuffle_row('Without Napoleon, from other years, shuffled only within one year', within_year),
        _shuffle_row('All battles, from other years', _find(results, ('all', 'year', 'decade'))),
        '',
        'Shuffling only within one year is a side check that decides nothing. It can move fewer names, so it is a weaker '
        'test' + ('.' if within_year['beaten'] >= run['pass_mark'] else
                  ', but its result leaves open that part of the gain reflects when a commander served rather than who they were.'),
        '',
        '## Does one other commander carry it?',
        '',
        'The deciding test again, with a second major commander removed as well. The rule needs at least half of the '
        'advantage to remain each time.'
        + ('' if run['verdict']['commanders']['real_names_beat_shuffles'] else
           ' The real names did not clearly beat shuffled ones, so these shares compare small, uncertain numbers.'),
        '',
        '| Also removed | N | Advantage of real names | Share kept | Shuffles beaten |',
        '|---|---:|---:|---:|---:|',
    ]
    for r in results:
        if '+' in r['version']:
            kept = '—' if r['share_kept'] is None else f"`{r['share_kept'] * 100:.0f}%`"
            lines.append(f"| {_second(r['version'])} | {r['battles']} | `{r['advantage']:+.4f}` | {kept} "
                         f"| {_beaten(r)} ({_count(r)}) |")
    lines += [
        '',
        '## What commanders add to force + nation',
        '',
        'SD 1.0 is the published commander prior and SD 0.5 the tighter one used in the shuffle tests. Intervals '
        'resample whole decades. Zero is not a neutral mark: names that carry no information raise loss, as the '
        'shuffled averages above show.',
        '',
        *interval_head,
        _change_row('All battles, other decades, SD 1.0 (published)', change['all']['decade']['joint']),
        _change_row('All battles, other years, SD 1.0', change['all']['year']['joint']),
        _change_row('All battles, other years, SD 0.5', change['all']['year']['tight']),
        _change_row('Without Napoleon, other decades, SD 1.0', change['no_napoleon']['decade']['joint']),
        _change_row('Without Napoleon, other decades, SD 0.5', change['no_napoleon']['decade']['tight']),
        _change_row('Without Napoleon, other years, SD 1.0', change['no_napoleon']['year']['joint']),
        _change_row('Without Napoleon, other years, SD 0.5', change['no_napoleon']['year']['tight']),
        '',
        '## Who carries the published gain',
        '',
        'Share of the SD 1.0 commander gain on all battles that falls in battles involving each major commander (at '
        f'least {MAJOR_MIN_BATTLES} battles). A battle between two of them counts for both, so shares do not add to 100%.',
        '',
        '| Commander | Bodart label | Battles | Other decades | Other years |',
        '|---|---|---:|---:|---:|',
    ]
    for d, y in zip(run['gain_shares']['decade'], run['gain_shares']['year']):
        lines.append(f"| {NAMES[d['commander']]} | `{d['commander']}` | {d['battles']} "
                     f"| `{d['share'] * 100:+.1f}%` | `{y['share'] * 100:+.1f}%` |")
    lines += [
        '',
        '## Do nation names matter?',
        '',
        "In each shuffle, every battle has an even chance of having its two nation names swapped. If nations differ in "
        "a lasting way, the real names should predict other decades better than almost every shuffle.",
        '',
        '| Test | N | Change, real names | Average change, swapped | Advantage of real names | Shuffles beaten |',
        '|---|---:|---:|---:|---:|---:|',
        _shuffle_row('**Without the Ottomans, from other decades (deciding)**', _find(results, NATION_TEST)),
        _shuffle_row('All battles, from other decades', _find(results, ('all', 'decade', 'sides'))),
        '',
        '## What nation adds to force + commander',
        '',
        *interval_head,
        _change_row('All battles, other decades (published)', nation['all']['decade']),
        _change_row('Without the Ottomans, other decades', nation['no_ottoman']['decade']),
        _change_row('All battles, other years', nation['all']['year']),
        _change_row('Without the Ottomans, other years', nation['no_ottoman']['year']),
        '',
        '## Held-out log loss by model',
        '',
        'Per battle; equal odds score `0.6931`. A battle is testable when at least one of its commanders also fought '
        f'in another fold. Years are held out in {YEAR_GROUPS} groups of years at least {YEAR_GROUPS} apart.',
        '',
        '| Version | Predicted from | Testable | Force | + nation | + commander | + both, SD 1.0 | + both, SD 0.5 |',
        '|---|---|---:|---:|---:|---:|---:|---:|',
    ]
    for v in MAIN:
        for scheme in FOLD_KEY:
            cells = ' | '.join(f"`{run['log_loss'][v][scheme][m]['battle']:.4f}`" for m in MODELS)
            lines.append(f"| {by_id[v]['label']} | other {scheme}s | {by_id[v]['testable'][scheme]}/{by_id[v]['battles']} "
                         f"| {cells} |")
    lines += [
        '',
        '## Limits',
        '',
        '- The test cannot separate a commander from the particular army they led for several years.',
        '- A failed test means a gain is not shown on these battles. The design gives the simulated chance of missing a '
        'real one.',
        '- Shuffling and removal work on printed command labels. The parent leaves out 13 battles with no usable nation text.',
        '- Three decades hold 348 of the 611 battles, so intervals from resampling decades are approximate.',
        '- Part of both answers was known before the design was written; the design says which part.',
        '- Bodart is the only compiler. This is prediction, not a causal effect or wins above replacement.',
        '',
        '## Provenance',
        '',
        f'- Design: [`{DESIGN}`](../{DESIGN}); simulations behind its rule: [`{SIMULATION}`](../{SIMULATION})',
        f'- Versions, year groups and removed battles: [`{SCENARIOS}`](../{SCENARIOS})',
        f'- Parent cohort (`{by_id["all"]["battles"]}` battles): [`{PARENT}`](../{PARENT})',
        f'- Held-out predictions: [`{CSV_OUT}`](../{CSV_OUT}); full run: [`{RUN}`](../{RUN})',
        f"- Seed `{run['seed']}`; `{run['bootstrap_reps']}` decade resamples for each interval",
        f"- Base Git commit before fit: `{run['git_rev']}`",
        '',
    ]
    return '\n'.join(lines)


def render_csv(run):
    """One line per battle, main version and kind of fold, with every model's held-out probability."""
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator='\n')
    writer.writerow(['version', 'predicted_from', *ROW_FIELDS, 'testable', *(f'p_{m}' for m in MODELS)])
    removed = {s['id']: set(s['removed_ids']) for s in run['scenarios']}
    for v in MAIN:
        rows = [r for r in run['battles'] if r['id'] not in removed[v]]
        for scheme in FOLD_KEY:
            columns = [run['predictions'][v][scheme][m] for m in MODELS]
            for r, seen, *probs in zip(rows, testable(rows, scheme), *columns):
                writer.writerow([v, f'other {scheme}s', *(r[k] for k in ROW_FIELDS), int(seen), *probs])
    return buf.getvalue()


# ---------- offline check ----------

def _refit(test, versions):
    """Losses for one shuffle test, fitted again: names left out, real names, first shuffle."""
    version, scheme, kind = test
    rows = versions[version]
    real, base = (loss(rows, held_out(rows, scheme, m)) for m in COMPARED[kind])
    return base, real, shuffled_loss(rows, test, 0)


def verify(root):
    root = Path(root)
    bc.require(bc.cohort_matches(prepare_scenarios(root), read_json(root / SCENARIOS)), 'scenario file out of date',
               prefix=PREFIX)
    run = read_json(root / RUN)
    bc.verify_input_bindings(root, run['input_sha256'], _bindings(root), prefix=PREFIX)
    _, _, versions, major = _inputs(root)
    tests = {(t['version'], t['folds'], t['shuffle']): t for t in run['shuffle_tests']}
    bc.require({k: len(t['shuffled']) for k, t in tests.items()} == shuffle_plan(major), 'shuffles missing', prefix=PREFIX)
    summary = summarise(versions, run['predictions'], run['shuffle_tests'], major)
    for key, value in summary.items():
        bc.require(bc.approx_equal(run[key], value), f'{key} does not follow from the saved run', prefix=PREFIX)
    check_published(read_json(root / PUBLISHED), summary['log_loss'])
    # The tolerances allow for another machine taking one solver step more or fewer.
    for (test, t), (base, real, first) in zip(tests.items(), pmap(_refit, list(tests), versions)):
        version, scheme, kind = test
        bc.require(math.isclose(t['real'], real - base, abs_tol=1e-7)
                   and math.isclose(t['shuffled'][0], first - base, abs_tol=1e-5), f'refit differs for {test}', prefix=PREFIX)
        if version in MAIN:
            for m, refitted in zip(COMPARED[kind], (real, base)):
                bc.require(math.isclose(loss(versions[version], run['predictions'][version][scheme][m]), refitted, abs_tol=1e-7),
                           f'saved predictions disagree with a refit for {test}', prefix=PREFIX)
    bc.require((root / REPORT).read_text(encoding='utf-8') == render_report(run), 'report out of date', prefix=PREFIX)
    bc.require((root / CSV_OUT).read_text(encoding='utf-8') == render_csv(run), 'csv out of date', prefix=PREFIX)


def main(argv=None):
    bc.run_experiment_cli(
        __doc__,
        prepare_fn=prepare_scenarios,
        run_fn=run_experiment,
        render_md_fn=render_report,
        render_csv_fn=render_csv,
        verify_fn=verify,
        cohort_path=SCENARIOS,
        run_path=RUN,
        report_path=REPORT,
        csv_path=CSV_OUT,
        argv=argv,
    )


if __name__ == '__main__':
    main()
