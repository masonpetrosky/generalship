"""One test of the next ratings' model on every battle it has never seen: 69 new ones and the reserved ones of 1814-1815.

The design is docs/bodart-final-test-v1.md. `--prepare` builds the list of new battles. `--predict` works out every chance,
and what the test can show, without reading who won. `--run` compares the chances with the winners, once. `--write`
rewrites the report and table. The default action checks again whatever has been done so far.
"""

import argparse
import csv
import io
import math
import random
import subprocess
from collections import Counter
from functools import partial
from itertools import compress
from pathlib import Path

from . import bodart_commander_robustness as rb
from . import bodart_common as bc
from . import bodart_joint_commands as jc
from . import bodart_last_pages as lp
from . import bodart_ratings as v1
from . import bodart_ratings_v6 as v6
from . import bodart_ratings_v7 as v7
from . import bodart_spreads as sp
from . import bodart_tyw as tyw
from .parallel import pmap
from .sources import digest, read_csv, read_json, write_json

READINGS = 'data/bodart/final-test-v1/readings.json'
DECISIONS = 'data/bodart/final-test-v1/decisions.json'
BATTLES = 'data/bodart/final-test-v1/battles.json'
PREDICTIONS = 'data/bodart/final-test-v1/predictions.json'
DESIGN = 'docs/bodart-final-test-v1.md'
RUN = 'artifacts/bodart-final-test-v1.json'
REPORT = 'artifacts/bodart-final-test-v1.md'
CSV_OUT = 'artifacts/bodart-final-test-v1.csv'
LOG = 'docs/research-log.md#one-test-on-every-battle-the-model-had-never-seen-bodart-final-test-v1-2026-12-22'

NONE = 0.01  # the spread of a part that a model goes without: one step turns even odds into 50.25%
MODELS = {  # the spreads each model holds fixed; it estimates the others
    'troops': dict.fromkeys(sp.PARTS, NONE),
    'nation': {'commander': NONE, 'campaign': NONE},
    'v7': sp.AS_V7[0],
    'new': {},
}
QUESTIONS = {'commanders': 'nation', 'whole': 'troops', 'spreads': 'v7'}  # the simpler model the new one has to beat
CHAINS, SWEEPS, THIN = 8, (3000, 500), 20  # chains per model, (all steps, dropped at the start), every how many steps are saved
EARLY = 20  # every chain also saves its values after this many steps, so that a check can repeat its start
WORLDS = 10000  # invented results of the new battles, for each model
SHUFFLES, SHUFFLE_SWEEPS, SHUFFLE_WORLDS = 999, (90, 10), 500
NUMBERS = 6  # a saved draw starts with the slope for troop numbers, the four spreads and the half-life
TOLERANCE = 1e-6

require = partial(bc.require, prefix='Bodart final test')


# ---------- the battles ----------

def reserved_land_battles(root):
    """The reserved entries that are land battles by v7's entry rule, which looks at the heading only."""
    table = {r['id']: r for r in read_csv(root / tyw.BULK_CSV)}
    return v7.land_battles(table) & set(read_json(root / v1.RESERVATION)['reserved_final'])


def old_battles(root):
    """v7's 888 battles. The 13 it held from machine-read text are replaced by their checked readings, which changes one number."""
    checked = {r['id']: r for r in lp.rows(root)[1]}
    return [checked.get(r['id'], r) for r in read_json(root / v7.COHORT)['rows']]


def keep_apart(row, apart):
    """The battle with its own label for a man whose index entry may stand for two."""
    for s in v7.SIDES:
        people = [apart.pop((row['id'], u), u) for u in sp.team(row, s)]
        row = {**row, s: ' & '.join(people), **({'joint_' + s: people} if len(people) > 1 else {})}
    return row


def reserved_battles(root):
    """The usable reserved battles, in the form of v7's list."""
    readings, record = {c['id']: c for c in read_json(root / READINGS)['entries']}, read_json(root / DECISIONS)
    registry = v7.source_registry_with_v7(root)
    require(set(readings) == reserved_land_battles(root), 'the readings are not the reserved land battles')
    for c in readings.values():
        lp.check_reading(c, registry)
    return jc.build(root, readings, record, 'bodart-final-test-v1')


