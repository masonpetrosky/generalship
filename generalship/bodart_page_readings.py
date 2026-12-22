"""Bodart's land battles of 1716-1748, 1764-1791 and 1816-1905, read from the page scans. Fits no model."""

import argparse
import csv
import io
import re
from collections import Counter
from functools import partial
from pathlib import Path

from . import bodart_common as bc
from . import bodart_louis_xiv as lx
from . import bodart_ratings as v1
from . import bodart_tyw as tyw
from .sources import digest, read_csv, read_json

SOURCES = 'data/bodart/page-readings-v1/sources.json'
CHECKS = 'data/bodart/page-readings-v1/image-checks.json'
V6_COHORT = 'data/bodart/ratings-v6/cohort.json'
V6_LEFT_OUT = 'data/bodart/ratings-v6/left-out.json'
DOC = 'docs/bodart-page-readings-v1.md'
REPORT = 'artifacts/bodart-page-readings-v1.md'
TABLE = 'artifacts/bodart-page-readings-v1.csv'
CORRECTIONS = 'artifacts/bodart-page-readings-v1-corrections.csv'
V6_CHANGES = 'artifacts/bodart-page-readings-v1-v6-changes.csv'

PERIODS = (('1716–1748', 1716, 1748), ('1764–1791', 1764, 1791), ('1816–1904', 1816, 1904), ('1905', 1905, 1905))
PAGES = ((172, 212), (249, 268), (489, 599))
ERRATA_PAGES = (915, 916)
BATTLE_WORDS = (*lx.FIELD_TYPES, 'KÄMPFE')
# Land battles on the same pages from 1715, 1762, 1792 and 1815.
OUTSIDE = {'BL172-002', 'BL172-009', 'BL249-001', 'BL249-010', 'B268d', 'B489a', 'B489b'}
MISSED = 'BL177-022'  # Francavilla 1719: the machine read "SCHLAjCHT" and made no entry for it.
PRINTED_SUM_ERRORS = {('BL523-028', 'loser_personnel')}  # Shiloh: 36.000 + 4.400 is printed as 40.000.
SIDES = ('winner', 'loser')
LOSS_TYPES = {'gesamt_verlust', 'tot_u_verw', 'unqualified_verl', 'missing'}
JOINT_SIDES = (*SIDES, 'both')
MACHINE_FIELDS = {'year': 'year', 'date': 'date_reading', 'type': 'type_reading', 'place': 'place',
                  'winner_commander': 'winner_commander_text', 'loser_commander': 'loser_commander_text',
                  'winner_personnel': 'winner_personnel', 'loser_personnel': 'loser_personnel'}
FIELD_NAMES = {'year': 'Year', 'date': 'Date', 'type': 'Kind of battle', 'place': 'Place',
               'commander': 'Commander', 'personnel': 'Troop number'}
REASONS = {'undecided': 'Printed as undecided', 'joint_command': 'Two commanders on one side',
           'missing_commander': 'A commander is not named', 'missing_personnel': 'A troop number is not printed',
           'other_kind': 'The heading says `KÄMPFE` (fights) instead of naming a battle'}
STATUS = {'in_v6': 'in v6', 'left_out': 'on v6\'s left-out list', 'new': 'not in v6'}

require = partial(bc.require, prefix='Bodart page readings')


def source_registry_with_page_readings(root):
    registry = lx.source_registry_with_louis_xiv(root)
    for source in read_json(root / SOURCES)['sources']:
        require(source['id'] not in registry, 'duplicate source id: ' + source['id'])
        path = root / source['path']
        require(path.is_file() and digest(path) == source['sha256'], 'source hash mismatch: ' + source['id'])
        registry[source['id']] = source
    return registry


def period(year):
    return next((name for name, first, last in PERIODS if first <= year <= last), None)


def machine_rows(root):
    """The machine table's rows for the land battles on these pages, without those dated outside the periods."""
    rows = {r['id']: r for r in read_csv(root / tyw.BULK_CSV)
            if r['naval'] != 'True' and any(first <= int(r['page']) <= last for first, last in PAGES)
            and any(word in r['type_reading'] for word in BATTLE_WORDS)}
    require(OUTSIDE <= set(rows), 'a battle outside the periods is not on these pages')
    return {i: r for i, r in rows.items() if i not in OUTSIDE}


