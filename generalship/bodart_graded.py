"""Exploratory graded-outcome paired-comparison pilot on 31 image-checked SYW battles."""

import argparse
from collections import Counter, defaultdict
import csv
import io
import math
from pathlib import Path
import subprocess

from . import bodart_ratings as v1
from . import bodart_syw as syw
from .sources import digest, read_json, write_json

LOSSES = 'data/bodart/graded-v1/losses.json'
COHORT = 'data/bodart/graded-v1/cohort.json'
DESIGN = 'docs/bodart-graded-v1.md'
CODE = 'generalship/bodart_graded.py'
TESTS = 'tests/test_bodart_graded.py'
RUN = 'artifacts/bodart-graded-v1.json'
REPORT = 'artifacts/bodart-graded-v1.md'
CSV_OUT = 'artifacts/bodart-graded-v1.csv'

LAMBDA_BETA = 0.25
LAMBDA_THETA = 1.0


def require(ok, message):
    if not ok:
        raise ValueError('Bodart graded: ' + message)


def clip(val, lo, hi):
    return max(lo, min(hi, val))


def prepare(root):
    syw_cohort = read_json(root / syw.COHORT)
    losses_doc = read_json(root / LOSSES)
    require(losses_doc['parent_cohort_sha256'] == digest(root / syw.COHORT), 'parent SYW cohort changed')
    reg = syw.source_registry_with_syw(root)
    losses_by_id = {e['id']: e for e in losses_doc['entries']}

    checked_rows = [r for r in syw_cohort['rows'] if r['image_checked']]
    require(len(checked_rows) == 32, f'expected 32 checked SYW rows, got {len(checked_rows)}')
    require(set(losses_by_id) == {r['id'] for r in checked_rows}, 'loss entries mismatch checked SYW rows')

    ledger, rows = [], []
    for r in checked_rows:
        le = losses_by_id[r['id']]
        src = reg[le['source_id']]
        require(le['source_sha256'] == src['sha256'] and src['format'] == 'jpg', 'loss source hash: ' + r['id'])
        wl, ll = le['winner_loss'], le['loser_loss']
        reasons = []
        if wl is None or wl < 0:
            reasons.append('winner:missing_loss')
        if ll is None or ll < 0:
            reasons.append('loser:missing_loss')
        ledger.append({
            'id': r['id'], 'year': r['year'], 'place': r['place'], 'included': not reasons,
            'reasons': reasons, 'winner_loss': wl, 'loser_loss': ll,
            'winner_loss_type': le['winner_loss_type'], 'loser_loss_type': le['loser_loss_type'],
            'note': le['note'],
        })
        if reasons:
            continue
        # Map winner/loser losses onto canonical alphabetical sides (a, b)
        la, lb = (wl, ll) if r['y'] == 1 else (ll, wl)
        ta, tb = (le['winner_loss_type'], le['loser_loss_type']) if r['y'] == 1 else (
            le['loser_loss_type'], le['winner_loss_type'])
        rate_a = la / r['personnel_a']
        rate_b = lb / r['personnel_b']
        m_loss = rate_b - rate_a
        g_comp = 0.5 * (2 * r['y'] - 1) + 0.5 * clip(m_loss / 0.25, -1.0, 1.0)
        both_gesamt = (ta == 'gesamt_verlust' and tb == 'gesamt_verlust')
        rows.append({
            **r,
            'loss_a': la, 'loss_b': lb,
            'loss_type_a': ta, 'loss_type_b': tb,
            'loss_rate_a': rate_a, 'loss_rate_b': rate_b,
            'm_loss': m_loss, 'g_comp': g_comp,
            'both_gesamt_verlust': both_gesamt,
        })

    rows = sorted(rows, key=lambda r: r['id'])
    cc = v1.components(rows)
    counts = Counter(r[s] for r in rows for s in ('a', 'b'))
    groups = Counter(cc.values())
    paths = (syw.COHORT, LOSSES, DESIGN, CODE, TESTS, v1.CODE, syw.CODE)
    return {
        'kind': 'bodart-graded-v1-cohort',
        'parent_checked_entries': len(checked_rows),
        'input_sha256': v1.bindings(root, paths),
        'summary': {
            'engagements': len(rows),
            'both_gesamt_verlust': sum(r['both_gesamt_verlust'] for r in rows),
            'mixed_composition': sum(not r['both_gesamt_verlust'] for r in rows),
            'pyrrhic_wins': sum((r['m_loss'] < 0 if r['y'] == 1 else r['m_loss'] > 0) for r in rows),
            'labels': len(counts),
            'labels_ge_2': sum(n >= 2 for n in counts.values()),
            'components': len(groups),
            'years': sorted({r['year'] for r in rows}),
        },
        'rows': rows,
        'ledger': ledger,
    }


