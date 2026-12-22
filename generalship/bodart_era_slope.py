"""Era-varying force-slope experiment across all 624 Bodart v5 engagements (28 decade folds)."""

import argparse
import csv
import io
import math
import random
import subprocess
from collections import Counter
from pathlib import Path

from . import bodart_ratings as v1
from . import bodart_ratings_v5 as v5
from . import bodart_tyw as tyw
from .bodart_common import cohort_matches, verify_input_bindings
from .sources import digest, read_json, write_json

COHORT = 'data/bodart/era-slope-v1/cohort.json'
DESIGN = 'docs/bodart-era-slope-v1.md'
CODE = 'generalship/bodart_era_slope.py'
TESTS = 'tests/test_bodart_era_slope.py'
RUN = 'artifacts/bodart-era-slope-v1.json'
REPORT = 'artifacts/bodart-era-slope-v1.md'
CSV_OUT = 'artifacts/bodart-era-slope-v1.csv'

ERAS = ('17th_c_1619_1699', '18th_c_1700_1790', 'napoleonic_1791_1815', 'post_1815_1816_1904')
MODELS = ('pooled_v5', 'era_sd_0.5', 'era_sd_2.0', 'force_only_era_0.5', 'force_only_pooled', 'equal_odds')
BOOT_REPS = 2000
BOOT_SEED = 20261206


def require(ok, message):
    if not ok:
        raise ValueError('Bodart era slope: ' + message)


def era_of(year):
    if year < 1700:
        return '17th_c_1619_1699'
    if year < 1791:
        return '18th_c_1700_1790'
    if year <= 1815:
        return 'napoleonic_1791_1815'
    return 'post_1815_1816_1904'


def _sigmoid(z):
    if z >= 0:
        ez = math.exp(-z)
        return 1.0 / (1.0 + ez)
    ez = math.exp(z)
    return ez / (1.0 + ez)


def _softplus(z):
    return z + math.log1p(math.exp(-z)) if z >= 0 else math.log1p(math.exp(z))


def fit_era_logistic(rows, commanders=True, delta_sd=0.5, beta_sd=10.0, theta_sd=1.0):
    """Fit logistic model eta = (beta_0 + delta_era) * x + theta_a - theta_b via Newton-CG."""
    era_idx = {e: 1 + i for i, e in enumerate(ERAS)}
    labels = sorted({r[s] for r in rows for s in ('a', 'b')}) if commanders else []
    u_offset = 1 + len(ERAS)
    u_idx = {u: u_offset + i for i, u in enumerate(labels)}
    n = u_offset + len(labels)
    prec = [1.0 / (beta_sd ** 2)] + [1.0 / (delta_sd ** 2)] * len(ERAS) + [1.0 / (theta_sd ** 2)] * len(labels)

    obs = []
    for r in rows:
        obs.append((r['x'], r['y'], era_idx[r['era']],
                    u_idx[r['a']] if commanders else None,
                    u_idx[r['b']] if commanders else None))

    def eval_obj_grad(coef):
        obj = 0.5 * math.fsum(p * c * c for p, c in zip(prec, coef))
        grad = [p * c for p, c in zip(prec, coef)]
        weights = []
        for x, y, ie, ia, ib in obs:
            eta = (coef[0] + coef[ie]) * x + (coef[ia] - coef[ib] if commanders else 0.0)
            obj += _softplus(eta) - y * eta
            pr = _sigmoid(eta)
            diff = pr - y
            w = pr * (1.0 - pr)
            weights.append(w)
            grad[0] += diff * x
            grad[ie] += diff * x
            if commanders:
                grad[ia] += diff
                grad[ib] -= diff
        return obj, grad, weights

    coef = [0.0] * n
    for _ in range(40):
        obj, grad, weights = eval_obj_grad(coef)
        if max(abs(g) for g in grad) < 1e-8:
            break
        diag = list(prec)
        for (x, _, ie, ia, ib), w in zip(obs, weights):
            wx2 = w * x * x
            diag[0] += wx2
            diag[ie] += wx2
            if commanders:
                diag[ia] += w
                diag[ib] += w

        def hvp(vec, weights=weights):
            out = [p * v for p, v in zip(prec, vec)]
            for (x, _, ie, ia, ib), w in zip(obs, weights):
                d_eta = (vec[0] + vec[ie]) * x + (vec[ia] - vec[ib] if commanders else 0.0)
                wd = w * d_eta
                out[0] += wd * x
                out[ie] += wd * x
                if commanders:
                    out[ia] += wd
                    out[ib] -= wd
            return out

        step = v1.cg(hvp, [-g for g in grad], diag, tol=1e-11)
        slope = math.fsum(g * s for g, s in zip(grad, step))
        alpha = 1.0
        while alpha > 1e-8:
            cand = [c + alpha * s for c, s in zip(coef, step)]
            cand_obj, _, _ = eval_obj_grad(cand)
            if cand_obj <= obj + 1e-4 * alpha * slope:
                coef = cand
                break
            alpha *= 0.5
        else:
            break

    obj, grad, _ = eval_obj_grad(coef)
    max_g = max(abs(g) for g in grad)
    require(max_g < 2e-7, f'era logistic not stationary: max_grad={max_g}')
    return {
        'beta_0': coef[0],
        'delta': {e: coef[era_idx[e]] for e in ERAS},
        'effective_beta': {e: coef[0] + coef[era_idx[e]] for e in ERAS},
        'theta': {u: coef[u_idx[u]] for u in labels},
        'delta_sd': delta_sd,
        'theta_sd': theta_sd,
        'objective': obj,
        'max_grad': max_g,
    }


