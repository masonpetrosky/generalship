"""Nation / army confounding experiment across Bodart v5 engagements (leave-one-decade-out CV)."""

import argparse
import csv
import io
import math
import random
import re
import subprocess
from collections import Counter
from pathlib import Path

from . import bodart_ratings as v1
from . import bodart_ratings_v5 as v5
from . import bodart_tyw as tyw
from .bodart_common import non_code_bindings
from .sources import digest, read_json, write_json

COHORT = 'data/bodart/nation-confounding-v1/cohort.json'
DESIGN = 'docs/bodart-nation-confounding-v1.md'
CODE = 'generalship/bodart_nation_confounding.py'
TESTS = 'tests/test_bodart_nation_confounding.py'
RUN = 'artifacts/bodart-nation-confounding-v1.json'
REPORT = 'artifacts/bodart-nation-confounding-v1.md'
CSV_OUT = 'artifacts/bodart-nation-confounding-v1.csv'

FRAME_PATH = 'data/napoleonic/frame-v1.json'
BULK_CSV_PATH = 'artifacts/bodart-bulk-v1.csv'

MODELS = (
    'force_only',
    'force_plus_nation',
    'force_plus_command',
    'force_plus_nation_plus_command',
    'joint_nation_sd_0.5',
    'equal_odds',
)
BOOT_REPS = 2000
BOOT_SEED = 20261206

FRAME_MAP = {
    'FR': 'france',
    'AT': 'austria_imperial',
    'HRE': 'austria_imperial',
    'CRO': 'austria_imperial',
    'RU': 'russia',
    'ES': 'spain',
    'GB': 'britain',
    'PR': 'prussia_germany',
    'BAV': 'bavaria',
    'SAX': 'saxony',
    'HAN': 'hanover',
    'WUR': 'wurttemberg',
    'HES': 'hesse',
    'RHB': 'rhine_confederation',
    'NL': 'netherlands',
    'PT': 'portugal',
    'PL': 'poland',
    'OT': 'ottoman',
    'SE': 'sweden',
    'DK': 'denmark',
    'SA': 'italy_sardinia',
    'IT': 'italy_sardinia',
    'NA': 'naples',
    'PAP': 'papal_states',
    'VEN': 'france_vendee',
    'US': 'usa_union',
    'EGY': 'egypt_mamluk',
    'IRL': 'ireland_insurgents',
    'TYR': 'tyrol_insurgents',
    'INS': 'insurgents_other',
    'ALLIES': 'allied_coalition',
}

BULK_PATTERNS = (
    ('france_fronde', r'frondeurs?'),
    ('france_vendee', r'vend[ée]e'),
    ('france', r'(?:fr|pr)[a&]n[zs8b&ag][oöae][szbe]|franz[öo]s|franco'),
    ('austria_imperial', r'[öo]sterr|kais[eo]rl|kaiser-?\s*lich|hab[sz]b|reichstr|reichsarmee|a[un]stro'),
    ('prussia_germany', r'pre[uno][ßsfl][eo]?n?|d[eu]ntsch|deutsch|brandenb|norddeutsch'),
    ('russia', r'\b(?:[rb][auo][se]sen|r[auo]ssisch|moskow)'),
    ('spain', r'[s8]panier|[s8]panisch'),
    ('britain', r'engl[äai]nd|eng-?\s*l[äai]nd|brit[ei]|gro[ßs]brit|anglo'),
    ('england_parliament', r'parlament'),
    ('scotland', r'schott'),
    ('sweden', r'[s8]chwed'),
    ('netherlands', r'holl[äau]nd|niederl[äa]nd|generalstaaten'),
    ('ottoman', r't[üuf]l?rk|osman'),
    ('poland', r'pol(?:en|nisch)'),
    ('saxony', r'sachs'),
    ('bavaria', r'bay[eo]r'),
    ('hanover', r'hannover'),
    ('hesse', r'hessen'),
    ('denmark', r'd[äa]n(?:en|isch)'),
    ('portugal', r'portug'),
    ('italy_sardinia', r's[as]rdin|italien|piemont|savoy'),
    ('italy_garibaldi', r'garibald'),
    ('naples', r'neap'),
    ('papal_states', r'p[äa]pst'),
    ('venice', r'venez|vened'),
    ('egypt_mamluk', r'[äa]gypt'),
    ('usa_union', r'[uü]niert|liniert|u\s*liiert|nordstaat|amerikan|union'),
    ('usa_confederate', r'[ke]on[\s-]*f[öo]d|s[üu]dstaat'),
    ('boer', r'b[uan]ern'),
    ('mexico', r'mexik'),
    ('japan', r'japan'),
    ('china', r'chines'),
    ('bohemia_insurgents', r'b[öo]hm'),
    ('hungary_insurgents', r'ungar|cng-?ar'),
    ('belgium', r'belg'),
    ('switzerland', r'schweiz'),
    ('greece', r'griech'),
    ('serbia', r'serb'),
    ('bulgaria', r'bulg'),
    ('romania', r'rum[äa]n'),
)


