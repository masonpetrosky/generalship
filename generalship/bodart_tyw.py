"""Thirty Years' War compact comparison (Bodart pp. 49-77, 1618-1648): binary + graded."""

import argparse
from collections import Counter
import csv
import io
import math
from pathlib import Path
import subprocess

from . import bodart_1701_1714 as w1701
from . import bodart_graded as graded
from . import bodart_ratings as v1
from . import bodart_syw as syw
from .sources import digest, read_csv, read_json, write_json
import unicodedata

BULK_CSV = 'artifacts/bodart-bulk-v1.csv'
SOURCES = 'data/bodart/tyw-v1/sources.json'
CHECKS = 'data/bodart/tyw-v1/image-checks.json'
ALIASES = 'data/bodart/tyw-v1/aliases.json'
COHORT = 'data/bodart/tyw-v1/cohort.json'
DESIGN = 'docs/bodart-tyw-v1.md'
CODE = 'generalship/bodart_tyw.py'
TESTS = 'tests/test_bodart_tyw.py'
RUN = 'artifacts/bodart-tyw-v1.json'
REPORT = 'artifacts/bodart-tyw-v1.md'
CSV_OUT = 'artifacts/bodart-tyw-v1.csv'

EXCLUDED_NEXT_PERIOD = {'BL077-017', 'BL077-028'}


def require(ok, message):
    if not ok:
        raise ValueError('Bodart TYW: ' + message)


