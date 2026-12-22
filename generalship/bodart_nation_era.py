"""Time-varying army quality (nation x era) and era force-slope experiment across 611 Bodart v5 rows."""

import csv
import io
import math
import subprocess
from collections import Counter
from pathlib import Path

from . import bodart_common as bc
from . import bodart_nation_confounding as nc
from .sources import digest, read_json

COHORT = 'data/bodart/nation-era-v1/cohort.json'
DESIGN = 'docs/bodart-nation-era-v1.md'
RUN = 'artifacts/bodart-nation-era-v1.json'
REPORT = 'artifacts/bodart-nation-era-v1.md'
CSV_OUT = 'artifacts/bodart-nation-era-v1.csv'

ERAS = ('17th_c_1619_1699', '18th_c_1700_1790', 'napoleonic_1791_1815', 'post_1815_1816_1904')
MODELS = (
    'force_plus_command',
    'static_joint',
    'static_joint_plus_era_slope',
    'hier_nation_era_0.5',
    'hier_nation_era_1.0',
    'full_combined',
    'nation_era_only',
)
BOOT_REPS = 2000
BOOT_SEED = 20261207


def era_of(year):
    if year < 1700:
        return '17th_c_1619_1699'
    if year < 1791:
        return '18th_c_1700_1790'
    if year <= 1815:
        return 'napoleonic_1791_1815'
    return 'post_1815_1816_1904'


def prepare_cohort(root):
    root = Path(root)
    parent = read_json(root / nc.COHORT)
    rows = []
    era_counts = Counter()
    ne_counts = Counter()
    for r in parent['rows']:
        era = era_of(r['year'])
        nea = f"{r['nation_a']}__{era}"
        neb = f"{r['nation_b']}__{era}"
        era_counts[era] += 1
        ne_counts[nea] += 1
        ne_counts[neb] += 1
        rows.append({**r, 'era': era, 'nation_era_a': nea, 'nation_era_b': neb})

    return {
        'kind': 'bodart-nation-era-cohort',
        'version': 1,
        'parent_v5_rows': parent['parent_v5_rows'],
        'mapped_rows': len(rows),
        'excluded_rows': parent['excluded_rows'],
        'coverage_rate': parent['coverage_rate'],
        'decades': parent['decades'],
        'unique_nations': parent['unique_nations'],
        'unique_nation_eras': len(ne_counts),
        'unique_commanders': parent['unique_commanders'],
        'era_counts': {e: era_counts[e] for e in ERAS},
        'input_sha256': {
            nc.COHORT: digest(root / nc.COHORT),
        },
        'rows': rows,
    }


def _fit_specs():
    return {
        'force_plus_command': {'include_command': True, 'theta_sd': 1.0},
        'static_joint': {'include_nation': True, 'include_command': True, 'nation_sd': 1.0, 'theta_sd': 1.0},
        'static_joint_plus_era_slope': {
            'include_nation': True, 'include_command': True, 'era_key': 'era', 'eras': ERAS,
            'era_sd': 0.5, 'nation_sd': 1.0, 'theta_sd': 1.0,
        },
        'hier_nation_era_0.5': {
            'include_nation': True, 'include_nation_era': True, 'include_command': True,
            'nation_sd': 1.0, 'nation_era_sd': 0.5, 'theta_sd': 1.0,
        },
        'hier_nation_era_1.0': {
            'include_nation': True, 'include_nation_era': True, 'include_command': True,
            'nation_sd': 1.0, 'nation_era_sd': 1.0, 'theta_sd': 1.0,
        },
        'full_combined': {
            'include_nation': True, 'include_nation_era': True, 'include_command': True,
            'era_key': 'era', 'eras': ERAS, 'era_sd': 0.5, 'nation_sd': 1.0, 'nation_era_sd': 0.5, 'theta_sd': 1.0,
        },
        'nation_era_only': {
            'include_nation': True, 'include_nation_era': True, 'include_command': False,
            'nation_sd': 1.0, 'nation_era_sd': 0.5,
        },
    }


