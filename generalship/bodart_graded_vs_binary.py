"""Head-to-head test: graded g_comp vs binary 1/0 for held-out win/loss prediction (409 rows)."""

import argparse
import csv
import io
import math
import random
import subprocess
from pathlib import Path

from . import bodart_graded as graded
from . import bodart_ratings as v1
from . import bodart_ratings_v5 as v5
from . import bodart_tyw as tyw
from .bodart_common import cohort_matches, verify_input_bindings
from .sources import digest, read_json, write_json

COHORT = 'data/bodart/graded-vs-binary-v1/cohort.json'
DESIGN = 'docs/bodart-graded-vs-binary-v1.md'
CODE = 'generalship/bodart_graded_vs_binary.py'
TESTS = 'tests/test_bodart_graded_vs_binary.py'
RUN = 'artifacts/bodart-graded-vs-binary-v1.json'
REPORT = 'artifacts/bodart-graded-vs-binary-v1.md'
CSV_OUT = 'artifacts/bodart-graded-vs-binary-v1.csv'

MODELS = ('binary', 'g_comp_nested', 'g_comp_infold', 'm_loss_nested', 'force_only', 'equal_odds')
BOOT_REPS = 2000
BOOT_SEED = 20261206


def require(ok, message):
    if not ok:
        raise ValueError('Bodart graded vs binary: ' + message)


def _sigmoid(z):
    if z >= 0:
        ez = math.exp(-z)
        return 1.0 / (1.0 + ez)
    ez = math.exp(z)
    return ez / (1.0 + ez)


def fit_scale_k(scores, ys, lam=0.01):
    """Fit 1D zero-intercept logistic scale k in P(y=1|s) = sigmoid(k*s) with ridge lam*k^2/2."""
    k = 1.0
    for _ in range(50):
        grad = lam * k
        hess = lam
        for s, y in zip(scores, ys):
            p = _sigmoid(k * s)
            grad += (p - y) * s
            hess += p * (1.0 - p) * s * s
        step = grad / hess
        k -= step
        if abs(step) < 1e-12:
            break
    require(abs(lam * k + math.fsum((_sigmoid(k * s) - y) * s for s, y in zip(scores, ys))) < 1e-9,
            'scale k not stationary')
    return k


def nested_oof_scores(train_rows, target_key, n_folds=5):
    """Deterministic nested K-fold (grouped by year) OOF scores strictly inside train_rows."""
    years = sorted({r['year'] for r in train_rows})
    year_bucket = {yr: i % n_folds for i, yr in enumerate(years)}
    scores, ys = [], []
    for b in range(n_folds):
        tr = [r for r in train_rows if year_bucket[r['year']] != b]
        va = [r for r in train_rows if year_bucket[r['year']] == b]
        if not va or not tr:
            continue
        m = graded.fit_ridge(tr, target_key, commanders=True)
        for r in va:
            scores.append(graded.predict_ridge(m, r))
            ys.append(r['y'])
    return scores, ys


def _auc(ys, ps):
    pos = [p for y, p in zip(ys, ps) if y == 1]
    neg = [p for y, p in zip(ys, ps) if y == 0]
    if not pos or not neg:
        return None
    wins = 0.0
    for p in pos:
        for q in neg:
            if p > q:
                wins += 1.0
            elif p == q:
                wins += 0.5
    return wins / (len(pos) * len(neg))


def eval_metrics(predictions, group_key):
    def calc(rows, mkey):
        ll = 0.0
        br = 0.0
        for r in rows:
            p = min(1.0 - 1e-15, max(1e-15, r[mkey]))
            ll -= math.log(p if r['y'] else 1.0 - p)
            br += (r[mkey] - r['y']) ** 2
        return {'log_loss': ll / len(rows), 'brier': br / len(rows)}

    groups = [[r for r in predictions if r[group_key] == g]
              for g in sorted({r[group_key] for r in predictions})]
    out = {'battle_weighted': {}, 'group_weighted': {}}
    for mkey in MODELS:
        bw = calc(predictions, mkey)
        bw['auc'] = _auc([r['y'] for r in predictions], [r[mkey] for r in predictions])
        out['battle_weighted'][mkey] = bw
        out['group_weighted'][mkey] = {
            metric: math.fsum(calc(g, mkey)[metric] for g in groups) / len(groups)
            for metric in ('log_loss', 'brier')
        }
    return out