def predict_era(model, row):
    eta = (model['beta_0'] + model['delta'][row['era']]) * row['x']
    t = model['theta']
    if t:
        eta += t.get(row['a'], 0.0) - t.get(row['b'], 0.0)
    return _sigmoid(eta)


def eval_metrics(predictions):
    def calc(rows, mkey):
        ll = br = 0.0
        for r in rows:
            p = min(1.0 - 1e-15, max(1e-15, r[mkey]))
            ll -= math.log(p if r['y'] else 1.0 - p)
            br += (r[mkey] - r['y']) ** 2
        return {'log_loss': ll / len(rows), 'brier': br / len(rows)}

    decades = [[r for r in predictions if r['decade'] == d]
               for d in sorted({r['decade'] for r in predictions})]
    out = {'battle_weighted': {}, 'decade_weighted': {}, 'by_era': {e: {} for e in ERAS}}
    for mkey in MODELS:
        out['battle_weighted'][mkey] = calc(predictions, mkey)
        out['decade_weighted'][mkey] = {
            metric: math.fsum(calc(g, mkey)[metric] for g in decades) / len(decades)
            for metric in ('log_loss', 'brier')
        }
        for e in ERAS:
            erows = [r for r in predictions if r['era'] == e]
            out['by_era'][e][mkey] = calc(erows, mkey)
    return out


def paired_decade_bootstrap(predictions, cand_key, ref_key='pooled_v5'):
    decades = [[r for r in predictions if r['decade'] == d]
               for d in sorted({r['decade'] for r in predictions})]
    rng = random.Random(BOOT_SEED)
    n_d = len(decades)
    d_bll, d_dll, d_bbr = [], [], []
    for _ in range(BOOT_REPS):
        sample = [decades[rng.randrange(n_d)] for _ in range(n_d)]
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
        d_dll.append(g_diff / n_d)

    def ci(vals):
        sv = sorted(vals)
        return {'mean': math.fsum(sv) / len(sv), 'ci95_low': sv[int(0.025 * len(sv))], 'ci95_high': sv[int(0.975 * len(sv))]}

    return {'battle_log_loss_delta': ci(d_bll), 'decade_log_loss_delta': ci(d_dll), 'battle_brier_delta': ci(d_bbr)}


def prepare(root):
    c5 = read_json(root / v5.COHORT)
    rows = [{**r, 'era': era_of(r['year'])} for r in c5['rows']]
    reserved = set(read_json(root / v1.RESERVATION)['reserved_final'])
    require(not ({r['id'] for r in rows} & reserved), 'reserved final leak')
    paths = (v5.COHORT, v1.RESERVATION, v1.CODE, tyw.CODE, DESIGN, CODE, TESTS)
    return {
        'kind': 'bodart-era-slope-v1-cohort',
        'version': 1,
        'input_sha256': v1.bindings(root, paths),
        'summary': {
            'engagements': len(rows),
            'decades': sorted({r['decade'] for r in rows}),
            'by_era': dict(sorted(Counter(r['era'] for r in rows).items())),
        },
        'rows': rows,
    }


