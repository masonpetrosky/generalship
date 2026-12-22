"""Wars of Louis XIV compact comparison (Bodart pp. 77-122, 1649-1697): binary + graded."""

import csv
import io
import math
import subprocess
import unicodedata
from collections import Counter, defaultdict
from functools import partial
from pathlib import Path

from . import bodart_common as bc
from . import bodart_graded as graded
from . import bodart_ratings as v1
from . import bodart_syw as syw
from . import bodart_tyw as tyw
from .sources import digest, read_csv, read_json

SOURCES = 'data/bodart/louis-xiv-v1/sources.json'
CHECKS = 'data/bodart/louis-xiv-v1/image-checks.json'
ALIASES = 'data/bodart/louis-xiv-v1/aliases.json'
COHORT = 'data/bodart/louis-xiv-v1/cohort.json'
V5_COHORT = 'data/bodart/ratings-v5/cohort.json'
DESIGN = 'docs/bodart-louis-xiv-v1.md'
RUN = 'artifacts/bodart-louis-xiv-v1.json'
REPORT = 'artifacts/bodart-louis-xiv-v1.md'
CSV_OUT = 'artifacts/bodart-louis-xiv-v1.csv'

FIRST_PAGE, LAST_PAGE = 77, 122
PREVIOUS_SECTION = {'BL077-001'}  # Lens 1648 closes the Thirty Years' War section on p. 77.
FIELD_TYPES = ('SCHLACHT', 'TREFFEN', 'GEFECHT')
SIDES = ('a', 'b')
MODELS = (('Force + command', 'commander'), ('Force only', 'force_only'), ('Equal odds', 'equal_odds'))
TARGETS = (('Net loss-share margin (`m_loss`)', 'm_loss'), ('Composite grade (`g_comp`)', 'g_comp'))
SENSITIVITIES = (('prior_sd_0.5', 0.5), ('prior_sd_2', 2.0))
COHORT_FACTS = ('summary', 'excluded', 'v5_overlap', 'v5_union')
BOOT_REPS = 2000
BOOT_SEED = 20261221
# Frozen v5 rows whose OCR year does not fit the entries printed around them (pp. 499, 532, 539).
V5_DOUBTFUL_YEARS = ('BL499-015', 'BL532-002', 'BL539-019')

require = partial(bc.require, prefix='Bodart Louis XIV')


def source_registry_with_louis_xiv(root):
    registry = tyw.source_registry_with_tyw(root)
    for source in read_json(root / SOURCES)['sources']:
        require(source['id'] not in registry, 'duplicate source id: ' + source['id'])
        path = root / source['path']
        require(path.is_file() and digest(path) == source['sha256'], 'source hash mismatch: ' + source['id'])
        registry[source['id']] = source
    return registry


def command_label(raw):
    """Printed name as a plain ASCII label, ranks kept (casefolding first turns ß into ss)."""
    text = unicodedata.normalize('NFKD', raw.casefold()).encode('ascii', 'ignore').decode('ascii')
    return ' '.join(''.join(c if c.isalnum() else ' ' for c in text).split())


def section_entries(root):
    return [e for e in read_csv(root / tyw.BULK_CSV)
            if FIRST_PAGE <= int(e['page']) <= LAST_PAGE and e['id'] not in PREVIOUS_SECTION]


def is_land_field(entry):
    kind = (entry['type_reading'] or '').upper()
    return entry['naval'] != 'True' and any(word in kind for word in FIELD_TYPES)


def exclusion_reason(check):
    if check['joint_command']:
        return 'joint_command'
    if not (check['winner_commander'] and check['loser_commander']):
        return 'missing_commander'
    if not (check['winner_personnel'] and check['loser_personnel']):
        return 'missing_personnel'
    return None