def ridge_system(rows, labels, target_key, commanders=True, lambda_beta=LAMBDA_BETA, lambda_theta=LAMBDA_THETA):
    idx = {u: i + 1 for i, u in enumerate(labels)} if commanders else {}
    n = 1 + len(idx)
    diag = [lambda_beta] + [lambda_theta] * len(idx)
    rhs = [0.0] * n
    triples = []
    for r in rows:
        x = r['x']
        t = r[target_key]
        ia = idx[r['a']] if commanders else None
        ib = idx[r['b']] if commanders else None
        triples.append((x, ia, ib, t))
        diag[0] += x * x
        rhs[0] += x * t
        if commanders:
            diag[ia] += 1.0
            diag[ib] += 1.0
            rhs[ia] += t
            rhs[ib] -= t

    def multiply(vec):
        out = [lambda_beta * vec[0]] + [lambda_theta * vec[i] for i in range(1, n)]
        for x, ia, ib, _ in triples:
            pred = x * vec[0] + (vec[ia] - vec[ib] if commanders else 0.0)
            out[0] += x * pred
            if commanders:
                out[ia] += pred
                out[ib] -= pred
        return out

    return n, diag, rhs, multiply, triples


def fit_ridge(rows, target_key, commanders=True, lambda_beta=LAMBDA_BETA, lambda_theta=LAMBDA_THETA):
    labels = sorted({r[s] for r in rows for s in ('a', 'b')}) if commanders else []
    n, diag, rhs, multiply, triples = ridge_system(rows, labels, target_key, commanders, lambda_beta, lambda_theta)
    coef = v1.cg(multiply, rhs, diag, tol=1e-12)
    hcoef = multiply(coef)
    max_res = max(abs(a - b) for a, b in zip(hcoef, rhs))
    require(max_res < 1e-9, f'ridge normal equation residual too large: {max_res}')
    rss = 0.0
    for x, ia, ib, t in triples:
        pred = x * coef[0] + (coef[ia] - coef[ib] if commanders else 0.0)
        rss += (t - pred) ** 2
    df_eff = max(1, len(rows) - 1)
    sigma2 = rss / df_eff
    return {
        'target': target_key,
        'beta': coef[0],
        'theta': {u: coef[i + 1] for i, u in enumerate(labels)},
        'lambda_beta': lambda_beta,
        'lambda_theta': lambda_theta,
        'rss': rss,
        'sigma2': sigma2,
        'max_normal_residual': max_res,
    }


def verify_ridge(rows, model):
    commanders = bool(model['theta'])
    labels = sorted(model['theta'])
    _, _, rhs, multiply, _ = ridge_system(
        rows, labels, model['target'], commanders, model['lambda_beta'], model['lambda_theta'])
    coef = [model['beta']] + [model['theta'][u] for u in labels]
    max_res = max(abs(a - b) for a, b in zip(multiply(coef), rhs))
    require(max_res < 1e-9, f'saved ridge normal equation mismatch: {max_res}')


def predict_ridge(model, row):
    t = model['theta']
    return model['beta'] * row['x'] + t.get(row['a'], 0.0) - t.get(row['b'], 0.0)


