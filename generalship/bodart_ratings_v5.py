"""Bodart ratings v5: 624-row binary + 409-row graded multi-century rerun integrating TYW v1."""

import argparse
from collections import Counter
import csv
import io
from pathlib import Path
import subprocess

from . import bodart_aliases as aliases_v1
from . import bodart_graded as graded
from . import bodart_graded_multi as gm
from . import bodart_ratings as v1
from . import bodart_ratings_v3 as v3
from . import bodart_ratings_v4 as v4
from . import bodart_tyw as tyw
from .sources import digest, read_json, write_json

COHORT = 'data/bodart/ratings-v5/cohort.json'
DESIGN = 'docs/bodart-ratings-v5.md'
CODE = 'generalship/bodart_ratings_v5.py'
TESTS = 'tests/test_bodart_ratings_v5.py'
RUN = 'artifacts/bodart-ratings-v5.json'
REPORT = 'artifacts/bodart-ratings-v5.md'
CSV_OUT = 'artifacts/bodart-ratings-v5.csv'

# Cross-section canonical bridge backed by pinned Bodart index page p924 (Condé p. 95 Seneffe).
V5_BRIDGE = {
    'a k fürst conde': 'a k prinz conde',
}


def require(ok, message):
    if not ok:
        raise ValueError('Bodart v5: ' + message)


def _normalize_row(r, origin, loss_info=None):
    a = V5_BRIDGE.get(r['a'], r['a'])
    b = V5_BRIDGE.get(r['b'], r['b'])
    require(a != b, 'same canonical unit on both sides: ' + r['id'])
    flipped = (a > b)
    out = {
        'id': r['id'],
        'year': r['year'],
        'decade': r['year'] // 10 * 10,
        'place': r['place'],
        'a': b if flipped else a,
        'b': a if flipped else b,
        'a_raw': r['b_raw'] if flipped else r['a_raw'],
        'b_raw': r['a_raw'] if flipped else r['b_raw'],
        'personnel_a': r['personnel_b'] if flipped else r['personnel_a'],
        'personnel_b': r['personnel_a'] if flipped else r['personnel_b'],
        'x': -r['x'] if flipped else r['x'],
        'y': (1 - r['y']) if flipped else r['y'],
        'personnel_checked': bool(r.get('image_checked', r.get('personnel_checked', False))),
        'origin_cohort': origin,
        'source_id': r.get('source_id', ''),
        'source_sha256': r.get('source_sha256', ''),
        'locator': r.get('locator', f'p. {r.get("page", "")}'),
        'scan_url': r.get('scan_url', ''),
    }
    if loss_info is not None:
        la = loss_info['loss_b'] if flipped else loss_info['loss_a']
        lb = loss_info['loss_a'] if flipped else loss_info['loss_b']
        ta = loss_info['loss_type_b'] if flipped else loss_info['loss_type_a']
        tb = loss_info['loss_type_a'] if flipped else loss_info['loss_type_b']
        m_loss = (lb / out['personnel_b']) - (la / out['personnel_a'])
        g_comp = 0.5 * (2 * out['y'] - 1) + 0.5 * graded.clip(m_loss / 0.25, -1.0, 1.0)
        out.update({
            'has_paired_losses': True,
            'loss_origin': loss_info['loss_origin'],
            'loss_a': la, 'loss_b': lb, 'loss_type_a': ta, 'loss_type_b': tb,
            'm_loss': m_loss, 'g_comp': g_comp,
            'both_gesamt_verlust': (ta == 'gesamt_verlust' and tb == 'gesamt_verlust'),
        })
    else:
        out['has_paired_losses'] = False
    return out