def require(ok, message):
    if not ok:
        raise ValueError('Bodart nation confounding: ' + message)


def parse_bulk_nation(text):
    """Extract earliest-occurring normalized belligerent code from a Bodart side string."""
    if not text:
        return None
    for chunk in (text.split('(')[0].lower(), text.lower()):
        best = None
        for code, pat in BULK_PATTERNS:
            m = re.search(pat, chunk)
            if m and (best is None or m.start() < best[0]):
                best = (m.start(), code)
        if best is not None:
            return best[1]
    return None


def extract_frame_nation(nation_list, fallback_text):
    """Map hand-checked frame-v1 nation list to normalized primary belligerent."""
    specific = [code for code in nation_list if code != 'ALLIES']
    if specific:
        code = specific[0]
        if code in FRAME_MAP:
            return FRAME_MAP[code], len(specific) > 1, 'napoleonic-frame-v1'
    if nation_list == ['ALLIES']:
        return 'allied_coalition', True, 'napoleonic-frame-v1'
    parsed = parse_bulk_nation(fallback_text)
    if parsed is not None:
        return parsed, False, 'bodart-bulk-v1'
    return None, False, None


def _sigmoid(z):
    if z >= 0:
        ez = math.exp(-z)
        return 1.0 / (1.0 + ez)
    ez = math.exp(z)
    return ez / (1.0 + ez)


def _softplus(z):
    return z + math.log1p(math.exp(-z)) if z >= 0 else math.log1p(math.exp(z))


def fit_joint_logistic(
    rows,
    include_nation=False,
    include_command=False,
    beta_sd=10.0,
    nation_sd=1.0,
    theta_sd=1.0,
):
    """Fit logistic model eta = beta * x + (gamma_na - gamma_nb) + (theta_a - theta_b)."""
    nations = sorted({r[s] for r in rows for s in ('nation_a', 'nation_b')}) if include_nation else []
    commanders = sorted({r[s] for r in rows for s in ('a', 'b')}) if include_command else []
    nat_offset = 1
    cmd_offset = nat_offset + len(nations)
    nat_idx = {k: nat_offset + i for i, k in enumerate(nations)}
    cmd_idx = {k: cmd_offset + i for i, k in enumerate(commanders)}
    n_params = cmd_offset + len(commanders)
    prec = (
        [1.0 / (beta_sd ** 2)]
        + [1.0 / (nation_sd ** 2)] * len(nations)
        + [1.0 / (theta_sd ** 2)] * len(commanders)
    )

    obs = []
    for r in rows:
        obs.append((
            r['x'],
            r['y'],
            nat_idx[r['nation_a']] if include_nation else None,
            nat_idx[r['nation_b']] if include_nation else None,
            cmd_idx[r['a']] if include_command else None,
            cmd_idx[r['b']] if include_command else None,
        ))

    def eval_obj_grad(coef):
        obj = 0.5 * math.fsum(p * c * c for p, c in zip(prec, coef))
        grad = [p * c for p, c in zip(prec, coef)]
        weights = []
        for x, y, ina, inb, ica, icb in obs:
            eta = coef[0] * x
            if include_nation:
                eta += coef[ina] - coef[inb]
            if include_command:
                eta += coef[ica] - coef[icb]
            obj += _softplus(eta) - y * eta
            pr = _sigmoid(eta)
            diff = pr - y
            w = pr * (1.0 - pr)
            weights.append(w)
            grad[0] += diff * x
            if include_nation:
                grad[ina] += diff
                grad[inb] -= diff
            if include_command:
                grad[ica] += diff
                grad[icb] -= diff
        return obj, grad, weights

    coef = [0.0] * n_params
    for _ in range(40):
        obj, grad, weights = eval_obj_grad(coef)
        if max(abs(g) for g in grad) < 1e-8:
            break
        diag = list(prec)
        for (x, _, ina, inb, ica, icb), w in zip(obs, weights):
            diag[0] += w * x * x
            if include_nation:
                if ina == inb:
                    pass
                else:
                    diag[ina] += w
                    diag[inb] += w
            if include_command:
                diag[ica] += w
                diag[icb] += w

        def hvp(vec, weights=weights):
            out = [p * v for p, v in zip(prec, vec)]
            for (x, _, ina, inb, ica, icb), w in zip(obs, weights):
                d_eta = vec[0] * x
                if include_nation:
                    d_eta += vec[ina] - vec[inb]
                if include_command:
                    d_eta += vec[ica] - vec[icb]
                wd = w * d_eta
                out[0] += wd * x
                if include_nation:
                    out[ina] += wd
                    out[inb] -= wd
                if include_command:
                    out[ica] += wd
                    out[icb] -= wd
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

    _, grad, _ = eval_obj_grad(coef)
    require(max(abs(g) for g in grad) < 1e-6, 'Newton-CG failed to converge')
    return {
        'beta': coef[0],
        'gamma': {k: coef[i] for k, i in nat_idx.items()},
        'theta': {k: coef[i] for k, i in cmd_idx.items()},
    }