def new_battles(root):
    """Every usable battle v7 lacks, each with the group it is reported in."""
    apart = {(d['id'], d['commander']): d['as'] for d in read_json(root / DECISIONS)['kept_apart']}
    campaign = {i: name for name, ids in read_json(root / v1.RESERVATION)['frozen_groups'].items() for i in ids}
    parts = {'joint': jc.rows(root), 'pages': lp.rows(root)[0], None: reserved_battles(root)}
    rows = [{**keep_apart(r, apart), 'group': name or campaign[r['id']]} for name, own in parts.items() for r in own]
    require(not apart, 'a man kept apart is not in the list')
    require(len({r['id'] for r in rows}) == len(rows), 'a battle is listed twice')
    return rows


def known_sides(old, new):
    """How many sides of each new battle have a commander with an old battle."""
    known = {r[s] for r in old for s in v7.SIDES}
    return [sum(any(u in known for u in sp.team(r, s)) for s in v7.SIDES) for r in new]


def prepare(root):
    root = Path(root)
    old, new, decisions = old_battles(root), new_battles(root), read_json(root / DECISIONS)
    require(not {r['id'] for r in old} & {r['id'] for r in new}, 'a new battle is an old one')
    sources = (READINGS, DECISIONS, jc.READINGS, jc.DECISIONS, lp.READINGS, lp.DECISIONS, v7.COHORT, v7.INDEX, v7.IDENTITIES, v1.RESERVATION, DESIGN)
    return {'kind': 'bodart-final-test-battles', 'version': 1, 'input_sha256': {p: digest(root / p) for p in sources},
            'old_battles': len(old), 'new_battles': len(new), 'reserved_left_out': decisions['left_out'], 'rows': new}


# ---------- the predictions: nothing here reads who won a new battle ----------

def chain(task, shared, length=None):
    """One chain of one model: its saved draws as text, each the model's numbers and then the log-odds of every new battle."""
    (name, number), (old, new) = task, shared
    (sweeps, dropped), held = length or SWEEPS, MODELS[name]
    model, rng = sp.Model(sp.blind(old) + sp.blind(new)), random.Random(f'{rb.SEED}/final/{name}/{number}')
    won = [r['y'] for r in old] + [None] * len(new)
    state, early, saved = ([0.0] * len(won), {**sp.START[0], **held}, sp.START[1]), '', []
    for n in range(1, sweeps + 1):
        state, ratings = model.sweep(state, won, rng, len(held) < len(sp.PARTS), held)
        if n == EARLY or n > dropped and (n - dropped) % THIN == 0:
            odds, spreads, half_life = state
            values = (ratings[0], *(spreads[p] for p in sp.PARTS), half_life, *odds[len(old):])
            line = ' '.join(f'{v:.2f}'.removesuffix('.00') for v in values)
            early = line if n == EARLY else early
            saved += [line] if n > dropped else []
    return {'early': early, 'draws': saved}


def numbers(lines):
    return [[float(v) for v in line.split()] for line in lines]


def average_chances(odds):
    """The chance that side a wins each new battle, averaged over the draws."""
    return [math.fsum(map(bc.sigmoid, own)) / len(odds) for own in zip(*odds)]


def v7_chances(old, new):
    """What v7's method, its best estimates alone, gives each new battle. A joint command counts as the average of its men."""
    fit = bc.fit_regularized_logistic(old, **rb.SPECS['tight'])

    def side(r, s):
        people = sp.team(r, s)
        return fit['gamma'].get(r['nation_' + s], 0.0) + math.fsum(fit['theta'].get(u, 0.0) for u in people) / len(people)

    return [bc.sigmoid(fit['beta'] * r['x'] + side(r, 'a') - side(r, 'b')) for r in new]


def typical(lines):
    """The middle estimate of each spread, and the likeliest half-life, over the saved draws of a model."""
    columns = list(zip(*(d[1:NUMBERS] for d in numbers(lines))))
    return {p: sp.middle(c)[1] for p, c in zip(sp.PARTS, columns)}, Counter(columns[-1]).most_common(1)[0][0]


def shuffled_chances(i, shared, length=SHUFFLE_SWEEPS):
    """The new model's chances after the commander names of the old battles were shuffled among one nation's sides in the same
    decade, or with the real names if `i` is None. A short chain with the spreads held as they are."""
    old, new, spreads, half_life = shared
    rows = old if i is None else rb.shuffle_names(old, 'decade', f'{rb.SEED}/final/shuffle/{i}')
    model, rng, (sweeps, dropped) = sp.Model(sp.blind(rows) + sp.blind(new)), random.Random(f'{rb.SEED}/final/names/{i}'), length
    won, odds = [r['y'] for r in rows] + [None] * len(new), []
    state = [0.0] * len(won), spreads, half_life
    for n in range(sweeps):
        state, _ = model.sweep(state, won, rng, False)
        odds += [state[0][len(old):]] if n >= dropped else []
    return average_chances(odds)


