"""Bodart ratings v4: expanded 589-row multi-century rerun integrating verified SYW & 1701-1714 cohorts."""

import argparse
from pathlib import Path
import subprocess

from . import bodart_1701_1714 as w1701
from . import bodart_aliases as aliases_v1
from . import bodart_ratings as v1
from . import bodart_ratings_v2 as v2
from . import bodart_ratings_v3 as v3
from . import bodart_syw as syw
from .sources import digest, read_json, write_json

COHORT = 'data/bodart/ratings-v4/cohort.json'
DESIGN = 'docs/bodart-ratings-v4.md'
CODE = 'generalship/bodart_ratings_v4.py'
TESTS = 'tests/test_bodart_ratings_v4.py'
RUN = 'artifacts/bodart-ratings-v4.json'
REPORT = 'artifacts/bodart-ratings-v4.md'
CSV_OUT = 'artifacts/bodart-ratings-v4.csv'

# Cross-section canonical bridges backed by pinned Bodart index pages p933 and p921.
CROSS_SECTION_BRIDGE = {
    'prinz karl v lothringen': 'fm prinz karl v lothringen',
    'erbprinz v braunschweig': 'hz v braunschweig',
}


def require(ok, message):
    if not ok:
        raise ValueError('Bodart v4: ' + message)


def _normalize_row(r, origin):
    a = CROSS_SECTION_BRIDGE.get(r['a'], r['a'])
    b = CROSS_SECTION_BRIDGE.get(r['b'], r['b'])
    require(a != b, 'same canonical unit on both sides: ' + r['id'])
    out = {
        'id': r['id'],
        'year': r['year'],
        'decade': r['year'] // 10 * 10,
        'place': r['place'],
        'a': a,
        'b': b,
        'a_raw': r['a_raw'],
        'b_raw': r['b_raw'],
        'personnel_a': r['personnel_a'],
        'personnel_b': r['personnel_b'],
        'x': r['x'],
        'y': r['y'],
        'personnel_checked': bool(r.get('image_checked', r.get('personnel_checked', False))),
        'origin_cohort': origin,
        'source_id': r['source_id'],
        'source_sha256': r['source_sha256'],
        'locator': r['locator'],
        'scan_url': r['scan_url'],
    }
    if a > b:
        out['a'], out['b'] = b, a
        out['a_raw'], out['b_raw'] = out['b_raw'], out['a_raw']
        out['personnel_a'], out['personnel_b'] = out['personnel_b'], out['personnel_a']
        out['x'], out['y'] = -out['x'], 1 - out['y']
    return out


def prepare(root):
    reserved = set(read_json(root / v1.RESERVATION)['reserved_final'])
    c3 = read_json(root / v3.COHORT)
    c_syw = read_json(root / syw.COHORT)
    c_17 = read_json(root / w1701.COHORT)

    override = {}
    for r in c_syw['rows']:
        override[r['id']] = _normalize_row(r, 'bodart-syw-v1')
    for r in c_17['rows']:
        require(r['id'] not in override, 'duplicate override id: ' + r['id'])
        override[r['id']] = _normalize_row(r, 'bodart-1701-1714-v1')

    v3_ids = {r['id'] for r in c3['rows']}
    rows = []
    for r in c3['rows']:
        if r['id'] in override:
            rows.append(override[r['id']])
        else:
            rows.append(_normalize_row(r, 'bodart-ratings-v3'))
    added = 0
    for rid, r in sorted(override.items()):
        if rid not in v3_ids:
            rows.append(r)
            added += 1

    rows.sort(key=lambda r: r['id'])
    require(len({r['id'] for r in rows}) == len(rows), 'duplicate row id')
    require(not ({r['id'] for r in rows} & reserved), 'reserved final leak in v4')

    paths = (v3.COHORT, v3.RUN, syw.COHORT, w1701.COHORT, v1.RESERVATION, v1.CODE, DESIGN, CODE, TESTS)
    return {
        'kind': 'bodart-ratings-v4-cohort',
        'parent_v3_rows': len(c3['rows']),
        'added_verified_rows': added,
        'reserved_final': len(reserved),
        'input_sha256': v1.bindings(root, paths),
        'before_v3': aliases_v1.coverage(c3['rows']),
        'after_v4': aliases_v1.coverage(rows),
        'v3_row_ids': sorted(v3_ids),
        'rows': rows,
    }