def execute(root, cohort):
    require(not (root / RUN).exists(), 'era-slope run already exists; preserve it')
    rows = cohort['rows']
    full_pooled = v1.fit(rows, commanders=True)
    full_era_05 = fit_era_logistic(rows, commanders=True, delta_sd=0.5)
    full_era_20 = fit_era_logistic(rows, commanders=True, delta_sd=2.0)

    predictions = []
    for dec in sorted({r['decade'] for r in rows}):
        train = [r for r in rows if r['decade'] != dec]
        test = [r for r in rows if r['decade'] == dec]
        m_pool = v1.fit(train, commanders=True)
        m_fpool = v1.fit(train, commanders=False)
        m_e05 = fit_era_logistic(train, commanders=True, delta_sd=0.5)
        m_e20 = fit_era_logistic(train, commanders=True, delta_sd=2.0)
        m_fe05 = fit_era_logistic(train, commanders=False, delta_sd=0.5)
        for r in test:
            predictions.append({
                'id': r['id'], 'decade': dec, 'era': r['era'], 'y': r['y'],
                'pooled_v5': v1.predict(m_pool, r),
                'era_sd_0.5': predict_era(m_e05, r),
                'era_sd_2.0': predict_era(m_e20, r),
                'force_only_era_0.5': predict_era(m_fe05, r),
                'force_only_pooled': v1.predict(m_fpool, r),
                'equal_odds': 0.5,
            })
    predictions.sort(key=lambda r: r['id'])
    return {
        'kind': 'bodart-era-slope-v1',
        'version': 1,
        'status': 'primary_verified_exploratory',
        'base_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip(),
        'input_sha256': {**cohort['input_sha256'], COHORT: digest(root / COHORT)},
        'full_fit_slopes': {
            'pooled_v5': full_pooled['beta'],
            'era_sd_0.5': full_era_05['effective_beta'],
            'era_sd_2.0': full_era_20['effective_beta'],
        },
        'predictions': predictions,
        'metrics': eval_metrics(predictions),
        'bootstrap_era_0.5_vs_pooled': paired_decade_bootstrap(predictions, 'era_sd_0.5', 'pooled_v5'),
        'bootstrap_era_2.0_vs_pooled': paired_decade_bootstrap(predictions, 'era_sd_2.0', 'pooled_v5'),
    }


def verify(root, cohort, run):
    require(run['version'] == 1 and run['kind'] == 'bodart-era-slope-v1', 'run identity')
    verify_input_bindings(root, run['input_sha256'], {**cohort['input_sha256'], COHORT: digest(root / COHORT)}, prefix='Bodart era slope')
    require(len(run['predictions']) == len(cohort['rows']), 'prediction count')
    require(tyw.approx_equal(eval_metrics(run['predictions']), run['metrics']), 'metrics mismatch')
    require(tyw.approx_equal(paired_decade_bootstrap(run['predictions'], 'era_sd_0.5', 'pooled_v5'),
                             run['bootstrap_era_0.5_vs_pooled']), 'boot 0.5 mismatch')
    require(tyw.approx_equal(paired_decade_bootstrap(run['predictions'], 'era_sd_2.0', 'pooled_v5'),
                             run['bootstrap_era_2.0_vs_pooled']), 'boot 2.0 mismatch')


def csv_text(run):
    buf = io.StringIO()
    cols = ['scope', 'model', 'log_loss', 'brier']
    w = csv.DictWriter(buf, fieldnames=cols, lineterminator='\n')
    w.writeheader()
    m = run['metrics']
    for scope in ('battle_weighted', 'decade_weighted'):
        for mkey in MODELS:
            w.writerow({'scope': scope, 'model': mkey,
                        'log_loss': f'{m[scope][mkey]["log_loss"]:.6f}', 'brier': f'{m[scope][mkey]["brier"]:.6f}'})
    for e in ERAS:
        for mkey in MODELS:
            w.writerow({'scope': e, 'model': mkey,
                        'log_loss': f'{m["by_era"][e][mkey]["log_loss"]:.6f}', 'brier': f'{m["by_era"][e][mkey]["brier"]:.6f}'})
    return buf.getvalue()