def without_napoleon(rows):
    return [i for i, r in enumerate(rows) if v7.NAPOLEON not in (*sp.team(r, 'a'), *sp.team(r, 'b'))]


def worlds(odds, name, count=WORLDS):
    """Invented results of the new battles if this model is right: for each battle, whether side a wins."""
    rng = random.Random(f'{rb.SEED}/final/worlds/{name}')
    return [[rng.random() < bc.sigmoid(z) for z in rng.choice(odds)] for _ in range(count)]


def gains(better, simpler, results, use):
    """For each list of results: by how much the log loss, summed over the battles in `use`, is lower with the `better` chances."""
    base = math.fsum(math.log((1 - better[i]) / (1 - simpler[i])) for i in use)
    steps = [0.0] * len(better)
    for i in use:
        steps[i] = math.log(better[i] / (1 - better[i])) - math.log(simpler[i] / (1 - simpler[i]))
    return [base + math.fsum(compress(steps, won)) for won in results]


def larger_than(gain, others):
    """The share of the other gains that are smaller."""
    return sum(g < gain for g in others) / len(others)


def needed(others):
    """A gain passes if it is above this: larger than in 95% of the worlds in which the simpler model is right, and above zero."""
    return max(0.0, sorted(others)[math.ceil(rb.PASS_MARK * len(others)) - 1])


def too_low(others):
    """v8 goes back to v7's model if its gain over that model is below this: smaller than in 95% of the worlds in which the new
    model is right, and below zero."""
    return min(0.0, sorted(others)[len(others) - math.ceil(rb.PASS_MARK * len(others))])


def beaten_shuffles(real, shuffled, results, use):
    """For each list of results: the share of the shuffled name lists that predict it worse than the real names."""
    return [sum(g > 0 for g in own) / len(own) for own in zip(*(gains(real, other, results, use) for other in shuffled))]


def forecasts(predictions):
    """(the log-odds of the new battles in every saved draw of each model, and each model's chances)"""
    odds = {m: [d[NUMBERS:] for d in numbers(lines)] for m, lines in predictions['draws'].items()}
    return odds, {**{m: average_chances(own) for m, own in odds.items()}, 'v7': predictions['v7']}


def uses(rows):
    return {'all': range(len(rows)), 'without_napoleon': without_napoleon(rows)}


def outlook(predictions, rows):
    """What the test can show, worked out from the predictions alone. `passes` says how often each question would be answered
    with yes if one of the models were right, `expected` gives the average gain in that case."""
    odds, chances = forecasts(predictions)
    invented = {m: worlds(own, m) for m, own in odds.items()}
    questions, back = {}, {}
    for question, simpler in QUESTIONS.items():
        questions[question] = {}
        for name, use in uses(rows).items():
            by_truth = {m: gains(chances['new'], chances[simpler], own, use) for m, own in invented.items()}
            mark = needed(by_truth[simpler])
            questions[question][name] = {'battles': len(use), 'needed': mark, 'expected': {m: math.fsum(g) / len(g) for m, g in by_truth.items()},
                                         'passes': {m: sum(x > mark for x in g) / len(g) for m, g in by_truth.items()}}
            if (question, name) == ('spreads', 'all'):
                low = too_low(by_truth['new'])
                back = {'below': low, 'happens': {m: sum(x < low for x in g) / len(g) for m, g in by_truth.items()}}
    actual, *shuffled = numbers(predictions['shuffled'])
    check = {name: {m: sum(b >= rb.PASS_MARK for b in beaten_shuffles(actual, shuffled, own[:SHUFFLE_WORLDS], use)) / SHUFFLE_WORLDS
                    for m, own in invented.items()} for name, use in uses(rows).items()}
    return {'questions': questions, 'back_to_v7': back, 'shuffle_check': check}


def agreement(lines_of_chains):
    """The largest ratio of Gelman and Rubin over the slope, the spreads and the log-odds of the new battles; near 1 if the chains agree."""
    chains = [numbers(own) for own in lines_of_chains]
    varying = [n for n in range(len(chains[0][0])) if len({d[n] for own in chains for d in own}) > 1]
    return max(sp.disagreement([[d[n] for d in own] for own in chains]) for n in varying)