def predict_joint(fit, row):
    eta = fit['beta'] * row['x']
    if fit['gamma']:
        eta += fit['gamma'].get(row['nation_a'], 0.0) - fit['gamma'].get(row['nation_b'], 0.0)
    if fit['theta']:
        eta += fit['theta'].get(row['a'], 0.0) - fit['theta'].get(row['b'], 0.0)
    return _sigmoid(eta)


def score_predictions(rows, probs):
    n = len(rows)
    b_ll = math.fsum(
        -(r['y'] * math.log(p) + (1 - r['y']) * math.log(1.0 - p))
        for r, p in zip(rows, probs)
    ) / n
    b_br = math.fsum((r['y'] - p) ** 2 for r, p in zip(rows, probs)) / n
    by_dec = {}
    for r, p in zip(rows, probs):
        by_dec.setdefault(r['decade'], []).append((r['y'], p))
    dec_lls, dec_brs = [], []
    for dec in sorted(by_dec):
        items = by_dec[dec]
        dec_lls.append(math.fsum(
            -(y * math.log(p) + (1 - y) * math.log(1.0 - p)) for y, p in items
        ) / len(items))
        dec_brs.append(math.fsum((y - p) ** 2 for y, p in items) / len(items))
    return {
        'battle_log_loss': b_ll,
        'battle_brier': b_br,
        'decade_log_loss': math.fsum(dec_lls) / len(dec_lls),
        'decade_brier': math.fsum(dec_brs) / len(dec_brs),
    }


def bootstrap_decade_diff(rows, probs_new, probs_ref, reps=BOOT_REPS, seed=BOOT_SEED):
    """Paired cluster bootstrap over calendar decades: returns delta = new - ref."""
    by_dec = {}
    for r, pn, pr in zip(rows, probs_new, probs_ref):
        ll_d = (
            -(r['y'] * math.log(pn) + (1 - r['y']) * math.log(1.0 - pn))
            - (-(r['y'] * math.log(pr) + (1 - r['y']) * math.log(1.0 - pr)))
        )
        br_d = (r['y'] - pn) ** 2 - (r['y'] - pr) ** 2
        by_dec.setdefault(r['decade'], []).append((ll_d, br_d))
    decs = sorted(by_dec)
    k = len(decs)
    dec_stats = [
        (len(by_dec[d]), math.fsum(x[0] for x in by_dec[d]), math.fsum(x[1] for x in by_dec[d]))
        for d in decs
    ]
    rng = random.Random(seed)
    b_ll, d_ll, b_br, d_br = [], [], [], []
    for _ in range(reps):
        picks = [dec_stats[rng.randrange(k)] for _ in range(k)]
        tot_n = sum(p[0] for p in picks)
        b_ll.append(math.fsum(p[1] for p in picks) / tot_n)
        b_br.append(math.fsum(p[2] for p in picks) / tot_n)
        d_ll.append(math.fsum(p[1] / p[0] for p in picks) / k)
        d_br.append(math.fsum(p[2] / p[0] for p in picks) / k)

    def ci(vals):
        s = sorted(vals)
        lo = s[int(0.025 * reps)]
        hi = s[int(0.975 * reps)]
        return {
            'mean': math.fsum(s) / reps,
            'ci95_low': lo,
            'ci95_high': hi,
            'p_improved': sum(1 for v in s if v < 0) / reps,
        }

    return {
        'battle_log_loss_delta': ci(b_ll),
        'decade_log_loss_delta': ci(d_ll),
        'battle_brier_delta': ci(b_br),
        'decade_brier_delta': ci(d_br),
    }