def report(cohort, run):
    s = cohort['summary']
    m = run['metrics']
    sl = run['full_fit_slopes']
    b05 = run['bootstrap_era_0.5_vs_pooled']
    b20 = run['bootstrap_era_2.0_vs_pooled']
    labels = {
        'pooled_v5': 'Pooled `v5` (single `beta` + command)',
        'era_sd_0.5': 'Era-varying `beta_era` (`delta_sd = 0.5` + command)',
        'era_sd_2.0': 'Era-varying `beta_era` (`delta_sd = 2.0` + command)',
        'force_only_era_0.5': 'Force only with era slopes (`delta_sd = 0.5`)',
        'force_only_pooled': 'Force only pooled (`v5` baseline)',
        'equal_odds': 'Equal odds (0.5)',
    }

    lines = [
        f'# Era-varying force-slope experiment ({s["engagements"]} Bodart v5 engagements, 28 decade folds)',
        '',
        f'Primary-verified pre-registered test of hierarchical era-specific force slopes '
        f'`(beta_0 + delta_era) * x` across all **{s["engagements"]}** `bodart-ratings-v5` engagements '
        f'(zero new downloads; all 52 reserved-final 1814–1815 entries excluded).',
        '',
        '## Full-cohort fitted force slopes (`beta`) by era',
        '',
        '| Era | Rows | Pooled `v5` `beta` | `era_sd = 0.5` effective `beta` | `era_sd = 2.0` effective `beta` |',
        '| --- | ---: | ---: | ---: | ---: |',
    ]
    for e in ERAS:
        lines.append(
            f'| `{e}` | {s["by_era"][e]} | {sl["pooled_v5"]:+.4f} | '
            f'{sl["era_sd_0.5"][e]:+.4f} | {sl["era_sd_2.0"][e]:+.4f} |'
        )
    lines += [
        '',
        '## Overall leave-one-decade-out evaluation (28 folds, 624 rows)',
        '',
        '| Model | Battle log loss | Battle Brier | Decade log loss | Decade Brier |',
        '| --- | ---: | ---: | ---: | ---: |',
    ]
    for mkey in MODELS:
        bw, dw = m['battle_weighted'][mkey], m['decade_weighted'][mkey]
        lines.append(
            f'| {labels[mkey]} | {bw["log_loss"]:.6f} | {bw["brier"]:.6f} | '
            f'{dw["log_loss"]:.6f} | {dw["brier"]:.6f} |'
        )
    lines += [
        '',
        '### Paired decade-cluster bootstrap (2,000 resamples; negative delta favors era-varying over pooled `v5`)',
        '',
        'Each Δ is the average over resamples, so it differs slightly from the gap between the held-out scores above.',
        '',
        '| Comparison | Battle log-loss Δ (95% CI) | Decade log-loss Δ (95% CI) | Battle Brier Δ (95% CI) |',
        '| --- | --- | --- | --- |',
        f'| `era_sd_0.5 − pooled_v5` | `{b05["battle_log_loss_delta"]["mean"]:+.6f}` ([`{b05["battle_log_loss_delta"]["ci95_low"]:+.6f}`, `{b05["battle_log_loss_delta"]["ci95_high"]:+.6f}`]) | `{b05["decade_log_loss_delta"]["mean"]:+.6f}` ([`{b05["decade_log_loss_delta"]["ci95_low"]:+.6f}`, `{b05["decade_log_loss_delta"]["ci95_high"]:+.6f}`]) | `{b05["battle_brier_delta"]["mean"]:+.6f}` ([`{b05["battle_brier_delta"]["ci95_low"]:+.6f}`, `{b05["battle_brier_delta"]["ci95_high"]:+.6f}`]) |',
        f'| `era_sd_2.0 − pooled_v5` | `{b20["battle_log_loss_delta"]["mean"]:+.6f}` ([`{b20["battle_log_loss_delta"]["ci95_low"]:+.6f}`, `{b20["battle_log_loss_delta"]["ci95_high"]:+.6f}`]) | `{b20["decade_log_loss_delta"]["mean"]:+.6f}` ([`{b20["decade_log_loss_delta"]["ci95_low"]:+.6f}`, `{b20["decade_log_loss_delta"]["ci95_high"]:+.6f}`]) | `{b20["battle_brier_delta"]["mean"]:+.6f}` ([`{b20["battle_brier_delta"]["ci95_low"]:+.6f}`, `{b20["battle_brier_delta"]["ci95_high"]:+.6f}`]) |',
        '',
        '## Held-out log loss by era',
        '',
        '| Era | Rows | Pooled `v5` | `era_sd = 0.5` | `era_sd = 2.0` | Force-only pooled |',
        '| --- | ---: | ---: | ---: | ---: | ---: |',
    ]
    for e in ERAS:
        be = m['by_era'][e]
        lines.append(
            f'| `{e}` | {s["by_era"][e]} | {be["pooled_v5"]["log_loss"]:.6f} | '
            f'{be["era_sd_0.5"]["log_loss"]:.6f} | {be["era_sd_2.0"]["log_loss"]:.6f} | '
            f'{be["force_only_pooled"]["log_loss"]:.6f} |'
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
        print('Era-slope cohort prepared:', cohort['summary'], '; no fit')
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
    print(f'Bodart era-slope v1: {cohort["summary"]["engagements"]} rows; saved run primary-verified.')


if __name__ == '__main__':
    main()