def ridge_estimates(rows, model, intervals=False):
    cc = v1.components(rows)
    sizes = Counter(cc.values())
    order_ids = {c: i + 1 for i, (c, _) in enumerate(sorted(sizes.items(), key=lambda x: (-x[1], x[0])))}
    stats = defaultdict(lambda: {'appearances': 0, 'wins': 0, 'raw': Counter(), 'margins': []})
    for r in rows:
        for s, win, sign in (('a', r['y'], 1.0), ('b', 1 - r['y'], -1.0)):
            st = stats[r[s]]
            st['appearances'] += 1
            st['wins'] += win
            st['raw'][r[s + '_raw']] += 1
            st['margins'].append(sign * r[model['target']])
    out = []
    for u, theta in model['theta'].items():
        st = stats[u]
        out.append({
            'unit': u, 'display_label': st['raw'].most_common(1)[0][0],
            'component': order_ids[cc[u]], 'component_labels': sizes[cc[u]],
            'appearances': st['appearances'], 'wins': st['wins'],
            'losses': st['appearances'] - st['wins'],
            'mean_target': math.fsum(st['margins']) / st['appearances'],
            'theta': theta, 'ordered': st['appearances'] >= 2,
        })
    if intervals:
        labels = sorted(model['theta'])
        n, diag, _, multiply, _ = ridge_system(
            rows, labels, model['target'], True, model['lambda_beta'], model['lambda_theta'])
        for item in out:
            if item['ordered']:
                idx = labels.index(item['unit']) + 1
                e_vec = [0.0] * n
                e_vec[idx] = 1.0
                sol = v1.cg(multiply, e_vec, diag, tol=1e-12)
                se = math.sqrt(model['sigma2'] * sol[idx])
                item.update(se=se, ci95_low=item['theta'] - v1.Z95 * se, ci95_high=item['theta'] + v1.Z95 * se)
    out.sort(key=lambda r: (r['component'], -r['theta'], r['unit']))
    ranks = Counter()
    for item in out:
        if item['ordered']:
            ranks[item['component']] += 1
            item['component_rank'] = ranks[item['component']]
        else:
            item['component_rank'] = None
    return out


def reg_metrics(predictions):
    def score(items, key):
        se = [(r['target'] - r[key]) ** 2 for r in items]
        ae = [abs(r['target'] - r[key]) for r in items]
        return {'rmse': math.sqrt(math.fsum(se) / len(items)), 'mae': math.fsum(ae) / len(items)}

    by_year = defaultdict(list)
    for r in predictions:
        by_year[r['year']].append(r)
    out = {'battle_weighted': {}, 'year_weighted': {},
           'cold_label_counts': {str(k): sum(r['seen_labels'] == k for r in predictions) for k in (0, 1, 2)}}
    for key in ('commander', 'force_only', 'zero'):
        out['battle_weighted'][key] = score(predictions, key)
        per_y = [score(items, key) for items in by_year.values()]
        out['year_weighted'][key] = {m: math.fsum(d[m] for d in per_y) / len(per_y) for m in ('rmse', 'mae')}
    return out


def run_target(rows, target_key):
    model = fit_ridge(rows, target_key, commanders=True)
    folds, predictions = [], []
    for year in sorted({r['year'] for r in rows}):
        train, test = [r for r in rows if r['year'] != year], [r for r in rows if r['year'] == year]
        joint = fit_ridge(train, target_key, commanders=True)
        force = fit_ridge(train, target_key, commanders=False)
        folds.append({'year': year, 'train_ids': [r['id'] for r in train], 'test_ids': [r['id'] for r in test],
                      'commander': joint, 'force_only': force})
        predictions += [{'id': r['id'], 'year': year, 'target': r[target_key],
                         'commander': predict_ridge(joint, r), 'force_only': predict_ridge(force, r), 'zero': 0.0,
                         'seen_labels': sum(u in joint['theta'] for u in (r['a'], r['b']))} for r in test]
    return {
        'model': model,
        'estimates': ridge_estimates(rows, model, intervals=True),
        'folds': folds,
        'predictions': sorted(predictions, key=lambda r: r['id']),
        'metrics': reg_metrics(predictions),
    }


def execute(root, cohort):
    require(not (root / RUN).exists(), 'graded run already exists; preserve it')
    rows = cohort['rows']
    gv_rows = [r for r in rows if r['both_gesamt_verlust']]
    bin_model = v1.fit(rows)
    gv_model = fit_ridge(gv_rows, 'm_loss', commanders=True)
    return {
        'kind': 'bodart-graded-outcome-pilot',
        'version': 1,
        'status': 'primary_verified_exploratory',
        'base_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip(),
        'input_sha256': {**cohort['input_sha256'], COHORT: digest(root / COHORT)},
        'targets': {
            'm_loss': run_target(rows, 'm_loss'),
            'g_comp': run_target(rows, 'g_comp'),
        },
        'binary_same_31': {
            'model': bin_model,
            'estimates': syw.syw_estimates(rows, bin_model, intervals=True),
        },
        'gesamt_verlust_only': {
            'rows': len(gv_rows),
            'ids': [r['id'] for r in gv_rows],
            'model': gv_model,
            'estimates': ridge_estimates(gv_rows, gv_model, intervals=False),
        },
    }