def prepare(root):
    reserved = set(read_json(root / v1.RESERVATION)['reserved_final'])
    c4 = read_json(root / v4.COHORT)
    c_tyw = read_json(root / tyw.COHORT)
    c_gm = read_json(root / gm.COHORT)

    gm_by_id = {r['id']: r for r in c_gm['rows']}
    tyw_by_id = {r['id']: r for r in c_tyw['rows']}
    v4_ids = {r['id'] for r in c4['rows']}

    rows = []
    for r in c4['rows']:
        rid = r['id']
        if rid in tyw_by_id:
            tr = tyw_by_id[rid]
            linfo = ({**tr, 'loss_origin': 'bodart-tyw-v1'} if tr['has_paired_losses'] else None)
            rows.append(_normalize_row(tr, 'bodart-tyw-v1', linfo))
        else:
            gr = gm_by_id.get(rid)
            rows.append(_normalize_row(r, r['origin_cohort'], gr))

    added = 0
    for rid, tr in sorted(tyw_by_id.items()):
        if rid not in v4_ids:
            linfo = ({**tr, 'loss_origin': 'bodart-tyw-v1'} if tr['has_paired_losses'] else None)
            rows.append(_normalize_row(tr, 'bodart-tyw-v1', linfo))
            added += 1

    rows.sort(key=lambda r: r['id'])
    require(len({r['id'] for r in rows}) == len(rows), 'duplicate row id')
    require(not ({r['id'] for r in rows} & reserved), 'reserved final leak in v5')

    graded_rows = [r for r in rows if r['has_paired_losses']]
    g_counts = Counter(r[s] for r in graded_rows for s in ('a', 'b'))
    g_cc = v1.components(graded_rows)
    paths = (v4.COHORT, v4.RUN, tyw.COHORT, gm.COHORT, v1.RESERVATION, v1.CODE, graded.CODE, tyw.CODE, DESIGN, CODE, TESTS)
    return {
        'kind': 'bodart-ratings-v5-cohort',
        'version': 5,
        'parent_v4_rows': len(c4['rows']),
        'added_tyw_rows': added,
        'reserved_final': len(reserved),
        'input_sha256': v1.bindings(root, paths),
        'before_v4': aliases_v1.coverage(c4['rows']),
        'after_v5': aliases_v1.coverage(rows),
        'v3_row_ids': c4['v3_row_ids'],
        'graded_summary': {
            'engagements': len(graded_rows),
            'by_origin': dict(sorted(Counter(r['loss_origin'] for r in graded_rows).items())),
            'both_gesamt_verlust': sum(r['both_gesamt_verlust'] for r in graded_rows),
            'mixed_composition': sum(not r['both_gesamt_verlust'] for r in graded_rows),
            'pyrrhic_wins': sum((r['m_loss'] < 0 if r['y'] == 1 else r['m_loss'] > 0) for r in graded_rows),
            'labels': len(g_counts),
            'labels_ge_3': sum(n >= 3 for n in g_counts.values()),
            'components': len(set(g_cc.values())),
            'years': sorted({r['year'] for r in graded_rows}),
        },
        'rows': rows,
    }


def execute(root, cohort):
    require(not (root / RUN).exists(), 'v5 run already exists; preserve it')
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
                         'force_only': v1.predict(force, r), 'equal_odds': 0.5,
                         'seen_labels': sum(u in joint['theta'] for u in (r['a'], r['b']))} for r in test]
    predictions.sort(key=lambda r: r['id'])
    paired_542 = [p for p in predictions if p['id'] in v3_ids]
    sensitivities = {}
    for name, rr, sd in [('prior_sd_0.5', rows, 0.5), ('prior_sd_2', rows, 2.0),
                         ('checked_personnel_only', [r for r in rows if r['personnel_checked']], 1.0)]:
        fitted = v1.fit(rr, theta_sd=sd)
        sensitivities[name] = {'rows': len(rr), 'ids': [r['id'] for r in rr], 'model': fitted,
                               'estimates': v1.estimates(rr, fitted)}
    g_rows = [r for r in rows if r['has_paired_losses']]
    return {
        'kind': 'bodart-provisional-ratings',
        'version': 5,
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
        'graded': {
            'rows': len(g_rows),
            'ids': [r['id'] for r in g_rows],
            'm_loss': graded.run_target(g_rows, 'm_loss'),
            'g_comp': graded.run_target(g_rows, 'g_comp'),
        },
    }