def prepare_cohort(root):
    root = Path(root)
    parent = read_json(root / v5.COHORT)
    frame = read_json(root / FRAME_PATH)
    frame_by_id = {e['id']: e for e in frame['entries']}

    bulk_by_id = {}
    with (root / BULK_CSV_PATH).open(newline='', encoding='utf-8') as handle:
        for row in csv.DictReader(handle):
            bulk_by_id[row['id']] = row

    rows = []
    excluded = []
    origin_counts = Counter()
    nation_counts = Counter()
    coalition_sides = 0

    for r in parent['rows']:
        eid = r['id']
        require(eid in bulk_by_id, f'Missing {eid} in {BULK_CSV_PATH}')
        br = bulk_by_id[eid]
        if eid in frame_by_id:
            fe = frame_by_id[eid]
            wn, w_coal, w_src = extract_frame_nation(fe.get('winner_nations', []), br['winner_text'])
            ln, l_coal, l_src = extract_frame_nation(fe.get('loser_nations', []), br['loser_text'])
        else:
            wn, w_coal, w_src = parse_bulk_nation(br['winner_text']), False, 'bodart-bulk-v1'
            ln, l_coal, l_src = parse_bulk_nation(br['loser_text']), False, 'bodart-bulk-v1'

        if wn is None or ln is None:
            excluded.append({
                'id': eid,
                'year': r['year'],
                'decade': r['decade'],
                'place': r['place'],
                'winner_text': br['winner_text'],
                'loser_text': br['loser_text'],
                'winner_nation': wn,
                'loser_nation': ln,
            })
            continue

        if r['y'] == 1:
            nation_a, nation_b = wn, ln
            coal_a, coal_b = w_coal, l_coal
            src_a, src_b = w_src, l_src
        else:
            nation_a, nation_b = ln, wn
            coal_a, coal_b = l_coal, w_coal
            src_a, src_b = l_src, w_src

        origin_counts[src_a] += 1
        origin_counts[src_b] += 1
        nation_counts[nation_a] += 1
        nation_counts[nation_b] += 1
        coalition_sides += int(coal_a) + int(coal_b)

        rows.append({
            'id': eid,
            'year': r['year'],
            'decade': r['decade'],
            'place': r['place'],
            'a': r['a'],
            'b': r['b'],
            'x': r['x'],
            'y': r['y'],
            'nation_a': nation_a,
            'nation_b': nation_b,
            'coalition_a': coal_a,
            'coalition_b': coal_b,
            'nation_source_a': src_a,
            'nation_source_b': src_b,
            'personnel_checked': r['personnel_checked'],
        })

    decades = sorted({r['decade'] for r in rows})
    return {
        'kind': 'bodart-nation-confounding-cohort',
        'version': 1,
        'parent_v5_rows': len(parent['rows']),
        'mapped_rows': len(rows),
        'excluded_rows': len(excluded),
        'coverage_rate': len(rows) / len(parent['rows']),
        'unique_nations': len(nation_counts),
        'unique_commanders': len({r[s] for r in rows for s in ('a', 'b')}),
        'decades': decades,
        'coalition_sides': coalition_sides,
        'side_source_counts': dict(sorted(origin_counts.items())),
        'nation_counts': dict(sorted(nation_counts.items(), key=lambda kv: (-kv[1], kv[0]))),
        'input_sha256': {
            v5.COHORT: digest(root / v5.COHORT),
            FRAME_PATH: digest(root / FRAME_PATH),
            BULK_CSV_PATH: digest(root / BULK_CSV_PATH),
        },
        'excluded': excluded,
        'rows': rows,
    }