def build_row(check, unit_of):
    """One admitted engagement, with sides a and b in alphabetical order of commander unit."""
    winner, loser = ({
        'unit': unit_of.get(command_label(check[side + '_commander']), command_label(check[side + '_commander'])),
        'raw': check[side + '_commander'], 'personnel': check[side + '_personnel'],
        'loss': check[side + '_loss'], 'loss_type': check[side + '_loss_type'],
    } for side in ('winner', 'loser'))
    require(winner['unit'] and loser['unit'] and winner['unit'] != loser['unit'], 'commander pair: ' + check['id'])
    a, b = (winner, loser) if winner['unit'] < loser['unit'] else (loser, winner)
    y = int(a is winner)
    has_losses = all(s['loss'] is not None and 0 < s['loss'] <= s['personnel'] for s in (a, b))
    m_loss = g_comp = None
    if has_losses:
        m_loss = b['loss'] / b['personnel'] - a['loss'] / a['personnel']
        g_comp = 0.5 * (2 * y - 1) + 0.5 * graded.clip(m_loss / 0.25, -1.0, 1.0)
    return {
        'id': check['id'], 'page': check['page'], 'year': check['year'], 'decade': check['year'] // 10 * 10,
        'place': check['place'], 'a': a['unit'], 'b': b['unit'], 'a_raw': a['raw'], 'b_raw': b['raw'],
        'personnel_a': a['personnel'], 'personnel_b': b['personnel'],
        'x': math.log(a['personnel'] / b['personnel']), 'y': y,
        'image_checked': True, 'personnel_checked': True,
        'has_paired_losses': has_losses, 'loss_a': a['loss'], 'loss_b': b['loss'],
        'loss_type_a': a['loss_type'], 'loss_type_b': b['loss_type'], 'm_loss': m_loss, 'g_comp': g_comp,
        'both_gesamt_verlust': has_losses and a['loss_type'] == b['loss_type'] == 'gesamt_verlust',
        'source_id': check['source_id'], 'source_sha256': check['source_sha256'],
        'locator': f'printed p. {check["page"]}, {check["place"]}',
        'scan_url': f'https://archive.org/download/bub_gb_A0kNAAAAYAAJ/page/n{check["page"] + 1}.jpg',
    }


def rows_by_unit(rows):
    out = defaultdict(list)
    for r in rows:
        for side in SIDES:
            out[r[side]].append(r)
    return out


def check_aliases(aliases, registry, rows, v5_outside):
    """Test every identity claim against the cited index page, this cohort and v5's other rows."""
    here, elsewhere = rows_by_unit(rows), rows_by_unit(v5_outside)
    v5_ids = {unit: {r['id'] for r in rr} for unit, rr in elsewhere.items()}
    printed = {command_label(r[side + '_raw']) for r in rows for side in SIDES}
    for record in aliases['groups'] + aliases['kept_apart']:
        require(record['citations'], 'no index citation: ' + record['id'])
        for c in record['citations']:
            source = registry[c['source_id']]
            require(c['source_sha256'] == source['sha256'] and c['index_quote']
                    and source['path'].endswith(f'/p{c["index_page"]}.jpg'), 'index citation: ' + record['id'])
    members = [m for g in aliases['groups'] for m in g['members']]
    require(len(members) == len(set(members)) and set(members) <= printed, 'overlapping or unused alias member')
    grouped = set()
    for g in aliases['groups']:
        unit, pages = g['canonical_unit'], set(g['index_page_references'])
        omitted = sorted(r['id'] for r in here[unit] if r['page'] not in pages)
        require(here[unit] and omitted == sorted(g['index_unlisted_battle_ids']), 'index omissions: ' + g['id'])
        require(set(g['v5_row_ids']) == v5_ids.get(unit, set())
                and all(int(i[2:5]) in pages for i in g['v5_row_ids']), 'v5 link: ' + g['id'])
        grouped.add(unit)
    for unit, unit_rows in here.items():
        require(unit in grouped or (len(unit_rows) == 1 and unit not in v5_ids), 'unchecked identity: ' + unit)
    for k in aliases['kept_apart']:
        require(k['cohort_unit'] in here and k['v5_unit'] not in here
                and set(k['v5_row_ids']) == v5_ids.get(k['v5_unit'], set()), 'kept apart: ' + k['id'])


def winner_loser_forces(row):
    forces = [row['personnel_a'], row['personnel_b']]
    return forces if row['y'] == 1 else forces[::-1]


def decade_spans(rows):
    """Commanders seen in more than one calendar decade, with their decades."""
    spans = {unit: sorted({r['decade'] for r in rr}) for unit, rr in sorted(rows_by_unit(rows).items())}
    return {unit: decades for unit, decades in spans.items() if len(decades) > 1}