def check_entry(c, registry):
    """One reading against its scans, Bodart's errata and Bodart's own sums."""
    for cite in (c, *([c['continued_on']] if c['continued_on'] else []), *c['corrections']):
        source = registry[cite['source_id']]
        require(cite['source_sha256'] == source['sha256'] and source['path'].endswith(f'/p{cite["page"]:03d}.jpg'),
                'page scan: ' + c['id'])
    require(f'{c["page"]:03d}' in c['id'] and period(c['year'])
            and any(word in c['type'] for word in BATTLE_WORDS), 'outside the frame: ' + c['id'])
    for fix in c['corrections']:
        require(fix['page'] in ERRATA_PAGES and fix['quote'] and fix['body_text_value'] != fix['corrected_value']
                and c.get(fix['field'], fix['corrected_value']) == fix['corrected_value'], 'erratum: ' + c['id'])
    require(c['joint_command'] == (c['joint_command_side'] in JOINT_SIDES), 'joint command: ' + c['id'])
    for side in SIDES:
        require(c[side] and c[side + '_loss_type'] in LOSS_TYPES
                and (c[side + '_loss'] is None) == (c[side + '_loss_type'] == 'missing'), 'loss type: ' + c['id'])
        for field in (side + '_personnel', side + '_loss'):
            total, parts = c[field], c[field + '_parts']
            require(total is None or total > 0, 'number: ' + c['id'])
            require(parts is None or sum(parts) == total or (c['id'], field) in PRINTED_SUM_ERRORS, 'sum: ' + c['id'])


def load(root):
    """All readings and the machine rows they check. Every land battle on these pages needs exactly one reading."""
    root = Path(root)
    registry = source_registry_with_page_readings(root)
    checks, machine = read_json(root / CHECKS)['entries'], machine_rows(root)
    ids = [c['id'] for c in checks]
    require(len(set(ids)) == len(ids) and set(ids) == set(machine) | {MISSED}, 'every land battle needs one reading')
    require(not set(ids) & set(read_json(root / v1.RESERVATION)['reserved_final']), 'a reserved battle was read')
    for c in checks:
        check_entry(c, registry)
    return checks, machine


def exclusion_reason(check):
    """Why neither entry rule used so far would take this battle into the ratings; None if at least one would."""
    if check['undecided']:
        return 'undecided'
    return lx.exclusion_reason(check) or (None if any(w in check['type'] for w in lx.FIELD_TYPES) else 'other_kind')


def use(check):
    """'ready' for the first list's rule (a plain SCHLACHT, TREFFEN, GEFECHT or REITERGEFECHT), 'mixed_kind' for the wider
    rule of the lists read from the pages for 1618-1697, or 'not_usable'."""
    if exclusion_reason(check):
        return 'not_usable'
    return 'ready' if check['type'] in v1.TYPES else 'mixed_kind'


def origin(check, machine):
    """How the battle relates to the machine table's land battles of the three periods."""
    if check['id'] == MISSED:
        return 'missed'
    if check['year'] > PERIODS[2][2]:
        return 'after_1904'
    row = machine[check['id']]
    if not row['type_reading'].startswith(lx.FIELD_TYPES):
        return 'other_first_word'
    return 'listed' if row['year'] and period(int(row['year'])) == period(check['year']) else 'year_misread'


def printed(check, field):
    """The value the entry itself prints, before Bodart's errata."""
    return next((f['body_text_value'] for f in check['corrections'] if f['field'] == field), check[field])


def differs(field, machine, reading):
    """Whether a machine value misses the page's, ignoring spacing and punctuation."""
    if field == 'year' or field.endswith('_personnel'):
        return machine != ('' if reading is None else str(reading))
    drop = {'date': r'\D', 'type': r'\s'}.get(field, r'[\W_]')
    return re.sub(drop, '', machine).casefold() != re.sub(drop, '', reading or '').casefold()


def machine_corrections(checks, machine):
    """Every value of the machine table that the page contradicts or fills in."""
    out = []
    for c in checks:
        base = {'id': c['id'], 'page': c['page'], 'year': c['year'], 'place': c['place']}
        if c['id'] == MISSED:
            out.append({**base, 'field': 'entry', 'change': 'added', 'machine': '', 'reading': c['type']})
            continue
        for field, column in MACHINE_FIELDS.items():
            old, new = machine[c['id']][column], printed(c, field)
            if differs(field, old, new):
                out.append({**base, 'field': field, 'change': 'corrected' if old else 'filled', 'machine': old, 'reading': new})
    return out