def verify(root, cohort, run):
    require(run['version'] == 5 and run['kind'] == 'bodart-provisional-ratings', 'v5 identity')
    require(run['input_sha256'] == {**cohort['input_sha256'], COHORT: digest(root / COHORT)}, 'v5 input binding')
    for path, sha in run['input_sha256'].items():
        require(digest(root / path) == sha, 'v5 changed bound file: ' + path)
    rows = cohort['rows']
    v3_ids = set(cohort['v3_row_ids'])
    require(not {r['id'] for r in rows} & set(read_json(root / v1.RESERVATION)['reserved_final']), 'v5 final leak')
    require(tyw.approx_equal(v1.estimates(rows, run['model'], intervals=True), run['estimates']), 'v5 estimate mismatch')
    v1.verify_model(rows, run['model'])
    predictions, heldout = [], []
    for fold in run['folds']:
        decade = fold['decade']
        train, test = [r for r in rows if r['decade'] != decade], [r for r in rows if r['decade'] == decade]
        require(fold['train_ids'] == [r['id'] for r in train] and fold['test_ids'] == [r['id'] for r in test], 'v5 fold scope')
        v1.verify_model(train, fold['commander'])
        v1.verify_model(train, fold['force_only'])
        for r in test:
            heldout.append(r['id'])
            predictions.append({'id': r['id'], 'decade': decade, 'y': r['y'],
                                'commander': v1.predict(fold['commander'], r),
                                'force_only': v1.predict(fold['force_only'], r), 'equal_odds': 0.5,
                                'seen_labels': sum(u in fold['commander']['theta'] for u in (r['a'], r['b']))})
    require(sorted(heldout) == sorted(r['id'] for r in rows), 'v5 heldout coverage')
    predictions.sort(key=lambda r: r['id'])
    require(tyw.approx_equal(predictions, run['predictions']), 'v5 predictions mismatch')
    require(tyw.approx_equal(v1.metrics(predictions), run['metrics']), 'v5 metrics mismatch')
    require(tyw.approx_equal(v1.metrics([p for p in predictions if p['id'] in v3_ids]), run['metrics_paired_542']), 'v5 paired metrics')
    for name, sd in [('prior_sd_0.5', 0.5), ('prior_sd_2', 2.0), ('checked_personnel_only', 1.0)]:
        rr = rows if name != 'checked_personnel_only' else [r for r in rows if r['personnel_checked']]
        s = run['sensitivities'][name]
        require(s['ids'] == [r['id'] for r in rr] and s['rows'] == len(rr), 'v5 sensitivity scope: ' + name)
        v1.verify_model(rr, s['model'])
        require(tyw.approx_equal(v1.estimates(rr, s['model']), s['estimates']), 'v5 sensitivity estimates: ' + name)
    g_rows = [r for r in rows if r['has_paired_losses']]
    gb = run['graded']
    require(gb['rows'] == len(g_rows) and gb['ids'] == [r['id'] for r in g_rows], 'v5 graded scope')
    for tkey in ('m_loss', 'g_comp'):
        block = gb[tkey]
        graded.verify_ridge(g_rows, block['model'])
        require(tyw.approx_equal(graded.ridge_estimates(g_rows, block['model'], intervals=True), block['estimates']),
                'v5 graded estimates: ' + tkey)
        preds = []
        for fold in block['folds']:
            yr = fold['year']
            tr, te = [r for r in g_rows if r['year'] != yr], [r for r in g_rows if r['year'] == yr]
            graded.verify_ridge(tr, fold['commander'])
            graded.verify_ridge(tr, fold['force_only'])
            for r in te:
                preds.append({'id': r['id'], 'year': yr, 'target': r[tkey],
                              'commander': graded.predict_ridge(fold['commander'], r),
                              'force_only': graded.predict_ridge(fold['force_only'], r), 'zero': 0.0,
                              'seen_labels': sum(u in fold['commander']['theta'] for u in (r['a'], r['b']))})
        require(tyw.approx_equal(sorted(preds, key=lambda r: r['id']), block['predictions']), 'v5 graded preds: ' + tkey)
        require(tyw.approx_equal(graded.reg_metrics(preds), block['metrics']), 'v5 graded metrics: ' + tkey)


def csv_text(run):
    buf = io.StringIO()
    cols = ['component', 'rank', 'unit', 'battles', 'wins', 'checked_personnel_battles',
            'theta', 'ci95_low', 'ci95_high', 'g_comp_rank', 'g_comp_theta']
    w = csv.DictWriter(buf, fieldnames=cols, lineterminator='\n')
    w.writeheader()
    gc_map = {e['unit']: e for e in run['graded']['g_comp']['estimates'] if e['appearances'] >= 3}
    ranked = sorted([e for e in run['estimates'] if e['rank'] is not None], key=lambda e: (e['component'], e['rank'], e['unit']))
    for e in ranked:
        ge = gc_map.get(e['unit'], {})
        lo, hi = e['interval_95']
        w.writerow({
            'component': e['component'], 'rank': e['rank'], 'unit': e['unit'],
            'battles': e['battles'], 'wins': e['wins'],
            'checked_personnel_battles': e['checked_personnel_battles'],
            'theta': f'{e["theta"]:.6f}', 'ci95_low': f'{lo:.6f}', 'ci95_high': f'{hi:.6f}',
            'g_comp_rank': ge.get('component_rank', ''),
            'g_comp_theta': f'{ge["theta"]:.6f}' if 'theta' in ge else '',
        })
    return buf.getvalue()


