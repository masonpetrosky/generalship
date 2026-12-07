"""Compact 1701-1714 (Spanish Succession & Great Northern War) comparison on Bodart pp. 124-171."""

import argparse
from collections import Counter, defaultdict
import csv
import math
from pathlib import Path
import re
import subprocess
import unicodedata

from . import bodart_ratings as v1
from . import bodart_ratings_v3 as v3
from . import bodart_syw as syw
from .sources import digest, read_json, safe_path, text_sections, validate_source_metadata, write_json

SOURCES = 'data/bodart/1701-1714-v1/sources.json'
IMAGE_CHECKS = 'data/bodart/1701-1714-v1/image-checks.json'
ALIASES = 'data/bodart/1701-1714-v1/aliases.json'
COHORT = 'data/bodart/1701-1714-v1/cohort.json'
DESIGN = 'docs/bodart-1701-1714-v1.md'
CODE = 'generalship/bodart_1701_1714.py'
TESTS = 'tests/test_bodart_1701_1714.py'
RUN = 'artifacts/bodart-1701-1714-v1.json'
REPORT = 'artifacts/bodart-1701-1714-v1.md'
CSV_OUT = 'artifacts/bodart-1701-1714-v1.csv'

PAGE_START = 124
PAGE_END = 171

W_RANK = re.compile(
    r'^(?:(?:engl\.|hessischen|preuß\.|österr\.|franz\.|fz\.|russ\.|bayr\.|sächs\.|span\.)\s+)*'
    r'(?:Gen\.\s*d\.\s*(?:Kav|Inft|Inf|Art)\.|G\.\s*d\.\s*K\.|Div\.-Gen\.|'
    r'Gen\.\s*-?\s*(?:Lt|Maj|Kpt|Cpt)\.|Gcn\.\s*-?\s*Lt\.|Brig\.-Gen\.|Lt\.-Gen\.|'
    r'D\.-G\.|Genliss\.|Gen\.|M\.\s*d\.\s*C\.|GFZM\.|GFWM\.|FML\.|FZM\.|FM\.|GM\.|GWM\.|'
    r'A\.-K\.|M\.|Marschall|Feldmarschall|Oberstlt\.|Obstlt\.|Oberst|Brigadier|Major|Hptm\.)\s+',
    re.I,
)
W_INNER_RANK = re.compile(
    r'\b(?:Gen\.\s*d\.\s*(?:Kav|Inft|Inf|Art)\.|G\.\s*d\.\s*K\.|Gen\.\s*-?\s*(?:Lt|Maj|Kpt|Cpt)\.|'
    r'GFZM\.|GFWM\.|FML\.|FZM\.|FM\.|GM\.|GWM\.|M\.\s*d\.\s*C\.|Marschall|Feldmarschall)\b',
    re.I,
)


def require(ok, message):
    if not ok:
        raise ValueError('Bodart 1701-1714: ' + message)


def source_registry_with_1701_1714(root):
    registry = v3.source_registry_with_v3(root)
    path = Path(root) / SOURCES
    if path.is_file():
        sources = read_json(path)['sources']
        require(len({s['id'] for s in sources}) == len(sources), 'duplicate source ID')
        require(not set(registry) & {s['id'] for s in sources}, 'source replaces a frozen entry')
        registry.update({s['id']: s for s in sources})
    return registry


def normalize_label(raw):
    if raw is None:
        return None, 'missing_command_label'
    text = unicodedata.normalize('NFC', raw).strip().strip('.')
    if not text:
        return None, 'missing_command_label'
    if len(text) > 80 or re.search(r'[()\d,;/&]', text) or syw.SYW_PROSE.search(text):
        return None, 'joint_or_complex_command_label'
    while W_RANK.match(text):
        text = W_RANK.sub('', text, count=1)
    if W_INNER_RANK.search(text):
        return None, 'joint_or_complex_command_label'
    key = ' '.join(''.join(c if c.isalnum() else ' ' for c in text.casefold()).split())
    if not key or len(key) < 3:
        return None, 'unusable_command_label'
    return key, None