def union_with_v5(rows, v5_rows, v5_outside):
    """Count multi-decade commanders if these rows replaced and extended v5 (nothing is fitted)."""
    union = v5_outside + rows
    before, after = decade_spans(v5_rows), decade_spans(union)
    dated = decade_spans([r for r in union if r['id'] not in V5_DOUBTFUL_YEARS])
    here, everywhere = rows_by_unit(rows), rows_by_unit(union)
    v5_ids = {r['id'] for r in v5_rows}

    def tested(rr, spans):
        return sum(r['a'] in spans or r['b'] in spans for r in rr)

    decades = sorted({r['decade'] for r in rows})
    return {
        'v5_rows': len(v5_rows), 'replaced_rows': len(v5_rows) - len(v5_outside),
        'new_rows': len(union) - len(v5_rows), 'union_rows': len(union),
        'v5_commanders': len(rows_by_unit(v5_rows)), 'union_commanders': len(everywhere),
        'v5_multi_decade': len(before), 'union_multi_decade': len(after),
        'v5_rows_with_multi_decade_commander': tested(v5_rows, before),
        'union_rows_with_multi_decade_commander': tested(union, after),
        'gained': sorted(set(after) - set(before)), 'dropped': sorted(set(before) - set(after)),
        'only_through_doubtful_v5_years': sorted(set(after) - set(dated)),
        'rows_by_decade': [{'decade': d, 'v5': sum(r['decade'] == d for r in v5_rows),
                            'union': sum(r['decade'] == d for r in union)} for d in decades],
        'commanders': [{
            'unit': unit, 'decades': d, 'years': [min(r['year'] for r in everywhere[unit]),
                                                  max(r['year'] for r in everywhere[unit])],
            'rows': len(everywhere[unit]), 'rows_here': len(here[unit]),
            'decades_of_v5_rows': sorted({r['decade'] for r in everywhere[unit] if r['id'] in v5_ids}),
        } for unit, d in after.items()],
    }


def prepare(root):
    root = Path(root)
    registry = source_registry_with_louis_xiv(root)
    checks, aliases = read_json(root / CHECKS)['entries'], read_json(root / ALIASES)
    v5_rows = read_json(root / V5_COHORT)['rows']
    section = section_entries(root)
    field = [e for e in section if is_land_field(e)]
    require([e['id'] for e in field] == [c['id'] for c in checks], 'every land field entry needs one image check')

    unit_of = {m: g['canonical_unit'] for g in aliases['groups'] for m in g['members']}
    rows, excluded = [], []
    for c in checks:
        source = registry[c['source_id']]
        require(c['source_sha256'] == source['sha256'] and source['path'].endswith(f'/p{c["page"]:03d}.jpg')
                and int(c['id'][2:5]) == c['page'], 'image check source: ' + c['id'])
        if 'correction' in c:
            fix = c['correction']
            require(registry[fix['source_id']]['sha256'] == fix['source_sha256']
                    and c[fix['field']] == fix['corrected_value'], 'printed correction: ' + c['id'])
        reason = exclusion_reason(c)
        if reason:
            excluded.append({'id': c['id'], 'year': c['year'], 'place': c['place'], 'reason': reason})
        else:
            rows.append(build_row(c, unit_of))
    rows.sort(key=lambda r: (r['year'], r['id']))

    section_ids, admitted = {e['id'] for e in section}, {r['id']: r for r in rows}
    require(not section_ids & set(read_json(root / v1.RESERVATION)['reserved_final']), 'reserved final entry in frame')
    v5_outside = [r for r in v5_rows if r['id'] not in section_ids]
    v5_inside = [r for r in v5_rows if r['id'] in section_ids]
    require({r['id'] for r in v5_inside} <= set(admitted), 'a v5 row in this section would be lost')
    check_aliases(aliases, registry, rows, v5_outside)

    overlap = []
    for old in v5_inside:
        new = admitted[old['id']]
        overlap.append({
            'id': old['id'], 'place': new['place'], 'year': new['year'], 'v5_year': old['year'],
            'forces': winner_loser_forces(new), 'v5_forces': winner_loser_forces(old),
            'v5_personnel_checked': old['personnel_checked'],
            'same_year_and_forces': (new['year'], winner_loser_forces(new)) == (old['year'], winner_loser_forces(old)),
        })

    units, graded_rows = rows_by_unit(rows), [r for r in rows if r['has_paired_losses']]
    battles = [e for e in field if 'SCHLACHT' in e['type_reading']]
    return {
        'kind': 'bodart-louis-xiv-v1-cohort',
        'version': 1,
        'input_sha256': v1.bindings(root, (
            tyw.BULK_CSV, SOURCES, CHECKS, ALIASES, V5_COHORT, v1.RESERVATION, DESIGN)),
        'summary': {
            'section_entries': len(section),
            'naval_entries': sum(e['naval'] == 'True' for e in section),
            'land_field_entries': len(field),
            'land_field_pages': len({e['page'] for e in field}),
            'schlacht_entries': len(battles),
            'schlacht_pages': len({e['page'] for e in battles}),
            'ocr_paired_totals': sum(bool(e['winner_personnel'] and e['loser_personnel']) for e in field),
            'image_checked_entries': len(checks),
            'admitted_rows': len(rows),
            'excluded_by_reason': dict(sorted(Counter(e['reason'] for e in excluded).items())),
            'alias_groups': len(aliases['groups']),
            'alias_groups_joining_labels': sum(len(g['members']) > 1 for g in aliases['groups']),
            'alias_groups_linked_to_v5': sum(bool(g['v5_row_ids']) for g in aliases['groups']),
            'index_page_omissions': sum(len(g['index_unlisted_battle_ids']) for g in aliases['groups']),
            'kept_apart': len(aliases['kept_apart']),
            'labels': len(units),
            'labels_ge_2': sum(len(rr) >= 2 for rr in units.values()),
            'labels_ge_3': sum(len(rr) >= 3 for rr in units.values()),
            'components': len(set(v1.components(rows).values())),
            'years': sorted({r['year'] for r in rows}),
            'graded_paired_rows': len(graded_rows),
            'graded_both_gesamt_verlust': sum(r['both_gesamt_verlust'] for r in graded_rows),
            'graded_pyrrhic_wins': sum(r['m_loss'] < 0 if r['y'] else r['m_loss'] > 0 for r in graded_rows),
        },
        'excluded': excluded,
        'v5_overlap': overlap,
        'v5_union': union_with_v5(rows, v5_rows, v5_outside),
        'rows': rows,
    }


