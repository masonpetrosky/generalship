"""Bodart ratings v6: troop numbers, nation and commander together, on a corrected and longer battle list.

The design is docs/bodart-ratings-v6.md. `--prepare` builds the battle list, `--run` makes the single fit and
the shuffled-name tests, `--write` rewrites the report and table, and the default action fits everything
again (apart from most shuffles) and compares it with the saved run.
"""

import csv
import io
import math
import subprocess
from collections import Counter, defaultdict
from functools import partial
from pathlib import Path

from . import bodart_commander_robustness as rb
from . import bodart_common as bc
from . import bodart_graded as graded
from . import bodart_louis_xiv as lx
from . import bodart_nation_confounding as nc
from . import bodart_ratings as v1
from . import bodart_ratings_v5 as v5
from . import bodart_tyw as tyw
from .parallel import pmap
from .sources import digest, read_csv, read_json

IDENTITIES = 'data/bodart/ratings-v6/identities.json'
CORRECTIONS = 'data/bodart/ratings-v6/corrections.json'
NATIONS = 'data/bodart/ratings-v6/nations.json'
LEFT_OUT = 'data/bodart/ratings-v6/left-out.json'  # found after the run
COHORT = 'data/bodart/ratings-v6/cohort.json'
DESIGN = 'docs/bodart-ratings-v6.md'
RUN = 'artifacts/bodart-ratings-v6.json'
REPORT = 'artifacts/bodart-ratings-v6.md'
CSV_OUT = 'artifacts/bodart-ratings-v6.csv'

SIDES = ('a', 'b')
RESULTS = ('winner', 'loser')
MIN_BATTLES = 3
GUSTAVUS = 'gustav ii adolf'
MODELS = ('force', 'nation', 'tight')  # names in bodart_commander_robustness; 'tight' is the v6 rating model
RATING = rb.SPECS['tight']
FORCE_SD = 10.0  # the shared solver's default prior for the troop-number slope
SENSITIVITIES = {
    'commander_sd_1': {**RATING, 'theta_sd': 1.0},
    'force_sd_2': {**RATING, 'beta_sd': 2.0},
    'without_nation': {'include_command': True, 'theta_sd': RATING['theta_sd']},
    'checked_only': RATING,
}
SUBSETS = {'checked_only': lambda r: r['personnel_checked']}  # sensitivities fitted to only some of the battles
SHUFFLE_TESTS = {'year': rb.COMMANDER_TEST, 'decade': rb.COMMANDER_REACH}
SHUFFLES = 999
RECHECKED_SHUFFLES = 3
FIT_TOLERANCE = 1e-8  # the shared solver's default; naming it lets held-out fits start from the full fit
TOLERANCE = 1e-6

require = partial(bc.require, prefix='Bodart v6')


# ---------- the battle list (no fitting) ----------

def page_of(row_id):
    """Printed page of a row id such as B273d or BL059-032."""
    return int(row_id.removeprefix('BL').removeprefix('B')[:3])


def winner_and_loser(row):
    """A parent row's two sides, winner first."""
    a, b = ({'unit': row[s], 'raw': row[s + '_raw'], 'personnel': row['personnel_' + s],
             'loss': row.get('loss_' + s) if row['has_paired_losses'] else None,
             'loss_type': row.get('loss_type_' + s) if row['has_paired_losses'] else None} for s in SIDES)
    return (a, b) if row['y'] else (b, a)