def report(root, cohort, run):
    r4 = read_json(root / v4.RUN)
    r3 = read_json(root / v3.RUN)
    b4, a5 = cohort['before_v4'], cohort['after_v5']
    gs = cohort['graded_summary']
    m5, mp, m4, m3 = run['metrics'], run['metrics_paired_542'], r4['metrics'], r3['metrics']
    chk_n = run['sensitivities']['checked_personnel_only']['rows']

    lines = [
        f'# Bodart ratings v5: {a5["engagements"]}-engagement multi-century binary & {gs["engagements"]}-row graded comparison (1619–1904)',
        '',
        f'Primary-verified multi-century expansion integrating `bodart-tyw-v1` (+{cohort["added_tyw_rows"]} rescued '
        f'17th-century rows and 10 index alias groups, plus the pinned `p924.jpg` Condé bridge linking Seneffe 1674 '
        f'to the Thirty Years\' War) into `bodart-ratings-v4`. Expands checked force pairs from '
        f'**{b4["personnel_checked"]}/{b4["engagements"]}** to **{a5["personnel_checked"]}/{a5["engagements"]}** '
        f'({100.0 * a5["personnel_checked"] / a5["engagements"]:.1f}%), provisional binary orders (`≥ 3` appearances) '
        f'from **{b4["ordered_labels"]}** to **{a5["ordered_labels"]}**, and the paired multi-era graded `g_comp` dataset from '
        f'**364** to **{gs["engagements"]}** checked engagements (1619–1815). All 52 reserved-final 1814–1815 entries '
        'remain excluded. Exploratory descriptive diagnostic, not causal WAR.',
        '',
        '## Held-out binary `1/0` evaluation (28 calendar-decade folds)',
        '',
        '| Version / Cohort | Rows | Battle log loss | Battle Brier | Decade log loss | Decade Brier |',
        '| --- | ---: | ---: | ---: | ---: | ---: |',
        f'| **v5 Force + command (all rows)** | {a5["engagements"]} | **{m5["battle_weighted"]["commander"]["log_loss"]:.6f}** | {m5["battle_weighted"]["commander"]["brier"]:.6f} | **{m5["decade_weighted"]["commander"]["log_loss"]:.6f}** | {m5["decade_weighted"]["commander"]["brier"]:.6f} |',
        f'| v5 Force only (all rows) | {a5["engagements"]} | {m5["battle_weighted"]["force_only"]["log_loss"]:.6f} | {m5["battle_weighted"]["force_only"]["brier"]:.6f} | {m5["decade_weighted"]["force_only"]["log_loss"]:.6f} | {m5["decade_weighted"]["force_only"]["brier"]:.6f} |',
        f'| v5 Force + command (paired 542 subset) | 542 | {mp["battle_weighted"]["commander"]["log_loss"]:.6f} | {mp["battle_weighted"]["commander"]["brier"]:.6f} | {mp["decade_weighted"]["commander"]["log_loss"]:.6f} | {mp["decade_weighted"]["commander"]["brier"]:.6f} |',
        f'| v4 Force + command (all 589 rows) | 589 | {m4["battle_weighted"]["commander"]["log_loss"]:.6f} | {m4["battle_weighted"]["commander"]["brier"]:.6f} | {m4["decade_weighted"]["commander"]["log_loss"]:.6f} | {m4["decade_weighted"]["commander"]["brier"]:.6f} |',
        f'| v3 Force + command (paired 542 rows) | 542 | {m3["battle_weighted"]["commander"]["log_loss"]:.6f} | {m3["battle_weighted"]["commander"]["brier"]:.6f} | {m3["decade_weighted"]["commander"]["log_loss"]:.6f} | {m3["decade_weighted"]["commander"]["brier"]:.6f} |',
        '| Equal odds baseline | — | 0.693147 | 0.250000 | 0.693147 | 0.250000 |',
        '',
        f'## Multi-era graded-outcome evaluation ({gs["engagements"]} checked rows, {len(gs["years"])} leave-one-year-out folds, 1619–1815)',
        '',
        f'Covers {gs["by_origin"]["bodart-tyw-v1"]} Thirty Years\' War, {gs["by_origin"]["graded-1701-v1"]} 1701–1714, '
        f'{gs["by_origin"]["graded-v1-syw"]} Seven Years\' War, and {gs["by_origin"]["napoleonic-frame-v1"]} '
        f'double-transcribed Napoleonic/1791–1815 engagements ({gs["both_gesamt_verlust"]} full `Gesamt-Verlust`, '
        f'{gs["mixed_composition"]} mixed, {gs["pyrrhic_wins"]} pyrrhic wins).',
        '',
        '| Target | Model | Battle RMSE | Battle MAE | Year-weighted RMSE | Year-weighted MAE |',
        '| --- | --- | ---: | ---: | ---: | ---: |',
    ]
    for label, tkey in [('Net loss-share margin (`m_loss`)', 'm_loss'), ('Composite grade (`g_comp`)', 'g_comp')]:
        gbw = run['graded'][tkey]['metrics']['battle_weighted']
        gyw = run['graded'][tkey]['metrics']['year_weighted']
        for mname, mkey in [('Force + command', 'commander'), ('Force only', 'force_only'), ('Zero baseline', 'zero')]:
            lines.append(
                f'| {label} | {mname} | {gbw[mkey]["rmse"]:.4f} | {gbw[mkey]["mae"]:.4f} | '
                f'{gyw[mkey]["rmse"]:.4f} | {gyw[mkey]["mae"]:.4f} |'
            )
    lines += [
        '',
        f'## Selected top provisional orders (`≥ 3` appearances, {a5["ordered_labels"]} total across {a5["components"]} components)',
        '',
        f'Checked-only sensitivity covers **{chk_n}** rows. Full {a5["ordered_labels"]}-order table is in [`{CSV_OUT}`](../{CSV_OUT}) '
        'and the interactive explorer (`bodart/explorer.html`).',
        '',
        '| Comp | Rank | Unit | W–L | Binary `theta` (95% CI) | `g_comp` rank (`theta`) |',
        '| ---: | ---: | --- | :---: | --- | --- |',
    ]
    gc_map = {e['unit']: e for e in run['graded']['g_comp']['estimates'] if e['appearances'] >= 3}
    ranked = sorted([e for e in run['estimates'] if e['rank'] is not None], key=lambda e: (e['component'], e['rank'], e['unit']))
    shown_per_comp = Counter()
    for e in ranked:
        if shown_per_comp[e['component']] >= 6 and e['battles'] < 8:
            continue
        shown_per_comp[e['component']] += 1
        lo, hi = e['interval_95']
        ge = gc_map.get(e['unit'])
        gstr = f'#{ge["component_rank"]} (`{ge["theta"]:+.3f}`)' if ge else '—'
        lines.append(
            f'| {e["component"]} | #{e["rank"]} | `{e["unit"]}` | {e["wins"]}–{e["battles"] - e["wins"]} | '
            f'`{e["theta"]:+.3f}` ([{lo:+.2f}, {hi:+.2f}]) | {gstr} |'
        )
    lines += [
        '',
        '## Provenance',
        '',
        f'- Design & admission: [`{DESIGN}`](../{DESIGN})',
        f'- Prepared cohort ({a5["engagements"]} rows): [`{COHORT}`](../{COHORT})',
        f'- Machine-readable CSV ({a5["ordered_labels"]} orders): [`{CSV_OUT}`](../{CSV_OUT})',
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
            require(tyw.approx_equal(cohort, read_json(root / COHORT)), 'cannot revise fitted v5 cohort')
        write_json(root / COHORT, cohort)
        print('Bodart v5 cohort prepared:', cohort['after_v5'], 'graded:', cohort['graded_summary']['engagements'], '; no fit')
        return
    require(tyw.approx_equal(cohort, read_json(root / COHORT)), 'v5 cohort changed')
    if args.run:
        write_json(root / RUN, execute(root, cohort))
    run = read_json(root / RUN)
    verify(root, cohort, run)
    md, csv_data = report(root, cohort, run), csv_text(run)
    if args.write or args.run:
        (root / REPORT).write_text(md, encoding='utf-8')
        (root / CSV_OUT).write_text(csv_data, encoding='utf-8')
    else:
        require((root / REPORT).read_text(encoding='utf-8') == md, 'v5 report differs')
        require((root / CSV_OUT).read_text(encoding='utf-8') == csv_data, 'v5 csv differs')
    print(f'Bodart v5: {cohort["after_v5"]["engagements"]} binary rows ({cohort["after_v5"]["personnel_checked"]} checked), '
          f'{cohort["graded_summary"]["engagements"]} graded rows; saved run primary-verified.')


if __name__ == '__main__':
    main()