def prepare_before_fit(root):
    cohort = prepare(root)
    if (Path(root) / RUN).exists():
        require(bc.cohort_matches(cohort, read_json(Path(root) / COHORT)), 'a fitted cohort cannot be revised')
    return cohort


def year_split(rows, year):
    return [r for r in rows if r['year'] != year], [r for r in rows if r['year'] == year]


def heldout_predictions(rows, folds):
    """Predictions for each left-out year, computed from that fold's models."""
    out = []
    for fold in folds:
        for r in year_split(rows, fold['year'])[1]:
            out.append({
                'id': r['id'], 'year': r['year'], 'y': r['y'],
                'commander': v1.predict(fold['commander'], r), 'force_only': v1.predict(fold['force_only'], r),
                'equal_odds': 0.5, 'seen_labels': sum(r[side] in fold['commander']['theta'] for side in SIDES),
            })
    return sorted(out, key=lambda p: p['id'])


def score(rows, predictions):
    """Main scores plus the two secondary summaries fixed in the design."""
    by_id = {p['id']: p for p in predictions}

    def gain(row):
        p, sign = by_id[row['id']], 1 if row['y'] else -1
        eta = {k: math.log(p[k] / (1 - p[k])) for k in ('force_only', 'commander')}
        return bc.softplus(-sign * eta['force_only']) - bc.softplus(-sign * eta['commander'])

    seen = [p for p in predictions if p['seen_labels']]
    return {
        'metrics': syw.year_metrics(predictions),
        'seen_commander_rows': {'rows': len(seen), 'years': len({p['year'] for p in seen}),
                                'metrics': syw.year_metrics(seen)},
        'bootstrap': bc.bootstrap_cluster_diff(
            predictions, [p['commander'] for p in predictions], [p['force_only'] for p in predictions],
            cluster_key='year', reps=BOOT_REPS, seed=BOOT_SEED),
        'heldout_gain': {unit: math.fsum(gain(r) for r in rr) for unit, rr in sorted(rows_by_unit(rows).items())},
    }


def analyse(rows):
    """Every fit and score, from the cohort rows alone."""
    folds = []
    for year in sorted({r['year'] for r in rows}):
        train, test = year_split(rows, year)
        folds.append({'year': year, 'train_ids': [r['id'] for r in train], 'test_ids': [r['id'] for r in test],
                      'commander': v1.fit(train), 'force_only': v1.fit(train, commanders=False)})
    predictions = heldout_predictions(rows, folds)
    model = v1.fit(rows)
    sensitivities = {}
    for name, sd in SENSITIVITIES:
        fitted = v1.fit(rows, theta_sd=sd)
        sensitivities[name] = {'model': fitted, 'estimates': syw.syw_estimates(rows, fitted)}
    graded_rows = [r for r in rows if r['has_paired_losses']]
    return {
        'model': model,
        'estimates': syw.syw_estimates(rows, model, intervals=True),
        'folds': folds,
        'predictions': predictions,
        **score(rows, predictions),
        'sensitivities': sensitivities,
        'graded': {'rows': len(graded_rows), 'ids': [r['id'] for r in graded_rows],
                   **{key: graded.run_target(graded_rows, key) for _, key in TARGETS}},
    }