def paired_bootstrap(predictions, group_key, cand_key, ref_key='binary'):
    """Year/decade-cluster paired bootstrap for delta = cand - ref (negative favors cand for loss/brier)."""
    groups = [[r for r in predictions if r[group_key] == g]
              for g in sorted({r[group_key] for r in predictions})]
    rng = random.Random(BOOT_SEED)
    n_g = len(groups)
    d_bll, d_gll, d_bbr = [], [], []
    for _ in range(BOOT_REPS):
        sample = [groups[rng.randrange(n_g)] for _ in range(n_g)]
        flat = [r for g in sample for r in g]
        n = len(flat)
        ll_c = ll_r = br_c = br_r = 0.0
        for r in flat:
            pc = min(1.0 - 1e-15, max(1e-15, r[cand_key]))
            pr = min(1.0 - 1e-15, max(1e-15, r[ref_key]))
            ll_c -= math.log(pc if r['y'] else 1.0 - pc)
            ll_r -= math.log(pr if r['y'] else 1.0 - pr)
            br_c += (r[cand_key] - r['y']) ** 2
            br_r += (r[ref_key] - r['y']) ** 2
        d_bll.append((ll_c - ll_r) / n)
        d_bbr.append((br_c - br_r) / n)
        g_diff = 0.0
        for g in sample:
            gc = gr = 0.0
            for r in g:
                pc = min(1.0 - 1e-15, max(1e-15, r[cand_key]))
                pr = min(1.0 - 1e-15, max(1e-15, r[ref_key]))
                gc -= math.log(pc if r['y'] else 1.0 - pc)
                gr -= math.log(pr if r['y'] else 1.0 - pr)
            g_diff += (gc - gr) / len(g)
        d_gll.append(g_diff / n_g)

    def ci(vals):
        sv = sorted(vals)
        lo = sv[int(0.025 * len(sv))]
        hi = sv[int(0.975 * len(sv))]
        return {'mean': math.fsum(sv) / len(sv), 'ci95_low': lo, 'ci95_high': hi}

    return {
        'battle_log_loss_delta': ci(d_bll),
        'group_log_loss_delta': ci(d_gll),
        'battle_brier_delta': ci(d_bbr),
    }


def run_cv(rows, group_key):
    folds, predictions = [], []
    for gval in sorted({r[group_key] for r in rows}):
        train = [r for r in rows if r[group_key] != gval]
        test = [r for r in rows if r[group_key] == gval]
        m_bin = v1.fit(train, commanders=True)
        m_frc = v1.fit(train, commanders=False)
        m_gc = graded.fit_ridge(train, 'g_comp', commanders=True)
        m_ml = graded.fit_ridge(train, 'm_loss', commanders=True)

        # In-fold scale k for g_comp
        s_in = [graded.predict_ridge(m_gc, r) for r in train]
        k_in = fit_scale_k(s_in, [r['y'] for r in train])
        # Nested OOF scale k for g_comp and m_loss
        s_gc_oof, y_oof = nested_oof_scores(train, 'g_comp')
        k_gc_oof = fit_scale_k(s_gc_oof, y_oof)
        s_ml_oof, y_ml_oof = nested_oof_scores(train, 'm_loss')
        k_ml_oof = fit_scale_k(s_ml_oof, y_ml_oof)

        folds.append({
            group_key: gval,
            'train_ids': [r['id'] for r in train],
            'test_ids': [r['id'] for r in test],
            'k_g_comp_infold': k_in,
            'k_g_comp_nested': k_gc_oof,
            'k_m_loss_nested': k_ml_oof,
        })
        for r in test:
            sg = graded.predict_ridge(m_gc, r)
            sm = graded.predict_ridge(m_ml, r)
            predictions.append({
                'id': r['id'],
                group_key: gval,
                'y': r['y'],
                'binary': v1.predict(m_bin, r),
                'force_only': v1.predict(m_frc, r),
                'equal_odds': 0.5,
                'g_comp_infold': _sigmoid(k_in * sg),
                'g_comp_nested': _sigmoid(k_gc_oof * sg),
                'm_loss_nested': _sigmoid(k_ml_oof * sm),
                'seen_labels': sum(u in m_bin['theta'] for u in (r['a'], r['b'])),
            })
    predictions.sort(key=lambda r: r['id'])
    return {
        'group_key': group_key,
        'folds': folds,
        'predictions': predictions,
        'metrics': eval_metrics(predictions, group_key),
        'bootstrap_g_comp_nested_vs_binary': paired_bootstrap(predictions, group_key, 'g_comp_nested', 'binary'),
        'bootstrap_g_comp_infold_vs_binary': paired_bootstrap(predictions, group_key, 'g_comp_infold', 'binary'),
        'bootstrap_m_loss_nested_vs_binary': paired_bootstrap(predictions, group_key, 'm_loss_nested', 'binary'),
    }