def _settings():
    return {'chains': CHAINS, 'sweeps': list(SWEEPS), 'thin': THIN, 'worlds': WORLDS, 'shuffles': SHUFFLES, 'held_spreads': MODELS}


def _clean_revision(root, message):
    git = partial(subprocess.check_output, cwd=root, text=True)
    require(not git(['git', 'status', '--porcelain']), message)
    return git(['git', 'rev-parse', 'HEAD']).strip()


def predict(root):
    """Every chance, and what the test can show. It needs a clean commit of the design, code and list of battles."""
    root = Path(root)
    require(not (root / PREDICTIONS).exists(), 'the predictions exist; preserve them')
    revision = _clean_revision(root, 'commit the design, code and list of battles first')
    old, rows = old_battles(root), _listed(root)
    new = sp.blind(rows)
    tasks = [(m, i) for i in range(CHAINS) for m in MODELS]
    done = dict(zip(tasks, pmap(chain, tasks, (old, new))))
    draws = {m: [line for i in range(CHAINS) for line in done[m, i]['draws']] for m in MODELS}
    names = pmap(shuffled_chances, [None, *range(SHUFFLES)], (old, new, *typical(draws['new'])))
    out = {'kind': 'bodart-final-test-predictions', 'version': 1, 'git_rev': revision, 'input_sha256': _bindings(root, BATTLES), 'settings': _settings(),
           'agreement': {m: agreement([done[m, i]['draws'] for i in range(CHAINS)]) for m in MODELS},
           'v7': [round(p, 6) for p in v7_chances(old, new)], 'shuffled': [' '.join(f'{p:.4f}' for p in own) for own in names],
           'early': {f'{m}/{i}': done[m, i]['early'] for m, i in tasks}, 'draws': draws}
    chances = forecasts(out)[1]
    readable = [{'id': r['id'], 'year': r['year'], 'place': r['place'], 'side_a': r['a'], 'side_b': r['b'],
                 'chance_of_a': {m: round(chances[m][i], 3) for m in MODELS}} for i, r in enumerate(rows)]
    long = ('shuffled', 'early', 'draws')
    return {**{k: v for k, v in out.items() if k not in long}, 'outlook': outlook(out, new), 'battles': readable, **{k: out[k] for k in long}}


# ---------- the single comparison with the winners ----------

def scores(rows, chances, use):
    """How well each model predicted these battles."""
    own, out = [rows[i] for i in use], {}
    for m, p in chances.items():
        picked = [p[i] for i in use]
        out[m] = {**v6.score(own, picked), 'called_right': sum((q - 0.5) * (r['y'] - 0.5) > 0 for r, q in zip(own, picked))}
    return {'battles': len(own), 'models': out}


def analyse(rows, predictions, old):
    """Everything that follows from the predictions and the winners."""
    odds, chances = forecasts(predictions)
    ahead = predictions['outlook']
    real, invented = [[bool(r['y']) for r in rows]], {m: worlds(odds[m], m) for m in QUESTIONS.values()}
    answers = {}
    for question, simpler in QUESTIONS.items():
        answers[question] = {}
        for name, use in uses(rows).items():
            gain, = gains(chances['new'], chances[simpler], real, use)
            others = gains(chances['new'], chances[simpler], invented[simpler], use)
            answers[question][name] = {'battles': len(use), 'gain': gain, 'per_battle': gain / len(use), 'larger_than': larger_than(gain, others),
                                       'pass': gain > ahead['questions'][question][name]['needed']}
    (actual, *shuffled), prior = numbers(predictions['shuffled']), (sum(r['y'] for r in old) + 1) / (len(old) + 2)
    everyone = {**chances, 'prior': [prior] * len(rows), 'equal': [0.5] * len(rows)}
    groups = list(dict.fromkeys(r['group'] for r in rows))
    return {
        'answers': answers,
        'v8': 'v7' if answers['spreads']['all']['gain'] < ahead['back_to_v7']['below'] else 'new',
        'scores': {name: scores(rows, everyone, use) for name, use in uses(rows).items()},
        'by_group': {g: scores(rows, everyone, [i for i, r in enumerate(rows) if r['group'] == g]) for g in groups},
        'by_known': {str(n): scores(rows, everyone, own) for n in (2, 1, 0) if (own := [i for i, k in enumerate(known_sides(old, rows)) if k == n])},
        'shuffle_check': {name: beaten_shuffles(actual, shuffled, real, use)[0] for name, use in uses(rows).items()},
        'years_covered': sum(r['year'] in {q['year'] for q in old} for r in rows),
        'battles': [{**{k: r[k] for k in ('id', 'year', 'place', 'group', 'nation_a', 'nation_b', 'personnel_a', 'personnel_b', 'y')},
                     'commanders': [sp.team(r, s) for s in v7.SIDES], 'known_sides': k, 'chance_of_winner': {m: p[i] if r['y'] else 1 - p[i] for m, p in chances.items()}}
                    for i, (r, k) in enumerate(zip(rows, known_sides(old, rows)))],
    }