def validate_inputs(root):
    registry = source_registry_with_1701_1714(root)
    sources = read_json(root / SOURCES)['sources']
    for s in sources:
        require(digest(safe_path(root, s['path'])) == s['sha256'], 'changed source: ' + s['id'])
        require(registry[s['parent_source_id']]['sha256'] == s['parent_sha256'], 'changed source parent')
    validate_source_metadata(root, registry)

    checks = read_json(root / IMAGE_CHECKS)
    seen = set()
    for e in checks['entries']:
        require(e['row_id'] not in seen, 'duplicate image check: ' + e['row_id'])
        seen.add(e['row_id'])
        src = registry[e['source_id']]
        require(e['source_sha256'] == src['sha256'] and src['format'] == 'jpg', 'image check source: ' + e['row_id'])

    aliases = read_json(root / ALIASES)
    require(aliases['sources_sha256'] == digest(root / SOURCES), 'aliases sources hash mismatch')
    seen_members = set()
    for g in aliases['groups']:
        members = g['members']
        require(len(members) >= 2 and len(members) == len(set(members)), 'invalid alias group: ' + g['id'])
        require(g['canonical_unit'] in members and not seen_members.intersection(members), 'overlapping alias group')
        seen_members.update(members)
        require(g['status'] == 'primary_verified_compiler_identity_mapping' and g['citations'], 'unadmitted group')
        for c in g['citations']:
            src, img = registry[c['source_id']], registry[c['image_source_id']]
            require(c['source_sha256'] == src['sha256'], 'citation hash: ' + g['id'])
            sections = text_sections(safe_path(root, src['path']).read_text(encoding='utf-8'))
            require(c['quote'] in sections[c['section']] and c['locator'], 'citation quote: ' + g['id'])
            require(src['facsimile_source_id'] == img['id'] and img['format'] == 'jpg', 'citation image: ' + g['id'])

    return checks, aliases, {s['path']: s['sha256'] for s in sources}