def execute(root):
    """The single historical run. It needs a clean commit of the design, code, tests and cohort."""
    root = Path(root)
    require(not (root / RUN).exists(), 'the single historical run already exists; preserve it')
    status = subprocess.check_output(['git', 'status', '--porcelain'], cwd=root, text=True)
    require(not status, 'commit the design, code, tests and cohort before running')
    cohort = read_json(root / COHORT)
    require(bc.cohort_matches(prepare(root), cohort, approx=True), 'prepared cohort changed')
    return {
        'kind': 'bodart-louis-xiv-v1',
        'version': 1,
        'status': 'primary_verified_exploratory',
        'base_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip(),
        'input_sha256': {**cohort['input_sha256'], COHORT: digest(root / COHORT)},
        **{key: cohort[key] for key in COHORT_FACTS},
        **analyse(cohort['rows']),
    }


def verify_binary(rows, model, theta_sd=1.0):
    require(model['theta_sd'] == theta_sd, 'prior changed')
    v1.verify_model(rows, model)


def verify_folds(rows, folds, check_model):
    require([f['year'] for f in folds] == sorted({r['year'] for r in rows}), 'fold years')
    for fold in folds:
        train, test = year_split(rows, fold['year'])
        require(fold['train_ids'] == [r['id'] for r in train] and fold['test_ids'] == [r['id'] for r in test],
                'fold scope')
        check_model(train, fold['commander'])
        check_model(train, fold['force_only'])
        require(fold['commander']['theta'] and not fold['force_only']['theta'], 'fold model types')


def verify_graded(rows, block, key):
    graded.verify_ridge(rows, block['model'])
    require(bc.approx_equal(graded.ridge_estimates(rows, block['model'], intervals=True), block['estimates'], 1e-9),
            'graded estimates: ' + key)
    verify_folds(rows, block['folds'], graded.verify_ridge)
    predictions = [{
        'id': r['id'], 'year': r['year'], 'target': r[key],
        'commander': graded.predict_ridge(fold['commander'], r),
        'force_only': graded.predict_ridge(fold['force_only'], r), 'zero': 0.0,
        'seen_labels': sum(r[side] in fold['commander']['theta'] for side in SIDES),
    } for fold in block['folds'] for r in year_split(rows, fold['year'])[1]]
    require(bc.approx_equal(sorted(predictions, key=lambda p: p['id']), block['predictions'], 1e-9),
            'graded predictions: ' + key)
    require(bc.approx_equal(graded.reg_metrics(predictions), block['metrics'], 1e-9), 'graded metrics: ' + key)


def verify_analysis(rows, run):
    """Check saved models are optimal for these rows and that every saved number follows from them."""
    verify_binary(rows, run['model'])
    require(bc.approx_equal(syw.syw_estimates(rows, run['model'], intervals=True), run['estimates'], 1e-9), 'estimates')
    verify_folds(rows, run['folds'], verify_binary)
    predictions = heldout_predictions(rows, run['folds'])
    require([p['id'] for p in predictions] == sorted(r['id'] for r in rows), 'held-out coverage')
    require(bc.approx_equal(predictions, run['predictions'], 1e-9), 'predictions')
    for key, value in score(rows, predictions).items():
        require(bc.approx_equal(value, run[key], 1e-9), 'scores: ' + key)
    for name, sd in SENSITIVITIES:
        saved = run['sensitivities'][name]
        verify_binary(rows, saved['model'], sd)
        require(bc.approx_equal(syw.syw_estimates(rows, saved['model']), saved['estimates'], 1e-9), 'sensitivity: ' + name)
    graded_rows = [r for r in rows if r['has_paired_losses']]
    require(run['graded']['ids'] == [r['id'] for r in graded_rows] and run['graded']['rows'] == len(graded_rows),
            'graded scope')
    for _, key in TARGETS:
        verify_graded(graded_rows, run['graded'][key], key)


def verify(root):
    """Check the saved run against its inputs, without refitting."""
    root = Path(root)
    cohort, run = read_json(root / COHORT), read_json(root / RUN)
    require(bc.cohort_matches(prepare(root), cohort, approx=True), 'prepared cohort changed')
    require(run['kind'] == 'bodart-louis-xiv-v1' and run['version'] == 1, 'run identity')
    bc.verify_input_bindings(root, run['input_sha256'], {**cohort['input_sha256'], COHORT: digest(root / COHORT)},
                             prefix='Bodart Louis XIV')
    require(all(run[key] == cohort[key] for key in COHORT_FACTS), 'cohort facts differ in run')
    verify_analysis(cohort['rows'], run)
    require((root / REPORT).read_text(encoding='utf-8') == render_report(run), 'report out of date')
    require((root / CSV_OUT).read_text(encoding='utf-8') == render_csv(run), 'csv out of date')