def prepare(root):
    c5 = read_json(root / v5.COHORT)
    rows = sorted([r for r in c5['rows'] if r.get('has_paired_losses')], key=lambda r: (r['year'], r['id']))
    require(len(rows) == 409, f'expected 409 graded rows, got {len(rows)}')
    reserved = set(read_json(root / v1.RESERVATION)['reserved_final'])
    require(not ({r['id'] for r in rows} & reserved), 'reserved final leak')
    paths = (v5.COHORT, v1.RESERVATION, v1.CODE, graded.CODE, tyw.CODE, DESIGN, CODE, TESTS)
    return {
        'kind': 'bodart-graded-vs-binary-v1-cohort',
        'version': 1,
        'input_sha256': v1.bindings(root, paths),
        'summary': {
            'engagements': len(rows),
            'years': sorted({r['year'] for r in rows}),
            'decades': sorted({r['decade'] for r in rows}),
            'by_origin': c5['graded_summary']['by_origin'],
        },
        'rows': rows,
    }


def execute(root, cohort):
    require(not (root / RUN).exists(), 'graded-vs-binary run already exists; preserve it')
    rows = cohort['rows']
    return {
        'kind': 'bodart-graded-vs-binary-v1',
        'version': 1,
        'status': 'primary_verified_exploratory',
        'base_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip(),
        'input_sha256': {**cohort['input_sha256'], COHORT: digest(root / COHORT)},
        'leave_one_year_out': run_cv(rows, 'year'),
        'leave_one_decade_out': run_cv(rows, 'decade'),
    }


def verify(root, cohort, run):
    require(run['version'] == 1 and run['kind'] == 'bodart-graded-vs-binary-v1', 'run identity')
    verify_input_bindings(root, run['input_sha256'], {**cohort['input_sha256'], COHORT: digest(root / COHORT)}, prefix='Bodart graded vs binary')
    rows = cohort['rows']
    for key, gkey in (('leave_one_year_out', 'year'), ('leave_one_decade_out', 'decade')):
        blk = run[key]
        require(len(blk['predictions']) == len(rows), 'pred count: ' + key)
        require(tyw.approx_equal(eval_metrics(blk['predictions'], gkey), blk['metrics']), 'metrics: ' + key)
        require(tyw.approx_equal(paired_bootstrap(blk['predictions'], gkey, 'g_comp_nested', 'binary'),
                                 blk['bootstrap_g_comp_nested_vs_binary']), 'boot g_comp_nested: ' + key)
        require(tyw.approx_equal(paired_bootstrap(blk['predictions'], gkey, 'g_comp_infold', 'binary'),
                                 blk['bootstrap_g_comp_infold_vs_binary']), 'boot g_comp_infold: ' + key)
        require(tyw.approx_equal(paired_bootstrap(blk['predictions'], gkey, 'm_loss_nested', 'binary'),
                                 blk['bootstrap_m_loss_nested_vs_binary']), 'boot m_loss_nested: ' + key)