def short_names(root, rows):
    """A reading name for every commander of a new battle: v7's, or what the index prints before the first comma."""
    names = read_json(root / v7.IDENTITIES)['names']
    return {u: names.get(u, u.split(',')[0]) for r in rows for s in v7.SIDES for u in sp.team(r, s)}


def _listed(root):
    """The list of new battles, after checking that it still follows from its sources."""
    saved = read_json(root / BATTLES)
    require(bc.cohort_matches(prepare(root), saved, approx=True), 'the list of new battles no longer matches its sources')
    return saved['rows']


def _bindings(root, *more):
    return {p: digest(root / p) for p in (DESIGN, v7.COHORT, lp.READINGS, *more)}


def run_experiment(root):
    """The single comparison with the winners. It needs a clean commit of the predictions."""
    root = Path(root)
    require(not (root / RUN).exists(), 'the single run already exists; preserve it')
    revision = _clean_revision(root, 'commit the predictions first')
    check_predictions(root)
    predictions = read_json(root / PREDICTIONS)
    return {'kind': 'bodart-final-test-run', 'version': 1, 'status': 'primary_verified_exploratory', 'git_rev': revision,
            'predictions_git_rev': predictions['git_rev'], 'input_sha256': _bindings(root, BATTLES, PREDICTIONS),
            'nation_names': read_json(root / v7.RUN)['nation_names'], 'old_battles': len(old_battles(root)), **_results(root, predictions)}


def _results(root, predictions):
    rows = _listed(root)
    return {'names': short_names(root, rows), **{k: predictions[k] for k in ('outlook', 'agreement')}, **analyse(rows, predictions, old_battles(root))}