def ordered_estimates(run):
    return sorted((e for e in run['estimates'] if e['ordered']), key=lambda e: (e['component'], e['component_rank']))


def render_csv(run):
    buffer = io.StringIO()
    columns = ['component', 'rank', 'unit', 'display_label', 'appearances', 'wins', 'losses', 'min_year', 'max_year',
               'theta', 'ci95_low', 'ci95_high', 'heldout_log_loss_gain', 'g_comp_rank', 'g_comp_theta', 'm_loss_rank']
    writer = csv.DictWriter(buffer, fieldnames=columns, lineterminator='\n')
    writer.writeheader()
    by_target = {key: {e['unit']: e for e in run['graded'][key]['estimates']} for _, key in TARGETS}
    for e in ordered_estimates(run):
        g, m = by_target['g_comp'].get(e['unit'], {}), by_target['m_loss'].get(e['unit'], {})
        writer.writerow({
            'component': e['component'], 'rank': e['component_rank'],
            **{k: e[k] for k in ('unit', 'display_label', 'appearances', 'wins', 'losses', 'min_year', 'max_year')},
            **{k: f'{e[k]:.6f}' for k in ('theta', 'ci95_low', 'ci95_high')},
            'heldout_log_loss_gain': f'{run["heldout_gain"][e["unit"]]:.6f}',
            'g_comp_rank': g.get('component_rank') or '', 'g_comp_theta': f'{g["theta"]:.6f}' if g else '',
            'm_loss_rank': m.get('component_rank') or '',
        })
    return buffer.getvalue()


def wins_on(metrics, model, reference):
    """Names of the held-out scores on which one model beats another."""
    return [f'{weight} {name}' for weight in ('battle', 'year') for name, key in (('log loss', 'log_loss'), ('Brier', 'brier'))
            if metrics[weight + '_weighted'][model][key] < metrics[weight + '_weighted'][reference][key]]


def verdict(metrics, model, reference):
    better = wins_on(metrics, model, reference)
    detail = f' ({", ".join(better)})' if 0 < len(better) < 4 else ''
    return f'{len(better)} of 4 scores{detail}'


def score_lines(metrics):
    return [
        f'| {label} | ' + ' | '.join(f'{metrics[w + "_weighted"][key][m]:.6f}' for w in ('battle', 'year')
                                     for m in ('log_loss', 'brier')) + ' |'
        for label, key in MODELS]


def interval(delta):
    crosses = delta['ci95_low'] <= 0 <= delta['ci95_high']
    return (f'`{delta["mean"]:+.4f}`, 95% interval `[{delta["ci95_low"]:+.4f}, {delta["ci95_high"]:+.4f}]`, '
            f'which {"includes" if crosses else "excludes"} zero')