def run_experiment(root):
    root = Path(root)
    cohort = read_json(root / COHORT)
    rows = cohort['rows']
    decades = sorted({r['decade'] for r in rows})

    preds = {m: [] for m in MODELS}
    fold_rows = []
    for dec in decades:
        train = [r for r in rows if r['decade'] != dec]
        test = [r for r in rows if r['decade'] == dec]
        fits = {
            'force_only': fit_joint_logistic(train, include_nation=False, include_command=False),
            'force_plus_nation': fit_joint_logistic(train, include_nation=True, include_command=False, nation_sd=1.0),
            'force_plus_command': fit_joint_logistic(train, include_nation=False, include_command=True, theta_sd=1.0),
            'force_plus_nation_plus_command': fit_joint_logistic(
                train, include_nation=True, include_command=True, nation_sd=1.0, theta_sd=1.0
            ),
            'joint_nation_sd_0.5': fit_joint_logistic(
                train, include_nation=True, include_command=True, nation_sd=0.5, theta_sd=1.0
            ),
        }
        for r in test:
            fold_rows.append(r)
            for m, fit in fits.items():
                preds[m].append(predict_joint(fit, r))
            preds['equal_odds'].append(0.5)

    metrics = {m: score_predictions(fold_rows, preds[m]) for m in MODELS}
    bootstraps = {
        'joint_minus_command': bootstrap_decade_diff(
            fold_rows, preds['force_plus_nation_plus_command'], preds['force_plus_command']
        ),
        'joint_minus_nation': bootstrap_decade_diff(
            fold_rows, preds['force_plus_nation_plus_command'], preds['force_plus_nation']
        ),
        'nation_minus_force': bootstrap_decade_diff(
            fold_rows, preds['force_plus_nation'], preds['force_only']
        ),
        'command_minus_nation': bootstrap_decade_diff(
            fold_rows, preds['force_plus_command'], preds['force_plus_nation']
        ),
        'joint_0.5_minus_command': bootstrap_decade_diff(
            fold_rows, preds['joint_nation_sd_0.5'], preds['force_plus_command']
        ),
    }

    # Full-sample fits for nation effects and commander shrinkage analysis
    full_cmd = fit_joint_logistic(rows, include_nation=False, include_command=True, theta_sd=1.0)
    full_nat = fit_joint_logistic(rows, include_nation=True, include_command=False, nation_sd=1.0)
    full_joint = fit_joint_logistic(rows, include_nation=True, include_command=True, nation_sd=1.0, theta_sd=1.0)
    full_joint_05 = fit_joint_logistic(rows, include_nation=True, include_command=True, nation_sd=0.5, theta_sd=1.0)

    # Per-nation stats
    nat_apps = Counter()
    nat_wins = Counter()
    for r in rows:
        nat_apps[r['nation_a']] += 1
        nat_apps[r['nation_b']] += 1
        if r['y'] == 1:
            nat_wins[r['nation_a']] += 1
        else:
            nat_wins[r['nation_b']] += 1

    nation_table = []
    for nat in sorted(nat_apps, key=lambda n: (-full_joint['gamma'].get(n, 0.0), n)):
        n = nat_apps[nat]
        nation_table.append({
            'nation': nat,
            'engagements': n,
            'wins': nat_wins[nat],
            'win_rate': nat_wins[nat] / n,
            'gamma_nation_only': full_nat['gamma'].get(nat, 0.0),
            'gamma_joint': full_joint['gamma'].get(nat, 0.0),
            'gamma_joint_0.5': full_joint_05['gamma'].get(nat, 0.0),
        })

    # Per-commander shrinkage table
    cmd_apps = Counter()
    cmd_wins = Counter()
    cmd_nations = {}
    for r in rows:
        cmd_apps[r['a']] += 1
        cmd_apps[r['b']] += 1
        cmd_nations.setdefault(r['a'], Counter())[r['nation_a']] += 1
        cmd_nations.setdefault(r['b'], Counter())[r['nation_b']] += 1
        if r['y'] == 1:
            cmd_wins[r['a']] += 1
        else:
            cmd_wins[r['b']] += 1

    commander_table = []
    for cmd in sorted(cmd_apps, key=lambda c: (-full_cmd['theta'].get(c, 0.0), c)):
        n = cmd_apps[cmd]
        primary_nat = cmd_nations[cmd].most_common(1)[0][0]
        t_cmd = full_cmd['theta'][cmd]
        t_j = full_joint['theta'][cmd]
        t_j05 = full_joint_05['theta'][cmd]
        commander_table.append({
            'commander': cmd,
            'primary_nation': primary_nat,
            'engagements': n,
            'wins': cmd_wins[cmd],
            'theta_command_only': t_cmd,
            'theta_joint': t_j,
            'theta_joint_0.5': t_j05,
            'delta_joint': t_j - t_cmd,
            'primary_nation_gamma_joint': full_joint['gamma'].get(primary_nat, 0.0),
        })

    # RMS / variance retention for commanders with >= 3 engagements
    multi_cmds = [c for c in commander_table if c['engagements'] >= 3]
    rms_cmd = math.sqrt(math.fsum(c['theta_command_only'] ** 2 for c in multi_cmds) / len(multi_cmds))
    rms_joint = math.sqrt(math.fsum(c['theta_joint'] ** 2 for c in multi_cmds) / len(multi_cmds))
    rms_joint_05 = math.sqrt(math.fsum(c['theta_joint_0.5'] ** 2 for c in multi_cmds) / len(multi_cmds))
    # Pearson correlation between theta_command_only and theta_joint across >=3 engagement commanders
    mx = math.fsum(c['theta_command_only'] for c in multi_cmds) / len(multi_cmds)
    my = math.fsum(c['theta_joint'] for c in multi_cmds) / len(multi_cmds)
    cov = math.fsum((c['theta_command_only'] - mx) * (c['theta_joint'] - my) for c in multi_cmds)
    vx = math.fsum((c['theta_command_only'] - mx) ** 2 for c in multi_cmds)
    vy = math.fsum((c['theta_joint'] - my) ** 2 for c in multi_cmds)
    corr_cmd_joint = cov / math.sqrt(vx * vy) if vx > 0 and vy > 0 else 0.0

    # Per-battle CSV rows
    battle_rows = []
    for i, r in enumerate(fold_rows):
        battle_rows.append({
            'id': r['id'],
            'year': r['year'],
            'decade': r['decade'],
            'place': r['place'],
            'a': r['a'],
            'b': r['b'],
            'nation_a': r['nation_a'],
            'nation_b': r['nation_b'],
            'x': r['x'],
            'y': r['y'],
            'p_force_only': preds['force_only'][i],
            'p_force_plus_nation': preds['force_plus_nation'][i],
            'p_force_plus_command': preds['force_plus_command'][i],
            'p_force_plus_nation_plus_command': preds['force_plus_nation_plus_command'][i],
            'p_joint_nation_sd_0.5': preds['joint_nation_sd_0.5'][i],
        })

    git_rev = subprocess.check_output(
        ['git', 'rev-parse', 'HEAD'], cwd=root, text=True
    ).strip()

    return {
        'kind': 'bodart-nation-confounding-run',
        'version': 1,
        'git_rev': git_rev,
        'input_sha256': {
            COHORT: digest(root / COHORT),
            DESIGN: digest(root / DESIGN),
            CODE: digest(root / CODE),
            TESTS: digest(root / TESTS),
        },
        'rows': len(rows),
        'parent_v5_rows': cohort['parent_v5_rows'],
        'excluded_rows': cohort['excluded_rows'],
        'coverage_rate': cohort['coverage_rate'],
        'decades': len(decades),
        'unique_nations': cohort['unique_nations'],
        'unique_commanders': cohort['unique_commanders'],
        'bootstrap_reps': BOOT_REPS,
        'bootstrap_seed': BOOT_SEED,
        'metrics': metrics,
        'bootstraps': bootstraps,
        'full_sample_betas': {
            'force_plus_command': full_cmd['beta'],
            'force_plus_nation': full_nat['beta'],
            'force_plus_nation_plus_command': full_joint['beta'],
            'joint_nation_sd_0.5': full_joint_05['beta'],
        },
        'shrinkage_summary': {
            'commanders_ge3': len(multi_cmds),
            'rms_theta_command_only': rms_cmd,
            'rms_theta_joint': rms_joint,
            'rms_theta_joint_0.5': rms_joint_05,
            'rms_retention_joint': rms_joint / rms_cmd if rms_cmd > 0 else 0.0,
            'rms_retention_joint_0.5': rms_joint_05 / rms_cmd if rms_cmd > 0 else 0.0,
            'pearson_r_cmd_vs_joint': corr_cmd_joint,
        },
        'nation_table': nation_table,
        'commander_table': commander_table,
        'battle_rows': battle_rows,
    }


