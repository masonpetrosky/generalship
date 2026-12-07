"""Bodart ratings v3: anomalous-force image checks and 11 additional index alias groups."""

import argparse
from collections import Counter
import math
from pathlib import Path
import re
import subprocess

from . import bodart_aliases as aliases_v1
from . import bodart_ratings as v1
from . import bodart_ratings_v2 as v2
from .bodart_syw import source_registry_with_syw
from .sources import digest, read_json, safe_path, text_sections, validate_source_metadata, write_json

SOURCES = 'data/bodart/ratings-v3/sources.json'
FORCE_CHECKS = 'data/bodart/ratings-v3/force-checks.json'
ALIASES = 'data/bodart/ratings-v3/aliases.json'
COHORT = 'data/bodart/ratings-v3/cohort.json'
DESIGN = 'docs/bodart-ratings-v3.md'
CODE = 'generalship/bodart_ratings_v3.py'
TESTS = 'tests/test_bodart_ratings_v3.py'
RUN = 'artifacts/bodart-ratings-v3.json'
REPORT = 'artifacts/bodart-ratings-v3.md'
CSV_OUT = 'artifacts/bodart-ratings-v3.csv'


def require(ok, message):
    if not ok:
        raise ValueError('Bodart v3: ' + message)


def source_registry_with_v3(root):
    registry = source_registry_with_syw(root)
    path = Path(root) / SOURCES
    if path.is_file():
        sources = read_json(path)['sources']
        require(len({s['id'] for s in sources}) == len(sources), 'duplicate source ID')
        require(not set(registry) & {s['id'] for s in sources}, 'source replaces a frozen entry')
        registry.update({s['id']: s for s in sources})
    return registry


def load(root, parent):
    registry = source_registry_with_v3(root)
    sources = read_json(root / SOURCES)['sources']
    for s in sources:
        require(digest(safe_path(root, s['path'])) == s['sha256'], 'changed source: ' + s['id'])
        require(registry[s['parent_source_id']]['sha256'] == s['parent_sha256'], 'changed source parent')
    validate_source_metadata(root, registry)

    fc = read_json(root / FORCE_CHECKS)
    parent_by_id = {r['id']: r for r in parent['rows']}
    seen_fc = set()
    for e in fc['entries']:
        require(e['id'] not in seen_fc and e['id'] in parent_by_id, 'invalid force check row: ' + e['id'])
        seen_fc.add(e['id'])
        src = registry[e['source_id']]
        require(e['source_sha256'] == src['sha256'] and src['format'] == 'jpg', 'force check source: ' + e['id'])
        r = parent_by_id[e['id']]
        require(e['v2_a'] == r['a'] and e['v2_b'] == r['b'], 'force check side mismatch: ' + e['id'])
        require(e['v2_personnel_a'] == r['personnel_a'] and e['v2_personnel_b'] == r['personnel_b'],
                'force check v2 personnel mismatch: ' + e['id'])
        require(e['checked_personnel_a'] > 0 and e['checked_personnel_b'] > 0, 'nonpositive checked personnel')

    manifest = read_json(root / ALIASES)
    require(manifest['parent_cohort_sha256'] == digest(root / aliases_v1.COHORT), 'changed parent v2 cohort')
    require(manifest['sources_sha256'] == digest(root / SOURCES), 'changed v3 source registry')
    require(len({g['id'] for g in manifest['groups']}) == len(manifest['groups']), 'duplicate alias group')
    seen_members = set()
    for g in manifest['groups']:
        members = g['members']
        require(len(members) >= 2 and len(members) == len(set(members)), 'invalid group members: ' + g['id'])
        require(g['canonical_unit'] in members and not seen_members.intersection(members), 'overlapping alias group')
        seen_members.update(members)
        actual = [{'battle_id': r['id'], 'side': s, 'v2_unit': r[s], 'raw_label': r[s + '_raw'],
                   'year': r['year'], 'source_id': r['source_id'], 'source_sha256': r['source_sha256'],
                   'locator': r['locator']}
                  for r in parent['rows'] for s in ('a', 'b') if r[s] in members]
        require(actual == g['scoped_occurrences'], 'occurrence scope changed: ' + g['id'])
        require(set(members) == {o['v2_unit'] for o in actual}, 'unobserved alias member: ' + g['id'])
        pages = g['index_page_references']
        unlisted = sorted({o['battle_id'] for o in actual if int(re.search(r'(\d{3})', o['battle_id']).group(1)) not in pages})
        require(unlisted == g['index_unlisted_battle_ids'], 'hidden index omission: ' + g['id'])
        require(g['status'] == 'primary_verified_compiler_identity_mapping' and g['citations'], 'unadmitted group')
        for c in g['citations']:
            src, img = registry[c['source_id']], registry[c['image_source_id']]
            require(c['source_sha256'] == src['sha256'], 'citation hash: ' + g['id'])
            sections = text_sections(safe_path(root, src['path']).read_text(encoding='utf-8'))
            require(c['quote'] in sections[c['section']] and c['locator'], 'citation quote: ' + g['id'])
            require(src['facsimile_source_id'] == img['id'] and img['format'] == 'jpg', 'citation image: ' + g['id'])

    return fc, manifest, {s['path']: s['sha256'] for s in sources}