def v6_changes(check, row):
    """Every value of a battle in v6 that the page changes or fills in, under v6's own field names. Errata are applied."""
    fields = [('', 'place', 'place')]
    for side, letter in zip(SIDES, 'ab' if row['y'] else 'ba'):
        fields += [(side, letter + '_raw', side + '_commander'), (side, 'personnel_' + letter, side + '_personnel'),
                   (side, 'loss_' + letter, side + '_loss')]
    out = []
    for side, column, field in fields:
        old, new = row[column], check[field]
        if old != new:
            spacing = isinstance(old, str) and not differs(field, old, new)
            out.append({'id': check['id'], 'page': check['page'], 'year': check['year'], 'place': check['place'], 'side': side,
                        'field': column, 'change': 'filled' if old is None else 'spacing' if spacing else 'corrected',
                        'v6': old, 'reading': new, 'loss_type': check[field + '_type'] if field.endswith('_loss') else ''})
    return out


def compare_v6(checks, root):
    """v6's values for each battle it shares with these readings, and its list of battles it missed."""
    rows = {r['id']: r for r in read_json(root / V6_COHORT)['rows']}
    left_out = read_json(root / V6_LEFT_OUT)
    shared = []
    for c in checks:
        if c['id'] in rows:
            old = rows[c['id']]
            require(old['year'] == c['year'], 'year in v6: ' + c['id'])
            shared.append({
                'id': c['id'], 'year': c['year'], 'place': c['place'], 'v6_checked': old['personnel_checked'],
                'v6_forces': lx.winner_loser_forces(old), 'forces': [c['winner_personnel'], c['loser_personnel']],
                'v6_losses': bool(old['loss_a'] and old['loss_b']), 'changes': v6_changes(c, old),
                'reason': exclusion_reason(c)})
    ids = {c['id'] for c in checks}
    return {'shared': shared,
            'left_out': {b['id'] for g in left_out['groups'] for b in g['battles']} & ids,
            'joint': {b['id'] for b in left_out['joint_commands']['battles']} & ids,
            'left_out_total': sum(len(g['battles']) for g in left_out['groups']),
            'joint_total': len(left_out['joint_commands']['battles'])}


def status(check, v6):
    if any(s['id'] == check['id'] for s in v6['shared']):
        return 'in_v6'
    return 'left_out' if check['id'] in v6['left_out'] else 'new'


def analyse(root):
    """Everything the report and tables show, from the readings and earlier files."""
    root = Path(root)
    checks, machine = load(root)
    v6 = compare_v6(checks, root)
    return {'checks': checks, 'machine': machine, 'v6': v6, 'status': {c['id']: status(c, v6) for c in checks},
            'corrections': machine_corrections(checks, machine), 'sources': len(read_json(root / SOURCES)['sources'])}


def as_csv(rows, columns):
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=columns, lineterminator='\n', extrasaction='ignore')
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue()


def render_table(data):
    side_fields = ('', '_commander', '_commander_fallen', '_personnel', '_engaged', '_loss', '_loss_type')
    columns = ['id', 'page', 'year', 'date', 'type', 'place', 'size_class', *(s + f for s in SIDES for f in side_fields),
               'undecided', 'joint_command_side', 'office_only_side', 'v6_status', 'use', 'reason', 'errata', 'note',
               'source_id', 'source_sha256', 'scan_url']
    return as_csv(({**c, 'v6_status': data['status'][c['id']], 'use': use(c), 'reason': exclusion_reason(c),
                    'errata': '; '.join(f'{f["field"]}: {f["body_text_value"] or "not printed"} → '
                                        f'{f["corrected_value"] or "delete"} (p. {f["page"]})' for f in c['corrections']),
                    'scan_url': f'https://archive.org/download/bub_gb_A0kNAAAAYAAJ/page/n{c["page"] + 1}.jpg'}
                   for c in data['checks']), columns)


def render_corrections(data):
    return as_csv(data['corrections'], ['id', 'page', 'year', 'place', 'field', 'change', 'machine', 'reading'])


def render_v6_changes(data):
    return as_csv((f for s in data['v6']['shared'] for f in s['changes']),
                  ['id', 'page', 'year', 'place', 'side', 'field', 'change', 'v6', 'reading', 'loss_type'])


def number(value):
    return 'not printed' if value is None else f'{value:,}'


def shown(value, empty):
    return empty if value is None else number(value) if isinstance(value, int) else value