def render_csv(run):
    buf = io.StringIO()
    fields = [
        'id', 'year', 'decade', 'place', 'a', 'b', 'nation_a', 'nation_b', 'x', 'y',
        'p_force_only', 'p_force_plus_nation', 'p_force_plus_command',
        'p_force_plus_nation_plus_command', 'p_joint_nation_sd_0.5',
    ]
    w = csv.DictWriter(buf, fieldnames=fields, lineterminator='\n')
    w.writeheader()
    for row in run['battle_rows']:
        w.writerow(row)
    return buf.getvalue()


def render_report(run):
    m = run['metrics']
    b = run['bootstraps']
    ss = run['shrinkage_summary']
    lines = [
        '# Bodart Nation / Army Confounding Experiment (`bodart-nation-confounding-v1`)',
        '',
        'Primary-verified diagnostic experiment testing how much of estimated commander skill (`theta_cmd`) '
        'in `bodart-ratings-v5` is attributable to army/state quality (`gamma_nation`), and whether adding '
        'nation effects improves leave-one-decade-out predictive accuracy.',
        '',
        '## Coverage & Setup',
        '',
        f"- Parent cohort: `bodart-ratings-v5` (`{run['parent_v5_rows']}` engagements)",
        f"- Mapped on both sides: **`{run['rows']} / {run['parent_v5_rows']}`** (`{run['coverage_rate']*100:.1f}%`; "
        f"`{run['excluded_rows']}` unmapped rows explicitly excluded, zero invented labels)",
        f"- Calendar-decade folds: `{run['decades']}`; unique nations/belligerents: `{run['unique_nations']}`; "
        f"unique commanders: `{run['unique_commanders']}`",
        f"- Paired decade-cluster bootstrap: `{run['bootstrap_reps']}` resamples (seed `{run['bootstrap_seed']}`)",
        '',
        '## Held-Out Leave-One-Decade-Out Performance',
        '',
        '| Model | Battle log loss | Decade log loss | Battle Brier | Decade Brier |',
        '|---|---:|---:|---:|---:|',
    ]
    labels = {
        'force_only': 'Force only (`beta * x`)',
        'force_plus_nation': 'Force + nation (`gamma_sd = 1.0`)',
        'force_plus_command': 'Force + command (`v5` baseline, `theta_sd = 1.0`)',
        'force_plus_nation_plus_command': 'Force + nation + command (`gamma_sd = 1.0, theta_sd = 1.0`)',
        'joint_nation_sd_0.5': 'Force + nation + command (`gamma_sd = 0.5, theta_sd = 1.0`)',
        'equal_odds': 'Equal odds (`p = 0.5`)',
    }
    for key in MODELS:
        r = m[key]
        lines.append(
            f"| {labels[key]} | `{r['battle_log_loss']:.6f}` | `{r['decade_log_loss']:.6f}` "
            f"| `{r['battle_brier']:.6f}` | `{r['decade_brier']:.6f}` |"
        )

    lines.extend([
        '',
        '## Paired Decade-Cluster Bootstrap Contrasts (Δ < 0 favors first model)',
        '',
        'Each Δ is the average over resamples, so it differs slightly from the gap between the held-out scores above.',
        '',
        '| Contrast | Battle Δ log loss [95% CI] | Decade Δ log loss [95% CI] | P(Decade Δ < 0) |',
        '|---|---|---|---:|',
    ])
    contrast_labels = (
        ('joint_minus_command', 'Joint (`nat+cmd`) − Command only'),
        ('joint_minus_nation', 'Joint (`nat+cmd`) − Nation only'),
        ('nation_minus_force', 'Nation only − Force only'),
        ('command_minus_nation', 'Command only − Nation only'),
        ('joint_0.5_minus_command', 'Joint (`nat_sd=0.5`) − Command only'),
    )
    for key, label in contrast_labels:
        bl = b[key]['battle_log_loss_delta']
        dl = b[key]['decade_log_loss_delta']
        lines.append(
            f"| {label} | `{bl['mean']:+.5f}` [`{bl['ci95_low']:+.5f}`, `{bl['ci95_high']:+.5f}`] "
            f"| `{dl['mean']:+.5f}` [`{dl['ci95_low']:+.5f}`, `{dl['ci95_high']:+.5f}`] "
            f"| `{dl['p_improved']*100:.1f}%` |"
        )

    lines.extend([
        '',
        '## Commander Skill Shrinkage Summary (Commanders with >= 3 Engagements)',
        '',
        f"- Commanders with >= 3 engagements: `{ss['commanders_ge3']}`",
        f"- RMS `theta_cmd` (command-only): `{ss['rms_theta_command_only']:.4f}`",
        f"- RMS `theta_joint` (`gamma_sd = 1.0`): `{ss['rms_theta_joint']:.4f}` "
        f"(retention `{ss['rms_retention_joint']*100:.1f}%`)",
        f"- RMS `theta_joint` (`gamma_sd = 0.5`): `{ss['rms_theta_joint_0.5']:.4f}` "
        f"(retention `{ss['rms_retention_joint_0.5']*100:.1f}%`)",
        f"- Pearson `r(theta_command_only, theta_joint)`: `{ss['pearson_r_cmd_vs_joint']:.4f}`",
        '',
        '## Top 20 Commanders: Before vs After Controlling for Nation',
        '',
        '| Commander | Primary nation | N | W | `theta` (cmd only) | `theta` (joint) | Δ `theta` | `gamma` (nation) |',
        '|---|---|---:|---:|---:|---:|---:|---:|',
    ])
    top_cmds = [c for c in run['commander_table'] if c['engagements'] >= 4][:20]
    for c in top_cmds:
        lines.append(
            f"| {c['commander']} | `{c['primary_nation']}` | {c['engagements']} | {c['wins']} "
            f"| `{c['theta_command_only']:+.3f}` | `{c['theta_joint']:+.3f}` "
            f"| `{c['delta_joint']:+.3f}` | `{c['primary_nation_gamma_joint']:+.3f}` |"
        )

    lines.extend([
        '',
        '## Nation / Belligerent Effects (Nations with >= 5 Engagements)',
        '',
        '| Nation / Belligerent | N | W | Win rate | `gamma` (nation only) | `gamma` (joint) | `gamma` (`sd=0.5`) |',
        '|---|---:|---:|---:|---:|---:|---:|',
    ])
    for nt in run['nation_table']:
        if nt['engagements'] >= 5:
            lines.append(
                f"| `{nt['nation']}` | {nt['engagements']} | {nt['wins']} | `{nt['win_rate']*100:.1f}%` "
                f"| `{nt['gamma_nation_only']:+.3f}` | `{nt['gamma_joint']:+.3f}` | `{nt['gamma_joint_0.5']:+.3f}` |"
            )

    lines.extend([
        '',
        '## Limits',
        '',
        f"- `{run['excluded_rows']}` of `{run['parent_v5_rows']}` v5 engagements had unmapped or missing "
        'belligerent text in the bulk OCR table and were excluded rather than guessed.',
        '- Coalitions are represented by their lead belligerent (`coalition_a`/`coalition_b` recorded in cohort); '
        'secondary allies and sub-era army reforms (e.g., 1643 vs 1805 France) are pooled under one nation effect.',
        '- Diagnostic comparison only; does not modify `bodart-ratings-v5` or admit nation effects into a frozen model.',
        '',
        '## Provenance',
        '',
        f'- Design & admission: [`{DESIGN}`](../{DESIGN})',
        f'- Prepared cohort (`{run["rows"]}` rows): [`{COHORT}`](../{COHORT})',
        f'- Machine-readable CSV: [`{CSV_OUT}`](../{CSV_OUT})',
        f'- Full JSON run: [`{RUN}`](../{RUN})',
        f'- Base Git commit before fit: `{run["git_rev"]}`',
        '',
    ])
    return '\n'.join(lines)


