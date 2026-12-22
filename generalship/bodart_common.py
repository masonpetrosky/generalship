"""Shared stdlib utilities for new Bodart experiments (forward-only; frozen modules stay untouched)."""

import argparse
import math
import random
from pathlib import Path

from .sources import digest, read_json, write_json


def non_code_bindings(mapping):
    """Strip .py code-file keys while preserving all data, design, and source SHA-256 bindings."""
    return {k: v for k, v in mapping.items() if not str(k).endswith('.py')}


def cohort_matches(recomputed, saved, approx=False):
    """Compare recomputed and saved cohorts ignoring .py code-file hashes in input_sha256."""
    left = dict(recomputed)
    right = dict(saved)
    if 'input_sha256' in left and 'input_sha256' in right:
        left['input_sha256'] = non_code_bindings(left['input_sha256'])
        right['input_sha256'] = non_code_bindings(right['input_sha256'])
    return approx_equal(left, right) if approx else left == right


def verify_input_bindings(root, run_hashes, expected_hashes, prefix='Bodart'):
    """Verify all non-.py input_sha256 bindings match expected hashes and current files on disk."""
    saved_nc = non_code_bindings(run_hashes)
    exp_nc = non_code_bindings(expected_hashes)
    require(saved_nc == exp_nc, 'input binding mismatch', prefix=prefix)
    for rel, sha in saved_nc.items():
        require(digest(root / rel) == sha, f'changed bound file: {rel}', prefix=prefix)


def require(ok, message, prefix='Bodart'):
    if not ok:
        raise ValueError(f'{prefix}: {message}')


def sigmoid(z):
    if z >= 0:
        ez = math.exp(-z)
        return 1.0 / (1.0 + ez)
    ez = math.exp(z)
    return ez / (1.0 + ez)


def softplus(z):
    return z + math.log1p(math.exp(-z)) if z >= 0 else math.log1p(math.exp(z))


def approx_equal(a, b, abs_tol=1e-12):
    """Recursive cross-platform equality for nested JSON-compatible structures."""
    if type(a) is not type(b):
        if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool) and not isinstance(b, bool):
            return math.isclose(float(a), float(b), rel_tol=0.0, abs_tol=abs_tol)
        return False
    if isinstance(a, float):
        return math.isclose(a, b, rel_tol=0.0, abs_tol=abs_tol)
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(approx_equal(a[k], b[k], abs_tol) for k in a)
    if isinstance(a, (list, tuple)):
        return len(a) == len(b) and all(approx_equal(x, y, abs_tol) for x, y in zip(a, b))
    return a == b