def prepare(root):
    parent = read_json(root / aliases_v1.COHORT)
    fc, manifest, source_bindings = load(root, parent)
    fc_by_id = {e['id']: e for e in fc['entries']}
    mapping = {u: g['canonical_unit'] for g in manifest['groups'] for u in g['members']}

    migrated = []
    force_updates = 0
    for original in parent['rows']:
        r = dict(original)
        if r['id'] in fc_by_id:
            chk = fc_by_id[r['id']]
            r['personnel_a'] = chk['checked_personnel_a']
            r['personnel_b'] = chk['checked_personnel_b']
            r['x'] = math.log(r['personnel_a'] / r['personnel_b'])
            r['personnel_checked'] = True
            r['v3_force_check_source_id'] = chk['source_id']
            if chk['changed']:
                force_updates += 1
        a, b = mapping.get(r['a'], r['a']), mapping.get(r['b'], r['b'])
        require(a != b, 'same canonical identity on both sides: ' + r['id'])
        r['v2_units'] = {'a': original['a'], 'b': original['b']}
        r['v3_orientation_flipped'] = a > b
        if a > b:
            a, b = b, a
            r['a_raw'], r['b_raw'] = r['b_raw'], r['a_raw']
            r['personnel_a'], r['personnel_b'] = r['personnel_b'], r['personnel_a']
            r['x'], r['y'] = -r['x'], 1 - r['y']
        r['a'], r['b'] = a, b
        migrated.append(r)

    paths = (v1.COHORT, v1.RUN, aliases_v1.COHORT, v2.RUN, v1.TABLE, v1.RESERVATION, v1.CODE,
             SOURCES, FORCE_CHECKS, ALIASES, DESIGN, CODE, TESTS)
    return {
        'kind': 'bodart-ratings-v3-cohort',
        'parent_entries': parent['parent_entries'],
        'reserved_final': parent['reserved_final'],
        'rows': migrated,
        'ledger': parent['ledger'],
        'input_sha256': {**v1.bindings(root, paths), **source_bindings},
        'before': aliases_v1.coverage(parent['rows']),
        'after': aliases_v1.coverage(migrated),
        'force_checks_total': len(fc['entries']),
        'force_checks_changed': force_updates,
        'alias_groups_added': len(manifest['groups']),
        'alias_occurrences': sum(len(g['scoped_occurrences']) for g in manifest['groups']),
        'changed_occurrences': sum(mapping.get(r[s], r[s]) != r[s] for r in parent['rows'] for s in ('a', 'b')),
        'orientation_flips': sum(r['v3_orientation_flipped'] for r in migrated),
        'groups': [{'id': g['id'], 'name': g['display_name'], 'canonical_unit': g['canonical_unit'],
                    'original_labels': len(g['members']), 'appearances': len(g['scoped_occurrences']),
                    'index_unlisted_battle_ids': g['index_unlisted_battle_ids']}
                   for g in manifest['groups']],
    }


