"""Multi-era graded-outcome model across checked Bodart engagements (1701-1815, zero new downloads)."""

import argparse
from collections import Counter
from pathlib import Path
import re
import subprocess

from . import bodart_graded as graded
from . import bodart_graded_1701 as g1701
from . import bodart_ratings as v1
from . import bodart_ratings_v4 as v4
from . import bodart_syw as syw
from .sources import digest, read_json, write_json

NAP_FRAME = 'data/napoleonic/frame-v1.json'
COHORT = 'data/bodart/graded-multi-v1/cohort.json'
DESIGN = 'docs/bodart-graded-multi-v1.md'
CODE = 'generalship/bodart_graded_multi.py'
TESTS = 'tests/test_bodart_graded_multi.py'
RUN = 'artifacts/bodart-graded-multi-v1.json'
REPORT = 'artifacts/bodart-graded-multi-v1.md'
CSV_OUT = 'artifacts/bodart-graded-multi-v1.csv'

_NUM = r'(\d{1,3}(?:[\.\s]\d{3})+|\d+)'


def require(ok, message):
    if not ok:
        raise ValueError('Bodart graded multi: ' + message)


def _to_int(tok):
    return int(re.sub(r'[\.\s]', '', tok))


def parse_napoleonic_loss(text):
    """Deterministically parse Bodart's double-transcribed loss string from frame-v1.json."""
    if not text:
        return None, 'missing'
    txt = text.strip()
    if (re.search(r'\bunbekannt\b|\bunbek\.|\bnicht angegeben\b|\bgering\b|\bminimal\b|\bwenig\b', txt, re.I)
            and not re.search(r'\d', txt)):
        return None, 'missing_or_unquantified'
    clean = re.sub(r'\[\d+\]', '', txt)
    m = re.search(r'\d+(?:[·\.,]\d+)?\s*%\s*=\s*(?:ca\.?\s*|über\s*|gegen\s*|fast\s*|etwa\s*)?' + _NUM, clean)
    if m:
        return _to_int(m.group(1)), 'gesamt_verlust'
    m = re.search(_NUM + r'\s*=\s*\d+(?:[·\.,]\d+)?\s*%', clean)
    if m and not re.search(r'zus\.|zusammen', clean, re.I):
        return _to_int(m.group(1)), 'gesamt_verlust'
    if re.fullmatch(r'(?:\([^)]*\)\s*)?(?:ca\.?\s*)?' + _NUM + r'(?:\s*\([^)]*\))?', clean):
        return _to_int(re.search(_NUM, clean).group(1)), 'gesamt_verlust'
    m = re.search(
        r'(?:zus\.|zusammen|Gesamt-?Verl(?:ust|uste|\.)?[:\s]*)\s*(?:\([^)]*\)\s*)?'
        r'(?:ca\.?\s*|über\s*|gegen\s*|fast\s*|etwa\s*)?' + _NUM + r'(?:\s*[-–—]\s*' + _NUM + r')?\s*(?:M\.|Mann|\(|\b)',
        clean, re.I,
    )
    if m:
        a = _to_int(m.group(1))
        if m.group(2):
            b = _to_int(m.group(2))
            if b > a and a < 100 and b >= 1000:
                a *= 1000
            return round((a + b) / 2), 'gesamt_verlust'
        return a, 'gesamt_verlust'
    m = re.search(
        r'Verl(?:ust|uste|\.)?[:\s]*(?:ca\.?\s*|über\s*|gegen\s*|fast\s*|etwa\s*|nur\s*)?'
        + _NUM + r'(?:\s*[-–—]\s*' + _NUM + r')?\s*(?:M\.?|Mann|Mameluken)\s*'
        r'(?:\((?:wov|wor|meist|zumeist|darunter|davon)[^)]*\))',
        clean, re.I,
    )
    if m:
        a = _to_int(m.group(1))
        if m.group(2):
            b = _to_int(m.group(2))
            if b > a and a < 100 and b >= 1000:
                a *= 1000
            return round((a + b) / 2), 'gesamt_verlust'
        return a, 'gesamt_verlust'
    m = re.search(
        r'Verl(?:ust|uste|\.)?[:\s]*(?:ca\.?\s*|über\s*|gegen\s*|fast\s*|etwa\s*|nur\s*)?'
        + _NUM + r'(?:\s*[-–—]\s*' + _NUM + r')?\s*(?:M\.?|Mann|Mameluken|\(\s*=)',
        clean, re.I,
    )
    if m and not re.search(r'zus\.|zusammen', clean, re.I):
        rest_no_paren = re.sub(r'\([^)]*\)', '', clean[m.end():])
        if not re.search(r'\d+\s*(?:M\.?|Mann|„|\"|\'\')?\s*(?:Gefg|Gefangene|verm|vermisst)', rest_no_paren, re.I):
            a = _to_int(m.group(1))
            if m.group(2):
                b = _to_int(m.group(2))
                if b > a and a < 100 and b >= 1000:
                    a *= 1000
                val = round((a + b) / 2)
            else:
                val = a
            if re.search(r'tot\s*u\.?\s*verw', clean, re.I):
                return val, 'tot_u_verw'
            if re.search(r'Gefg|Gefangene', rest_no_paren, re.I):
                return val, 'gefg_only'
            return val, 'unqualified_verl'
    return None, 'needs_inspection'