def execute(root, cohort):
    require(not (root / RUN).exists(), 'v4 run already exists; preserve it')
    rows = cohort['rows']
    v3_ids = set(cohort['v3_row_ids'])
    model = v1.fit(rows)
    folds, predictions = [], []
    for decade in sorted({r['decade'] for r in rows}):
        train, test = [r for r in rows if r['decade'] != decade], [r for r in rows if r['decade'] == decade]
        joint, force = v1.fit(train), v1.fit(train, commanders=False)
        folds.append({'decade': decade, 'train_ids': [r['id'] for r in train], 'test_ids': [r['id'] for r in test],
                      'commander': joint, 'force_only': force})
        predictions += [{'id': r['id'], 'decade': decade, 'y': r['y'], 'commander': v1.predict(joint, r),
                         'force_only': v1.predict(force, r), 'equal_odds': .5,
                         'seen_labels': sum(u in joint['theta'] for u in (r['a'], r['b']))} for r in test]
    predictions = sorted(predictions, key=lambda r: r['id'])
    paired_542 = [p for p in predictions if p['id'] in v3_ids]
    sensitivities = {}
    for name, rr, sd in [('prior_sd_0.5', rows, .5), ('prior_sd_2', rows, 2.),
                         ('checked_personnel_only', [r for r in rows if r['personnel_checked']], 1.)]:
        fitted = v1.fit(rr, theta_sd=sd)
        sensitivities[name] = {'rows': len(rr), 'ids': [r['id'] for r in rr], 'model': fitted,
                               'estimates': v1.estimates(rr, fitted)}
    return {
        'kind': 'bodart-provisional-ratings',
        'version': 4,
        'status': 'primary_verified_exploratory',
        'base_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip(),
        'input_sha256': {**cohort['input_sha256'], COHORT: digest(root / COHORT)},
        'model': model,
        'estimates': v1.estimates(rows, model, intervals=True),
        'folds': folds,
        'predictions': predictions,
        'metrics': v1.metrics(predictions),
        'metrics_paired_542': v1.metrics(paired_542),
        'sensitivities': sensitivities,
    }


def verify(root, cohort, run):
    require(run['version'] == 4 and run['kind'] == 'bodart-provisional-ratings', 'v4 identity')
    require(run['input_sha256'] == {**cohort['input_sha256'], COHORT: digest(root / COHORT)}, 'v4 input binding')
    for path, sha in run['input_sha256'].items():
        require(digest(root / path) == sha, 'v4 changed bound file: ' + path)
    rows = cohort['rows']
    v3_ids = set(cohort['v3_row_ids'])
    require(not ({r['id'] for r in rows} & set(read_json(root / v1.RESERVATION)['reserved_final'])), 'v4 final leak')
    require(v1.estimates(rows, run['model'], intervals=True) == run['estimates'], 'v4 estimate mismatch')
    models = [(rows, run['model'], True, 1.)]
    predictions, heldout = [], []
    for fold in run['folds']:
        decade = fold['decade']
        train, test = [r for r in rows if r['decade'] != decade], [r for r in rows if r['decade'] == decade]
        require(fold['train_ids'] == [r['id'] for r in train] and fold['test_ids'] == [r['id'] for r in test],
                'v4 fold scope')
        models += [(train, fold['commander'], True, 1.), (train, fold['force_only'], False, 1.)]
        for r in test:
            heldout.append(r['id'])
            predictions.append({'id': r['id'], 'decade': decade, 'y': r['y'],
                                'commander': v1.predict(fold['commander'], r),
                                'force_only': v1.predict(fold['force_only'], r), 'equal_odds': .5,
                                'seen_labels': sum(u in fold['commander']['theta'] for u in (r['a'], r['b']))})
    require(sorted(heldout) == sorted(r['id'] for r in rows), 'v4 heldout coverage')
    predictions = sorted(predictions, key=lambda r: r['id'])
    require(predictions == run['predictions'], 'v4 predictions mismatch')
    require(v1.metrics(predictions) == run['metrics'], 'v4 metrics mismatch')
    require(v1.metrics([p for p in predictions if p['id'] in v3_ids]) == run['metrics_paired_542'], 'v4 paired metrics')
    for name, sd in [('prior_sd_0.5', .5), ('prior_sd_2', 2.), ('checked_personnel_only', 1.)]:
        rr = rows if name != 'checked_personnel_only' else [r for r in rows if r['personnel_checked']]
        s = run['sensitivities'][name]
        require(s['ids'] == [r['id'] for r in rr] and s['rows'] == len(rr), 'v4 sensitivity scope: ' + name)
        require(v1.estimates(rr, s['model']) == s['estimates'], 'v4 sensitivity estimates: ' + name)
        models.append((rr, s['model'], True, sd))
    for rr, model, commanders, sd in models:
        require(model['theta_sd'] == sd, 'v4 prior changed')
        require(set(model['theta']) == ({r[s] for r in rr for s in ('a', 'b')} if commanders else set()), 'v4 labels')
        v1.verify_model(rr, model)