def verify(root, cohort, run):
    require(run['version'] == 1 and run['kind'] == 'bodart-graded-outcome-pilot', 'run identity')
    require(run['input_sha256'] == {**cohort['input_sha256'], COHORT: digest(root / COHORT)}, 'input binding')
    for path, sha in run['input_sha256'].items():
        require(digest(root / path) == sha, 'changed bound file: ' + path)
    rows = cohort['rows']
    for tkey in ('m_loss', 'g_comp'):
        block = run['targets'][tkey]
        verify_ridge(rows, block['model'])
        require(ridge_estimates(rows, block['model'], intervals=True) == block['estimates'], 'estimates: ' + tkey)
        preds = []
        for fold in block['folds']:
            year = fold['year']
            train, test = [r for r in rows if r['year'] != year], [r for r in rows if r['year'] == year]
            require(fold['train_ids'] == [r['id'] for r in train] and fold['test_ids'] == [r['id'] for r in test],
                    'fold scope: ' + tkey)
            verify_ridge(train, fold['commander'])
            verify_ridge(train, fold['force_only'])
            for r in test:
                preds.append({'id': r['id'], 'year': year, 'target': r[tkey],
                              'commander': predict_ridge(fold['commander'], r),
                              'force_only': predict_ridge(fold['force_only'], r), 'zero': 0.0,
                              'seen_labels': sum(u in fold['commander']['theta'] for u in (r['a'], r['b']))})
        require(sorted(preds, key=lambda r: r['id']) == block['predictions'], 'predictions: ' + tkey)
        require(reg_metrics(preds) == block['metrics'], 'metrics: ' + tkey)
    v1.verify_model(rows, run['binary_same_31']['model'])
    require(syw.syw_estimates(rows, run['binary_same_31']['model'], intervals=True) == run['binary_same_31']['estimates'],
            'binary estimates mismatch')
    gv_rows = [r for r in rows if r['both_gesamt_verlust']]
    gv = run['gesamt_verlust_only']
    require(gv['rows'] == len(gv_rows) and gv['ids'] == [r['id'] for r in gv_rows], 'gesamt_verlust scope')
    verify_ridge(gv_rows, gv['model'])
    require(ridge_estimates(gv_rows, gv['model'], intervals=False) == gv['estimates'], 'gesamt_verlust estimates')


def csv_text(run):
    buf = io.StringIO()
    fields = ['unit', 'display_label', 'component', 'appearances', 'wins', 'losses',
              'binary_rank', 'binary_theta', 'm_loss_rank', 'm_loss_theta', 'm_loss_ci95_low', 'm_loss_ci95_high',
              'g_comp_rank', 'g_comp_theta', 'gv_only_m_loss_rank']
    w = csv.DictWriter(buf, fieldnames=fields, lineterminator='\n')
    w.writeheader()
    b_map = {e['unit']: e for e in run['binary_same_31']['estimates']}
    g_map = {e['unit']: e for e in run['targets']['g_comp']['estimates']}
    gv_map = {e['unit']: e for e in run['gesamt_verlust_only']['estimates']}
    for e in run['targets']['m_loss']['estimates']:
        u = e['unit']
        b = b_map[u]
        g = g_map[u]
        gv = gv_map.get(u, {})
        w.writerow({
            'unit': u, 'display_label': e['display_label'], 'component': e['component'],
            'appearances': e['appearances'], 'wins': e['wins'], 'losses': e['losses'],
            'binary_rank': b.get('component_rank', '') or '', 'binary_theta': b['theta'],
            'm_loss_rank': e.get('component_rank', '') or '', 'm_loss_theta': e['theta'],
            'm_loss_ci95_low': e.get('ci95_low', ''), 'm_loss_ci95_high': e.get('ci95_high', ''),
            'g_comp_rank': g.get('component_rank', '') or '', 'g_comp_theta': g['theta'],
            'gv_only_m_loss_rank': gv.get('component_rank', '') or '',
        })
    return buf.getvalue()