def verify(root):
    root = Path(root)
    cohort = read_json(root / COHORT)
    expected_cohort = prepare_cohort(root)
    require(cohort == expected_cohort, 'Prepared cohort does not match deterministic extraction')

    run = read_json(root / RUN)
    for rel, expected_hash in non_code_bindings(run['input_sha256']).items():
        actual = digest(root / rel)
        require(actual == expected_hash, f'Input SHA-256 drift for {rel}')

    recomputed = run_experiment(root)
    for key in ('rows', 'parent_v5_rows', 'excluded_rows', 'decades', 'unique_nations', 'unique_commanders'):
        require(run[key] == recomputed[key], f'Metadata mismatch for {key}')
    require(tyw.approx_equal(run['metrics'], recomputed['metrics'], abs_tol=1e-12), 'Metrics mismatch')
    require(tyw.approx_equal(run['bootstraps'], recomputed['bootstraps'], abs_tol=1e-12), 'Bootstrap mismatch')
    require(tyw.approx_equal(run['shrinkage_summary'], recomputed['shrinkage_summary'], abs_tol=1e-12),
            'Shrinkage summary mismatch')
    require(tyw.approx_equal(run['full_sample_betas'], recomputed['full_sample_betas'], abs_tol=1e-12),
            'Full-sample betas mismatch')

    expected_md = render_report(run)
    actual_md = (root / REPORT).read_text(encoding='utf-8')
    require(actual_md == expected_md, f'Report {REPORT} is out of date')

    expected_csv = render_csv(run)
    actual_csv = (root / CSV_OUT).read_text(encoding='utf-8')
    require(actual_csv == expected_csv, f'CSV {CSV_OUT} is out of date')