def fit_regularized_logistic(
    rows,
    *,
    include_nation=False,
    include_nation_era=False,
    include_command=False,
    era_key=None,
    eras=(),
    beta_sd=10.0,
    era_sd=0.5,
    nation_sd=1.0,
    nation_era_sd=0.5,
    theta_sd=1.0,
    start=None,
    tol=1e-8,
):
    """Unified L2-regularized logistic solver via Newton-CG.

    Linear predictor:
        eta = (beta + delta_era) * x
              + (gamma_na - gamma_nb)
              + (phi_nea - phi_neb)
              + (theta_a - theta_b)
    Any subset of era, nation, nation×era, and command terms may be enabled. `start` is an earlier
    fit to begin from (it changes speed, not the solution); the search stops once every gradient
    entry is below `tol`.
    """
    era_list = tuple(eras) if era_key else ()
    nations = sorted({r[s] for r in rows for s in ('nation_a', 'nation_b')}) if include_nation else []
    nation_eras = (
        sorted({r[s] for r in rows for s in ('nation_era_a', 'nation_era_b')})
        if include_nation_era
        else []
    )
    commanders = sorted({r[s] for r in rows for s in ('a', 'b')}) if include_command else []

    era_offset = 1
    nat_offset = era_offset + len(era_list)
    ne_offset = nat_offset + len(nations)
    cmd_offset = ne_offset + len(nation_eras)
    n_params = cmd_offset + len(commanders)

    era_idx = {e: era_offset + i for i, e in enumerate(era_list)}
    nat_idx = {k: nat_offset + i for i, k in enumerate(nations)}
    ne_idx = {k: ne_offset + i for i, k in enumerate(nation_eras)}
    cmd_idx = {k: cmd_offset + i for i, k in enumerate(commanders)}

    prec = (
        [1.0 / (beta_sd ** 2)]
        + [1.0 / (era_sd ** 2)] * len(era_list)
        + [1.0 / (nation_sd ** 2)] * len(nations)
        + [1.0 / (nation_era_sd ** 2)] * len(nation_eras)
        + [1.0 / (theta_sd ** 2)] * len(commanders)
    )

    obs = []
    for r in rows:
        obs.append((
            r['x'],
            r['y'],
            era_idx[r[era_key]] if era_key else None,
            nat_idx[r['nation_a']] if include_nation else None,
            nat_idx[r['nation_b']] if include_nation else None,
            ne_idx[r['nation_era_a']] if include_nation_era else None,
            ne_idx[r['nation_era_b']] if include_nation_era else None,
            cmd_idx[r['a']] if include_command else None,
            cmd_idx[r['b']] if include_command else None,
        ))

    def eval_obj_grad(coef):
        obj = 0.5 * math.fsum(p * c * c for p, c in zip(prec, coef))
        grad = [p * c for p, c in zip(prec, coef)]
        weights = []
        for x, y, ie, ina, inb, inea, ineb, ica, icb in obs:
            slope = coef[0] + (coef[ie] if ie is not None else 0.0)
            eta = slope * x
            if include_nation:
                eta += coef[ina] - coef[inb]
            if include_nation_era:
                eta += coef[inea] - coef[ineb]
            if include_command:
                eta += coef[ica] - coef[icb]
            obj += softplus(eta) - y * eta
            pr = sigmoid(eta)
            diff = pr - y
            w = pr * (1.0 - pr)
            weights.append(w)
            dx = diff * x
            grad[0] += dx
            if ie is not None:
                grad[ie] += dx
            if include_nation:
                grad[ina] += diff
                grad[inb] -= diff
            if include_nation_era:
                grad[inea] += diff
                grad[ineb] -= diff
            if include_command:
                grad[ica] += diff
                grad[icb] -= diff
        return obj, grad, weights

    coef = [0.0] * n_params
    if start:
        coef[0] = start['beta']
        for name, index in (('delta_era', era_idx), ('gamma', nat_idx), ('phi', ne_idx), ('theta', cmd_idx)):
            for k, i in index.items():
                coef[i] = start[name].get(k, 0.0)
    for _ in range(40):
        obj, grad, weights = eval_obj_grad(coef)
        steepest = max(abs(g) for g in grad)
        if steepest < tol:
            break
        diag = list(prec)
        for (x, _, ie, ina, inb, inea, ineb, ica, icb), w in zip(obs, weights):
            wx2 = w * x * x
            diag[0] += wx2
            if ie is not None:
                diag[ie] += wx2
            if include_nation and ina != inb:
                diag[ina] += w
                diag[inb] += w
            if include_nation_era and inea != ineb:
                diag[inea] += w
                diag[ineb] += w
            if include_command and ica != icb:
                diag[ica] += w
                diag[icb] += w

        def hvp(vec, weights=weights):
            out = [p * v for p, v in zip(prec, vec)]
            for (x, _, ie, ina, inb, inea, ineb, ica, icb), w in zip(obs, weights):
                d_eta = (vec[0] + (vec[ie] if ie is not None else 0.0)) * x
                if include_nation:
                    d_eta += vec[ina] - vec[inb]
                if include_nation_era:
                    d_eta += vec[inea] - vec[ineb]
                if include_command:
                    d_eta += vec[ica] - vec[icb]
                wd = w * d_eta
                wdx = wd * x
                out[0] += wdx
                if ie is not None:
                    out[ie] += wdx
                if include_nation:
                    out[ina] += wd
                    out[inb] -= wd
                if include_nation_era:
                    out[inea] += wd
                    out[ineb] -= wd
                if include_command:
                    out[ica] += wd
                    out[icb] -= wd
            return out

        from . import bodart_ratings as v1

        step = v1.cg(hvp, [-g for g in grad], diag, tol=1e-11 if tol <= 1e-8 else tol * 1e-3)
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
            # Close to the optimum the predicted decrease can be smaller than the objective's rounding
            # error, so the line search rejects a good step. If the fit is not yet within tolerance,
            # take the full step when it shrinks the gradient.
            cand = [c + s for c, s in zip(coef, step)]
            if steepest < 1e-6 or max(abs(g) for g in eval_obj_grad(cand)[1]) >= steepest:
                break
            coef = cand

    _, grad, _ = eval_obj_grad(coef)
    require(max(abs(g) for g in grad) < max(tol, 1e-6), 'Newton-CG failed to converge')
    return {
        'beta': coef[0],
        'era_key': era_key,
        'delta_era': {k: coef[i] for k, i in era_idx.items()},
        'gamma': {k: coef[i] for k, i in nat_idx.items()},
        'phi': {k: coef[i] for k, i in ne_idx.items()},
        'theta': {k: coef[i] for k, i in cmd_idx.items()},
    }


def predict_regularized_logistic(fit, row):
    slope = fit['beta']
    if fit['era_key'] and fit['delta_era']:
        slope += fit['delta_era'].get(row[fit['era_key']], 0.0)
    eta = slope * row['x']
    if fit['gamma']:
        eta += fit['gamma'].get(row['nation_a'], 0.0) - fit['gamma'].get(row['nation_b'], 0.0)
    if fit.get('phi'):
        eta += fit['phi'].get(row['nation_era_a'], 0.0) - fit['phi'].get(row['nation_era_b'], 0.0)
    if fit['theta']:
        eta += fit['theta'].get(row['a'], 0.0) - fit['theta'].get(row['b'], 0.0)
    return sigmoid(eta)