def execute(root, cohort):
    require(not (root / RUN).exists(), 'v3 run already exists; preserve it')
    rows = cohort['rows']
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
    sensitivities = {}
    for name, rr, sd in [('prior_sd_0.5', rows, .5), ('prior_sd_2', rows, 2.),
                         ('checked_personnel_only', [r for r in rows if r['personnel_checked']], 1.)]:
        fitted = v1.fit(rr, theta_sd=sd)
        sensitivities[name] = {'rows': len(rr), 'ids': [r['id'] for r in rr], 'model': fitted,
                               'estimates': v1.estimates(rr, fitted)}
    return {
        'kind': 'bodart-provisional-ratings',
        'version': 3,
        'status': 'primary_verified_exploratory',
        'base_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip(),
        'input_sha256': {**cohort['input_sha256'], COHORT: digest(root / COHORT)},
        'model': model,
        'estimates': v1.estimates(rows, model, intervals=True),
        'folds': folds,
        'predictions': sorted(predictions, key=lambda r: r['id']),
        'metrics': v1.metrics(predictions),
        'sensitivities': sensitivities,
    }


def verify(root, cohort, run):
    require(run['version'] == 3 and run['kind'] == 'bodart-provisional-ratings', 'v3 identity')
    require(run['input_sha256'] == {**cohort['input_sha256'], COHORT: digest(root / COHORT)}, 'v3 input binding')
    for path, sha in run['input_sha256'].items():
        require(digest(root / path) == sha, 'v3 changed bound file: ' + path)
    rows = cohort['rows']
    v2_rows = read_json(root / aliases_v1.COHORT)['rows']
    v2_run = read_json(root / v2.RUN)
    require([r['id'] for r in rows] == [r['id'] for r in v2_rows], 'v3 row population changed')
    require(not {r['id'] for r in rows} & set(read_json(root / v1.RESERVATION)['reserved_final']), 'v3 final leak')
    require(v1.estimates(rows, run['model'], intervals=True) == run['estimates'], 'v3 estimate mismatch')
    models = [(rows, run['model'], True, 1.)]
    predictions, heldout = [], []
    v2_folds = {f['decade']: f for f in v2_run['folds']}
    for fold in run['folds']:
        decade = fold['decade']
        train, test = [r for r in rows if r['decade'] != decade], [r for r in rows if r['decade'] == decade]
        require(fold['train_ids'] == v2_folds[decade]['train_ids'] == [r['id'] for r in train], 'v3 train scope')
        require(fold['test_ids'] == v2_folds[decade]['test_ids'] == [r['id'] for r in test], 'v3 test scope')
        models += [(train, fold['commander'], True, 1.), (train, fold['force_only'], False, 1.)]
        for r in test:
            heldout.append(r['id'])
            predictions.append({'id': r['id'], 'decade': decade, 'y': r['y'],
                                'commander': v1.predict(fold['commander'], r),
                                'force_only': v1.predict(fold['force_only'], r), 'equal_odds': .5,
                                'seen_labels': sum(u in fold['commander']['theta'] for u in (r['a'], r['b']))})
    require(sorted(heldout) == sorted(r['id'] for r in rows), 'v3 heldout coverage')
    require(sorted(predictions, key=lambda r: r['id']) == run['predictions'], 'v3 predictions mismatch')
    require(v1.metrics(predictions) == run['metrics'], 'v3 metrics mismatch')
    for name, sd in [('prior_sd_0.5', .5), ('prior_sd_2', 2.), ('checked_personnel_only', 1.)]:
        rr = rows if name != 'checked_personnel_only' else [r for r in rows if r['personnel_checked']]
        s = run['sensitivities'][name]
        require(s['ids'] == [r['id'] for r in rr] and s['rows'] == len(rr), 'v3 sensitivity scope: ' + name)
        require(v1.estimates(rr, s['model']) == s['estimates'], 'v3 sensitivity estimates: ' + name)
        models.append((rr, s['model'], True, sd))
    for rr, model, commanders, sd in models:
        require(model['theta_sd'] == sd, 'v3 prior changed')
        require(set(model['theta']) == ({r[s] for r in rr for s in ('a', 'b')} if commanders else set()), 'v3 labels')
        v1.verify_model(rr, model)