def prepare(root):
    v4_cohort = read_json(root / v4.COHORT)
    v4_by_id = {r['id']: r for r in v4_cohort['rows']}
    frame_entries = read_json(root / NAP_FRAME)['entries']
    frame_by_id = {e['id']: e for e in frame_entries}
    reserved_ids = {e['id'] for e in frame_entries if e.get('in_frame') and e.get('start_year') in (1814, 1815)}
    require(not (reserved_ids & set(v4_by_id)), 'reserved 1814-1815 entries leaked into v4')

    syw_losses = {e['id']: e for e in read_json(root / graded.LOSSES)['entries']}
    g1701_losses = {e['id']: e for e in read_json(root / g1701.LOSSES)['entries']}

    rows = []
    excluded = []
    source_counts = Counter()

    for r in v4_cohort['rows']:
        bid = r['id']
        if bid in g1701_losses:
            le = g1701_losses[bid]
            wl, ll = le['winner_loss'], le['loser_loss']
            wt, lt = le['winner_loss_type'], le['loser_loss_type']
            loss_origin = 'graded-1701-v1'
        elif bid in syw_losses:
            le = syw_losses[bid]
            wl, ll = le['winner_loss'], le['loser_loss']
            wt, lt = le['winner_loss_type'], le['loser_loss_type']
            loss_origin = 'graded-v1-syw'
            if wl is None or ll is None:
                excluded.append({'id': bid, 'place': r['place'], 'origin': loss_origin, 'reason': 'missing_printed_loss'})
                continue
        elif bid in frame_by_id:
            fe = frame_by_id[bid]
            wl, wt = parse_napoleonic_loss(fe.get('winner_loss_printed', ''))
            ll, lt = parse_napoleonic_loss(fe.get('loser_loss_printed', ''))
            loss_origin = 'napoleonic-frame-v1'
            if wl is None or ll is None:
                excluded.append({
                    'id': bid, 'place': r['place'], 'origin': loss_origin,
                    'reason': f'{wt}/{lt}',
                })
                continue
        else:
            continue

        la, lb = (wl, ll) if r['y'] == 1 else (ll, wl)
        ta, tb = (wt, lt) if r['y'] == 1 else (lt, wt)
        require(0 < la <= r['personnel_a'] and 0 < lb <= r['personnel_b'], f'implausible loss ratio on {bid}')
        rate_a = la / r['personnel_a']
        rate_b = lb / r['personnel_b']
        m_loss = rate_b - rate_a
        g_comp = 0.5 * (2 * r['y'] - 1) + 0.5 * graded.clip(m_loss / 0.25, -1.0, 1.0)
        source_counts[loss_origin] += 1
        rows.append({
            **r,
            'loss_origin': loss_origin,
            'loss_a': la, 'loss_b': lb,
            'loss_type_a': ta, 'loss_type_b': tb,
            'loss_rate_a': rate_a, 'loss_rate_b': rate_b,
            'm_loss': m_loss, 'g_comp': g_comp,
            'both_gesamt_verlust': (ta == 'gesamt_verlust' and tb == 'gesamt_verlust'),
        })

    rows = sorted(rows, key=lambda r: (r['year'], r['id']))
    cc = v1.components(rows)
    counts = Counter(r[s] for r in rows for s in ('a', 'b'))
    groups = Counter(cc.values())
    paths = (v4.COHORT, NAP_FRAME, graded.LOSSES, g1701.LOSSES, DESIGN, CODE, TESTS, v1.CODE, graded.CODE)
    return {
        'kind': 'bodart-graded-multi-v1-cohort',
        'input_sha256': v1.bindings(root, paths),
        'summary': {
            'engagements': len(rows),
            'by_origin': dict(sorted(source_counts.items())),
            'excluded_checked_candidates': len(excluded),
            'both_gesamt_verlust': sum(r['both_gesamt_verlust'] for r in rows),
            'mixed_composition': sum(not r['both_gesamt_verlust'] for r in rows),
            'pyrrhic_wins': sum((r['m_loss'] < 0 if r['y'] == 1 else r['m_loss'] > 0) for r in rows),
            'labels': len(counts),
            'labels_ge_2': sum(n >= 2 for n in counts.values()),
            'labels_ge_3': sum(n >= 3 for n in counts.values()),
            'components': len(groups),
            'years': sorted({r['year'] for r in rows}),
        },
        'excluded': sorted(excluded, key=lambda x: x['id']),
        'rows': rows,
    }