def approx_equal(a, b, abs_tol=1e-12):
    """Cross-platform tolerant structural comparison (handles 1-ULP libm differences)."""
    if isinstance(a, float) or isinstance(b, float):
        if isinstance(a, bool) or isinstance(b, bool):
            return False
        if not (isinstance(a, (int, float)) and isinstance(b, (int, float))):
            return False
        return math.isclose(float(a), float(b), rel_tol=1e-12, abs_tol=abs_tol)
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(approx_equal(a[k], b[k], abs_tol) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(approx_equal(x, y, abs_tol) for x, y in zip(a, b))
    return a == b


def source_registry_with_tyw(root):
    reg = w1701.source_registry_with_1701_1714(root)
    for s in read_json(root / SOURCES)['sources']:
        require(s['id'] not in reg, 'duplicate TYW source id: ' + s['id'])
        p = root / s['path']
        require(p.is_file() and digest(p) == s['sha256'], 'TYW source hash mismatch: ' + s['id'])
        reg[s['id']] = s
    return reg


def normalize_cmd(raw):
    text = unicodedata.normalize('NFKD', raw).encode('ascii', 'ignore').decode('ascii').lower()
    return ' '.join(''.join(c if c.isalnum() else ' ' for c in text).split())


def prepare(root):
    reg = source_registry_with_tyw(root)
    bulk_rows = read_csv(root / BULK_CSV)
    checks_doc = read_json(root / CHECKS)
    aliases_doc = read_json(root / ALIASES)
    checks_by_id = {e['id']: e for e in checks_doc['entries']}

    alias_map = {}
    for g in aliases_doc['groups']:
        src = reg[g['source_id']]
        require(g['source_sha256'] == src['sha256'] and src['format'] == 'jpg', 'alias source: ' + g['id'])
        for m in g['members']:
            alias_map[m] = g['canonical_unit']

    section = [e for e in bulk_rows
               if 49 <= int(e['page']) <= 77 and e['id'] not in EXCLUDED_NEXT_PERIOD]
    field_candidates = [e for e in section
                        if e['naval'] != 'True' and any(k in (e['type_reading'] or '').upper()
                                                        for k in ('SCHLACHT', 'TREFFEN', 'GEFECHT'))]

    rows = []
    excluded = []
    for e in field_candidates:
        bid = e['id']
        page = int(e['page'])
        chk = checks_by_id.get(bid)
        if chk:
            src = reg[chk['source_id']]
            require(chk['source_sha256'] == src['sha256'] and src['format'] == 'jpg', 'check source: ' + bid)
            if chk['joint_command']:
                excluded.append({'id': bid, 'place': chk['place'], 'reason': 'joint_command', 'image_checked': True})
                continue
            wf, lf = chk['winner_personnel'], chk['loser_personnel']
            if wf is None or lf is None:
                excluded.append({'id': bid, 'place': chk['place'], 'reason': 'missing_personnel', 'image_checked': True})
                continue
            yr = chk['year']
            place = chk['place']
            wc_raw, lc_raw = chk['winner_commander'], chk['loser_commander']
            w_loss, w_lt = chk['winner_loss'], chk['winner_loss_type']
            l_loss, l_lt = chk['loser_loss'], chk['loser_loss_type']
            img_checked = True
            scan_url = src.get('url', '')
            source_id, source_sha = chk['source_id'], chk['source_sha256']
        else:
            wf = int(e['winner_personnel']) if e.get('winner_personnel') else None
            lf = int(e['loser_personnel']) if e.get('loser_personnel') else None
            wc_raw, lc_raw = (e.get('winner_commander_text') or '').strip(), (e.get('loser_commander_text') or '').strip()
            yr = int(e['year']) if e.get('year') else None
            place = e['place']
            if wf is None or lf is None or not yr or not wc_raw or not lc_raw:
                excluded.append({'id': bid, 'place': place, 'reason': 'incomplete_ocr', 'image_checked': False})
                continue
            if any(tok in wc_raw.lower() or tok in lc_raw.lower() for tok in (' & ', ' und ', ' u. ')):
                excluded.append({'id': bid, 'place': place, 'reason': 'joint_command_ocr', 'image_checked': False})
                continue
            w_loss = l_loss = None
            w_lt = l_lt = 'unchecked_ocr'
            img_checked = False
            scan_url = f'https://archive.org/download/bub_gb_A0kNAAAAYAAJ/page/n{page + 1}.jpg'
            source_id = e.get('source_id', '')
            source_sha = e.get('source_sha256', '')

        wu_norm = normalize_cmd(wc_raw)
        lu_norm = normalize_cmd(lc_raw)
        wu = alias_map.get(wu_norm, wu_norm)
        lu = alias_map.get(lu_norm, lu_norm)
        require(wu and lu and wu != lu, f'invalid commander pair on {bid}: {wu!r} vs {lu!r}')

        if wu < lu:
            a, b, a_raw, b_raw, pa, pb, y = wu, lu, wc_raw, lc_raw, wf, lf, 1
            la, lb, ta, tb = w_loss, l_loss, w_lt, l_lt
        else:
            a, b, a_raw, b_raw, pa, pb, y = lu, wu, lc_raw, wc_raw, lf, wf, 0
            la, lb, ta, tb = l_loss, w_loss, l_lt, w_lt

        has_losses = (img_checked and la is not None and lb is not None and 0 < la <= pa and 0 < lb <= pb)
        m_loss = (lb / pb) - (la / pa) if has_losses else None
        g_comp = (0.5 * (2 * y - 1) + 0.5 * graded.clip(m_loss / 0.25, -1.0, 1.0)) if has_losses else None

        rows.append({
            'id': bid, 'page': page, 'year': yr, 'decade': (yr // 10) * 10, 'place': place,
            'a': a, 'b': b, 'a_raw': a_raw, 'b_raw': b_raw,
            'personnel_a': pa, 'personnel_b': pb, 'x': math.log(pa / pb), 'y': y,
            'image_checked': img_checked, 'personnel_checked': img_checked,
            'has_paired_losses': has_losses,
            'loss_a': la, 'loss_b': lb, 'loss_type_a': ta, 'loss_type_b': tb,
            'm_loss': m_loss, 'g_comp': g_comp,
            'both_gesamt_verlust': (has_losses and ta == 'gesamt_verlust' and tb == 'gesamt_verlust'),
            'source_id': source_id, 'source_sha256': source_sha, 'scan_url': scan_url,
        })

    rows = sorted(rows, key=lambda r: (r['year'], r['id']))
    cc = v1.components(rows)
    counts = Counter(r[s] for r in rows for s in ('a', 'b'))
    groups = Counter(cc.values())
    graded_rows = [r for r in rows if r['has_paired_losses']]
    paths = (BULK_CSV, SOURCES, CHECKS, ALIASES, DESIGN, CODE, TESTS, v1.CODE, syw.CODE, graded.CODE)
    return {
        'kind': 'bodart-tyw-v1-cohort',
        'version': 1,
        'input_sha256': v1.bindings(root, paths),
        'summary': {
            'section_entries': len(section),
            'land_field_candidates': len(field_candidates),
            'image_checked_entries': len(checks_by_id),
            'admitted_rows': len(rows),
            'image_checked_admitted': sum(r['image_checked'] for r in rows),
            'ocr_candidate_admitted': sum(not r['image_checked'] for r in rows),
            'excluded_field_candidates': len(excluded),
            'alias_groups': len(aliases_doc['groups']),
            'labels': len(counts),
            'labels_ge_2': sum(n >= 2 for n in counts.values()),
            'labels_ge_3': sum(n >= 3 for n in counts.values()),
            'components': len(groups),
            'years': sorted({r['year'] for r in rows}),
            'graded_paired_rows': len(graded_rows),
            'graded_both_gesamt_verlust': sum(r['both_gesamt_verlust'] for r in graded_rows),
            'graded_pyrrhic_wins': sum((r['m_loss'] < 0 if r['y'] == 1 else r['m_loss'] > 0) for r in graded_rows),
        },
        'excluded': sorted(excluded, key=lambda x: x['id']),
        'rows': rows,
    }


def execute(root, cohort):
    require(not (root / RUN).exists(), 'TYW run already exists; preserve it')
    rows = cohort['rows']
    model = v1.fit(rows)
    folds, predictions = [], []
    for year in sorted({r['year'] for r in rows}):
        train = [r for r in rows if r['year'] != year]
        test = [r for r in rows if r['year'] == year]
        joint, force = v1.fit(train), v1.fit(train, commanders=False)
        folds.append({'year': year, 'train_ids': [r['id'] for r in train], 'test_ids': [r['id'] for r in test],
                      'commander': joint, 'force_only': force})
        for r in test:
            predictions.append({
                'id': r['id'], 'year': year, 'y': r['y'],
                'commander': v1.predict(joint, r), 'force_only': v1.predict(force, r), 'equal_odds': 0.5,
                'seen_labels': sum(u in joint['theta'] for u in (r['a'], r['b'])),
            })
    sensitivities = {}
    for name, rr, sd in [('prior_sd_0.5', rows, 0.5), ('prior_sd_2', rows, 2.0),
                         ('image_checked_only', [r for r in rows if r['image_checked']], 1.0)]:
        fitted = v1.fit(rr, theta_sd=sd)
        sensitivities[name] = {'rows': len(rr), 'ids': [r['id'] for r in rr], 'model': fitted,
                               'estimates': syw.syw_estimates(rr, fitted)}
    g_rows = [r for r in rows if r['has_paired_losses']]
    return {
        'kind': 'bodart-tyw-v1',
        'version': 1,
        'status': 'primary_verified_exploratory',
        'base_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip(),
        'input_sha256': {**cohort['input_sha256'], COHORT: digest(root / COHORT)},
        'model': model,
        'estimates': syw.syw_estimates(rows, model, intervals=True),
        'folds': folds,
        'predictions': sorted(predictions, key=lambda r: r['id']),
        'metrics': syw.year_metrics(predictions),
        'sensitivities': sensitivities,
        'graded': {
            'rows': len(g_rows),
            'ids': [r['id'] for r in g_rows],
            'm_loss': graded.run_target(g_rows, 'm_loss'),
            'g_comp': graded.run_target(g_rows, 'g_comp'),
        },
    }


def verify(root, cohort, run):
    require(run['version'] == 1 and run['kind'] == 'bodart-tyw-v1', 'TYW run identity')
    require(run['input_sha256'] == {**cohort['input_sha256'], COHORT: digest(root / COHORT)}, 'TYW input binding')
    for path, sha in run['input_sha256'].items():
        require(digest(root / path) == sha, 'changed bound file: ' + path)
    rows = cohort['rows']
    v1.verify_model(rows, run['model'])
    require(approx_equal(syw.syw_estimates(rows, run['model'], intervals=True), run['estimates']), 'estimates mismatch')
    predictions, heldout = [], []
    for fold in run['folds']:
        year = fold['year']
        train, test = [r for r in rows if r['year'] != year], [r for r in rows if r['year'] == year]
        require(fold['train_ids'] == [r['id'] for r in train] and fold['test_ids'] == [r['id'] for r in test], 'fold scope')
        v1.verify_model(train, fold['commander'])
        v1.verify_model(train, fold['force_only'])
        for r in test:
            heldout.append(r['id'])
            predictions.append({
                'id': r['id'], 'year': year, 'y': r['y'],
                'commander': v1.predict(fold['commander'], r), 'force_only': v1.predict(fold['force_only'], r),
                'equal_odds': 0.5, 'seen_labels': sum(u in fold['commander']['theta'] for u in (r['a'], r['b'])),
            })
    require(sorted(heldout) == sorted(r['id'] for r in rows), 'heldout coverage')
    require(approx_equal(sorted(predictions, key=lambda r: r['id']), run['predictions']), 'predictions mismatch')
    require(approx_equal(syw.year_metrics(predictions), run['metrics']), 'metrics mismatch')
    for name, sd in [('prior_sd_0.5', 0.5), ('prior_sd_2', 2.0), ('image_checked_only', 1.0)]:
        rr = rows if name != 'image_checked_only' else [r for r in rows if r['image_checked']]
        s = run['sensitivities'][name]
        require(s['ids'] == [r['id'] for r in rr] and s['rows'] == len(rr), 'sensitivity scope: ' + name)
        v1.verify_model(rr, s['model'])
        require(approx_equal(syw.syw_estimates(rr, s['model']), s['estimates']), 'sensitivity estimates: ' + name)
    g_rows = [r for r in rows if r['has_paired_losses']]
    gb = run['graded']
    require(gb['rows'] == len(g_rows) and gb['ids'] == [r['id'] for r in g_rows], 'graded scope')
    for tkey in ('m_loss', 'g_comp'):
        block = gb[tkey]
        graded.verify_ridge(g_rows, block['model'])
        require(approx_equal(graded.ridge_estimates(g_rows, block['model'], intervals=True), block['estimates']),
                'graded estimates: ' + tkey)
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
        require(approx_equal(sorted(preds, key=lambda r: r['id']), block['predictions']), 'graded preds: ' + tkey)
        require(approx_equal(graded.reg_metrics(preds), block['metrics']), 'graded metrics: ' + tkey)


def csv_text(run):
    buf = io.StringIO()
    cols = ['component', 'rank', 'unit', 'display_label', 'appearances', 'wins', 'losses',
            'theta', 'ci95_low', 'ci95_high', 'g_comp_rank', 'g_comp_theta', 'm_loss_rank']
    w = csv.DictWriter(buf, fieldnames=cols, lineterminator='\n')
    w.writeheader()
    gc_map = {e['unit']: e for e in run['graded']['g_comp']['estimates']}
    ml_map = {e['unit']: e for e in run['graded']['m_loss']['estimates']}
    for e in sorted([x for x in run['estimates'] if x['ordered']], key=lambda x: (x['component'], x['component_rank'])):
        u = e['unit']
        ge, me = gc_map.get(u, {}), ml_map.get(u, {})
        w.writerow({
            'component': e['component'], 'rank': e['component_rank'], 'unit': u,
            'display_label': e['display_label'], 'appearances': e['appearances'],
            'wins': e['wins'], 'losses': e['losses'],
            'theta': f'{e["theta"]:.6f}', 'ci95_low': f'{e["ci95_low"]:.6f}', 'ci95_high': f'{e["ci95_high"]:.6f}',
            'g_comp_rank': ge.get('component_rank', ''),
            'g_comp_theta': f'{ge["theta"]:.6f}' if 'theta' in ge else '',
            'm_loss_rank': me.get('component_rank', ''),
        })
    return buf.getvalue()


def report(cohort, run):
    s = cohort['summary']
    bw, yw = run['metrics']['battle_weighted'], run['metrics']['year_weighted']
    gc_map = {e['unit']: e for e in run['graded']['g_comp']['estimates']}
    s05 = {e['unit']: e for e in run['sensitivities']['prior_sd_0.5']['estimates']}
    s2 = {e['unit']: e for e in run['sensitivities']['prior_sd_2']['estimates']}
    schk = {e['unit']: e for e in run['sensitivities']['image_checked_only']['estimates']}

    lines = [
        f'# Thirty Years\' War compact comparison (Bodart pp. 49–77, 1619–1648)',
        '',
        f'Primary-verified compact comparison on Bodart\'s contiguous *Periode des dreißigjährigen Krieges* '
        f'section (pp. 49–77, **{s["section_entries"]}** entries / **{s["land_field_candidates"]}** land field '
        f'candidates). Selective primary image checks across all 22 `SCHLACHT` pages (**{s["image_checked_entries"]}** '
        f'field entries checked) and **{s["alias_groups"]}** Bodart alphabetic-index alias groups expand '
        f'admitted rows to **{s["admitted_rows"]}** ({s["image_checked_admitted"]} primary image-checked, '
        f'{s["ocr_candidate_admitted"]} OCR candidates), while keeping genuine joint commands (Marston-Moor, '
        f'Naseby, Zusmarshausen) and Wolfenbüttel\'s missing forces excluded. Exploratory single-compiler '
        f'diagnostic, not causal WAR.',
        '',
        '## Coverage and OCR fixes',
        '',
        f'- **Admitted engagements:** **{s["admitted_rows"]}** ({s["image_checked_admitted"]} checked, '
        f'{s["ocr_candidate_admitted"]} OCR candidates; {s["excluded_field_candidates"]} field candidates excluded).',
        f'- **Labels & components:** **{s["labels"]}** canonical labels across **{s["components"]}** components '
        f'(**{s["labels_ge_2"]}** ordered with `≥ 2` appearances, **{s["labels_ge_3"]}** with `≥ 3`).',
        '- **Major OCR fixes:** Breitenfeld 1631 (Tilly `84k → 34k`, Gustavus `missing → 36k`), Tuttlingen 1643 '
        '(Mercy `82k → 22k`), Nördlingen 1634 (`36k → 35k`), Allersheim 1645 (year `1646 → 1645`, loser `18k → 16k`, '
        'Condé restored), Rocroi 1643 (Condé restored), Lützen (`1633 → 1632`), Lens (`1048 → 1648`).',
        f'- **Fitted force slope (`beta`):** `{run["model"]["beta"]:+.4f}` (all {s["admitted_rows"]} rows), '
        f'`{run["sensitivities"]["image_checked_only"]["model"]["beta"]:+.4f}` (checked-only '
        f'{s["image_checked_admitted"]} rows).',
        '',
        f'## Binary `1/0` leave-one-year-out evaluation ({len(s["years"])} folds, {s["admitted_rows"]} rows)',
        '',
        '| Model | Battle log loss | Battle Brier | Year-weighted log loss | Year-weighted Brier |',
        '| --- | ---: | ---: | ---: | ---: |',
    ]
    for label, key in [('Force + command', 'commander'), ('Force only', 'force_only'), ('Equal odds', 'equal_odds')]:
        lines.append(
            f'| {label} | {bw[key]["log_loss"]:.6f} | {bw[key]["brier"]:.6f} | '
            f'{yw[key]["log_loss"]:.6f} | {yw[key]["brier"]:.6f} |'
        )
    lines += [
        '',
        f'## Graded-outcome diagnostic ({s["graded_paired_rows"]} checked paired-loss rows, '
        f'{s["graded_both_gesamt_verlust"]} full `Gesamt-Verlust`, {s["graded_pyrrhic_wins"]} pyrrhic wins)',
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
        '## Within-component provisional orders (`≥ 2` appearances)',
        '',
        'Conditional 95% intervals overlap widely; disconnected components have no common scale.',
        '',
        '| Comp | Label | W–L | Binary rank (`theta`, 95% CI) | SD 0.5 | SD 2.0 | Checked | `g_comp` rank |',
        '| ---: | --- | :---: | --- | :---: | :---: | :---: | :---: |',
    ]
    for e in sorted([x for x in run['estimates'] if x['ordered']], key=lambda x: (x['component'], x['component_rank'])):
        u = e['unit']
        r05 = s05.get(u, {}).get('component_rank') or '—'
        r2 = s2.get(u, {}).get('component_rank') or '—'
        rc = schk.get(u, {}).get('component_rank') or '—'
        rg = gc_map.get(u, {}).get('component_rank') or '—'
        lines.append(
            f'| {e["component"]} | {e["display_label"]} | {e["wins"]}–{e["losses"]} | '
            f'**#{e["component_rank"]}** (`{e["theta"]:+.3f}`, [{e["ci95_low"]:+.2f}, {e["ci95_high"]:+.2f}]) | '
            f'{r05} | {r2} | {rc} | {rg} |'
        )
    lines += [
        '',
        '## Provenance',
        '',
        f'- Design & admission: [`{DESIGN}`](../{DESIGN})',
        f'- Companion source registry (26 new scans): [`{SOURCES}`](../{SOURCES})',
        f'- Primary image checks ({s["image_checked_entries"]} entries): [`{CHECKS}`](../{CHECKS})',
        f'- Index-backed aliases ({s["alias_groups"]} groups): [`{ALIASES}`](../{ALIASES})',
        f'- Prepared cohort: [`{COHORT}`](../{COHORT})',
        f'- Machine-readable CSV: [`{CSV_OUT}`](../{CSV_OUT})',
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
            require(cohort == read_json(root / COHORT), 'cannot revise fitted TYW cohort')
        write_json(root / COHORT, cohort)
        print('TYW cohort prepared:', cohort['summary'], '; no fit')
        return
    require(approx_equal(cohort, read_json(root / COHORT)), 'TYW cohort changed')
    if args.run:
        write_json(root / RUN, execute(root, cohort))
    run = read_json(root / RUN)
    verify(root, cohort, run)
    md, csv_data = report(cohort, run), csv_text(run)
    if args.write or args.run:
        (root / REPORT).write_text(md, encoding='utf-8')
        (root / CSV_OUT).write_text(csv_data, encoding='utf-8')
    else:
        require((root / REPORT).read_text(encoding='utf-8') == md, 'TYW report differs')
        require((root / CSV_OUT).read_text(encoding='utf-8') == csv_data, 'TYW csv differs')
    print(f'Bodart TYW v1: {cohort["summary"]["admitted_rows"]} rows '
          f'({cohort["summary"]["image_checked_admitted"]} image-checked); saved run primary-verified.')


if __name__ == '__main__':
    main()