def report(root, cohort, run):
    r1 = read_json(root / v1.RUN)
    r2 = read_json(root / v2.RUN)
    fc = read_json(root / FORCE_CHECKS)
    b, a = cohort['before'], cohort['after']
    m1, m2, m3 = r1['metrics'], r2['metrics'], run['metrics']
    ranked = sorted([e for e in run['estimates'] if e['rank'] is not None],
                    key=lambda e: (e['component'], e['rank'], e['unit']))
    sens05 = {e['unit']: e['rank'] for e in run['sensitivities']['prior_sd_0.5']['estimates']}
    sens2 = {e['unit']: e['rank'] for e in run['sensitivities']['prior_sd_2']['estimates']}
    sensc = {e['unit']: e['rank'] for e in run['sensitivities']['checked_personnel_only']['estimates']}

    lines = [
        '# Bodart provisional ratings v3: anomalous-force checks and 11 additional alias groups',
        '',
        'Primary-verified paired rerun on the exact same **542 field engagements** (1619–1904) and '
        '**28 calendar-decade folds** as `bodart-ratings-v1` and `bodart-ratings-v2`, using the frozen '
        'symmetric force-adjusted solver without edits. All 52 reserved-final 1814–1815 entries remain '
        'excluded. This is a development diagnostic, not causal generalship or WAR.',
        '',
        '## Paired held-out comparison: v1 → v2 → v3 (542 rows, 28 decade folds)',
        '',
        '| Version / model | Battle log loss | Battle Brier | Decade-weighted log loss | Decade-weighted Brier | Force slope (`beta`) |',
        '| --- | ---: | ---: | ---: | ---: | ---: |',
        f'| v3 Force + command labels | **{m3["battle_weighted"]["commander"]["log_loss"]:.6f}** | '
        f'{m3["battle_weighted"]["commander"]["brier"]:.6f} | '
        f'**{m3["decade_weighted"]["commander"]["log_loss"]:.6f}** | '
        f'{m3["decade_weighted"]["commander"]["brier"]:.6f} | {run["model"]["beta"]:.6f} |',
        f'| v3 Force only | {m3["battle_weighted"]["force_only"]["log_loss"]:.6f} | '
        f'{m3["battle_weighted"]["force_only"]["brier"]:.6f} | '
        f'{m3["decade_weighted"]["force_only"]["log_loss"]:.6f} | '
        f'{m3["decade_weighted"]["force_only"]["brier"]:.6f} | — |',
        f'| v2 Force + command (8 aliases) | {m2["battle_weighted"]["commander"]["log_loss"]:.6f} | '
        f'{m2["battle_weighted"]["commander"]["brier"]:.6f} | '
        f'{m2["decade_weighted"]["commander"]["log_loss"]:.6f} | '
        f'{m2["decade_weighted"]["commander"]["brier"]:.6f} | {r2["model"]["beta"]:.6f} |',
        f'| v1 Force + command (raw labels) | {m1["battle_weighted"]["commander"]["log_loss"]:.6f} | '
        f'{m1["battle_weighted"]["commander"]["brier"]:.6f} | '
        f'{m1["decade_weighted"]["commander"]["log_loss"]:.6f} | '
        f'{m1["decade_weighted"]["commander"]["brier"]:.6f} | {r1["model"]["beta"]:.6f} |',
        f'| v1/v2 Force only | {m2["battle_weighted"]["force_only"]["log_loss"]:.6f} | '
        f'{m2["battle_weighted"]["force_only"]["brier"]:.6f} | '
        f'{m2["decade_weighted"]["force_only"]["log_loss"]:.6f} | '
        f'{m2["decade_weighted"]["force_only"]["brier"]:.6f} | — |',
        f'| Equal odds (0.5) | {m3["battle_weighted"]["equal_odds"]["log_loss"]:.6f} | '
        f'{m3["battle_weighted"]["equal_odds"]["brier"]:.6f} | '
        f'{m3["decade_weighted"]["equal_odds"]["log_loss"]:.6f} | '
        f'{m3["decade_weighted"]["equal_odds"]["brier"]:.6f} | — |',
        '',
        '## Coverage and structure changes (v2 → v3)',
        '',
        f'- **Engagements:** 542 unchanged IDs; primary-checked force pairs rise from **{b["personnel_checked"]}** to **{a["personnel_checked"]}** ({cohort["force_checks_total"]} inspected, **{cohort["force_checks_changed"]}** corrected).',
        f'- **Command labels:** **{b["labels"]} → {a["labels"]}** estimated labels; **{b["ordered_labels"]} → {a["ordered_labels"]}** provisional orders (`≥ 3` appearances).',
        f'- **Connectivity:** **{b["components"]} → {a["components"]}** opponent components (largest component: **{b["largest_component_labels"]} → {a["largest_component_labels"]}** labels).',
        '',
        '## Anomalous-force image checks (9 OCR corrections out of 18 inspected)',
        '',
        '| ID | Year | Place | v2 personnel (A vs B) | Checked (A vs B) | Note |',
        '| --- | ---: | --- | --- | --- | --- |',
    ]
    for e in fc['entries']:
        if e['changed']:
            lines.append(
                f'| `{e["id"]}` | {next(r["year"] for r in cohort["rows"] if r["id"] == e["id"])} | '
                f'{next(r["place"] for r in cohort["rows"] if r["id"] == e["id"])} | '
                f'{e["v2_personnel_a"]:,} vs {e["v2_personnel_b"]:,} | '
                f'{e["checked_personnel_a"]:,} vs {e["checked_personnel_b"]:,} | {e["note"]} |'
            )
    lines += [
        '',
        'Nine additional flagged rows (`BL094-022`, `BL095-009`, `BL115-002`, `BL122-017`, `BL130-023`, '
        '`BL175-002`, `BL251-001`, `BL552-002`, `BL576-025`) matched printed Bodart totals exactly.',
        '',
        '## Eleven additional Bodart index alias groups (19 total with v2)',
        '',
        '| Group | Canonical unit | v2 labels merged | Appearances | Index omissions |',
        '| --- | --- | ---: | ---: | --- |',
    ]
    for g in cohort['groups']:
        om = ', '.join(f'`{x}`' for x in g['index_unlisted_battle_ids']) or 'none'
        lines.append(f'| {g["name"]} | `{g["canonical_unit"]}` | {g["original_labels"]} | {g["appearances"]} | {om} |')
    lines += [
        '',
        '## Top provisional orders in Component 1 (`≥ 3` appearances)',
        '',
        'Marginal 95% Laplace intervals are conditional on the model and data; most intervals overlap widely. '
        f'All {len(ranked)} provisional orders across components are in [`{CSV_OUT}`](../{CSV_OUT}).',
        '',
        '| Rank | Unit | W–L | Checked | Theta | 95% interval | SD 0.5 / SD 2 / Checked-only rank |',
        '| ---: | --- | :---: | :---: | ---: | :---: | :---: |',
    ]
    for e in [x for x in ranked if x['component'] == 1][:25]:
        lo, hi = e['interval_95']
        r05, r2, rc = sens05.get(e['unit']) or '—', sens2.get(e['unit']) or '—', sensc.get(e['unit']) or '—'
        lines.append(
            f'| {e["rank"]} | `{e["unit"]}` | {e["wins"]}–{e["battles"] - e["wins"]} | '
            f'{e["checked_personnel_battles"]}/{e["battles"]} | {e["theta"]:+.3f} | '
            f'[{lo:+.3f}, {hi:+.3f}] | {r05} / {r2} / {rc} |'
        )
    lines += [
        '',
        '## Provenance',
        '',
        f'- Design & admission: [`{DESIGN}`](../{DESIGN})',
        f'- Anomalous-force checks: [`{FORCE_CHECKS}`](../{FORCE_CHECKS})',
        f'- v3 alias manifest: [`{ALIASES}`](../{ALIASES})',
        f'- Prepared v3 cohort: [`{COHORT}`](../{COHORT})',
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
            require(cohort == read_json(root / COHORT), 'cannot revise fitted v3 cohort')
        write_json(root / COHORT, cohort)
        print('v3 prepared:', cohort['before'], '->', cohort['after'], '; force changes:', cohort['force_checks_changed'])
        return
    require(cohort == read_json(root / COHORT), 'v3 prepared cohort changed')
    if args.run:
        write_json(root / RUN, execute(root, cohort))
    run = read_json(root / RUN)
    verify(root, cohort, run)
    md, csv_data = report(root, cohort, run), v1.csv_text(run)
    if args.write or args.run:
        (root / REPORT).write_text(md, encoding='utf-8')
        (root / CSV_OUT).write_text(csv_data, encoding='utf-8')
    else:
        require((root / REPORT).read_text(encoding='utf-8') == md, 'v3 report differs')
        require((root / CSV_OUT).read_text(encoding='utf-8') == csv_data, 'v3 CSV differs')
    print(f'Bodart v3: {len(cohort["rows"])} rows; {cohort["force_checks_changed"]} force fixes; '
          f'{cohort["alias_groups_added"]} new alias groups; saved run primary-verified.')


if __name__ == '__main__':
    main()