def prepare(root):
    reserved = set(read_json(root / v1.RESERVATION)['reserved_final'])
    checks, aliases, source_bindings = validate_inputs(root)
    checks_by_id = {e['row_id']: e for e in checks['entries']}
    alias_map = {m: g['canonical_unit'] for g in aliases['groups'] for m in g['members']}
    group_by_member = {m: g for g in aliases['groups'] for m in g['members']}

    with (root / v1.TABLE).open(encoding='utf-8', newline='') as f:
        sec_table = [r for r in csv.DictReader(f) if r['page'] and PAGE_START <= int(r['page']) <= PAGE_END]
    require(len(sec_table) == 140, f'expected 140 section rows, got {len(sec_table)}')
    require(not (reserved & {r['id'] for r in sec_table}), 'reserved final ID in section')

    ledger, rows = [], []
    alias_hits = Counter()
    group_pages_used = defaultdict(set)

    for r in sec_table:
        reasons = []
        chk = checks_by_id.get(r['id'])
        if r['naval'] == 'True':
            reasons.append('naval')
        indecisive = chk['checked_fields'].get('indecisive_printed', False) if chk else (r['indecisive_printed'] == 'True')
        if indecisive:
            reasons.append('indecisive')
        if r['no_combat_printed'] == 'True':
            reasons.append('no_combat')
        if r['type_reading'] not in v1.TYPES:
            reasons.append('outside_single_field_engagement_types')

        year = chk['checked_fields']['year'] if chk else (int(r['year']) if r['year'] else None)
        place = chk['checked_fields']['place'] if chk else r['place']
        if year is None:
            reasons.append('unknown_year')

        units, raw_labels, personnel = {}, {}, {}
        for side in ('winner', 'loser'):
            raw_cmd = chk['checked_fields'][side + '_commander_text'] if chk else r[side + '_commander_text']
            raw_labels[side] = raw_cmd or ''
            unit, reason = normalize_label(raw_cmd)
            if reason:
                reasons.append(side + ':' + reason)
            units[side] = unit

            val = chk['checked_fields'][side + '_personnel'] if chk else (
                int(r[side + '_personnel']) if r[side + '_personnel'] else None)
            personnel[side] = val
            if val is None or val <= 0:
                reasons.append(side + ':missing_positive_personnel')
            if not chk:
                flags = r[side + '_strength_flags'].split(';')
                corrected = any(f.startswith('primary_image_reading:') for f in flags)
                if not corrected and any(f not in ('', 'ocr_candidate') for f in flags):
                    reasons.append(side + ':ambiguous_personnel_flags')

        if units['winner'] and units['winner'] == units['loser']:
            reasons.append('same_opposing_command_label')

        decision = {
            'id': r['id'], 'page': int(r['page']), 'year': year, 'type': r['type_reading'],
            'place': place, 'image_checked': bool(chk), 'included': not reasons, 'reasons': reasons,
        }
        if chk:
            decision['check_note'] = chk['note']
        ledger.append(decision)
        if reasons:
            continue

        canon = {}
        for side in ('winner', 'loser'):
            u = units[side]
            mapped = alias_map.get(u, u)
            if u in group_by_member:
                g = group_by_member[u]
                alias_hits[g['id']] += 1
                group_pages_used[g['id']].add(int(r['page']))
            canon[side] = mapped
        require(canon['winner'] != canon['loser'], 'same canonical unit on both sides: ' + r['id'])

        a, b = sorted(canon.values())
        sa = 'winner' if a == canon['winner'] else 'loser'
        sb = 'loser' if sa == 'winner' else 'winner'
        pa, pb = personnel[sa], personnel[sb]
        rows.append({
            'id': r['id'], 'page': int(r['page']), 'year': year, 'place': place, 'type': r['type_reading'],
            'a': a, 'b': b, 'a_raw': raw_labels[sa], 'b_raw': raw_labels[sb],
            'a_pre_alias': units[sa], 'b_pre_alias': units[sb],
            'personnel_a': pa, 'personnel_b': pb, 'x': math.log(pa / pb), 'y': int(sa == 'winner'),
            'image_checked': bool(chk),
            'source_id': chk['source_id'] if chk else r['source_id'],
            'source_sha256': chk['source_sha256'] if chk else r['source_sha256'],
            'locator': chk['locator'] if chk else r['locator'],
            'scan_url': r['scan_url'],
        })

    for g in aliases['groups']:
        require(alias_hits[g['id']] >= 2, 'alias group under-observed: ' + g['id'])
        unlisted = sorted(p for p in group_pages_used[g['id']] if p not in g['index_page_references'])
        require(unlisted == g['index_unlisted_battle_ids'], 'index omission mismatch: ' + g['id'])

    sec_ids = {r['id'] for r in sec_table}
    v3_cohort = read_json(root / v3.COHORT)
    v3_base = [r for r in v3_cohort['rows'] if r['id'] in sec_ids]

    rows = sorted(rows, key=lambda r: r['id'])
    cc = v1.components(rows)
    counts = Counter(r[s] for r in rows for s in ('a', 'b'))
    groups = Counter(cc.values())

    paths = (v1.TABLE, v1.META, v1.RESERVATION, v1.CODE, v3.COHORT,
             SOURCES, IMAGE_CHECKS, ALIASES, DESIGN, CODE, TESTS)
    return {
        'kind': 'bodart-1701-1714-v1-cohort',
        'section_pages': [PAGE_START, PAGE_END],
        'parent_entries': len(sec_table),
        'field_engagement_entries': sum(1 for r in sec_table if r['type_reading'] in v1.TYPES),
        'image_checked_entries': len(checks['entries']),
        'reserved_final': len(reserved),
        'input_sha256': {**v1.bindings(root, paths), **source_bindings},
        'summary': {
            'engagements': len(rows),
            'image_checked_engagements': sum(r['image_checked'] for r in rows),
            'ocr_candidate_engagements': sum(not r['image_checked'] for r in rows),
            'labels': len(counts),
            'labels_ge_2': sum(n >= 2 for n in counts.values()),
            'labels_ge_3': sum(n >= 3 for n in counts.values()),
            'components': len(groups),
            'largest_component_labels': max(groups.values(), default=0),
            'years': sorted({r['year'] for r in rows}),
        },
        'v3_baseline_summary': {
            'engagements': len(v3_base),
            'ids': [r['id'] for r in v3_base],
            'labels': len({r[s] for r in v3_base for s in ('a', 'b')}),
            'components': len(set(v1.components(v3_base).values())),
        },
        'alias_groups': [
            {'id': g['id'], 'name': g['display_name'], 'canonical_unit': g['canonical_unit'],
             'members': g['members'], 'appearances': alias_hits[g['id']]}
            for g in aliases['groups']
        ],
        'rows': rows,
        'v3_baseline_rows': v3_base,
        'ledger': ledger,
    }