def render_report(run):
    s, overlap, union, seen = run['summary'], run['v5_overlap'], run['v5_union'], run['seen_commander_rows']
    reasons = s['excluded_by_reason']
    battle = run['metrics']['battle_weighted']
    total_gain = s['admitted_rows'] * (battle['force_only']['log_loss'] - battle['commander']['log_loss'])
    leaders = sorted(run['estimates'], key=lambda e: (-run['heldout_gain'][e['unit']], e['unit']))[:2]
    score_header = ['| Model | Battle log loss | Battle Brier | Year-weighted log loss | Year-weighted Brier |',
                    '| --- | ---: | ---: | ---: | ---: |']
    lines = [
        '# Wars of Louis XIV compact comparison (Bodart pp. 77–122, 1649–1697)',
        '',
        f'**{s["admitted_rows"]}** engagements, every one read from its page scan. Leaving out one year at a time, '
        f'force + command beats force only on **{verdict(run["metrics"], "commander", "force_only")}** and equal odds '
        f'on **{verdict(run["metrics"], "commander", "equal_odds")}**.',
        '',
        'This is primary-verified, exploratory work on a single compiler. It is not causal WAR.',
        '',
        f'## Held-out results ({len(s["years"])} year folds, {s["admitted_rows"]} rows)',
        '',
        *score_header,
        *score_lines(run['metrics']),
        '',
        'Force + command minus force only, resampling whole years (negative favours force + command):',
        '',
        f'- Battle log loss: {interval(run["bootstrap"]["battle_log_loss_delta"])}.',
        f'- Year-weighted log loss: {interval(run["bootstrap"]["year_log_loss_delta"])}.',
        '',
        'The resampling keeps the saved predictions fixed, and the folds share most of their training rows. The real '
        'uncertainty is therefore wider than these intervals.',
        '',
        f'Added over all {s["admitted_rows"]} rows, the log-loss gain is `{total_gain:+.3f}`. The largest sums are in the '
        'rows of ' + ' and '.join(f'{e["display_label"]} (`{run["heldout_gain"][e["unit"]]:+.3f}`, {e["appearances"]} rows)'
                                  for e in leaders) + '.',
        '',
        f'Only **{seen["rows"]}** of the {s["admitted_rows"]} rows have a commander who also appears in another year, '
        'so only those rows can test commander skill:',
        '',
        *score_header,
        *score_lines(seen['metrics']),
        '',
        f'The full-sample force slope, fitted with the commander effects, is `{run["model"]["beta"]:+.4f}`.'
        + (' It is negative: with commanders accounted for, the larger force did not win more often in these rows.' if run['model']['beta'] < 0 else ''),
        '',
        f'## Graded outcomes ({s["graded_paired_rows"]} rows with losses printed for both sides)',
        '',
        f'Rows with a full `Gesamt-Verlust` on both sides: {s["graded_both_gesamt_verlust"]}. Rows where the winner lost '
        f'the larger share: {s["graded_pyrrhic_wins"]}.',
        '',
        '| Target | Model | Battle RMSE | Battle MAE | Year-weighted RMSE | Year-weighted MAE |',
        '| --- | --- | ---: | ---: | ---: | ---: |',
    ]
    for label, key in TARGETS:
        metrics = run['graded'][key]['metrics']
        for name, model in (*MODELS[:2], ('Zero baseline', 'zero')):
            cells = [f'{metrics[w + "_weighted"][model][m]:.4f}' for w in ('battle', 'year') for m in ('rmse', 'mae')]
            lines.append(f'| {label} | {name} | ' + ' | '.join(cells) + ' |')
    lines += [
        '',
        '## Provisional orders (two or more appearances)',
        '',
        'Ranks hold only within a connected component, and the intervals overlap widely. "Held-out gain" is the '
        'summed log-loss improvement of force + command over force only in that commander\'s rows; each row counts '
        'for both of its commanders. The SD columns give the rank under the two other commander priors.',
        '',
        '| Comp | Commander | W–L | Years | Rank (`theta`, 95% interval) | SD 0.5 | SD 2.0 | `g_comp` rank | Held-out gain |',
        '| ---: | --- | :---: | :---: | --- | :---: | :---: | :---: | ---: |',
    ]
    ranks = [{e['unit']: e['component_rank'] for e in estimates} for estimates in (
        run['sensitivities']['prior_sd_0.5']['estimates'], run['sensitivities']['prior_sd_2']['estimates'],
        run['graded']['g_comp']['estimates'])]
    for e in ordered_estimates(run):
        others = ' | '.join(str(r.get(e['unit']) or '—') for r in ranks)
        lines.append(
            f'| {e["component"]} | {e["display_label"]} | {e["wins"]}–{e["losses"]} | {e["min_year"]}–{e["max_year"]} | '
            f'**#{e["component_rank"]}** (`{e["theta"]:+.3f}`, [{e["ci95_low"]:+.2f}, {e["ci95_high"]:+.2f}]) | '
            f'{others} | `{run["heldout_gain"][e["unit"]]:+.3f}` |')
    lines += [
        '',
        '## Coverage',
        '',
        f'- **Frame:** {s["section_entries"]} entries in the section, {s["naval_entries"]} of them naval. '
        f'**{s["land_field_entries"]}** are land field engagements ({s["schlacht_entries"]} `SCHLACHT`) on '
        f'{s["land_field_pages"]} pages. The OCR table has both force totals for {s["ocr_paired_totals"]}.',
        f'- **Image checks:** {s["image_checked_entries"]} of {s["land_field_entries"]} entries.',
        f'- **Commanders:** {s["labels"]} in {s["components"]} components; {s["labels_ge_2"]} appear at least twice and '
        f'{s["labels_ge_3"]} at least three times.',
        f'- **Identity checks:** {s["alias_groups"]} index-checked groups. {s["alias_groups_joining_labels"]} join '
        f'different printed names, and {s["alias_groups_linked_to_v5"]} link to v5 rows outside this section. '
        f'{s["kept_apart"]} similar v5 names are kept apart.',
        f'- **Excluded:** {len(run["excluded"])} entries: {reasons["joint_command"]} joint commands, '
        f'{reasons["missing_commander"]} with an unnamed commander, {reasons["missing_personnel"]} with a missing force.',
        '',
        '| Excluded entry | Year | Place | Reason |',
        '| --- | ---: | --- | --- |',
        *(f'| `{e["id"]}` | {e["year"]} | {e["place"]} | {e["reason"].replace("_", " ")} |' for e in run['excluded']),
        '',
        '## Combined with `bodart-ratings-v5`',
        '',
        f'{len(overlap)} rows are already in v5 and {union["new_rows"]} are new. The scans confirm v5\'s year and forces '
        f'in {sum(o["same_year_and_forces"] for o in overlap)} of the {len(overlap)} shared rows, '
        f'{sum(not o["v5_personnel_checked"] for o in overlap)} of which v5 had not checked.',
        '',
        'The counts below only show what a later merge could test. No combined model was fitted, and v5 is unchanged.',
        '',
        '| | v5 | v5 with these rows |',
        '| --- | ---: | ---: |',
        f'| Rows | {union["v5_rows"]} | {union["union_rows"]} |',
        f'| Commanders | {union["v5_commanders"]} | {union["union_commanders"]} |',
        f'| Commanders in more than one calendar decade | {union["v5_multi_decade"]} | {union["union_multi_decade"]} |',
        f'| Rows with at least one such commander | {union["v5_rows_with_multi_decade_commander"]} | '
        f'{union["union_rows_with_multi_decade_commander"]} |',
        *(f'| Rows in the {d["decade"]}s | {d["v5"]} | {d["union"]} |' for d in union['rows_by_decade']),
        '',
        f'{len(union["gained"])} commanders are added. One v5 label is dropped: `hz karl v lothringen` joins two dukes of '
        'Lorraine whom Bodart\'s index separates. Wilhelm v. Oranien, later Wilhelm III. of England, is added because v5 '
        'uses two labels for that one person. A span can be short: any two battles either side of a decade boundary count.',
        '',
        '| Multi-decade commander in this section | Years | Rows | Decades | Decades with a v5 row |',
        '| --- | :---: | ---: | --- | --- |',
    ]
    names = {e['unit']: e['display_label'] for e in run['estimates']}
    for c in union['commanders']:
        if c['rows_here']:
            added = ' (added)' if c['unit'] in union['gained'] else ''
            lines.append(f'| {names[c["unit"]]}{added} | {c["years"][0]}–{c["years"][1]} | {c["rows"]} | '
                         + ' | '.join(', '.join(f'{d}s' for d in c[key]) or 'none'
                                      for key in ('decades', 'decades_of_v5_rows')) + ' |')
    others = [c['unit'] for c in union['commanders'] if not c['rows_here']]
    lines += [
        '',
        f'The other {len(others)} come from v5 alone: ' + ', '.join(f'`{u}`' for u in others) + '.',
        '',
        f'{len(V5_DOUBTFUL_YEARS)} v5 rows have a doubtful OCR year ({", ".join(f"`{i}`" for i in V5_DOUBTFUL_YEARS)}; '
        'see the design). On this list only because of them: '
        + ', '.join(f'`{u}`' for u in union['only_through_doubtful_v5_years']) + '.',
        '',
        '## Provenance',
        '',
        f'- Design, committed before the fit: [`{DESIGN}`](../{DESIGN})',
        f'- Page scans added here: [`{SOURCES}`](../{SOURCES})',
        f'- Image checks: [`{CHECKS}`](../{CHECKS})',
        f'- Index-backed identities: [`{ALIASES}`](../{ALIASES})',
        f'- Prepared cohort: [`{COHORT}`](../{COHORT})',
        f'- Commander table: [`{CSV_OUT}`](../{CSV_OUT})',
        f'- Git commit before the fit: `{run["base_commit"]}`',
        '',
    ]
    return '\n'.join(lines)


def main(argv=None):
    bc.run_experiment_cli(
        __doc__,
        prepare_fn=prepare_before_fit,
        run_fn=execute,
        render_md_fn=render_report,
        render_csv_fn=render_csv,
        verify_fn=verify,
        cohort_path=COHORT,
        run_path=RUN,
        report_path=REPORT,
        csv_path=CSV_OUT,
        argv=argv,
    )


if __name__ == '__main__':
    main()