def main(argv=None):
    parser = argparse.ArgumentParser(description='Bodart nation / army confounding experiment')
    parser.add_argument('--root', default='.', help='Repository root')
    parser.add_argument('--prepare', action='store_true', help='Write prepared cohort JSON')
    parser.add_argument('--run', action='store_true', help='Run experiment and write artifacts')
    parser.add_argument('--write', action='store_true', help='Verify saved JSON and rewrite report and CSV')
    args = parser.parse_args(argv)
    root = Path(args.root)

    if args.prepare:
        cohort = prepare_cohort(root)
        write_json(root / COHORT, cohort)
        print(
            f"Prepared {COHORT}: {cohort['mapped_rows']}/{cohort['parent_v5_rows']} mapped "
            f"({cohort['coverage_rate']*100:.1f}%), {cohort['unique_nations']} nations, "
            f"{len(cohort['decades'])} decades."
        )
        return

    if args.run:
        run = run_experiment(root)
        write_json(root / RUN, run)
        (root / REPORT).write_text(render_report(run), encoding='utf-8')
        (root / CSV_OUT).write_text(render_csv(run), encoding='utf-8')
        m = run['metrics']
        print(
            f"Ran {RUN}: N={run['rows']}, "
            f"cmd_ll={m['force_plus_command']['battle_log_loss']:.6f}, "
            f"nat_ll={m['force_plus_nation']['battle_log_loss']:.6f}, "
            f"joint_ll={m['force_plus_nation_plus_command']['battle_log_loss']:.6f}."
        )
        return

    if args.write:
        run = read_json(root / RUN)
        (root / REPORT).write_text(render_report(run), encoding='utf-8')
        (root / CSV_OUT).write_text(render_csv(run), encoding='utf-8')
        verify(root)
        print(f'Wrote and verified {REPORT} and {CSV_OUT}.')
        return

    verify(root)
    print(f'Verified {RUN}, {REPORT}, and {CSV_OUT}.')


if __name__ == '__main__':
    main()