def execute(root, cohort):
    require(not (root / RUN).exists(), '1701-1714 run already exists; preserve it')
    rows = cohort['rows']
    model = v1.fit(rows)
    folds, predictions = [], []
    for year in sorted({r['year'] for r in rows}):
        train, test = [r for r in rows if r['year'] != year], [r for r in rows if r['year'] == year]
        joint, force = v1.fit(train), v1.fit(train, commanders=False)
        folds.append({'year': year, 'train_ids': [r['id'] for r in train], 'test_ids': [r['id'] for r in test],
                      'commander': joint, 'force_only': force})
        predictions += [{'id': r['id'], 'year': year, 'y': r['y'], 'commander': v1.predict(joint, r),
                         'force_only': v1.predict(force, r), 'equal_odds': .5,
                         'seen_labels': sum(u in joint['theta'] for u in (r['a'], r['b']))} for r in test]
    sensitivities = {}
    for name, rr, sd in [
        ('prior_sd_0.5', rows, .5),
        ('prior_sd_2', rows, 2.),
        ('image_checked_only', [r for r in rows if r['image_checked']], 1.),
        ('v3_baseline_16', cohort['v3_baseline_rows'], 1.),
    ]:
        fitted = v1.fit(rr, theta_sd=sd)
        sensitivities[name] = {'rows': len(rr), 'ids': [r['id'] for r in rr], 'model': fitted,
                               'estimates': syw.syw_estimates(rr, fitted)}
    return {
        'kind': 'bodart-1701-1714-compact-comparison',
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
    }


def verify(root, cohort, run):
    require(run['version'] == 1 and run['kind'] == 'bodart-1701-1714-compact-comparison', 'run identity')
    require(run['input_sha256'] == {**cohort['input_sha256'], COHORT: digest(root / COHORT)}, 'input binding')
    for path, sha in run['input_sha256'].items():
        require(digest(root / path) == sha, 'changed bound file: ' + path)
    rows = cohort['rows']
    require(syw.syw_estimates(rows, run['model'], intervals=True) == run['estimates'], 'estimates mismatch')
    models = [(rows, run['model'], True, 1.)]
    predictions, heldout = [], []
    for fold in run['folds']:
        year = fold['year']
        train, test = [r for r in rows if r['year'] != year], [r for r in rows if r['year'] == year]
        require(fold['train_ids'] == [r['id'] for r in train], 'train scope')
        require(fold['test_ids'] == [r['id'] for r in test], 'test scope')
        models += [(train, fold['commander'], True, 1.), (train, fold['force_only'], False, 1.)]
        for r in test:
            heldout.append(r['id'])
            predictions.append({'id': r['id'], 'year': year, 'y': r['y'],
                                'commander': v1.predict(fold['commander'], r),
                                'force_only': v1.predict(fold['force_only'], r), 'equal_odds': .5,
                                'seen_labels': sum(u in fold['commander']['theta'] for u in (r['a'], r['b']))})
    require(sorted(heldout) == sorted(r['id'] for r in rows), 'heldout coverage')
    require(sorted(predictions, key=lambda r: r['id']) == run['predictions'], 'predictions mismatch')
    require(syw.year_metrics(predictions) == run['metrics'], 'metrics mismatch')
    for name, rr, sd in [
        ('prior_sd_0.5', rows, .5),
        ('prior_sd_2', rows, 2.),
        ('image_checked_only', [r for r in rows if r['image_checked']], 1.),
        ('v3_baseline_16', cohort['v3_baseline_rows'], 1.),
    ]:
        s = run['sensitivities'][name]
        require(s['ids'] == [r['id'] for r in rr] and s['rows'] == len(rr), 'sensitivity scope: ' + name)
        require(syw.syw_estimates(rr, s['model']) == s['estimates'], 'sensitivity estimates: ' + name)
        models.append((rr, s['model'], True, sd))
    for rr, model, commanders, sd in models:
        require(model['theta_sd'] == sd, 'prior changed')
        require(set(model['theta']) == ({r[s] for r in rr for s in ('a', 'b')} if commanders else set()), 'labels')
        v1.verify_model(rr, model)