def report(root, cohort, run):
    r1 = read_json(root / v1.RUN)
    r2 = read_json(root / v2.RUN)
    r3 = read_json(root / v3.RUN)
    b, a = cohort['before_v3'], cohort['after_v4']
    m1, m2, m3, m4, mp = r1['metrics'], r2['metrics'], r3['metrics'], run['metrics'], run['metrics_paired_542']
    ranked = sorted([e for e in run['estimates'] if e['rank'] is not None],
                    key=lambda e: (e['component'], e['rank'], e['unit']))
    sens05 = {e['unit']: e['rank'] for e in run['sensitivities']['prior_sd_0.5']['estimates']}
    sens2 = {e['unit']: e['rank'] for e in run['sensitivities']['prior_sd_2']['estimates']}
    sensc = {e['unit']: e['rank'] for e in run['sensitivities']['checked_personnel_only']['estimates']}

    lines = [
        '# Bodart provisional ratings v4: expanded 589-engagement multi-century rerun',
        '',
        'Primary-verified expansion integrating our verified Seven Years\' War (`bodart-syw-v1`, 40 rows) '
        'and 1701–1714 Spanish Succession & Great Northern War (`bodart-1701-1714-v1`, 42 rows) cohorts '
        'into `bodart-ratings-v3`, using the frozen symmetric force-adjusted solver across the same '
        '**28 calendar-decade folds** (1619–1904). All 52 reserved-final 1814–1815 entries remain '
        'excluded. This is a development diagnostic, not causal generalship or WAR.',
        '',
        '## Held-out comparison: v1 → v2 → v3 → v4 (28 calendar-decade folds)',
        '',
        '| Version / model | Rows | Battle log loss | Battle Brier | Decade-weighted log loss | Decade-weighted Brier | Force slope (`beta`) |',
        '| --- | ---: | ---: | ---: | ---: | ---: | ---: |',
        f'| **v4 Force + command (expanded)** | **{a["engagements"]}** | **{m4["battle_weighted"]["commander"]["log_loss"]:.6f}** | '
        f'{m4["battle_weighted"]["commander"]["brier"]:.6f} | '
        f'**{m4["decade_weighted"]["commander"]["log_loss"]:.6f}** | '
        f'{m4["decade_weighted"]["commander"]["brier"]:.6f} | {run["model"]["beta"]:.6f} |',
        f'| v4 Force only (expanded) | {a["engagements"]} | {m4["battle_weighted"]["force_only"]["log_loss"]:.6f} | '
        f'{m4["battle_weighted"]["force_only"]["brier"]:.6f} | '
        f'{m4["decade_weighted"]["force_only"]["log_loss"]:.6f} | '
        f'{m4["decade_weighted"]["force_only"]["brier"]:.6f} | — |',
        f'| v4 Force + command (paired 542 test IDs) | 542 | {mp["battle_weighted"]["commander"]["log_loss"]:.6f} | '
        f'{mp["battle_weighted"]["commander"]["brier"]:.6f} | '
        f'{mp["decade_weighted"]["commander"]["log_loss"]:.6f} | '
        f'{mp["decade_weighted"]["commander"]["brier"]:.6f} | — |',
        f'| v3 Force + command | 542 | {m3["battle_weighted"]["commander"]["log_loss"]:.6f} | '
        f'{m3["battle_weighted"]["commander"]["brier"]:.6f} | '
        f'{m3["decade_weighted"]["commander"]["log_loss"]:.6f} | '
        f'{m3["decade_weighted"]["commander"]["brier"]:.6f} | {r3["model"]["beta"]:.6f} |',
        f'| v2 Force + command | 542 | {m2["battle_weighted"]["commander"]["log_loss"]:.6f} | '
        f'{m2["battle_weighted"]["commander"]["brier"]:.6f} | '
        f'{m2["decade_weighted"]["commander"]["log_loss"]:.6f} | '
        f'{m2["decade_weighted"]["commander"]["brier"]:.6f} | {r2["model"]["beta"]:.6f} |',
        f'| v1 Force + command | 542 | {m1["battle_weighted"]["commander"]["log_loss"]:.6f} | '
        f'{m1["battle_weighted"]["commander"]["brier"]:.6f} | '
        f'{m1["decade_weighted"]["commander"]["log_loss"]:.6f} | '
        f'{m1["decade_weighted"]["commander"]["brier"]:.6f} | {r1["model"]["beta"]:.6f} |',
        f'| Equal odds (0.5) | — | 0.693147 | 0.250000 | 0.693147 | 0.250000 | — |',
        '',
        '## Coverage and connectivity changes (v3 → v4)',
        '',
        f'- **Engagements:** **{b["engagements"]} → {a["engagements"]}** (+{cohort["added_verified_rows"]} newly rescued primary-checked engagements: +21 Seven Years\' War, +26 1701–1714).',
        f'- **Checked force pairs:** **{b["personnel_checked"]} → {a["personnel_checked"]}** ({100 * a["personnel_checked"] / a["engagements"]:.1f}%).',
        f'- **Command labels:** **{b["labels"]} → {a["labels"]}** estimated labels; **{b["ordered_labels"]} → {a["ordered_labels"]}** provisional orders (`≥ 3` appearances).',
        f'- **Connectivity:** **{b["components"]} → {a["components"]}** opponent components (largest component: **{b["largest_component_labels"]} → {a["largest_component_labels"]}** labels).',
        '',
        '## Provisional leaders across major opponent components (`≥ 3` appearances)',
        '',
        f'All {len(ranked)} provisional orders across components are browsable in the '
        '[interactive explorer](../bodart/explorer.html) and downloadable in '
        f'[`{CSV_OUT}`](../{CSV_OUT}). Marginal 95% Laplace intervals overlap widely; components have no common scale.',
        '',
        '| Comp | Rank | Unit | W–L | Checked | Theta | 95% interval | SD 0.5 / SD 2 / Checked-only |',
        '| ---: | ---: | --- | :---: | :---: | ---: | :---: | :---: |',
    ]
    shown = [e for e in ranked if e['component'] == 1][:15] + [e for e in ranked if e['component'] in (2, 3, 4, 5)]
    for e in shown:
        lo, hi = e['interval_95']
        r05, r2, rc = sens05.get(e['unit']) or '—', sens2.get(e['unit']) or '—', sensc.get(e['unit']) or '—'
        lines.append(
            f'| {e["component"]} | {e["rank"]} | `{e["unit"]}` | {e["wins"]}–{e["battles"] - e["wins"]} | '
            f'{e["checked_personnel_battles"]}/{e["battles"]} | {e["theta"]:+.3f} | '
            f'[{lo:+.3f}, {hi:+.3f}] | {r05} / {r2} / {rc} |'
        )
    lines += [
        '',
        '## Provenance',
        '',
        f'- Design & admission: [`{DESIGN}`](../{DESIGN})',
        f'- Prepared v4 cohort: [`{COHORT}`](../{COHORT})',
        f'- Full estimates CSV: [`{CSV_OUT}`](../{CSV_OUT})',
        f'- Saved run JSON: [`{RUN}`](../{RUN})',
        f'- Base Git commit before fit: `{run["base_commit"]}`',
        '',
    ]
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument('--prepare', action='store_true')
    action.add_argument('--run', action='store_true')
    action.add_argument('--write', action='store_true')
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    cohort = prepare(root)
    if args.prepare:
        if (root / RUN).exists():
            require(cohort == read_json(root / COHORT), 'cannot revise fitted v4 cohort')
        write_json(root / COHORT, cohort)
        print('v4 prepared:', cohort['before_v3'], '->', cohort['after_v4'])
        return
    require(cohort == read_json(root / COHORT), 'v4 prepared cohort changed')
    if args.run:
        write_json(root / RUN, execute(root, cohort))
    run = read_json(root / RUN)
    verify(root, cohort, run)
    md, csv_data = report(root, cohort, run), v1.csv_text(run)
    if args.write or args.run:
        (root / REPORT).write_text(md, encoding='utf-8')
        (root / CSV_OUT).write_text(csv_data, encoding='utf-8')
    else:
        require((root / REPORT).read_text(encoding='utf-8') == md, 'v4 report differs')
        require((root / CSV_OUT).read_text(encoding='utf-8') == csv_data, 'v4 CSV differs')
    print(f'Bodart v4: {len(cohort["rows"])} rows ({cohort["after_v4"]["personnel_checked"]} checked); saved run primary-verified.')


if __name__ == '__main__':
    main()