def csv_text(run):
    buf = io.StringIO()
    cols = ['cv', 'model', 'battle_log_loss', 'battle_brier', 'battle_auc', 'group_log_loss', 'group_brier']
    w = csv.DictWriter(buf, fieldnames=cols, lineterminator='\n')
    w.writeheader()
    for cv_name in ('leave_one_year_out', 'leave_one_decade_out'):
        m = run[cv_name]['metrics']
        for mkey in MODELS:
            bw, gw = m['battle_weighted'][mkey], m['group_weighted'][mkey]
            w.writerow({
                'cv': cv_name, 'model': mkey,
                'battle_log_loss': f'{bw["log_loss"]:.6f}', 'battle_brier': f'{bw["brier"]:.6f}',
                'battle_auc': f'{bw["auc"]:.6f}',
                'group_log_loss': f'{gw["log_loss"]:.6f}', 'group_brier': f'{gw["brier"]:.6f}',
            })
    return buf.getvalue()


def report(cohort, run):
    s = cohort['summary']
    yr = run['leave_one_year_out']
    dc = run['leave_one_decade_out']
    labels = {
        'binary': 'Binary `1/0` (force + command)',
        'g_comp_nested': 'Graded `g_comp` (nested OOF scale `k`)',
        'g_comp_infold': 'Graded `g_comp` (in-fold scale `k`)',
        'm_loss_nested': 'Pure `m_loss` (nested OOF scale `k`)',
        'force_only': 'Force only (binary logistic)',
        'equal_odds': 'Equal odds (0.5)',
    }

    lines = [
        f'# Head-to-head: graded `g_comp` vs binary `1/0` on held-out win/loss prediction ({s["engagements"]} checked battles)',
        '',
        f'Primary-verified head-to-head experiment across all **{s["engagements"]}** checked paired-loss Bodart '
        f'engagements ({s["by_origin"]["bodart-tyw-v1"]} Thirty Years\' War, {s["by_origin"]["graded-1701-v1"]} '
        f'1701–1714, {s["by_origin"]["graded-v1-syw"]} Seven Years\' War, {s["by_origin"]["napoleonic-frame-v1"]} '
        'Napoleonic/1791–1815; all 52 reserved-final 1814–1815 entries excluded). Held-out test losses are never '
        'accessed; every model predicts binary win/loss `P(y = 1)` strictly out-of-sample.',
        '',
        f'## Primary evaluation: leave-one-year-out ({len(s["years"])} folds, {s["engagements"]} rows)',
        '',
        '| Model | Battle log loss | Battle Brier | Battle AUC | Year-weighted log loss | Year-weighted Brier |',
        '| --- | ---: | ---: | ---: | ---: | ---: |',
    ]
    for mkey in MODELS:
        bw, gw = yr['metrics']['battle_weighted'][mkey], yr['metrics']['group_weighted'][mkey]
        lines.append(
            f'| {labels[mkey]} | {bw["log_loss"]:.6f} | {bw["brier"]:.6f} | {bw["auc"]:.4f} | '
            f'{gw["log_loss"]:.6f} | {gw["brier"]:.6f} |'
        )
    b_gn = yr['bootstrap_g_comp_nested_vs_binary']
    b_gi = yr['bootstrap_g_comp_infold_vs_binary']
    b_ml = yr['bootstrap_m_loss_nested_vs_binary']
    lines += [
        '',
        '### Paired year-cluster bootstrap (2,000 resamples; negative delta favors graded over binary `1/0`)',
        '',
        'Each Δ is the average over resamples, so it differs slightly from the gap between the held-out scores above.',
        '',
        '| Comparison vs binary `1/0` | Battle log-loss Δ (95% CI) | Year-weighted log-loss Δ (95% CI) | Battle Brier Δ (95% CI) |',
        '| --- | --- | --- | --- |',
        f'| `g_comp_nested − binary` | `{b_gn["battle_log_loss_delta"]["mean"]:+.6f}` ([`{b_gn["battle_log_loss_delta"]["ci95_low"]:+.6f}`, `{b_gn["battle_log_loss_delta"]["ci95_high"]:+.6f}`]) | `{b_gn["group_log_loss_delta"]["mean"]:+.6f}` ([`{b_gn["group_log_loss_delta"]["ci95_low"]:+.6f}`, `{b_gn["group_log_loss_delta"]["ci95_high"]:+.6f}`]) | `{b_gn["battle_brier_delta"]["mean"]:+.6f}` ([`{b_gn["battle_brier_delta"]["ci95_low"]:+.6f}`, `{b_gn["battle_brier_delta"]["ci95_high"]:+.6f}`]) |',
        f'| `g_comp_infold − binary` | `{b_gi["battle_log_loss_delta"]["mean"]:+.6f}` ([`{b_gi["battle_log_loss_delta"]["ci95_low"]:+.6f}`, `{b_gi["battle_log_loss_delta"]["ci95_high"]:+.6f}`]) | `{b_gi["group_log_loss_delta"]["mean"]:+.6f}` ([`{b_gi["group_log_loss_delta"]["ci95_low"]:+.6f}`, `{b_gi["group_log_loss_delta"]["ci95_high"]:+.6f}`]) | `{b_gi["battle_brier_delta"]["mean"]:+.6f}` ([`{b_gi["battle_brier_delta"]["ci95_low"]:+.6f}`, `{b_gi["battle_brier_delta"]["ci95_high"]:+.6f}`]) |',
        f'| `m_loss_nested − binary` | `{b_ml["battle_log_loss_delta"]["mean"]:+.6f}` ([`{b_ml["battle_log_loss_delta"]["ci95_low"]:+.6f}`, `{b_ml["battle_log_loss_delta"]["ci95_high"]:+.6f}`]) | `{b_ml["group_log_loss_delta"]["mean"]:+.6f}` ([`{b_ml["group_log_loss_delta"]["ci95_low"]:+.6f}`, `{b_ml["group_log_loss_delta"]["ci95_high"]:+.6f}`]) | `{b_ml["battle_brier_delta"]["mean"]:+.6f}` ([`{b_ml["battle_brier_delta"]["ci95_low"]:+.6f}`, `{b_ml["battle_brier_delta"]["ci95_high"]:+.6f}`]) |',
        '',
        f'## Secondary evaluation: leave-one-decade-out ({len(s["decades"])} folds, {s["engagements"]} rows)',
        '',
        '| Model | Battle log loss | Battle Brier | Battle AUC | Decade-weighted log loss | Decade-weighted Brier |',
        '| --- | ---: | ---: | ---: | ---: | ---: |',
    ]
    for mkey in MODELS:
        bw, gw = dc['metrics']['battle_weighted'][mkey], dc['metrics']['group_weighted'][mkey]
        lines.append(
            f'| {labels[mkey]} | {bw["log_loss"]:.6f} | {bw["brier"]:.6f} | {bw["auc"]:.4f} | '
            f'{gw["log_loss"]:.6f} | {gw["brier"]:.6f} |'
        )
    lines += [
        '',
        '## Provenance',
        '',
        f'- Design & admission: [`{DESIGN}`](../{DESIGN})',
        f'- Prepared cohort ({s["engagements"]} rows): [`{COHORT}`](../{COHORT})',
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
            require(cohort_matches(cohort, read_json(root / COHORT), approx=True), 'cannot revise fitted cohort')
        write_json(root / COHORT, cohort)
        print('Graded-vs-binary cohort prepared:', cohort['summary'], '; no fit')
        return
    require(cohort_matches(cohort, read_json(root / COHORT), approx=True), 'cohort changed')
    if args.run:
        write_json(root / RUN, execute(root, cohort))
    run = read_json(root / RUN)
    verify(root, cohort, run)
    md, csv_data = report(cohort, run), csv_text(run)
    if args.write or args.run:
        (root / REPORT).write_text(md, encoding='utf-8')
        (root / CSV_OUT).write_text(csv_data, encoding='utf-8')
    else:
        require((root / REPORT).read_text(encoding='utf-8') == md, 'report differs')
        require((root / CSV_OUT).read_text(encoding='utf-8') == csv_data, 'csv differs')
    print(f'Bodart graded-vs-binary v1: {cohort["summary"]["engagements"]} rows; saved run primary-verified.')


if __name__ == '__main__':
    main()