def execute(root, cohort):
    require(not (root / RUN).exists(), 'graded multi run already exists; preserve it')
    rows = cohort['rows']
    gv_rows = [r for r in rows if r['both_gesamt_verlust']]
    bin_model = v1.fit(rows)
    gv_model = graded.fit_ridge(gv_rows, 'm_loss', commanders=True)
    return {
        'kind': 'bodart-graded-multi-v1',
        'version': 1,
        'status': 'primary_verified_exploratory',
        'base_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip(),
        'input_sha256': {**cohort['input_sha256'], COHORT: digest(root / COHORT)},
        'targets': {
            'm_loss': graded.run_target(rows, 'm_loss'),
            'g_comp': graded.run_target(rows, 'g_comp'),
        },
        'binary_same_rows': {
            'model': bin_model,
            'estimates': syw.syw_estimates(rows, bin_model, intervals=True),
        },
        'gesamt_verlust_only': {
            'rows': len(gv_rows),
            'ids': [r['id'] for r in gv_rows],
            'model': gv_model,
            'estimates': graded.ridge_estimates(gv_rows, gv_model, intervals=False),
        },
    }


def verify(root, cohort, run):
    require(run['version'] == 1 and run['kind'] == 'bodart-graded-multi-v1', 'run identity')
    require(run['input_sha256'] == {**cohort['input_sha256'], COHORT: digest(root / COHORT)}, 'input binding')
    for path, sha in run['input_sha256'].items():
        require(digest(root / path) == sha, 'changed bound file: ' + path)
    rows = cohort['rows']
    for tkey in ('m_loss', 'g_comp'):
        block = run['targets'][tkey]
        graded.verify_ridge(rows, block['model'])
        require(graded.ridge_estimates(rows, block['model'], intervals=True) == block['estimates'], 'estimates: ' + tkey)
        preds = []
        for fold in block['folds']:
            year = fold['year']
            train, test = [r for r in rows if r['year'] != year], [r for r in rows if r['year'] == year]
            require(fold['train_ids'] == [r['id'] for r in train] and fold['test_ids'] == [r['id'] for r in test],
                    'fold scope: ' + tkey)
            graded.verify_ridge(train, fold['commander'])
            graded.verify_ridge(train, fold['force_only'])
            for r in test:
                preds.append({'id': r['id'], 'year': year, 'target': r[tkey],
                              'commander': graded.predict_ridge(fold['commander'], r),
                              'force_only': graded.predict_ridge(fold['force_only'], r), 'zero': 0.0,
                              'seen_labels': sum(u in fold['commander']['theta'] for u in (r['a'], r['b']))})
        require(sorted(preds, key=lambda r: r['id']) == block['predictions'], 'predictions: ' + tkey)
        require(graded.reg_metrics(preds) == block['metrics'], 'metrics: ' + tkey)
    v1.verify_model(rows, run['binary_same_rows']['model'])
    require(syw.syw_estimates(rows, run['binary_same_rows']['model'], intervals=True) == run['binary_same_rows']['estimates'],
            'binary estimates mismatch')
    gv_rows = [r for r in rows if r['both_gesamt_verlust']]
    gv = run['gesamt_verlust_only']
    require(gv['rows'] == len(gv_rows) and gv['ids'] == [r['id'] for r in gv_rows], 'gesamt_verlust scope')
    graded.verify_ridge(gv_rows, gv['model'])
    require(graded.ridge_estimates(gv_rows, gv['model'], intervals=False) == gv['estimates'], 'gesamt_verlust estimates')