def score_binary_predictions(rows, probs, cluster_key='decade'):
    """Compute battle-weighted and equal-cluster-weighted log loss and Brier score."""
    n = len(rows)
    require(n > 0 and n == len(probs), 'rows and probs must be non-empty and aligned')
    b_ll = math.fsum(
        -(r['y'] * math.log(p) + (1 - r['y']) * math.log(1.0 - p))
        for r, p in zip(rows, probs)
    ) / n
    b_br = math.fsum((r['y'] - p) ** 2 for r, p in zip(rows, probs)) / n
    by_cluster = {}
    for r, p in zip(rows, probs):
        by_cluster.setdefault(r[cluster_key], []).append((r['y'], p))
    c_lls, c_brs = [], []
    for key in sorted(by_cluster):
        items = by_cluster[key]
        c_lls.append(math.fsum(
            -(y * math.log(p) + (1 - y) * math.log(1.0 - p)) for y, p in items
        ) / len(items))
        c_brs.append(math.fsum((y - p) ** 2 for y, p in items) / len(items))
    return {
        'battle_log_loss': b_ll,
        'battle_brier': b_br,
        f'{cluster_key}_log_loss': math.fsum(c_lls) / len(c_lls),
        f'{cluster_key}_brier': math.fsum(c_brs) / len(c_brs),
    }


def bootstrap_cluster_diff(rows, probs_new, probs_ref, cluster_key='decade', reps=2000, seed=20261206):
    """Paired cluster bootstrap over `cluster_key` groups: delta = new - ref (negative favors new)."""
    by_cluster = {}
    for r, pn, pr in zip(rows, probs_new, probs_ref):
        ll_d = (
            -(r['y'] * math.log(pn) + (1 - r['y']) * math.log(1.0 - pn))
            - (-(r['y'] * math.log(pr) + (1 - r['y']) * math.log(1.0 - pr)))
        )
        br_d = (r['y'] - pn) ** 2 - (r['y'] - pr) ** 2
        by_cluster.setdefault(r[cluster_key], []).append((ll_d, br_d))
    keys = sorted(by_cluster)
    k = len(keys)
    stats = [
        (len(by_cluster[c]), math.fsum(x[0] for x in by_cluster[c]), math.fsum(x[1] for x in by_cluster[c]))
        for c in keys
    ]
    rng = random.Random(seed)
    b_ll, c_ll, b_br, c_br = [], [], [], []
    for _ in range(reps):
        picks = [stats[rng.randrange(k)] for _ in range(k)]
        tot_n = sum(p[0] for p in picks)
        b_ll.append(math.fsum(p[1] for p in picks) / tot_n)
        b_br.append(math.fsum(p[2] for p in picks) / tot_n)
        c_ll.append(math.fsum(p[1] / p[0] for p in picks) / k)
        c_br.append(math.fsum(p[2] / p[0] for p in picks) / k)

    def summarize(vals):
        s = sorted(vals)
        return {
            'mean': math.fsum(s) / reps,
            'ci95_low': s[int(0.025 * reps)],
            'ci95_high': s[int(0.975 * reps)],
            'p_improved': sum(1 for v in s if v < 0) / reps,
        }

    return {
        'battle_log_loss_delta': summarize(b_ll),
        f'{cluster_key}_log_loss_delta': summarize(c_ll),
        'battle_brier_delta': summarize(b_br),
        f'{cluster_key}_brier_delta': summarize(c_br),
    }


def run_experiment_cli(
    description,
    *,
    prepare_fn,
    run_fn,
    render_md_fn,
    render_csv_fn,
    verify_fn,
    cohort_path,
    run_path,
    report_path,
    csv_path,
    complete_fn=None,
    argv=None,
):
    """Standard --prepare / --run / --write / verify CLI harness for new experiments.

    `complete_fn(root, run)`, if given, returns the run with what the report shows beside it; the saved run stays as it is.
    """
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument('--root', default='.', help='Repository root')
    action = parser.add_mutually_exclusive_group()
    action.add_argument('--prepare', action='store_true', help='Write prepared cohort JSON')
    action.add_argument('--run', action='store_true', help='Run experiment and write artifacts')
    action.add_argument('--write', action='store_true', help='Verify saved JSON and rewrite report/CSV')
    args = parser.parse_args(argv)
    root = Path(args.root)

    def write_report(run):
        (root / report_path).write_text(render_md_fn(complete_fn(root, run) if complete_fn else run), encoding='utf-8')
        (root / csv_path).write_text(render_csv_fn(run), encoding='utf-8')

    if args.prepare:
        cohort = prepare_fn(root)
        write_json(root / cohort_path, cohort)
        print(f'Prepared {cohort_path}.')
        return cohort

    if args.run:
        run = run_fn(root)
        write_json(root / run_path, run)
        write_report(run)
        print(f'Ran {run_path}, wrote {report_path} and {csv_path}.')
        return run

    if args.write:
        run = read_json(root / run_path)
        write_report(run)
        verify_fn(root)
        print(f'Wrote and verified {report_path} and {csv_path}.')
        return run

    verify_fn(root)
    print(f'Verified {run_path}, {report_path}, and {csv_path}.')
    return None