def period_rows(data):
    """One line per period, then the total: battles read, and how many the next ratings version could use."""
    rows = []
    for name in (*(p[0] for p in PERIODS), 'Total'):
        group = [c for c in data['checks'] if name in ('Total', period(c['year']))]
        cells = [len(group), sum(data['status'][c['id']] == 'in_v6' for c in group)]
        fresh = Counter(use(c) for c in group if data['status'][c['id']] != 'in_v6')
        rows.append(f'| {name} | ' + ' | '.join(
            str(n) for n in (*cells, *(fresh[k] for k in ('ready', 'mixed_kind', 'not_usable')))) + ' |')
    return rows


def render_report(data):
    checks, status_of, v6, fixes = data['checks'], data['status'], data['v6'], data['corrections']
    by_id = {c['id']: c for c in checks}
    fresh = [c for c in checks if status_of[c['id']] != 'in_v6']
    ready = [c for c in fresh if use(c) == 'ready']
    mixed = [c for c in fresh if use(c) == 'mixed_kind']
    shared = v6['shared']
    wrong = [s for s in shared if s['forces'] != s['v6_forces']]
    checked = sum(s['v6_checked'] for s in shared)
    changes = [f for s in shared for f in s['changes']]
    kinds = Counter(f['change'] for f in changes)
    garbled = [f for f in changes if f['field'].endswith('_raw') and f['change'] == 'corrected' and not by_id[f['id']]['joint_command']]
    with_losses = {i for i, c in by_id.items() if c['winner_loss'] and c['loser_loss']}
    origins = Counter(origin(c, data['machine']) for c in checks)
    counts = Counter((f['field'].rpartition('_')[2], f['change']) for f in fixes)
    numbers = [f for f in fixes if f['field'].endswith('_personnel') and f['change'] != 'filled']
    fought = [c for c in checks if c['winner_engaged'] and c['loser_engaged']]
    engaged = [c for c in fought if c['winner_engaged'] != c['winner_personnel']]
    flipped = [c for c in engaged if (c['winner_personnel'] > c['loser_personnel']) != (c['winner_engaged'] > c['loser_engaged'])]
    pages = {c['page'] for c in checks} | {c['continued_on']['page'] for c in checks if c['continued_on']}

    short = {c['id']: f'{c["place"].partition(" (")[0]} {c["year"]}' for c in checks}
    twice = {label for label, n in Counter(short.values()).items() if n > 1}

    def name(c):
        label = short[c['id']]
        return f'{label} ({by_id[c["id"]]["date"]})' if label in twice else label

    def wrong_in_v6(f):
        side = SIDES.index(f['field'].partition('_')[0])
        return any(s['id'] == f['id'] and s['v6_forces'][side] != s['forces'][side] for s in wrong)

    def listed(field):
        return [f for f in fixes if f['field'] == field and f['change'] != 'filled']

    others = [f for f in numbers if not wrong_in_v6(f)]
    return '\n'.join([
        '# Bodart\'s land battles of 1716–1748, 1764–1791 and 1816–1905, read from the pages',
        '',
        f'All {len(checks)} land battles Bodart prints for these years are now read from the page scans. '
        f'**{len(ready)} battles that the current ratings (v6) miss are ready for the next version**, and {len(mixed)} more if '
        f'mixed kinds of battle are let in. {len(wrong)} battles already in v6 have a wrong troop number.',
        '',
        'No rating model was fitted here, and v6 is unchanged. The work is primary-verified: the agent that read the pages '
        'also checked them, and nobody else has reviewed it.',
        '',
        '## Counts by period',
        '',
        '| Period | Battles read | Already in v6 | New and ready | New, mixed kind | New, not usable |',
        '|---|---:|---:|---:|---:|---:|',
        *period_rows(data),
        '',
        f'- **Ready** means Bodart prints a winner, one commander and a troop total for each side, and calls it simply a '
        f'`SCHLACHT`, `TREFFEN`, `GEFECHT` or `REITERGEFECHT`. This is the entry rule of the first ratings list. '
        f'{sum(status_of[c["id"]] == "left_out" for c in ready)} of the {len(ready)} were already on v6\'s '
        f'[list of battles it missed](../{V6_LEFT_OUT}).',
        '- **Mixed kind** means the heading adds another word, such as `ÜBERFALL` (surprise attack) or `KAPITULATION`. The first '
        'list refused these. The two lists read from the pages for 1618–1697 took them, so v6 has three.',
        f'- **Where the {len(checks)} come from:** the machine table lists {origins["listed"]} battles for the three periods. The '
        f'other {len(checks) - origins["listed"]} are {origins["year_misread"]} whose year it misread or lost, '
        f'{origins["other_first_word"]} whose heading starts with another word, {name(by_id[MISSED])}, which it missed, and the '
        f'{origins["after_1904"]} battles of 1905 that close the Russo-Japanese War on p. 599.',
        '',
        '## Battles already in v6',
        '',
        f'v6 has {len(shared)} of these battles, all in the right year. It had {checked} of them with checked troop numbers, and '
        f'this reading agrees with all {checked}. Of the other {len(shared) - checked}, {len(wrong)} are wrong:',
        '',
        '| Battle | Winner in v6 | Winner on the page | Loser in v6 | Loser on the page |',
        '|---|---:|---:|---:|---:|',
        *(f'| {name(s)} | ' + ' | '.join(
            f'{number(old)} | **{number(new)}**' if old != new else f'{number(old)} | {number(new)}'
            for old, new in zip(s['v6_forces'], s['forces'])) + ' |' for s in wrong),
        '',
        *(f'- **One battle should leave.** For {name(s)}, Bodart names two commanders on the winning side.'
          for s in shared if s['reason']),
        *(f'- **One is a mixed kind.** {name(by_id[s["id"]])} is headed `{by_id[s["id"]]["type"]}`; the machine read only '
          f'`{data["machine"][s["id"]]["type_reading"]}`.' for s in shared if use(by_id[s['id']]) == 'mixed_kind'),
        f'- **Names:** {len(garbled)} of the {2 * len(shared)} commander names in v6\'s list for these battles have misread or '
        'stray letters. The table has the printed names.',
        f'- **Losses:** v6 has losses for {sum(s["v6_losses"] for s in shared)} of its {len(shared)} battles here. The pages give '
        f'both sides\' losses for {sum(s["id"] in with_losses for s in shared)} of them, and for '
        f'{sum(c["id"] in with_losses for c in ready)} of the {len(ready)} new ones.',
        f'- **Every change:** [this file]({Path(V6_CHANGES).name}) lists the old and new value of each place, commander, troop '
        f'number and loss that the pages change in v6: {kinds["corrected"]} corrected, {kinds["filled"]} filled in, and '
        f'{kinds["spacing"]} where only spaces or punctuation differ. Bodart\'s errata are applied.',
        f'- **Left-out list:** {len(v6["left_out"])} of its {v6["left_out_total"]} battles fall in these years, and the pages '
        f'confirm that v6 should have had all {len(v6["left_out"])}. They also confirm {len(v6["joint"])} of the '
        f'{v6["joint_total"]} battles it rightly refused for two commanders: '
        + ', '.join(name(c) for c in checks if c['id'] in v6['joint']) + '.',
        '- **Named only by office:** ' + '; '.join(
            f'{c[c["office_only_side"] + "_commander"]} ({name(c)}, {STATUS[status_of[c["id"]]]})'
            for c in checks if c['office_only_side']) + '.',
        '',
        '## Corrections to the machine table',
        '',
        f'The [machine table](bodart-bulk-v1.md) has {len(data["machine"])} of these battles. The pages change {len(fixes) - 1} of '
        'its values, and [this file lists every change](bodart-page-readings-v1-corrections.csv).',
        '',
        '| Field | Misread | Left blank |',
        '|---|---:|---:|',
        *(f'| {label} | {counts[key, "corrected"]} | {counts[key, "filled"]} |'
          for key, label in FIELD_NAMES.items()),
        '',
        'A place or commander counts as misread when any letter differs, so most of those are small slips. The machine never swapped '
        'winner and loser.',
        '',
        '**Years**',
        '',
        '| Battle | Machine | Page |',
        '|---|---:|---:|',
        *(f'| {f["place"].partition(" (")[0]} (p. {f["page"]}) | {f["machine"] or "blank"} | {f["reading"]} |'
          for f in fixes if f['field'] == 'year'),
        '',
        '**Kinds of battle**',
        '',
        *(f'- {f["place"]} {f["year"]}: `{f["machine"]}` → `{f["reading"]}`' for f in listed('type')),
        '',
        f'**Troop numbers.** {len(numbers) - len(others)} of the {len(numbers)} misread numbers are in the v6 table above. '
        f'These are the other {len(others)}:',
        '',
        '| Battle | Side | Machine | Page |',
        '|---|---|---:|---:|',
        *(f'| {name(f)} | {f["field"].partition("_")[0]} | {number(int(f["machine"]))} | {number(f["reading"])} |'
          for f in others),
        '',
        '**Places**',
        '',
        '; '.join(f'{f["machine"].rstrip(".")} → {f["reading"]}' for f in listed('place')) + '.',
        '',
        '## Bodart\'s own errata',
        '',
        f'{sum(len(c["corrections"]) for c in checks)} lines on pp. 915–916 concern these battles. The data file keeps both values. '
        'Size classes run from (1.), the largest battles, to (6.).',
        '',
        '| Battle | What changes | Printed in the entry | Corrected |',
        '|---|---|---|---|',
        *(f'| {name(c)} | {f["field"].replace("_", " ")} | {shown(f["body_text_value"], "nothing")} | '
          f'{shown(f["corrected_value"], "delete")} |' for c in checks for f in c['corrections']),
        '',
        'Only two touch what the ratings use: Melegnano loses its single commander, and Liao-jang\'s Japanese loss rises from 17,500 '
        'to 24,000. Solferino\'s French loss is split differently, but its total stays.',
        '',
        '## What stays unknown',
        '',
        f'{sum(bool(exclusion_reason(c)) for c in checks)} battles cannot be used as they stand:',
        '',
        '| Reason | Battles |',
        '|---|---|',
        *(f'| {label} | ' + ', '.join(name(c) for c in checks if exclusion_reason(c) == key) + ' |'
          for key, label in REASONS.items()),
        '',
        f'{len(checks) - len(with_losses)} battles lack a printed loss for one side: '
        + ', '.join(name(c) for c in checks if c['id'] not in with_losses) + '. Nothing was filled in from other books.',
        '',
        '## Before using these numbers',
        '',
        f'- **Totals are not always the troops that fought.** For {len(engaged)} battles Bodart also prints how many took part on '
        f'each side, and the table keeps both numbers. In {len(flipped)} of them the larger side changes: '
        + ', '.join(f'{name(c)} ({number(c["winner_personnel"])} against {number(c["loser_personnel"])} in all, '
                    f'{number(c["winner_engaged"])} against {number(c["loser_engaged"])} engaged)' for c in flipped) + '. For '
        + ', '.join(name(c) for c in fought if c not in engaged) + ' he prints only the troops that took part, so the table uses '
        'those as the total.',
        '- **Bodart\'s arithmetic slips are kept.** Where his printed percentages do not fit his own numbers, the note says so. At '
        'Chancellorsville and the second Bull Run they imply a losing army 10,000 smaller than he prints.',
        '- **This is one compiler.** The readings show what Bodart printed in 1908, not whether he was right.',
        '',
        '## Files',
        '',
        '- [The table](bodart-page-readings-v1.csv), one row per battle with its page and scan',
        '- [Every change to the machine table](bodart-page-readings-v1-corrections.csv)',
        f'- [Every change to v6\'s values]({Path(V6_CHANGES).name})',
        f'- [Full readings](../{CHECKS}) with force and loss parts, printed percentages and errata',
        f'- [How the pages were read](../{DOC})',
        f'- [Page scans added](../{SOURCES}): {data["sources"]}. The readings use {len(pages)} battle pages, '
        f'{len(pages) + len(ERRATA_PAGES) - data["sources"]} of them already in the repository, and errata pp. 915–916.',
        '',
    ])


OUTPUTS = {REPORT: render_report, TABLE: render_table, CORRECTIONS: render_corrections, V6_CHANGES: render_v6_changes}


def write(root):
    data = analyse(root)
    for path, render in OUTPUTS.items():
        (Path(root) / path).write_text(render(data), encoding='utf-8')


def verify(root):
    data = analyse(root)
    for path, render in OUTPUTS.items():
        require((Path(root) / path).read_text(encoding='utf-8') == render(data), 'out of date: ' + path)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', default='.', help='Repository root')
    parser.add_argument('--write', action='store_true', help='Rewrite the report and the tables')
    args = parser.parse_args(argv)
    (write if args.write else verify)(args.root)
    print(('Wrote ' if args.write else 'Verified ') + ', '.join(OUTPUTS) + '.')


if __name__ == '__main__':
    main()