def report(cohort, run):
    s = cohort['summary']
    ml = run['targets']['m_loss']
    gc = run['targets']['g_comp']
    b_map = {e['unit']: e for e in run['binary_same_31']['estimates']}
    g_map = {e['unit']: e for e in gc['estimates']}
    gv_map = {e['unit']: e for e in run['gesamt_verlust_only']['estimates']}

    lines = [
        '# Graded-outcome exploratory pilot (Seven Years\' War, 31 image-checked battles)',
        '',
        'Primary-verified pilot addressing the open owner decision on moving beyond binary `1/0` '
        'win/loss (distinguishing pyrrhic victories from decisive routs). Uses the 32 primary '
        'image-checked Seven Years\' War engagements from `bodart-syw-v1` (31 with paired printed '
        'loss totals; Hilbersdorf `BL246-013` excluded for missing winner loss). This is an '
        'exploratory diagnostic on one compiler, not causal WAR.',
        '',
        '## Coverage and pyrrhic-win highlights',
        '',
        f'- **Admitted paired-loss engagements:** **{s["engagements"]}/32** ({s["both_gesamt_verlust"]} '
        f'with full `Gesamt-Verlust` on both sides, {s["mixed_composition"]} with `tot u. verw.`-only '
        f'or unqualified `Verl.` on at least one side; 1 excluded for missing winner loss).',
        f'- **Pyrrhic wins (`winner loss % > loser loss %`):** **{s["pyrrhic_wins"]}** battles — '
        'Lobositz (`11.3%` vs `9.1%`, `-2.2 pp`), Prag (`22.5%` vs `22.3%`, `-0.2 pp`), and '
        'Torgau 1760 (`31.8%` vs `24.2%`, `-7.6 pp`), all three won by Friedrich II.',
        f'- **Largest decisive routs:** Landeshut (`+77.4 pp`, Laudon over Fouqué), Breslau '
        '(`+42.8 pp`, Karl von Lothringen over Bevern), Langensalza (`+44.1 pp`), Kolin '
        '(`+27.6 pp`, Daun over Friedrich II), and Leuthen (`+23.8 pp`, Friedrich II over Karl).',
        f'- **Fitted force slope (`beta`):** `{ml["model"]["beta"]:+.4f}` (`m_loss`), '
        f'`{gc["model"]["beta"]:+.4f}` (`g_comp`), vs `{run["binary_same_31"]["model"]["beta"]:+.4f}` (binary `1/0`).',
        '',
        '## Leave-one-year-out held-out evaluation (7 folds, 1756–1762, 31 rows)',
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
        '## Binary `1/0` vs Graded within-component orders (`≥ 2` appearances on same 31 rows)',
        '',
        'Marginal 95% intervals for `m_loss` are conditional ridge intervals and overlap widely. '
        'Components have no common scale.',
        '',
        '| Comp | Label | W–L | Binary `1/0` rank | `m_loss` rank (`theta`, 95% CI) | `g_comp` rank | `Gesamt-Verlust`-only rank |',
        '| ---: | --- | :---: | :---: | --- | :---: | :---: |',
    ]
    for e in sorted([x for x in ml['estimates'] if x['ordered']], key=lambda x: (x['component'], x['component_rank'])):
        u = e['unit']
        br = b_map[u]['component_rank']
        gr = g_map[u]['component_rank']
        gvr = gv_map.get(u, {}).get('component_rank') or '—'
        lines.append(
            f'| {e["component"]} | {e["display_label"]} | {e["wins"]}–{e["losses"]} | '
            f'#{br} | **#{e["component_rank"]}** (`{e["theta"]:+.3f}`, [{e["ci95_low"]:+.3f}, {e["ci95_high"]:+.3f}]) | '
            f'#{gr} | {gvr} |'
        )
    lines += [
        '',
        '## Provenance',
        '',
        f'- Design & admission: [`{DESIGN}`](../{DESIGN})',
        f'- Primary loss readings (32 entries): [`{LOSSES}`](../{LOSSES})',
        f'- Prepared cohort & exclusion ledger: [`{COHORT}`](../{COHORT})',
        f'- Machine-readable comparison CSV: [`{CSV_OUT}`](../{CSV_OUT})',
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
            require(cohort == read_json(root / COHORT), 'cannot revise fitted graded cohort')
        write_json(root / COHORT, cohort)
        print('Graded cohort prepared:', cohort['summary'], '; no fit')
        return
    require(cohort == read_json(root / COHORT), 'graded prepared cohort changed')
    if args.run:
        write_json(root / RUN, execute(root, cohort))
    run = read_json(root / RUN)
    verify(root, cohort, run)
    md, csv_data = report(cohort, run), csv_text(run)
    if args.write or args.run:
        (root / REPORT).write_text(md, encoding='utf-8')
        (root / CSV_OUT).write_text(csv_data, encoding='utf-8')
    else:
        require((root / REPORT).read_text(encoding='utf-8') == md, 'graded report differs')
        require((root / CSV_OUT).read_text(encoding='utf-8') == csv_data, 'graded CSV differs')
    print(f'Bodart graded v1: {cohort["summary"]["engagements"]} paired-loss rows; saved run primary-verified.')


if __name__ == '__main__':
    main()