def check_predictions(root):
    """Recompute what follows from the saved draws, and repeat the start of a chain of each model and one shuffle."""
    saved, rows, old = read_json(root / PREDICTIONS), _listed(root), old_battles(root)
    new = sp.blind(rows)
    bc.verify_input_bindings(root, saved['input_sha256'], _bindings(root, BATTLES), prefix='Bodart final test')
    require(saved['settings'] == _settings(), 'settings')
    require(bc.approx_equal(v7_chances(old, new), saved['v7'], TOLERANCE), "v7's chances")
    for m in MODELS:
        require(len(saved['draws'][m]) == CHAINS * (SWEEPS[0] - SWEEPS[1]) // THIN, 'number of draws: ' + m)
        start = chain((m, 0), (old, new), (EARLY, EARLY))['early']
        require(bc.approx_equal(numbers([start]), numbers([saved['early'][f'{m}/0']]), 0.011), 'the start of a chain: ' + m)
    first = shuffled_chances(0, (old, new, *typical(saved['draws']['new'])))
    require(len(saved['shuffled']) == SHUFFLES + 1 and bc.approx_equal([first], numbers(saved['shuffled'][1:2]), 1e-4), 'shuffled names')
    require(bc.approx_equal(outlook(saved, new), saved['outlook']), 'what the test can show')
    chances = forecasts(saved)[1]
    require(all(abs(b['chance_of_a'][m] - chances[m][i]) < 0.00051 for i, b in enumerate(saved['battles']) for m in MODELS), 'printed chances')


def verify(root):
    """Check whatever exists: the list, then the predictions, then the run and its printed files."""
    root = Path(root)
    done = [p for p in (BATTLES, PREDICTIONS, RUN) if (root / p).exists()]
    if PREDICTIONS in done:
        check_predictions(root)
    elif BATTLES in done:
        _listed(root)
    if RUN in done:
        run = read_json(root / RUN)
        bc.verify_input_bindings(root, run['input_sha256'], _bindings(root, BATTLES, PREDICTIONS), prefix='Bodart final test')
        again = _results(root, read_json(root / PREDICTIONS))
        require(bc.approx_equal(again, {k: run[k] for k in again}), 'the comparison with the winners')
        require((root / REPORT).read_text(encoding='utf-8') == render_report(run), 'report differs')
        require((root / CSV_OUT).read_text(encoding='utf-8') == render_csv(run), 'table differs')
    return done


# ---------- report ----------

MODEL_NAMES = {'troops': 'Troop numbers only', 'nation': '+ nations', 'v7': "v7's model", 'new': '**+ commanders: the new model**'}
GROUP_NAMES = {'joint': 'Several commanders on one side', 'pages': 'The last 30 pages', 'liberation 1814': '1814, France and its neighbours',
               'peninsula 1814': '1814, Spain and the south of France', 'hundred-days-1815 1815': '1815'}
ASKED = {'commanders': 'Do commander names help?', 'whole': 'Is the whole model better than troop numbers alone?', 'spreads': "Is the new model better than v7's?"}
LISTS = {'all': 'all', 'without_napoleon': 'without Napoleon'}
SCORES = ('battle_log_loss', 'battle_brier', 'decade_log_loss', 'decade_brier')
VERDICTS = {  # the opening of the report; the design fixes every sentence. For commanders: (all battles, without Napoleon's)
    'commanders': {(True, True): '**Commander names help to predict battles the model had never seen, and not only because of Napoleon.**',
                   (True, False): "**Commander names help to predict battles the model had never seen.** Without Napoleon's battles this is not shown.",
                   (False, False): '**This test does not show that commander names help to predict new battles.**',
                   (False, True): '**This test does not show that commander names help to predict new battles.** They pass without Napoleon\'s battles, but the rule counts all.'},
    'whole': {True: 'The whole model is clearly better here than troop numbers alone.', False: 'The whole model is not clearly better here than troop numbers alone.'},
    'spreads': {'better': "The new model is clearly better than v7's.", 'open': "Whether the new model is better than v7's stays open.",
                'worse': "The new model is clearly worse than v7's, so v8 keeps v7's model."},
}


def verdict(run):
    a = run['answers']
    return ' '.join((VERDICTS['commanders'][tuple(a['commanders'][k]['pass'] for k in LISTS)], VERDICTS['whole'][a['whole']['all']['pass']],
                     VERDICTS['spreads']['better' if a['spreads']['all']['pass'] else 'worse' if run['v8'] == 'v7' else 'open']))


def _share(p):
    return f'{p:.0%}' if 0.0005 <= p <= 0.9995 and round(p, 2) not in (0, 1) else f'{p:.1%}'


def answer_lines(run):
    out = ['| Question | Battles | Gain per battle | Invented worlds it beats | Needed | Result | Chance of a yes if the new model is right |', '|---|---|---:|---:|---:|---|---:|']
    for q, label in ASKED.items():
        for name, note in LISTS.items():
            x = run['answers'][q][name]
            out.append(f"| {label} | {x['battles']}, {note} | `{x['per_battle']:+.4f}` | {_share(x['larger_than'])} | {rb.PASS_MARK:.0%} | {'**yes**' if x['pass'] else 'not shown'} "
                       f"| {_share(run['outlook']['questions'][q][name]['passes']['new'])} |")
    return out


def expected_gains(run):
    """What the new model itself led to expect, beside what happened. Worked out from the saved run."""
    pairs = [(run['outlook']['questions'][q]['all']['expected']['new'], run['answers'][q]['all']) for q in QUESTIONS]
    first, second, third = (f"`{e / x['battles']:+.4f}`" for e, x in pairs)
    luck = ' The actual gains are all larger, so part of each is probably luck.' if all(x['gain'] > e for e, x in pairs) else ''
    return f'If the new model is right, the gains to expect over all battles were {first}, {second} and {third} per battle.{luck}'


def score_lines(run, name):
    s = run['scores'][name]
    return ['| Model | Called right | Log loss | Brier | Log loss, decades equal | Brier, decades equal |', '|---|---:|---:|---:|---:|---:|',
            *(f"| {label} | {s['models'][m]['called_right']} of {s['battles']} | " + ' | '.join(f"`{s['models'][m][k]:.4f}`" for k in SCORES) + ' |'
              for m, label in MODEL_NAMES.items())]


def group_lines(run):
    out = ['| Battles | Number | ' + ' | '.join(('Troop numbers', '+ nations', "v7's model", 'New model')) + ' |', '|---|---:|---:|---:|---:|---:|']
    for label, s in [*((GROUP_NAMES[g], s) for g, s in run['by_group'].items()),
                     *((f"Commanders known on {'both sides' if n == '2' else 'one side' if n == '1' else 'neither side'}", s) for n, s in run['by_known'].items())]:
        out.append(f"| {label} | {s['battles']} | " + ' | '.join(f"`{s['models'][m]['battle_log_loss']:.4f}` ({s['models'][m]['called_right']})" for m in MODEL_NAMES) + ' |')
    return out


def help_of_names(battle):
    """How much the commander names raised or lowered the log of the chance given to what happened."""
    c = battle['chance_of_winner']
    return math.log(c['new'] / c['nation'])


def sides(run, battle):
    """(the commanders of the winning side, of the losing side), and the keys of the two sides."""
    names = [' & '.join(run['names'][u] for u in people) for people in battle['commanders']]
    return (names, v7.SIDES) if battle['y'] else (names[::-1], v7.SIDES[::-1])


def battle_lines(run, count=6):
    order = sorted(run['battles'], key=help_of_names, reverse=True)
    out = ['| Battle | Winner | Loser | Troops, winner : loser | Troop numbers only | + nations | New model |', '|---|---|---|---:|---:|---:|---:|']
    for b in order[:count] + order[-count:]:
        ((winner, loser), (w, l)), c = sides(run, b), b['chance_of_winner']
        out.append(f"| {b['place']} ({b['year']}) | {winner} | {loser} | {b['personnel_' + w]:,} : {b['personnel_' + l]:,} | {c['troops']:.0%} | {c['nation']:.0%} | {c['new']:.0%} |")
    return out


def render_report(run):
    a, ahead, s = run['answers'], run['outlook'], run['scores']['all']
    n, models, back = s['battles'], s['models'], ahead['back_to_v7']
    lines = [
        '# One test on every battle the model had never seen',
        '',
        verdict(run),
        '',
        f"The new model called {models['new']['called_right']} of the {n} new battles right. Troop numbers and nations called {models['nation']['called_right']}, "
        f"troop numbers alone {models['troops']['called_right']}. A battle counts as called right if the winner had been given more than an even chance.",
        '',
        f"The model for the next ratings was chosen on v7's {run['old_battles']} battles. None of the battles here is in that list. The [design](../{DESIGN}), the "
        f'[list of battles](../{BATTLES}) and [every prediction](../{PREDICTIONS}) were pushed before a single one was compared with a result. This was the one use of '
        'the battles of 1814–1815, which had been reserved for it. Primary-verified and exploratory.',
        '',
        '## The three questions',
        '',
        *answer_lines(run),
        '',
        'The gain is how much the new model lowers log loss, a measure of how far the chances were from what happened. It counts only if it is above zero and beats the gains in '
        f"{rb.PASS_MARK:.0%} of {WORLDS:,} invented worlds in which the rival model is right: the one without commanders for the first question, the one with troop numbers alone "
        "for the second, and v7's for the third.",
        '',
        f"The last column was worked out before the winners were read. If commander names meant nothing, the first question would be answered with yes in "
        f"{_share(ahead['questions']['commanders']['all']['passes']['nation'])} of cases. {expected_gains(run)}",
        '',
        '## How well each model predicted',
        '',
        *score_lines(run, 'all'),
        '',
        f"For log loss and Brier score, lower is better. Equal odds have a log loss of `{models['equal']['battle_log_loss']:.4f}`. Giving side A, whose commander comes first in "
        f"the alphabet, its share of wins in the old list has `{models['prior']['battle_log_loss']:.4f}`.",
        '',
        "Without Napoleon's battles:",
        '',
        *score_lines(run, 'without_napoleon'),
        '',
        '### Group by group',
        '',
        f'Log loss, with the number of battles called right in parentheses. The groups are small, so none of these rows is a test. The other scores are in the [run file](../{RUN}).',
        '',
        *group_lines(run),
        '',
        '### Where the commander names helped and hurt most',
        '',
        'The chance each model gave to the side that won.',
        '',
        *battle_lines(run),
        '',
        f'All battles are in the [table](../{CSV_OUT}). Checks made after the result are in the [research log](../{LOG}).',
        '',
        '## A check with shuffled names',
        '',
        f"The new model was fitted again with the commander names of the old battles shuffled {SHUFFLES} times among one nation's sides in the same decade. The real names "
        f"predict the new battles better than {_share(run['shuffle_check']['all'])} of the shuffles, and without Napoleon's battles better than "
        f"{_share(run['shuffle_check']['without_napoleon'])}. If the new model is right, this check reaches {rb.PASS_MARK:.0%} in {_share(ahead['shuffle_check']['all']['new'])} of cases "
        f"({_share(ahead['shuffle_check']['without_napoleon']['new'])} without Napoleon); if names mean nothing, in {_share(ahead['shuffle_check']['all']['nation'])}. It decides nothing.",
        '',
        '## What this means for v8',
        '',
        f"The rule was fixed in advance: v8 uses the new model unless it does worse here than v7's, by more than in 95% of the worlds in which it is right. "
        f"That would be a total gain below `{back['below']:.2f}`; it is `{a['spreads']['all']['gain']:+.2f}`. If v7's model were right, v8 would go back to it in "
        f"{_share(back['happens']['v7'])} of cases.",
        '',
        '## Limits',
        '',
        '- A yes says that the names carry information. It does not say why. A name also stands for an army, a staff and the opponents a man met.',
        f"- {run['years_covered']} of the {n} new battles are from years that the old list also covers. The test is about battles the model has not seen, not about the future.",
        '- The results of the battles of 1814–1815 are well known. The rules were fixed first for that reason, and because anyone can guess that a model with a high '
        "rating for Napoleon does well in 1814, every answer is also given without his battles.",
        "- The groups of the reserved battles are too few to say anything by themselves, as the reservation's own rules note.",
        '- Bodart (1908) is the only source, and he lists only battles he judged important.',
        f"- The chances are averages over random draws. The largest ratio of Gelman and Rubin is `{max(run['agreement'].values()):.3f}`; 1 means that the chains agree.",
        '',
        '## Provenance',
        '',
        f'- Design: [`{DESIGN}`](../{DESIGN})',
        f'- New battles: [`{BATTLES}`](../{BATTLES}); the reserved ones were read in [`{READINGS}`](../{READINGS}), with the names in [`{DECISIONS}`](../{DECISIONS})',
        f"- Predictions: [`{PREDICTIONS}`](../{PREDICTIONS}), made from Git commit `{run['predictions_git_rev']}`",
        f"- Compared with the winners at Git commit `{run['git_rev']}`; full run: [`{RUN}`](../{RUN})",
        '',
    ]
    return '\n'.join(lines)


def render_csv(run):
    """Every new battle, with the chance each model gave to the side that won."""
    out = io.StringIO()
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(['id', 'year', 'place', 'group', 'winner', 'loser', 'winner_nation', 'loser_nation', 'winner_troops', 'loser_troops', 'sides_with_a_known_commander',
                     *(f'chance_of_winner_{m}' for m in MODELS)])
    for b in sorted(run['battles'], key=lambda b: (b['year'], b['id'])):
        (winner, loser), (w, l) = sides(run, b)
        writer.writerow([b['id'], b['year'], b['place'], b['group'], winner, loser, *(run['nation_names'].get(b['nation_' + s], b['nation_' + s]) for s in (w, l)),
                         b['personnel_' + w], b['personnel_' + l], b['known_sides'], *(f"{b['chance_of_winner'][m]:.4f}" for m in MODELS)])
    return out.getvalue()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', default='.', help='Repository root')
    action = parser.add_mutually_exclusive_group()
    for name, text in (('prepare', 'Write the list of new battles'), ('predict', 'Work out every chance, without the winners'),
                       ('run', 'Compare the chances with the winners, once'), ('write', 'Rewrite the report and table')):
        action.add_argument('--' + name, action='store_true', help=text)
    args = parser.parse_args(argv)
    root = Path(args.root)
    if args.prepare:
        require(not (root / PREDICTIONS).exists(), 'the predictions exist, so the list of battles is fixed')
        write_json(root / BATTLES, prepare(root))
        print(f'Prepared {BATTLES}.')
    elif args.predict:
        out = predict(root)
        write_json(root / PREDICTIONS, out)
        print(f'Wrote {PREDICTIONS}. How often each question would be answered with yes:')
        for q, own in out['outlook']['questions'].items():
            print(f'  {q}: ' + '; '.join(f'{name}: ' + ', '.join(f'{m} {p:.0%}' for m, p in x['passes'].items()) for name, x in own.items()))
    else:
        if args.run:
            write_json(root / RUN, run_experiment(root))
        if args.run or args.write:
            run = read_json(root / RUN)
            (root / REPORT).write_text(render_report(run), encoding='utf-8')
            (root / CSV_OUT).write_text(render_csv(run), encoding='utf-8')
        print('Verified ' + (', '.join(verify(root)) or 'nothing yet: the list of battles is not prepared') + '.')


if __name__ == '__main__':
    main()