def run_experiment(root):
    root = Path(root)
    cohort = read_json(root / COHORT)
    rows = cohort['rows']
    decades = sorted({r['decade'] for r in rows})
    specs = _fit_specs()

    preds = {m: [] for m in MODELS}
    fold_rows = []
    for dec in decades:
        train = [r for r in rows if r['decade'] != dec]
        test = [r for r in rows if r['decade'] == dec]
        fits = {m: bc.fit_regularized_logistic(train, **kw) for m, kw in specs.items()}
        for r in test:
            fold_rows.append(r)
            for m, fit in fits.items():
                preds[m].append(bc.predict_regularized_logistic(fit, r))

    metrics = {m: bc.score_binary_predictions(fold_rows, preds[m], cluster_key='decade') for m in MODELS}
    contrasts = (
        ('era_slope_minus_static', 'static_joint_plus_era_slope', 'static_joint'),
        ('ne_0.5_minus_static', 'hier_nation_era_0.5', 'static_joint'),
        ('ne_1.0_minus_static', 'hier_nation_era_1.0', 'static_joint'),
        ('full_minus_static', 'full_combined', 'static_joint'),
        ('ne_0.5_minus_ne_only', 'hier_nation_era_0.5', 'nation_era_only'),
        ('full_minus_v5', 'full_combined', 'force_plus_command'),
    )
    bootstraps = {
        name: bc.bootstrap_cluster_diff(fold_rows, preds[m_new], preds[m_ref], cluster_key='decade', reps=BOOT_REPS, seed=BOOT_SEED)
        for name, m_new, m_ref in contrasts
    }

    # Full-sample fits for diagnostics
    full_v5 = bc.fit_regularized_logistic(rows, **specs['force_plus_command'])
    full_static = bc.fit_regularized_logistic(rows, **specs['static_joint'])
    full_ne05 = bc.fit_regularized_logistic(rows, **specs['hier_nation_era_0.5'])
    full_comb = bc.fit_regularized_logistic(rows, **specs['full_combined'])

    # Nation x era trajectory table for nations appearing in >= 2 eras with >= 15 total engagements
    nat_apps = Counter()
    ne_apps = Counter()
    ne_wins = Counter()
    for r in rows:
        nat_apps[r['nation_a']] += 1
        nat_apps[r['nation_b']] += 1
        ne_apps[r['nation_era_a']] += 1
        ne_apps[r['nation_era_b']] += 1
        if r['y'] == 1:
            ne_wins[r['nation_era_a']] += 1
        else:
            ne_wins[r['nation_era_b']] += 1

    nation_era_table = []
    for nat in sorted(nat_apps, key=lambda n: (-nat_apps[n], n)):
        present_eras = [e for e in ERAS if ne_apps[f'{nat}__{e}'] > 0]
        if nat_apps[nat] < 15 or len(present_eras) < 2:
            continue
        entry = {
            'nation': nat,
            'total_engagements': nat_apps[nat],
            'gamma_static': full_static['gamma'].get(nat, 0.0),
            'gamma_base': full_ne05['gamma'].get(nat, 0.0),
            'eras': {},
        }
        for e in ERAS:
            key = f'{nat}__{e}'
            n_e = ne_apps[key]
            if n_e > 0:
                eff = full_ne05['gamma'].get(nat, 0.0) + full_ne05['phi'].get(key, 0.0)
                entry['eras'][e] = {
                    'n': n_e,
                    'wins': ne_wins[key],
                    'phi': full_ne05['phi'].get(key, 0.0),
                    'effective_gamma': eff,
                }
        nation_era_table.append(entry)

    # Commander shrinkage table
    cmd_apps = Counter()
    cmd_wins = Counter()
    cmd_nat = {}
    for r in rows:
        cmd_apps[r['a']] += 1
        cmd_apps[r['b']] += 1
        cmd_nat.setdefault(r['a'], Counter())[r['nation_a']] += 1
        cmd_nat.setdefault(r['b'], Counter())[r['nation_b']] += 1
        if r['y'] == 1:
            cmd_wins[r['a']] += 1
        else:
            cmd_wins[r['b']] += 1

    commander_table = []
    for cmd in sorted(cmd_apps, key=lambda c: (-full_v5['theta'][c], c)):
        commander_table.append({
            'commander': cmd,
            'primary_nation': cmd_nat[cmd].most_common(1)[0][0],
            'engagements': cmd_apps[cmd],
            'wins': cmd_wins[cmd],
            'theta_v5': full_v5['theta'][cmd],
            'theta_static_joint': full_static['theta'][cmd],
            'theta_hier_ne_0.5': full_ne05['theta'][cmd],
            'theta_full_combined': full_comb['theta'][cmd],
        })

    ge3 = [c for c in commander_table if c['engagements'] >= 3]
    rms_v5 = math.sqrt(math.fsum(c['theta_v5'] ** 2 for c in ge3) / len(ge3))
    rms_static = math.sqrt(math.fsum(c['theta_static_joint'] ** 2 for c in ge3) / len(ge3))
    rms_ne05 = math.sqrt(math.fsum(c['theta_hier_ne_0.5'] ** 2 for c in ge3) / len(ge3))
    rms_comb = math.sqrt(math.fsum(c['theta_full_combined'] ** 2 for c in ge3) / len(ge3))

    battle_rows = []
    for i, r in enumerate(fold_rows):
        row_out = {
            'id': r['id'], 'year': r['year'], 'decade': r['decade'], 'era': r['era'],
            'place': r['place'], 'a': r['a'], 'b': r['b'],
            'nation_a': r['nation_a'], 'nation_b': r['nation_b'], 'x': r['x'], 'y': r['y'],
        }
        for m in MODELS:
            row_out[f'p_{m}'] = preds[m][i]
        battle_rows.append(row_out)

    git_rev = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip()
    return {
        'kind': 'bodart-nation-era-run',
        'version': 1,
        'git_rev': git_rev,
        'input_sha256': {
            COHORT: digest(root / COHORT),
            DESIGN: digest(root / DESIGN),
        },
        'rows': len(rows),
        'parent_v5_rows': cohort['parent_v5_rows'],
        'excluded_rows': cohort['excluded_rows'],
        'decades': len(decades),
        'unique_nations': cohort['unique_nations'],
        'unique_nation_eras': cohort['unique_nation_eras'],
        'unique_commanders': cohort['unique_commanders'],
        'bootstrap_reps': BOOT_REPS,
        'bootstrap_seed': BOOT_SEED,
        'metrics': metrics,
        'bootstraps': bootstraps,
        'full_combined_era_slopes': {
            e: full_comb['beta'] + full_comb['delta_era'].get(e, 0.0) for e in ERAS
        },
        'shrinkage_summary': {
            'commanders_ge3': len(ge3),
            'rms_v5': rms_v5,
            'rms_static_joint': rms_static,
            'rms_hier_ne_0.5': rms_ne05,
            'rms_full_combined': rms_comb,
            'retention_static_vs_v5': rms_static / rms_v5,
            'retention_ne05_vs_v5': rms_ne05 / rms_v5,
            'retention_comb_vs_v5': rms_comb / rms_v5,
        },
        'nation_era_table': nation_era_table,
        'commander_table': commander_table,
        'battle_rows': battle_rows,
    }