def report(cohort, run):
    s = cohort['summary']
    ml = run['targets']['m_loss']
    gc = run['targets']['g_comp']
    b_map = {e['unit']: e for e in run['binary_same_rows']['estimates']}
    g_map = {e['unit']: e for e in gc['estimates']}
    gv_map = {e['unit']: e for e in run['gesamt_verlust_only']['estimates']}

    # Identify top pyrrhic wins and decisive routs
    rows = cohort['rows']
    win_margins = []
    for r in rows:
        wm = r['m_loss'] if r['y'] == 1 else -r['m_loss']
        winner = r['a_raw'] if r['y'] == 1 else r['b_raw']
        win_margins.append((wm, r['place'], r['year'], winner, r['id']))
    pyrrhic_top = sorted(win_margins)[:5]
    rout_top = sorted(win_margins, reverse=True)[:5]

    lines = [
        f'# Multi-era graded-outcome comparison ({s["engagements"]} checked Bodart engagements, 1701–1815)',
        '',
        f'Primary-verified multi-era scaling of `bodart-graded-v1` across **{s["engagements"]}** checked '
        f'Bodart engagements ({s["by_origin"]["napoleonic-frame-v1"]} double-transcribed Napoleonic/1791–1815 '
        f'rows from `frame-v1.json`, {s["by_origin"]["graded-v1-syw"]} Seven Years\' War rows, and '
        f'{s["by_origin"]["graded-1701-v1"]} 1701–1714 rows) using zero new downloads and the exact same '
        'fixed `m_loss`, `g_comp`, and symmetric ridge paired-comparison solver. All 52 reserved-final '
        '1814–1815 French-war entries remain excluded. Exploratory single-compiler diagnostic, not causal WAR.',
        '',
        '## Coverage, pyrrhic wins, and force slopes',
        '',
        f'- **Admitted paired-loss engagements:** **{s["engagements"]}** ({s["both_gesamt_verlust"]} full '
        f'`Gesamt-Verlust` pairs, {s["mixed_composition"]} mixed `tot u. verw.` / unqualified `Verl.`; '
        f'{s["excluded_checked_candidates"]} checked candidates excluded for missing/unquantified losses).',
        f'- **Labels & components:** **{s["labels"]}** canonical `v4` labels across **{s["components"]}** '
        f'opponent components (**{s["labels_ge_3"]}** with `≥ 3` appearances, **{s["labels_ge_2"]}** with `≥ 2`).',
        f'- **Pyrrhic wins (`winner loss % > loser loss %`):** **{s["pyrrhic_wins"]}** battles — largest: '
        + ', '.join(f'{p} {yr} ({w}, `{m*100:+.1f} pp`)' for m, p, yr, w, _ in pyrrhic_top) + '.',
        '- **Largest decisive routs:** '
        + ', '.join(f'{p} {yr} ({w}, `{m*100:+.1f} pp`)' for m, p, yr, w, _ in rout_top) + '.',
        f'- **Fitted force slope (`beta`):** `{ml["model"]["beta"]:+.4f}` (`m_loss`), '
        f'`{gc["model"]["beta"]:+.4f}` (`g_comp`), vs `{run["binary_same_rows"]["model"]["beta"]:+.4f}` (binary `1/0`).',
        '',
        f'## Leave-one-year-out held-out evaluation ({len(s["years"])} folds, {s["engagements"]} rows)',
        '',
        '| Target | Model | Battle RMSE | Battle MAE | Year-weighted RMSE | Year-weighted MAE |',
        '| --- | --- | ---: | ---: | ---: | ---: |',
    ]
    for label, blk in [('Net loss-share margin (`m_loss`)', ml), ('Composite grade (`g_comp`)', gc)]:
        bw, yw = blk['metrics']['battle_weighted'], blk['metrics']['year_weighted']
        for mname, mkey in [('Force + command', 'commander'), ('Force only', 'force_only'), ('Zero baseline', 'zero')]:
            lines.append(
                f'| {label} | {mname} | {bw[mkey]["rmse"]:.4f} | {bw[mkey]["mae"]:.4f} | '
                f'{yw[mkey]["rmse"]:.4f} | {yw[mkey]["mae"]:.4f} |'
            )
    lines += [
        '',
        '## Binary `1/0` vs Graded within-component orders (`≥ 3` appearances on same '
        f'{s["engagements"]} rows)',
        '',
        'Ordered by `g_comp` within each connected opponent component. Conditional 95% intervals for `g_comp` '
        'overlap widely for most pairs; components have no common scale. All `≥ 2` orders appear in the CSV.',
        '',
        '| Comp | Label | W–L | Binary `1/0` rank | `g_comp` rank (`theta`, 95% CI) | `m_loss` rank | `Gesamt-Verlust`-only rank |',
        '| ---: | --- | :---: | :---: | --- | :---: | :---: |',
    ]
    ml_map = {e['unit']: e for e in ml['estimates']}
    ge3 = [x for x in gc['estimates'] if x['appearances'] >= 3]
    for e in sorted(ge3, key=lambda x: (x['component'], x['component_rank'])):
        u = e['unit']
        br = b_map[u]['component_rank']
        mr = ml_map[u]['component_rank']
        gvr = gv_map.get(u, {}).get('component_rank') or '—'
        lines.append(
            f'| {e["component"]} | {e["display_label"]} | {e["wins"]}–{e["losses"]} | '
            f'#{br} | **#{e["component_rank"]}** (`{e["theta"]:+.3f}`, [{e["ci95_low"]:+.3f}, {e["ci95_high"]:+.3f}]) | '
            f'#{mr} | {gvr} |'
        )
    lines += [
        '',
        '## Provenance',
        '',
        f'- Design & admission: [`{DESIGN}`](../{DESIGN})',
        f'- Prepared cohort ({s["engagements"]} rows): [`{COHORT}`](../{COHORT})',
        f'- Machine-readable comparison CSV (all `{s["labels_ge_2"]}` `≥ 2` orders): [`{CSV_OUT}`](../{CSV_OUT})',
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
            require(cohort == read_json(root / COHORT), 'cannot revise fitted graded multi cohort')
        write_json(root / COHORT, cohort)
        print('Graded multi cohort prepared:', cohort['summary'], '; no fit')
        return
    require(cohort == read_json(root / COHORT), 'graded multi cohort changed')
    if args.run:
        write_json(root / RUN, execute(root, cohort))
    run = read_json(root / RUN)
    verify(root, cohort, run)
    run_for_csv = {**run, 'binary_same_31': run['binary_same_rows']}
    md, csv_data = report(cohort, run), graded.csv_text(run_for_csv)
    if args.write or args.run:
        (root / REPORT).write_text(md, encoding='utf-8')
        (root / CSV_OUT).write_text(csv_data, encoding='utf-8')
    else:
        require((root / REPORT).read_text(encoding='utf-8') == md, 'graded multi report differs')
        require((root / CSV_OUT).read_text(encoding='utf-8') == csv_data, 'graded multi csv differs')
    print(f'Bodart graded multi v1: {cohort["summary"]["engagements"]} paired-loss rows; saved run primary-verified.')


if __name__ == '__main__':
    main()