def report(cohort, run):
    s = cohort['summary']
    v3s = cohort['v3_baseline_summary']
    m = run['metrics']
    bw, yw = m['battle_weighted'], m['year_weighted']
    cold = m['cold_label_counts']
    sens_sd05 = {e['unit']: e['component_rank'] for e in run['sensitivities']['prior_sd_0.5']['estimates']}
    sens_sd2 = {e['unit']: e['component_rank'] for e in run['sensitivities']['prior_sd_2']['estimates']}
    sens_chk = {e['unit']: e['component_rank'] for e in run['sensitivities']['image_checked_only']['estimates']}

    lines = [
        '# War of the Spanish Succession & Great Northern War compact comparison (Bodart pp. 124–171, v1)',
        '',
        'Primary-verified exploratory comparison on Gaston Bodart\'s contiguous *Nordischer Krieg — '
        'Spanischer Erbfolgekrieg* section (printed pp. 124–171, 1701–1714). It reuses our '
        '`bodart-bulk-v1` table, adds primary image checks across all 24 `SCHLACHT` pages (41 field '
        'entries), consolidates six Bodart index alias groups, and fits the frozen symmetric '
        'force-adjusted solver. This is a descriptive single-compiler diagnostic, not causal WAR.',
        '',
        '## Coverage and comparison with v3 baseline rows',
        '',
        f'- **Section denominator:** {cohort["parent_entries"]} candidate entries on Bodart pp. 124–171 '
        f'({cohort["field_engagement_entries"]} single-field engagements: `SCHLACHT`, `TREFFEN`, `GEFECHT`).',
        f'- **Admitted engagements:** **{s["engagements"]}** ({s["image_checked_engagements"]} primary '
        f'image-checked, {s["ocr_candidate_engagements"]} unchanged OCR candidates), up from '
        f'**{v3s["engagements"]}** rows in `bodart-ratings-v3`.',
        f'- **Command labels:** **{s["labels"]}** canonical labels across **{s["components"]}** connected '
        f'opponent components (largest component: **{s["largest_component_labels"]}** labels), vs '
        f'{v3s["labels"]} labels in {v3s["components"]} components in the v3 subset.',
        f'- **Ordered labels (`≥ 2` appearances):** {s["labels_ge_2"]} ({s["labels_ge_3"]} also meet `≥ 3`).',
        f'- **Fitted force slope (`beta`):** `{run["model"]["beta"]:.6f}` (image-checked-only: '
        f'`{run["sensitivities"]["image_checked_only"]["model"]["beta"]:.6f}`; '
        f'v3 16-row baseline: `{run["sensitivities"]["v3_baseline_16"]["model"]["beta"]:.6f}`).',
        '',
        '## Major OCR corrections and genuine exclusions',
        '',
        '- **Force-size OCR corrections fixed:** Ramillies (`BL147-002`, Marlborough `80,000 → 60,000`), '
        'Turin (`BL149-003`, Burgund `48,000 → 42,000`), Propoisk / Lesnaya (`BL156-014`, Lewenhaupt '
        '`18,000 → 13,000`, plus missing winner Menczikoff), Schellenberg (`BL136-020`, Marlborough '
        '`26,000 → 25,000`), and Faltschi (`BL165-017`, Mehmet Pascha `860,000 → 260,000`, reused from v3).',
        '- **Genuine joint commands kept excluded (2 `SCHLACHT`):** Höchstädt / Blenheim (`BL137-012`, '
        'Marlborough & Eugen vs Tallard & Max Emmanuel) and Oudenarde (`BL154-002`, Marlborough & Eugen).',
        '- **Genuine printed indecisive kept excluded (1 `SCHLACHT`):** Luzzara (`BL127-012`, '
        '*Unentschiedene Schlacht*).',
        '- **Unchecked OCR exclusions retained:** 14 single-field engagements on the remaining 24 '
        'unchecked pages stay in the ledger with their exact flags.',
        '',
        f'## Leave-one-year-out held-out evaluation ({min(s["years"])}–{max(s["years"])})',
        '',
        f'Small-sample development diagnostic across {len(run["folds"])} calendar-year folds ({s["engagements"]} rows). '
        f'Cold-label coverage in held-out rows: **{cold["2"]}** with both labels seen in training, '
        f'**{cold["1"]}** with one label seen, **{cold["0"]}** with neither seen.',
        '',
        '| Model | Battle log loss | Battle Brier | Year-weighted log loss | Year-weighted Brier |',
        '| --- | ---: | ---: | ---: | ---: |',
        f'| Force + command labels | {bw["commander"]["log_loss"]:.6f} | {bw["commander"]["brier"]:.6f} | '
        f'{yw["commander"]["log_loss"]:.6f} | {yw["commander"]["brier"]:.6f} |',
        f'| Force only | {bw["force_only"]["log_loss"]:.6f} | {bw["force_only"]["brier"]:.6f} | '
        f'{yw["force_only"]["log_loss"]:.6f} | {yw["force_only"]["brier"]:.6f} |',
        f'| Equal odds (0.5) | {bw["equal_odds"]["log_loss"]:.6f} | {bw["equal_odds"]["brier"]:.6f} | '
        f'{yw["equal_odds"]["log_loss"]:.6f} | {yw["equal_odds"]["brier"]:.6f} |',
        '',
        '## Provisional within-component orders (`≥ 2` appearances)',
        '',
        'Intervals are marginal 95% Laplace intervals conditional on the model and data; they omit OCR, '
        'identity, campaign-dependence, and selection uncertainty. Components have no common scale.',
        '',
        '| Comp | Rank | Label | W–L | Checked | Theta | 95% interval | ≥3? | SD 0.5 / SD 2 / Chk-only rank |',
        '| ---: | ---: | --- | :---: | :---: | ---: | :---: | :---: | :---: |',
    ]
    for e in run['estimates']:
        if not e['ordered']:
            continue
        r05 = sens_sd05.get(e['unit']) or '—'
        r2 = sens_sd2.get(e['unit']) or '—'
        rchk = sens_chk.get(e['unit']) or '—'
        lines.append(
            f'| {e["component"]} | {e["component_rank"]} | {e["display_label"]} | '
            f'{e["wins"]}–{e["losses"]} | {e["checked_appearances"]}/{e["appearances"]} | '
            f'{e["theta"]:+.3f} | [{e["ci95_low"]:+.3f}, {e["ci95_high"]:+.3f}] | '
            f'{"yes" if e["meets_v1_min3"] else "no"} | {r05} / {r2} / {rchk} |'
        )
    lines += [
        '',
        '## Scoped Bodart index alias groups (6)',
        '',
        '| Group | Canonical unit | Consolidated normalized variants | Admitted appearances |',
        '| --- | --- | --- | ---: |',
    ]
    for g in cohort['alias_groups']:
        lines.append(f'| {g["name"]} | `{g["canonical_unit"]}` | {", ".join(f"`{m}`" for m in g["members"])} | {g["appearances"]} |')
    lines += [
        '',
        '## Provenance',
        '',
        f'- Design & admission: [`{DESIGN}`](../{DESIGN})',
        f'- Image checks (41 entries on 24 pages): [`{IMAGE_CHECKS}`](../{IMAGE_CHECKS})',
        f'- Alias manifest (6 groups): [`{ALIASES}`](../{ALIASES})',
        f'- Prepared cohort & 140-entry ledger: [`{COHORT}`](../{COHORT})',
        f'- Machine-readable estimates: [`{CSV_OUT}`](../{CSV_OUT})',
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
            require(cohort == read_json(root / COHORT), 'cannot revise fitted cohort')
        write_json(root / COHORT, cohort)
        print('1701-1714 cohort prepared:', cohort['summary'], '; no fit')
        return
    require(cohort == read_json(root / COHORT), 'prepared cohort changed')
    if args.run:
        write_json(root / RUN, execute(root, cohort))
    run = read_json(root / RUN)
    verify(root, cohort, run)
    md, csv_data = report(cohort, run), syw.csv_text(run)
    if args.write or args.run:
        (root / REPORT).write_text(md, encoding='utf-8')
        (root / CSV_OUT).write_text(csv_data, encoding='utf-8')
    else:
        require((root / REPORT).read_text(encoding='utf-8') == md, 'report differs')
        require((root / CSV_OUT).read_text(encoding='utf-8') == csv_data, 'CSV differs')
    print(f'Bodart 1701-1714 v1: {cohort["summary"]["engagements"]} rows '
          f'({cohort["summary"]["image_checked_engagements"]} image-checked); saved run primary-verified.')


if __name__ == '__main__':
    main()