def render_csv(run):
    buf = io.StringIO()
    fields = [
        'id', 'year', 'decade', 'era', 'place', 'a', 'b', 'nation_a', 'nation_b', 'x', 'y',
        *[f'p_{m}' for m in MODELS],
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
    labels = {
        'force_plus_command': 'Force + command (`v5` baseline)',
        'static_joint': 'Static joint (`force + nation + command`)',
        'static_joint_plus_era_slope': 'Static joint + era force slope (`delta_sd=0.5`)',
        'hier_nation_era_0.5': 'Hierarchical `nation + nation×era` (`phi_sd=0.5`) + command',
        'hier_nation_era_1.0': 'Hierarchical `nation + nation×era` (`phi_sd=1.0`) + command',
        'full_combined': 'Full combined (`nation×era` + era slope + command)',
        'nation_era_only': 'Ablation: `nation + nation×era` only (no commanders)',
    }
    lines = [
        '# Bodart Time-Varying Army Quality (`nation × era`) & Era Force-Slope Experiment (`bodart-nation-era-v1`)',
        '',
        'Primary-verified Milestone 3 specification test comparing static nation effects against hierarchical '
        'era-varying nation quality (`gamma_nat + phi_nat_era`) and era-varying force slopes across all '
        f"**{run['rows']} / {run['parent_v5_rows']}** mapped `bodart-ratings-v5` engagements (`{run['decades']}` "
        f"calendar-decade folds, `{run['unique_nations']}` nations, `{run['unique_nation_eras']}` nation-era cells).",
        '',
        '## Held-Out Leave-One-Decade-Out Performance',
        '',
        '| Model | Battle log loss | Decade log loss | Battle Brier | Decade Brier |',
        '|---|---:|---:|---:|---:|',
    ]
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
        ('era_slope_minus_static', 'Static joint + era slope − Static joint'),
        ('ne_0.5_minus_static', 'Hier `nation×era (0.5)` − Static joint'),
        ('ne_1.0_minus_static', 'Hier `nation×era (1.0)` − Static joint'),
        ('full_minus_static', 'Full combined − Static joint'),
        ('ne_0.5_minus_ne_only', 'Hier `nation×era (0.5)` − Nation×era only (no cmd)'),
        ('full_minus_v5', 'Full combined − `v5` (`force + command`)'),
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
        '## Major Powers Across Eras (Effective `gamma + phi` in `hier_nation_era_0.5`)',
        '',
        '| Nation | N | Static `gamma` | 17th c. | 18th c. | Napoleonic | Post-1815 |',
        '|---|---:|---:|---:|---:|---:|---:|',
    ])
    for row in run['nation_era_table']:
        cells = []
        for e in ERAS:
            if e in row['eras']:
                info = row['eras'][e]
                cells.append(f"`{info['effective_gamma']:+.2f}` ({info['wins']}/{info['n']})")
            else:
                cells.append('—')
        lines.append(
            f"| `{row['nation']}` | {row['total_engagements']} | `{row['gamma_static']:+.2f}` "
            f"| {' | '.join(cells)} |"
        )

    lines.extend([
        '',
        '## Commander Shrinkage Summary (`>= 3` Engagements)',
        '',
        f"- Commanders with >= 3 engagements: `{ss['commanders_ge3']}`",
        f"- RMS `theta`: `v5` `{ss['rms_v5']:.4f}` → static joint `{ss['rms_static_joint']:.4f}` "
        f"(`{ss['retention_static_vs_v5']*100:.1f}%`) → `nation×era (0.5)` `{ss['rms_hier_ne_0.5']:.4f}` "
        f"(`{ss['retention_ne05_vs_v5']*100:.1f}%`) → full combined `{ss['rms_full_combined']:.4f}` "
        f"(`{ss['retention_comb_vs_v5']*100:.1f}%`)",
        "- Full-combined era force slopes: "
        + ', '.join(f"`{e}` `{run['full_combined_era_slopes'][e]:+.3f}`" for e in ERAS),
        '',
        '## Top 20 Commanders Across Specifications (`>= 4` Engagements)',
        '',
        '| Commander | Nation | N | W | `v5` | Static joint | `nation×era (0.5)` | Full combined |',
        '|---|---|---:|---:|---:|---:|---:|---:|',
    ])
    for c in [x for x in run['commander_table'] if x['engagements'] >= 4][:20]:
        lines.append(
            f"| {c['commander']} | `{c['primary_nation']}` | {c['engagements']} | {c['wins']} "
            f"| `{c['theta_v5']:+.3f}` | `{c['theta_static_joint']:+.3f}` "
            f"| `{c['theta_hier_ne_0.5']:+.3f}` | `{c['theta_full_combined']:+.3f}` |"
        )

    lines.extend([
        '',
        '## Provenance',
        '',
        f'- Design: [`{DESIGN}`](../{DESIGN})',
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
    bc.require(bc.cohort_matches(prepare_cohort(root), cohort), 'prepared cohort mismatch', prefix='Bodart nation-era')
    run = read_json(root / RUN)
    bc.verify_input_bindings(
        root,
        run['input_sha256'],
        {COHORT: digest(root / COHORT), DESIGN: digest(root / DESIGN)},
        prefix='Bodart nation-era',
    )
    recomputed = run_experiment(root)
    bc.require(bc.approx_equal(run['metrics'], recomputed['metrics']), 'metrics mismatch', prefix='Bodart nation-era')
    bc.require(bc.approx_equal(run['bootstraps'], recomputed['bootstraps']), 'bootstraps mismatch', prefix='Bodart nation-era')
    bc.require(bc.approx_equal(run['shrinkage_summary'], recomputed['shrinkage_summary']), 'shrinkage mismatch', prefix='Bodart nation-era')
    bc.require((root / REPORT).read_text(encoding='utf-8') == render_report(run), 'report out of date', prefix='Bodart nation-era')
    bc.require((root / CSV_OUT).read_text(encoding='utf-8') == render_csv(run), 'csv out of date', prefix='Bodart nation-era')


def main(argv=None):
    bc.run_experiment_cli(
        __doc__,
        prepare_fn=prepare_cohort,
        run_fn=run_experiment,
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