def build_row(row_id, winner, loser, **facts):
    """One battle with its commanders in alphabetical order, so that who comes first says nothing about who won."""
    require(winner['unit'] != loser['unit'], 'one commander on both sides: ' + row_id)
    a, b = sorted((winner, loser), key=lambda side: side['unit'])
    y = int(a is winner)
    m_loss = g_comp = None
    if a['loss'] is not None and b['loss'] is not None:
        m_loss = b['loss'] / b['personnel'] - a['loss'] / a['personnel']
        g_comp = 0.5 * (2 * y - 1) + 0.5 * graded.clip(m_loss / 0.25, -1.0, 1.0)
    row = {'id': row_id, **facts, 'decade': facts['year'] // 10 * 10}
    for s, side in zip(SIDES, (a, b)):
        row |= {s: side['unit'], f'{s}_raw': side['raw'], f'nation_{s}': side['nation'],
                f'personnel_{s}': side['personnel'], f'loss_{s}': side['loss'], f'loss_type_{s}': side['loss_type']}
    return {**row, 'x': math.log(a['personnel'] / b['personnel']), 'y': y, 'm_loss': m_loss, 'g_comp': g_comp}


def check_citations(registry, *documents):
    """Every citation names a registered source by its hash, and a scan reading names that page's image."""
    todo, checked = list(documents), 0
    while todo:
        item = todo.pop()
        if isinstance(item, dict) and 'read_from' in item:
            source = registry[item['source_id']]
            require(source['sha256'] == item['source_sha256'], 'citation hash: ' + item['source_id'])
            if item['read_from'] == 'scan':
                require(source['path'].endswith(f"/p{item['printed_page']:03d}.jpg"), 'citation page: ' + item['source_id'])
            checked += 1
        elif isinstance(item, (dict, list)):
            todo.extend(item.values() if isinstance(item, dict) else item)
    return checked


def check_identities(people, rows):
    """Each joined name is one index entry: its battles are on the pages that entry lists, or are named as omitted."""
    battles, members = defaultdict(list), [m for g in people['joined'] for m in g['members']]
    for r in rows:
        for s in SIDES:
            battles[r[s]].append(r['id'])
    require(len(members) == len(set(members)), 'a label is joined twice')
    for g in people['joined']:
        omitted = sorted(i for i in battles[g['unit']] if page_of(i) not in g['index_pages'])
        require(g['unit'] in g['members'] and omitted == g['rows_the_index_omits'], 'index pages: ' + g['name'])
        require(not any(battles.get(m) for m in g['members'] if m != g['unit']), 'left over label: ' + g['name'])
    ranked = {u for u, ids in battles.items() if len(ids) >= MIN_BATTLES}
    require(ranked <= set(people['names']), 'ranked commander without a reading name')


def nation_codes(root, nations):
    """{(row id, 'winner' or 'loser'): nation}: the tested map, its text patterns elsewhere, then sides set by hand."""
    codes = {(e['id'], w): nc.parse_bulk_nation(e[w + '_text']) for e in read_csv(root / tyw.BULK_CSV) for w in RESULTS}
    tested = {}
    for r in read_json(root / nc.COHORT)['rows']:
        for w, s in zip(RESULTS, SIDES if r['y'] else SIDES[::-1]):
            tested[r['id'], w] = r['nation_' + s]
    for side in nations['sides']:
        require(tested.get((side['id'], side['side'])) == side['tested'], 'tested nation: ' + side['id'])
    return {**codes, **tested, **{(side['id'], side['side']): side['nation'] for side in nations['sides']}}


def corrected_rows(root, people, fixes, codes):
    """v5's battles with the Louis XIV rows put in and every correction applied."""
    old = {r['id']: (r, 'bodart-ratings-v5') for r in read_json(root / v5.COHORT)['rows']}
    new = {r['id']: (r, 'bodart-louis-xiv-v1') for r in read_json(root / lx.COHORT)['rows']}
    parents, dropped = {**old, **new}, {d['id'] for d in fixes['dropped']}
    years = {f['id']: f['year'] for f in fixes['years']}
    require(all(parents[f['id']][0]['year'] == f['v5_year'] for f in fixes['years']), 'corrected years')
    name_of = {m: g['unit'] for g in people['joined'] for m in g['members']}
    split = {s['id']: s for s in people['split']}
    rows = []

    def named(row_id, side, w):
        s = split.get(row_id, {})
        unit = s['new_unit'] if side['unit'] == s.get('unit') else name_of.get(side['unit'], side['unit'])
        return {**side, 'unit': unit, 'nation': codes[row_id, w]}

    for row_id, (r, origin) in parents.items():
        if row_id not in dropped:
            pair = [named(row_id, side, w) for side, w in zip(winner_and_loser(r), RESULTS)]
            rows.append(build_row(row_id, *pair, year=years.get(row_id, r['year']), place=r['place'], origin=origin,
                                  **{k: r[k] for k in ('personnel_checked', 'source_id', 'source_sha256', 'locator', 'scan_url')}))
    for r in fixes['added']:
        page = r['citations'][0]
        rows.append(build_row(
            r['id'], *(named(r['id'], r[w], w) for w in RESULTS), year=r['year'], place=r['place'], origin='erratum',
            personnel_checked=True, source_id=page['source_id'], source_sha256=page['source_sha256'],
            locator=f"printed p. {page['printed_page']}, {r['place']}; commander from the errata",
            scan_url=f"https://archive.org/details/bub_gb_A0kNAAAAYAAJ/page/n{page['printed_page'] + 1}/mode/1up"))
    return sorted(rows, key=lambda r: r['id']), len(old), len(set(old) & set(new)), len(set(new) - set(old))


def summary_of(rows, napoleon=rb.NAPOLEON):
    counts = Counter(r[s] for r in rows for s in SIDES)
    parts = Counter(v1.components(rows).values())
    return {
        'battles': len(rows),
        'force_checked': sum(r['personnel_checked'] for r in rows),
        'commanders': len(counts),
        'ranked_commanders': sum(n >= MIN_BATTLES for n in counts.values()),
        'networks': len(parts),
        'largest_network_commanders': max(parts.values()),
        'nations': len({r['nation_' + s] for r in rows for s in SIDES}),
        'nation_battles': dict(sorted(Counter(n for r in rows for n in {r['nation_a'], r['nation_b']}).items())),
        'years': [min(r['year'] for r in rows), max(r['year'] for r in rows)],
        'decades': len({r['decade'] for r in rows}),
        'battles_with_both_losses': sum(r['m_loss'] is not None for r in rows),
        'without_napoleon': len(without_napoleon(rows, napoleon)),
    }


def prepare(root):
    root = Path(root)
    people, fixes, nations = (read_json(root / p) for p in (IDENTITIES, CORRECTIONS, NATIONS))
    citations = check_citations(lx.source_registry_with_louis_xiv(root), people, fixes, nations)
    rows, in_v5, replaced, added = corrected_rows(root, people, fixes, nation_codes(root, nations))
    require(len({r['id'] for r in rows}) == len(rows), 'duplicate row')
    require(not {r['id'] for r in rows} & set(read_json(root / v1.RESERVATION)['reserved_final']), 'reserved final row')
    require({r['nation_' + s] for r in rows for s in SIDES} == set(nations['names']), 'unnamed or unused nation code')
    check_identities(people, rows)
    years = sorted({r['year'] for r in rows})
    groups = [years[g::rb.YEAR_GROUPS] for g in range(rb.YEAR_GROUPS)]
    rows = rb.with_year_groups(rows, groups)
    return {
        'kind': 'bodart-ratings-v6-cohort',
        'version': 6,
        'input_sha256': {p: digest(root / p) for p in (
            v5.COHORT, lx.COHORT, nc.COHORT, tyw.BULK_CSV, v1.RESERVATION, IDENTITIES, CORRECTIONS, NATIONS, DESIGN)},
        'changes': {
            'v5_battles': in_v5, 'louis_xiv_replaced': replaced, 'louis_xiv_added': added,
            'errata_added': len(fixes['added']), 'errata_dropped': len(fixes['dropped']),
            'years_corrected': len(fixes['years']), 'commanders_joined': len(people['joined']),
            'labels_joined': sum(len(g['members']) for g in people['joined']), 'commanders_split': len(people['split']),
            'index_pages_read_from_ocr': len({g['citation']['printed_page'] for g in people['joined']
                                              if g['citation']['read_from'] == 'ocr'}),
            'nation_sides_set_by_hand': len(nations['sides']),
            'tested_nation_sides_changed': sum(s['tested'] is not None for s in nations['sides']),
            'citations_checked': citations,
        },
        'summary': summary_of(rows),
        'year_groups': groups,
        'rows': rows,
    }


def prepare_before_fit(root):
    cohort = prepare(root)
    if (Path(root) / RUN).exists():
        require(bc.cohort_matches(cohort, read_json(Path(root) / COHORT), approx=True), 'a fitted battle list cannot change')
    return cohort


# ---------- estimates ----------

def half_widths(rows, fit, units):
    """95% half-width of each unit's estimate, from the curvature of the penalised likelihood at the v6 fit."""
    names = ['beta', *sorted(('nation', n) for n in fit['gamma']), *sorted(('commander', u) for u in fit['theta'])]
    index, sd = {name: i for i, name in enumerate(names)}, {'nation': RATING['nation_sd'], 'commander': RATING['theta_sd']}
    precision = [FORCE_SD ** -2, *(sd[kind] ** -2 for kind, _ in names[1:])]
    diagonal, battles = list(precision), []
    for r in rows:
        p = bc.predict_regularized_logistic(fit, r)
        weight, pairs = p * (1 - p), [[index[kind, r[key + s]] for s in SIDES] for kind, key in (('nation', 'nation_'), ('commander', ''))]
        battles.append((weight, r['x'], *pairs[0], *pairs[1]))
        diagonal[0] += weight * r['x'] ** 2
        for a, b in pairs:
            if a != b:
                diagonal[a] += weight
                diagonal[b] += weight

    def curvature(v):
        out, slope = [k * x for k, x in zip(precision, v)], 0.0
        for weight, x, nation_a, nation_b, a, b in battles:
            pull = weight * (v[0] * x + v[nation_a] - v[nation_b] + v[a] - v[b])
            slope += pull * x
            out[nation_a] += pull
            out[nation_b] -= pull
            out[a] += pull
            out[b] -= pull
        out[0] += slope
        return out

    widths = {}
    for u in units:
        i = index['commander', u]
        widths[u] = v1.Z95 * math.sqrt(v1.cg(curvature, [float(j == i) for j in range(len(names))], diagonal)[i])
    return widths


def estimates(rows, fit, names=None):
    """Every commander's estimate; those with at least three battles are ranked within their network of opponents.

    `names` are reading names: given for the main model only, they add its intervals and each commander's record.
    """
    network, record = v1.components(rows), defaultdict(list)
    for r in rows:
        for s in SIDES:
            record[r[s]].append((r['year'], r['id'], r['y'] if s == 'a' else 1 - r['y'], r['nation_' + s],
                                 r['personnel_checked'], r[s + '_raw']))
    ranked = [u for u in sorted(record) if len(record[u]) >= MIN_BATTLES]
    widths = half_widths(rows, fit, ranked) if names else {}
    size = {u: round(fit['theta'][u], 6) for u in record}
    out = []
    for u, battles in sorted(record.items()):
        years, ids, wins, nations, checked, raw = zip(*sorted(battles))
        theta, width = fit['theta'][u], widths.get(u)
        entry = {
            'unit': u, 'network': network[u], 'battles': len(ids), 'theta': theta,
            'rank': 1 + sum(size[o] > size[u] and network[o] == network[u] for o in ranked) if u in ranked else None,
        }
        if names:
            entry |= {
                'name': names.get(u, raw[0]), 'wins': sum(wins), 'years': [years[0], years[-1]],
                'nations': [n for n, _ in Counter(nations).most_common()], 'force_checked': sum(checked),
                'printed_labels': sorted(set(raw)), 'battle_ids': list(ids),
                'interval_95': [theta - width, theta + width] if width else None,
            }
        out.append(entry)
    return out


# ---------- everything that can be recomputed from the battle list ----------

def score(rows, probs):
    s = bc.score_binary_predictions(rows, probs)
    return {k: s[k] for k in ('battle_log_loss', 'battle_brier', 'decade_log_loss', 'decade_brier')}


def against(rows, probs, old_chance):
    """(new scores, old scores, their difference) on the battles both rated, each predicted from other decades.

    `old_chance` is the chance an earlier published run gave each battle's winner.
    """
    shared = [(r, p, old_chance[r['id']] if r['y'] else 1 - old_chance[r['id']]) for r, p in zip(rows, probs) if r['id'] in old_chance]
    common, new, before = map(list, zip(*shared))
    return score(common, new), score(common, before), rb.contrast(common, new, before)


def against_v5(rows, probs, old_predictions):
    new, before, change = against(rows, probs, {p['id']: p['commander'] if p['y'] else 1 - p['commander'] for p in old_predictions})
    return {'v6': new, 'v5': before, 'change': change}


def published_order(people, old_estimates):
    """v5's rank for each v6 commander, taken from the joined label with the most v5 battles."""
    name_of = {m: g['unit'] for g in people['joined'] for m in g['members']} | {s['unit']: None for s in people['split']}
    ranked = [(e['battles'], name_of.get(e['unit'], e['unit']), e) for e in old_estimates if e['rank'] is not None]
    return {u: {'rank': e['rank'], 'network': e['component'], 'battles': n, 'theta': e['theta']}
            for n, u, e in sorted(ranked, key=lambda t: t[0]) if u}


def fits(rows, names, settings=SENSITIVITIES, subsets=SUBSETS):
    """Every fit and score that needs only the battle list and reading names, except the shuffled-name tests."""
    held_out = {scheme: {m: rb.held_out(rows, scheme, m, FIT_TOLERANCE) for m in MODELS} for scheme in rb.FOLD_KEY}
    fit = bc.fit_regularized_logistic(rows, **RATING)
    sensitivities = {}
    for name, spec in settings.items():
        own = [r for r in rows if name not in subsets or subsets[name](r)]
        other = bc.fit_regularized_logistic(own, **spec)
        sensitivities[name] = {'battles': len(own), 'beta': other['beta'], 'estimates': estimates(own, other)}
    with_losses = [r for r in rows if r['g_comp'] is not None]
    grades = graded.run_target(with_losses, 'g_comp')
    return {
        'model': {k: fit[k] for k in ('beta', 'gamma', 'theta')},
        'estimates': estimates(rows, fit, names),
        'held_out': held_out,
        'scores': {scheme: {m: score(rows, p) for m, p in by_model.items()} for scheme, by_model in held_out.items()},
        'commander_change': {scheme: rb.contrast(rows, p['tight'], p['nation']) for scheme, p in held_out.items()},
        'sensitivities': sensitivities,
        'graded': {'battles': len(with_losses), 'estimates': grades['estimates'], 'metrics': grades['metrics']},
    }


def analyse(rows, people, old):
    """Every fit and score except the shuffled-name tests. `old` is the published v5 run."""
    out, before = fits(rows, people['names']), published_order(people, old['estimates'])
    return {**out, 'estimates': [{**e, 'v5': before.get(e['unit'])} for e in out['estimates']],
            'against_v5': against_v5(rows, out['held_out']['decade']['tight'], old['predictions'])}


# ---------- shuffled commander names, without Napoleon ----------

def without_napoleon(rows, napoleon=rb.NAPOLEON):
    return [r for r in rows if napoleon not in (r['a'], r['b'])]


def _shuffled(task, rows):
    test, i = task
    return rb.shuffled_loss(rows, test, i)


def commander_gain(rows, scheme):
    """(held-out loss with nation only, change when the real commanders are added)."""
    nation, rating = (rb.loss(rows, rb.held_out(rows, scheme, m, FIT_TOLERANCE)) for m in ('nation', 'tight'))
    return nation, rating - nation


def shuffle_tests(rows, shuffles=SHUFFLES, napoleon=rb.NAPOLEON):
    """The robustness test's two commander tests, repeated on this battle list."""
    rows, out = without_napoleon(rows, napoleon), {}
    losses = pmap(_shuffled, [(t, i) for t in SHUFFLE_TESTS.values() for i in range(shuffles)], rows)
    for n, (scheme, test) in enumerate(SHUFFLE_TESTS.items()):
        nation, real = commander_gain(rows, scheme)
        shuffled = [x - nation for x in losses[n * shuffles:(n + 1) * shuffles]]
        out[scheme] = {'battles': len(rows), 'real': real, 'shuffled': shuffled, 'result': shuffle_result(test, rows, real, shuffled)}
    return out


def shuffle_result(test, rows, real, shuffled):
    version, folds, kind = test
    r = rb.shuffle_result({'version': version, 'folds': folds, 'shuffle': kind, 'battles': len(rows),
                           'real': real, 'shuffled': shuffled})
    return {**{k: r[k] for k in ('shuffles', 'change', 'shuffled_mean', 'advantage', 'beaten')},
            'pass': r['beaten'] >= rb.PASS_MARK and r['advantage'] > 0}


def standing(tests):
    """What the rankings may claim, by the rule fixed in the design."""
    if not tests['year']['result']['pass']:
        return 'unsupported'
    return 'unsettled_across_decades' if tests['decade']['result']['pass'] else 'other_years_only'


# ---------- run and check ----------

def _inputs(root):
    cohort = read_json(root / COHORT)
    require(bc.cohort_matches(prepare(root), cohort, approx=True), 'the battle list no longer matches its sources')
    return cohort, read_json(root / IDENTITIES), read_json(root / v5.RUN)


def _bindings(root, cohort):
    return {**cohort['input_sha256'], COHORT: digest(root / COHORT), v5.RUN: digest(root / v5.RUN)}


def run_experiment(root):
    """The single fit. It needs a clean commit of the design, code, tests and battle list."""
    root = Path(root)
    require(not (root / RUN).exists(), 'the single v6 run already exists; preserve it')
    git = partial(subprocess.check_output, cwd=root, text=True)
    require(not git(['git', 'status', '--porcelain']), 'commit the design, code, tests and battle list first')
    cohort, people, old = _inputs(root)
    tests = shuffle_tests(cohort['rows'])
    return {
        'kind': 'bodart-ratings-v6',
        'version': 6,
        'status': 'primary_verified_exploratory',
        'git_rev': git(['git', 'rev-parse', 'HEAD']).strip(),
        'input_sha256': _bindings(root, cohort),
        'priors_sd': {'force': FORCE_SD, 'nation': RATING['nation_sd'], 'commander': RATING['theta_sd']},
        'changes': cohort['changes'],
        'summary': cohort['summary'],
        'nation_names': read_json(root / NATIONS)['names'],
        'standing': standing(tests),
        **analyse(cohort['rows'], people, old),
        'shuffle_tests': tests,
    }


def check_shuffle_tests(rows, run):
    """Repeat the first few shuffles of each test and recompute what the saved losses say."""
    for scheme, test in SHUFFLE_TESTS.items():
        saved, (nation, real) = run['shuffle_tests'][scheme], commander_gain(rows, scheme)
        again = [rb.shuffled_loss(rows, test, i) - nation for i in range(RECHECKED_SHUFFLES)]
        require(len(saved['shuffled']) == SHUFFLES
                and bc.approx_equal([real, *again], [saved['real'], *saved['shuffled'][:RECHECKED_SHUFFLES]], TOLERANCE),
                'shuffled-name test: ' + scheme)
        require(bc.approx_equal(shuffle_result(test, rows, saved['real'], saved['shuffled']), saved['result']),
                'shuffled-name summary: ' + scheme)
    require(run['standing'] == standing(run['shuffle_tests']), 'standing')


def verify(root):
    """Fit everything again, repeat a few shuffles, and compare with the saved run and its printed files."""
    root = Path(root)
    cohort, people, old = _inputs(root)
    run, rows = read_json(root / RUN), cohort['rows']
    bc.verify_input_bindings(root, run['input_sha256'], _bindings(root, cohort), prefix='Bodart v6')
    require((run['changes'], run['summary']) == (cohort['changes'], cohort['summary']), 'battle list summary')
    analysis = analyse(rows, people, old)
    require(bc.approx_equal(analysis, {k: run[k] for k in analysis}, TOLERANCE), 'fits, estimates or scores differ')
    check_shuffle_tests(without_napoleon(rows), run)
    require((root / REPORT).read_text(encoding='utf-8') == render_report(run), 'report differs')
    require((root / CSV_OUT).read_text(encoding='utf-8') == render_csv(run), 'table differs')


# ---------- report ----------

STANDING = {
    'other_years_only': 'The ranking is supported when predicting other years. It is **not shown to hold across decades**.',
    'unsettled_across_decades': 'The ranking is supported when predicting other years. Across decades the evidence is unsettled: '
                                'this list passes a test that the earlier, uncorrected list failed.',
    'unsupported': '**The ranking is not supported.** On this list the real commander names do not clearly beat shuffled ones.',
}
WORSE_THAN_V5 = ' **It predicts other decades less well than v5 did, on the battles both rated.**'
MODEL_NAMES = {'force': 'Troop numbers only', 'nation': '+ nation', 'tight': '**+ nation and commander ({})**'}
SENSITIVITY_NAMES = {
    'commander_sd_1': "Commander prior SD 1.0 (v5's) instead of 0.5",
    'force_sd_2': 'Troop-number prior SD 2 (what v5 really used) instead of 10',
    'without_nation': 'Without nation',
    'checked_only': 'Only battles whose troop numbers were checked',
}


def ranking(run, network=1):
    return sorted((e for e in run['estimates'] if e['rank'] is not None and e['network'] == network),
                  key=lambda e: (e['rank'], e['unit']))


def rank_agreement(run, sensitivity):
    """Spearman correlation with the main order, over commanders ranked in the largest network both times."""
    other = {e['unit']: e for e in run['sensitivities'][sensitivity]['estimates'] if e['rank'] is not None and e['network'] == 1}
    main = [e['unit'] for e in ranking(run) if e['unit'] in other]
    place = {u: i for i, u in enumerate(sorted(main, key=lambda u: (-other[u]['theta'], u)))}
    n = len(main)
    return n, 1 - 6 * sum((i - place[u]) ** 2 for i, u in enumerate(main)) / (n * (n * n - 1))


def interval_note(run):
    """Which ranked commanders, if any, have an interval that excludes zero."""
    clear = [e['name'] for n in range(1, run['summary']['networks'] + 1) for e in ranking(run, n)
             if e['interval_95'][0] > 0 or e['interval_95'][1] < 0]
    who = f"only {', '.join(clear)} {'has' if len(clear) == 1 else 'have'}" if clear else 'none has'
    return f"of the {run['summary']['ranked_commanders']} ranked commanders, {who} an interval that excludes zero"


def _sweden(run, bare):
    """The clearest case of a nation taking a commander's credit."""
    e = next((e for e in run['estimates'] if e['unit'] == GUSTAVUS), None)
    return '' if e is None else (
        f" Sweden's rests on {run['summary']['nation_battles']['sweden']} battles from 1626 to 1808. Judged against it, Gustavus "
        f"Adolphus is number {e['rank']} in his network; without nation he is number {bare[GUSTAVUS]}.")


def _nations(e, names):
    return '; '.join(names[n] for n in e['nations'])


def _record(e):
    return f"{e['wins']}–{e['battles'] - e['wins']}"


def _estimate(e):
    lo, hi = e['interval_95']
    return f"`{e['theta']:+.2f}` ({lo:+.2f} to {hi:+.2f})"


def _score_row(name, s):
    return (f"| {name} | `{s['battle_log_loss']:.4f}` | `{s['battle_brier']:.4f}` | `{s['decade_log_loss']:.4f}` "
            f"| `{s['decade_brier']:.4f}` |")


def _change(part):
    return f"`{part['change']:+.4f}` ({part['low']:+.4f} to {part['high']:+.4f})"


def leaders(run, count=3):
    """The ranked commanders who fought the largest shares of their one nation's battles."""
    s, nation = run['summary'], run['nation_names']
    led = sorted(((e['battles'] / s['nation_battles'][e['nations'][0]], e['name'], e) for e in run['estimates']
                  if e['rank'] is not None and len(e['nations']) == 1), key=lambda t: (-t[0], t[1]))[:count]
    return '; '.join(f"{e['name']} ({nation[e['nations'][0]]}, {e['battles']} of {s['nation_battles'][e['nations'][0]]} battles)" for _, _, e in led)


def network_lines(run):
    """One table row for each smaller network with ranked commanders."""
    return ['| Network | Ranked commanders, best first |', '|---:|---|'] + [
        f'| {n} | ' + '; '.join(f"{e['name']} `{e['theta']:+.2f}`" for e in own) + ' |'
        for n in range(2, run['summary']['networks'] + 1) if (own := ranking(run, n))]


def nation_lines(run):
    s = run['summary']
    return [
        f"Estimates for nations with at least 10 battles, over the whole period. Troop numbers have slope "
        f"`{run['model']['beta']:.3f}` per unit of log ratio.",
        '',
        '| Nation | Battles | Estimate |',
        '|---|---:|---:|',
        *(f"| {run['nation_names'][n]} | {k} | `{run['model']['gamma'][n]:+.2f}` |"
          for n, k in sorted(s['nation_battles'].items(), key=lambda t: (-run['model']['gamma'][t[0]], t[0])) if k >= 10)]


def prediction_lines(run, version):
    return ['| Predicted from | Model | Log loss | Brier | Log loss, decades equal | Brier, decades equal |', '|---|---|---:|---:|---:|---:|'] + [
        _score_row(f'other {scheme}s | {MODEL_NAMES[m].format(version)}', run['scores'][scheme][m]) for scheme in rb.FOLD_KEY for m in MODELS]


def commander_gain_line(run):
    s, gain, bare_gain = run['summary'], run['commander_change'], run['shuffle_tests']
    return ('**What commanders add to troop numbers and nation is small.** Log loss changes by '
            f"{_change(gain['decade']['battle'])} per battle when predicting other decades, and by {_change(gain['decade']['decade'])} "
            f"with decades weighted equally. For other years the changes are {_change(gain['year']['battle'])} and "
            f"{_change(gain['year']['decade'])}. Leaving out Napoleon's {s['battles'] - s['without_napoleon']} battles, the changes per "
            f"battle are `{bare_gain['decade']['real']:+.4f}` for other decades and `{bare_gain['year']['real']:+.4f}` for other years.")


def shuffle_line(name, r):
    return (f"| {name} | `{r['change']:+.4f}` | `{r['shuffled_mean']:+.4f}` | {round(r['beaten'] * r['shuffles'])} of {r['shuffles']} "
            f"| {'pass' if r['pass'] else 'not shown'} |")


def shuffle_lines(run):
    return ['| Predicted from | Change, real names | Average change, shuffled | Shuffles beaten | Result |', '|---|---:|---:|---:|---|'] + [
        shuffle_line(f'other {scheme}s', test['result']) for scheme, test in run['shuffle_tests'].items()]


def sensitivity_lines(run, labels=SENSITIVITY_NAMES):
    out = ['Agreement is the rank correlation with the main order in the largest network; 1 means the same order.', '',
           '| Changed setting | Battles | Commanders compared | Agreement |', '|---|---:|---:|---:|']
    for name, label in labels.items():
        n, rho = rank_agreement(run, name)
        out.append(f"| {label} | {run['sensitivities'][name]['battles']} | {n} | `{rho:.3f}` |")
    return out


def graded_line(run):
    grades = run['graded']['metrics']['battle_weighted']
    return (f"For the {run['graded']['battles']} battles where Bodart gives both sides' losses, a second model grades each result by the "
            "losses as well as the winner, from -1 for a crushing defeat to +1 for a crushing victory. It keeps v5's method: troop "
            "numbers and commander, without nation. Predicting other years, its typical error (RMSE) is "
            f"`{grades['commander']['rmse']:.4f}`, against `{grades['force_only']['rmse']:.4f}` from troop numbers alone and "
            f"`{grades['zero']['rmse']:.4f}` from always predicting an even result. The table and explorer show its ranks beside the main ones.")


def render_report(run):
    s, c, order, nation, vs = run['summary'], run['changes'], ranking(run), run['nation_names'], run['against_v5']
    bare = {e['unit']: e['rank'] for e in run['sensitivities']['without_nation']['estimates']}
    moved = sorted(order, key=lambda e: (-abs(bare[e['unit']] - e['rank']), e['rank']))[:8]
    lines = [
        '# Bodart ratings v6',
        '',
        STANDING[run['standing']] + (WORSE_THAN_V5 if vs['change']['battle']['change'] > 0 else ''),
        '',
        f"v6 rates {s['ranked_commanders']} commanders with at least {MIN_BATTLES} battles, from {s['battles']} battles fought "
        f"between {s['years'][0]} and {s['years'][1]}. It replaces [v5](bodart-ratings-v5.md) as the current ratings. The "
        f'[design](../{DESIGN}) and battle list were fixed before the single fit. Primary-verified and exploratory: this is '
        'prediction from one compiler, Gaston Bodart (1908), not a causal effect or wins above replacement.',
        '',
        '## What is new',
        '',
        '- **Nation is in the model.** An estimate says how a commander did beyond what troop numbers and his side\'s overall '
        'record would predict. Napoleon is compared with other French commanders, not credited with every French victory.',
        '- **Commander estimates are pulled harder toward zero** (prior SD 0.5; v5 used 1.0). That is the setting '
        'with which commander names passed the [robustness test](bodart-commander-robustness-v1.md).',
        f"- **More battles:** {c['louis_xiv_added']} new ones from the [wars of Louis XIV](bodart-louis-xiv-v1.md), and "
        f"{c['louis_xiv_replaced']} v5 rows replaced by its checked readings.",
        f"- **Errors in v5 corrected:** {c['years_corrected']} wrong years, {c['commanders_joined']} commanders split over "
        f"{c['labels_joined']} labels, and labels that joined two men. Bodart's own errata remove one battle and add another. The "
        f'[design](../{DESIGN}#3-corrections-to-v5) lists each with its source.',
        '',
        '## The ranking',
        '',
        f"Commanders are ranked only against others linked by a chain of opponents. The largest such network has "
        f"{s['largest_network_commanders']} commanders, {len(order)} of them ranked. The estimate is in log-odds of winning, with "
        f'its 95% interval; zero is an average commander for his nation. **Intervals overlap widely, so nearby ranks mean '
        f'little:** {interval_note(run)}.',
        '',
        '| Rank | Commander | Nation | Won–lost | Estimate (95% interval) | Rank without nation | v5 rank |',
        '|---:|---|---|:---:|---|---:|---:|',
    ]
    for e in order[:25]:
        old = f"{e['v5']['rank']}" if e['v5'] and e['v5']['network'] == 1 else '—'
        lines.append(f"| {e['rank']} | {e['name']} | {_nations(e, nation)} | {_record(e)} | {_estimate(e)} "
                     f"| {bare[e['unit']]} | {old} |")
    lines += [
        '',
        f'The other {len(order) - 25} are in the [table](../{CSV_OUT}) and the interactive explorer. v5 ranked fewer '
        'commanders, so its ranks are a rough guide only; a dash means v5 had no rank for that commander in its largest network. '
        'Where several nations are shown, the commander led allied armies, which take the nation Bodart names first, or served '
        'more than one state.',
        '',
        '### Who moves when nation is added',
        '',
        'The same battles and prior, with and without nation.',
        '',
        '| Commander | Nation | Rank without nation | Rank with nation |',
        '|---|---|---:|---:|',
        *(f"| {e['name']} | {_nations(e, nation)} | {bare[e['unit']]} | {e['rank']} |" for e in moved),
        '',
        '### Smaller networks',
        '',
        'These cannot be compared with the list above or with one another.',
        '',
        *network_lines(run),
        '',
        '### Nations',
        '',
        *nation_lines(run),
        '',
        '## How well it predicts',
        '',
        'Each battle is predicted by a model that never saw its decade, or its year. Lower is better; equal odds score `0.6931`. '
        'These numbers describe v6. They did not decide what goes into it, because most of the battles were used in earlier tests.',
        '',
        *prediction_lines(run, 'v6'),
        '',
        f"Against v5, on the {vs['change']['battles']} battles both rated and predicting from other decades, v6 changes log loss by "
        f"{_change(vs['change']['battle'])} per battle, from `{vs['v5']['battle_log_loss']:.4f}` to "
        f"`{vs['v6']['battle_log_loss']:.4f}`. With decades weighted equally the change is {_change(vs['change']['decade'])}. "
        'Brackets are 95% intervals from resampling whole decades.',
        '',
        commander_gain_line(run),
        '',
        '## Do commander names still beat shuffled ones?',
        '',
        f"The two commander tests from the [robustness test](bodart-commander-robustness-v1.md), repeated on this list without "
        f"Napoleon ({s['without_napoleon']} battles). Names are shuffled among one nation's battles in the same decade; the real "
        f"names must beat {rb.PASS_MARK * 100:g}% of shuffles. Most battles are the same as before, so this checks that the result "
        'survives the corrections. It is not new evidence.',
        '',
        *shuffle_lines(run),
        '',
        '## Does the order depend on our choices?',
        '',
        *sensitivity_lines(run),
        '',
        '## How decisive the victories were',
        '',
        graded_line(run),
        '',
        '## Limits',
        '',
        f'- **66 battles are missing by mistake.** This was found after the run, so they wait for the next version ([list](../{LEFT_OUT})). '
        'The first version\'s rule against joint commands also rejects a prefix such as "russ." or "M." (Marshal), letter-spaced names, and the '
        '"U." in "U. S. Grant". It left out 55 battles with one commander on each side, among them Eylau and Groß-Görschen (Lützen 1813) for '
        'Napoleon, four of Grant\'s and three of Lee\'s. Four more are out because two generals named Joubert share a label, and seven because '
        'the machine lost the year.',
        "- **Nation and commander cannot be fully separated.** A commander's results also move his nation's estimate, most of all where "
        f"he led a large share of its battles: {leaders(run)}. Some of what such men did is counted as their nation's.",
        '- **A nation has one estimate for the whole period.**' + _sweden(run, bare),
        '- An estimate also reflects the army, subordinates and opponents a commander had. It is not a causal effect.',
        f"- Troop numbers were checked against the page for {s['force_checked']} of {s['battles']} battles; the rest are "
        f"machine-read. {c['index_pages_read_from_ocr']} index pages used to join commanders, Bodart's errata and the "
        f'sources for two of the corrected years were read as machine text only; the [design](../{DESIGN}) marks them.',
        '- The 52 battles of 1814–1815 reserved for a final test are left out, so late Napoleonic careers are incomplete.',
        '- Bodart lists only battles he judged important, and he is the only source.',
        '',
        '## Provenance',
        '',
        f'- Design and corrections: [`{DESIGN}`](../{DESIGN})',
        f'- Battle list: [`{COHORT}`](../{COHORT}), built from [`{IDENTITIES}`](../{IDENTITIES}), '
        f'[`{CORRECTIONS}`](../{CORRECTIONS}) and [`{NATIONS}`](../{NATIONS})',
        f'- All ranked commanders: [`{CSV_OUT}`](../{CSV_OUT}); full run: [`{RUN}`](../{RUN})',
        f"- Base Git commit before the fit: `{run['git_rev']}`",
        '',
    ]
    return '\n'.join(lines)


def render_csv(run, previous='v5'):
    """One line per ranked commander, with the rank he had in the previous version."""
    others = {name: {e['unit']: e for e in s['estimates']} for name, s in run['sensitivities'].items()}
    grades = {e['unit']: e for e in run['graded']['estimates'] if e['appearances'] >= MIN_BATTLES}
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator='\n')
    writer.writerow(['network', 'rank', 'commander', 'bodart_label', 'nations', 'first_year', 'last_year', 'battles', 'wins',
                     'force_checked_battles', 'estimate', 'ci95_low', 'ci95_high', *(f'rank_{name}' for name in others),
                     'grade_network', 'grade_rank', 'grade_estimate', f'{previous}_network', f'{previous}_rank'])
    for n in range(1, run['summary']['networks'] + 1):
        for e in ranking(run, n):
            grade, old = grades.get(e['unit']), e[previous] or {}
            writer.writerow([
                n, e['rank'], e['name'], e['unit'], '; '.join(run['nation_names'][x] for x in e['nations']), *e['years'],
                e['battles'], e['wins'], e['force_checked'], *(f'{x:.4f}' for x in (e['theta'], *e['interval_95'])),
                *(own.get(e['unit'], {}).get('rank') for own in others.values()),
                *((grade['component'], grade['component_rank'], f"{grade['theta']:.4f}") if grade else ('', '', '')),
                old.get('network'), old.get('rank')])
    return buf.getvalue()


def main(argv=None):
    return bc.run_experiment_cli(
        __doc__, prepare_fn=prepare_before_fit, run_fn=run_experiment, render_md_fn=render_report, render_csv_fn=render_csv,
        verify_fn=verify, cohort_path=COHORT, run_path=RUN, report_path=REPORT, csv_path=CSV_OUT, argv=argv)


if __name__ == '__main__':
    main()
