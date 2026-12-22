"""Bodart ratings v7: v6's model on every usable land battle of the book that has been read, matched to its index.

The design is docs/bodart-ratings-v7.md. `--prepare` builds the battle list, `--run` makes the single fit, the
shuffled-name tests and the test of v6 on battles it never saw, `--write` rewrites the report and table, and the
default action fits everything again (apart from most shuffles) and compares it with the saved run.
"""

import math
import random
import re
import subprocess
import unicodedata
from collections import Counter, defaultdict
from functools import partial
from itertools import compress
from pathlib import Path

from . import bodart_commander_robustness as rb
from . import bodart_common as bc
from . import bodart_graded as graded
from . import bodart_louis_xiv as lx
from . import bodart_nation_confounding as nc
from . import bodart_page_readings as pr
from . import bodart_ratings as v1
from . import bodart_ratings_v6 as v6
from . import bodart_tyw as tyw
from .parallel import pmap
from .sources import digest, read_csv, read_json

SOURCES = 'data/bodart/ratings-v7/sources.json'
INDEX = 'data/bodart/ratings-v7/index.json'
READINGS = 'data/bodart/ratings-v7/readings.json'
LOSSES = 'data/bodart/ratings-v7/losses.json'
IDENTITIES = 'data/bodart/ratings-v7/identities.json'
NATIONS = 'data/bodart/ratings-v7/nations.json'
COHORT = 'data/bodart/ratings-v7/cohort.json'
DESIGN = 'docs/bodart-ratings-v7.md'
RUN = 'artifacts/bodart-ratings-v7.json'
REPORT = 'artifacts/bodart-ratings-v7.md'
CSV_OUT = 'artifacts/bodart-ratings-v7.csv'

SIDES, RESULTS, MIN_BATTLES, MODELS = v6.SIDES, v6.RESULTS, v6.MIN_BATTLES, v6.MODELS
NAPOLEON = 'Napoleon I., Kaiser d. Franzosen'
SETTINGS = {**v6.SENSITIVITIES, 'plain_kinds_only': v6.RATING}
SUBSETS = {**v6.SUBSETS, 'plain_kinds_only': lambda r: r['kind'] in v1.TYPES}
SHUFFLES, RECHECKED_SHUFFLES, TOLERANCE = v6.SHUFFLES, v6.RECHECKED_SHUFFLES, v6.TOLERANCE
UNSEEN_TEST = ('no_napoleon', 'unseen', 'decade')  # v6's battles in, new battles out; names shuffled as in v6
SIMULATED_DRAWS = 1000

require = partial(bc.require, prefix='Bodart v7')


# ---------- who commanded: Bodart's printed index ----------

def letters(text):
    """Lower-case letters and digits only, without accents; "von" is read as "v."."""
    text = re.sub(r'\bvon\b', 'v', text.casefold().replace('ß', 'ss'))
    return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFKD', text).encode('ascii', 'ignore').decode())


def surname(entry):
    """What an index entry prints before the first comma, or before the nationality where the comma is missing."""
    return letters(re.sub(r'\(.*?\)', '', re.split(r',| (?=(?:russ|hann|franz|türk)\b)', entry)[0]))


def index_entries(document):
    """{entry: the pages it lists}."""
    lines = [line.split(' | ') for page in document['pages'] for line in page['entries']]
    entries = {entry: [int(n) for n in numbers.split()] for entry, numbers in lines}
    require(len(entries) == len(lines), 'an index entry is listed twice')
    return entries


def sides_by_hand(people):
    """{(battle id, side): commander} for every side the rule does not settle."""
    groups = [g for key in ('two_entries_fit', 'page_missing_from_entry', 'no_entry') for g in people[key]]
    groups += [{'commander': name, 'sides': sides} for g in people['entries_split'] for name, sides in g['commanders'].items()]
    sides = [(tuple(side.split()), g['commander']) for g in groups for side in g['sides']]
    require(len(dict(sides)) == len(sides), 'a side is settled twice by hand')
    return dict(sides)


def entries_that_fit(people, entries, battle, side):
    """The index entries that list one of the battle's pages and whose surname is in the printed name."""
    first = {entry: group[0] for group in people['one_person_two_entries'] for entry in group}
    printed = letters(battle[side]['raw'])
    forms = [printed, *(printed.replace(letters(a), letters(b)) for a, b in people['spellings'].items() if letters(a) in printed)]
    return {first.get(entry, entry) for entry, pages in entries.items()
            if set(pages) & set(battle['pages']) and any(surname(entry) in form for form in forms)}


def commanders(people, entries, battles):
    """{(battle id, side): commander}. Exactly one index entry must fit, unless the side is settled by hand."""
    hand, split, out = sides_by_hand(people), {g['index_entry'] for g in people['entries_split']}, {}
    require(set(hand) <= {(b['id'], side) for b in battles for side in RESULTS}, 'a side settled by hand is not in the list')
    listing = defaultdict(dict)  # only the entries that can matter for a page, which saves a search of the whole index
    for entry, pages in entries.items():
        for page in pages:
            listing[page][entry] = pages
    for b in battles:
        near = {entry: pages for page in b['pages'] for entry, pages in listing[page].items()}
        for side in RESULTS:
            key, fits = (b['id'], side), entries_that_fit(people, near, b, side)
            require((len(fits) != 1 or fits <= split) if key in hand else len(fits) == 1, f'{len(fits)} index entries fit {key}')
            out[key] = hand[key] if key in hand else fits.pop()
        require(out[b['id'], 'winner'] != out[b['id'], 'loser'], 'one commander on both sides: ' + b['id'])
    return out


def check_hand_made(people, entries, battles):
    """Each decision made by hand is of the kind its list says, and every ranked commander has a reading name."""
    pages = {b['id']: set(b['pages']) for b in battles}
    for g in people['page_missing_from_entry']:
        require(all(not pages[side.split()[0]] & set(entries[g['commander']]) for side in g['sides']), 'the entry lists the page: ' + g['commander'])
    for g in people['two_entries_fit']:
        require(g['commander'] in entries, 'not an index entry: ' + g['commander'])
    split = [name for g in people['entries_split'] for name in g['commanders']]
    require(not set(entries) & {*split, *(g['commander'] for g in people['no_entry'])}, 'an index entry exists')
    require({e for group in people['one_person_two_entries'] for e in group} | {g['index_entry'] for g in people['entries_split']} <= set(entries),
            'unknown index entry')


# ---------- the battle list (no fitting) ----------

def add_sources(registry, root, path):
    """The registry with the sources of one more list, each checked against its file."""
    for source in read_json(root / path)['sources']:
        require(source['id'] not in registry, 'duplicate source id: ' + source['id'])
        file = root / source['path']
        require(file.is_file() and digest(file) == source['sha256'], 'source hash mismatch: ' + source['id'])
        registry[source['id']] = source
    return registry


def source_registry_with_v7(root):
    return add_sources(pr.source_registry_with_page_readings(root), root, SOURCES)


def check_reading(c, registry, loss_types=frozenset(pr.LOSS_TYPES)):
    """One of v7's own readings against its scan and its own fields."""
    source = registry[c['source_id']]
    require(source['sha256'] == c['source_sha256'] and source['path'].endswith(f'/p{c["page"]:03d}.jpg')
            and v6.page_of(c['id']) == c['page'], 'page scan: ' + c['id'])
    require(c['joint_command'] == (c['joint_command_side'] in pr.JOINT_SIDES), 'joint command: ' + c['id'])
    for side in RESULTS:
        loss, troops = c[side + '_loss'], c[side + '_personnel']
        require(c[side] and c[side + '_loss_type'] in loss_types and (loss is None) == (c[side + '_loss_type'] == 'missing')
                and (loss is None or troops is None or 0 < loss <= troops), 'numbers: ' + c['id'])


def printed_losses(root):
    """{battle id: a reading of its losses} where v6 has none, from the older lists and then v7's own."""
    return {c['id']: c for path in (tyw.CHECKS, lx.CHECKS, graded.LOSSES, LOSSES) for c in read_json(root / path)['entries']}


def from_v6(r, kind, losses, repairs):
    """A v6 battle that no later reading replaces, winner first."""
    b = {'id': r['id'], 'pages': [v6.page_of(r['id'])], 'kind': kind, 'year': r['year'], 'place': r['place'], 'origin': 'bodart-ratings-v6',
         **{k: r[k] for k in ('personnel_checked', 'source_id', 'source_sha256', 'locator', 'scan_url')}}
    for side, s in zip(RESULTS, SIDES if r['y'] else SIDES[::-1]):
        loss = losses.get(r['id'], {}) if r['loss_a'] is None or r['id'] in repairs['losses'] else None
        b[side] = {'raw': r[s + '_raw'], 'personnel': r['personnel_' + s], 'nation': r['nation_' + s],
                   'loss': r['loss_' + s] if loss is None else loss.get(side + '_loss'),
                   'loss_type': r['loss_type_' + s] if loss is None else loss.get(side + '_loss_type')}
    for fix in repairs['text'].get(r['id'], ()):
        place = fix['field'] == 'place'
        require((b['place'] if place else b[fix['field']]['raw']) == fix['machine'], 'garbled text: ' + r['id'])
        if place:
            b['place'] = fix['repaired']
        else:
            b[fix['field']]['raw'] = fix['repaired']
    return b


def from_reading(c, origin, old):
    """A battle read from its page, winner first. `old` is v6's version, which only supplies the nation codes."""
    continued = c.get('continued_on')
    b = {'id': c['id'], 'pages': [c['page'], *([continued['page']] if continued else [])], 'kind': c['type'], 'year': c['year'],
         'place': c['place'], 'origin': origin, 'personnel_checked': True, 'source_id': c['source_id'], 'source_sha256': c['source_sha256'],
         'locator': f'printed p. {c["page"]}, {c["place"]}',
         'scan_url': f'https://archive.org/details/bub_gb_A0kNAAAAYAAJ/page/n{c["page"] + 1}/mode/1up'}
    for side in RESULTS:
        b[side] = {'raw': c[side + '_commander'], 'personnel': c[side + '_personnel'], 'loss': c[side + '_loss'],
                   'loss_type': c[side + '_loss_type'], 'printed': c[side], 'nation': old[side]['nation'] if old else None}
    return b


def assemble(root, people, table):
    """Every battle the entry rule lets in: v6's, then the two sets of page readings, which replace or add."""
    text = defaultdict(list)
    for fix in people['garbled_text']:
        text[fix['id']].append(fix)
    repairs = {'text': text, 'losses': {c['id'] for c in read_json(root / LOSSES)['entries']}}
    losses, rows = printed_losses(root), read_json(root / v6.COHORT)['rows']
    out = {r['id']: from_v6(r, table[r['id']]['type_reading'], losses, repairs) for r in rows}
    for origin, path in (('bodart-page-readings-v1', pr.CHECKS), ('bodart-ratings-v7', READINGS)):
        for c in read_json(root / path)['entries']:
            if pr.use(c) == 'not_usable':
                out.pop(c['id'], None)
            else:
                out[c['id']] = from_reading(c, origin, out.get(c['id']))
    return [out[i] for i in sorted(out)]


def build_rows(battles, who, nations):
    by_hand = {(s['id'], s['side']): s for s in nations['sides']}
    rows = []
    for b in battles:
        pair = []
        for side in RESULTS:
            s, fixed = b[side], by_hand.pop((b['id'], side), None)
            require(fixed is None or (s['nation'] is None and s['printed'] == fixed['printed']), 'nation by hand: ' + b['id'])
            nation = fixed['nation'] if fixed else s['nation'] or nc.parse_bulk_nation(s['printed'])
            require(nation is not None, f'no nation for the {side} of {b["id"]}')
            pair.append({**{k: s[k] for k in ('raw', 'personnel', 'loss', 'loss_type')}, 'unit': who[b['id'], side], 'nation': nation})
        rows.append(v6.build_row(b['id'], *pair, **{k: b[k] for k in (
            'year', 'place', 'kind', 'origin', 'personnel_checked', 'source_id', 'source_sha256', 'locator', 'scan_url')}))
    require(not by_hand, 'a nation set by hand is not used')
    return rows


# ---------- every land battle in the book, and why it is or is not in the list ----------

def land_battles(table):
    """Headings with SCHLACHT, TREFFEN or GEFECHT that are not at sea, and the one the machine table missed."""
    return {i for i, r in table.items() if r['naval'] != 'True' and not r['type_reading'].startswith('SEE')
            and any(word in r['type_reading'] for word in lx.FIELD_TYPES)} | {pr.MISSED}


def left_out(root, table, rows, registry):
    """(the battles left out, each with its reason, and the number kept back for the final test)."""
    frame, listed, reserved = land_battles(table), {r['id'] for r in rows}, set(read_json(root / v1.RESERVATION)['reserved_final'])
    require(listed <= frame and not listed & reserved, 'a listed battle is reserved or is not a land battle')
    readings = {c['id']: c for path in (tyw.CHECKS, lx.CHECKS, pr.CHECKS, READINGS) for c in read_json(root / path)['entries']}
    require(not set(readings) & reserved, 'a reserved battle was read')
    joint = {b['id']: b for b in read_json(root / v6.LEFT_OUT)['joint_commands']['battles']}
    scanned = {int(m[1]) for s in registry.values() if s['id'].startswith('bodart-1908') and (m := re.search(r'/p(\d{3})\.jpg$', s['path']))}
    out = []
    for i in sorted(frame - listed - reserved, key=lambda i: (v6.page_of(i), i)):
        c, page = readings.get(i), v6.page_of(i)
        if c:
            reason = 'undecided' if c.get('undecided') else lx.exclusion_reason(c)
        else:
            reason = 'joint_command' if i in joint else 'page_not_scanned'
            require(i in joint or page not in scanned, 'a scanned battle was not read: ' + i)
        require(reason is not None, 'a usable battle is left out: ' + i)
        year = c['year'] if c else table[i]['year'] and int(table[i]['year']) or None
        out.append({'id': i, 'page': page, 'year': year, 'place': c['place'] if c else table[i]['place'], 'reason': reason})
    return out, len(frame & reserved), len(frame)


def winner_first(row):
    return SIDES if row['y'] else SIDES[::-1]


def v6_labels(old_rows, rows):
    """{commander: the same person's label in v6}, from the battles both lists have. It must be one to one."""
    old, same = {r['id']: r for r in old_rows}, {}
    for r in rows:
        if r['id'] in old:
            for s, t in zip(winner_first(r), winner_first(old[r['id']])):
                label = old[r['id']][t]
                require(same.setdefault(r[s], label) == label, 'v6 split this commander: ' + r[s])
    require(len(set(same.values())) == len(same), 'v6 joined two commanders')
    return same


def changes(old_rows, rows):
    """What differs from v6, in numbers."""
    old, new = {r['id']: r for r in old_rows}, {r['id']: r for r in rows}
    shared = [(old[i], new[i]) for i in old if i in new]

    def differing(field):
        return sum(any(a[field + s] != b[field + t] for s, t in zip(winner_first(a), winner_first(b))) for a, b in shared)

    fresh, known = [r for r in rows if r['id'] not in old], v6_labels(old_rows, rows)
    return {
        'v6_battles': len(old), 'shared_battles': len(shared), 'dropped': sorted(set(old) - set(new)), 'new_battles': len(fresh),
        'new_by_origin': dict(sorted(Counter(r['origin'] for r in fresh).items())),
        'new_by_known_commanders': {str(n): sum(sum(r[s] in known for s in SIDES) == n for r in fresh) for n in (2, 1, 0)},
        'shared_read_from_pages': sum(b['origin'] != 'bodart-ratings-v6' for _, b in shared),
        'shared_troop_numbers_changed': differing('personnel_'),
        'v6_battles_with_both_losses': sum(r['m_loss'] is not None for r in old_rows),
        'mixed_kinds': sum(r['kind'] not in v1.TYPES for r in rows),
    }


def prepare(root):
    root = Path(root)
    index, people, nations = (read_json(root / p) for p in (INDEX, IDENTITIES, NATIONS))
    registry, table = source_registry_with_v7(root), {r['id']: r for r in read_csv(root / tyw.BULK_CSV)}
    citations = v6.check_citations(registry, index, people, nations, read_json(root / LOSSES))
    for c in read_json(root / READINGS)['entries']:
        check_reading(c, registry)
    entries, battles = index_entries(index), assemble(root, people, table)
    check_hand_made(people, entries, battles)
    rows, old_rows = build_rows(battles, commanders(people, entries, battles), nations), read_json(root / v6.COHORT)['rows']
    summary = v6.summary_of(rows, NAPOLEON)
    ranked = {u for u, n in Counter(r[s] for r in rows for s in SIDES).items() if n >= MIN_BATTLES}
    require(ranked == set(people['names']) and len(set(people['names'].values())) == len(ranked), 'reading names of ranked commanders')
    require({r['nation_' + s] for r in rows for s in SIDES} == set(nations['names']), 'unnamed or unused nation code')
    out, reserved, frame = left_out(root, table, rows, registry)
    years = sorted({r['year'] for r in rows})
    groups = [years[g::rb.YEAR_GROUPS] for g in range(rb.YEAR_GROUPS)]
    return {
        'kind': 'bodart-ratings-v7-cohort',
        'version': 7,
        'input_sha256': {p: digest(root / p) for p in (
            v6.COHORT, v6.LEFT_OUT, pr.CHECKS, tyw.CHECKS, lx.CHECKS, graded.LOSSES, tyw.BULK_CSV, v1.RESERVATION, pr.SOURCES,
            SOURCES, INDEX, READINGS, LOSSES, IDENTITIES, NATIONS, DESIGN)},
        'changes': {**changes(old_rows, rows), 'index_entries': len(entries), 'sides_settled_by_hand': len(sides_by_hand(people)),
                    'nation_sides_set_by_hand': len(nations['sides']), 'citations_checked': citations},
        'ledger': {'land_battles': frame, 'listed': len(rows), 'reserved_for_final_test': reserved,
                   **dict(sorted(Counter(b['reason'] for b in out).items()))},
        'summary': summary,
        'left_out': out,
        'year_groups': groups,
        'rows': rb.with_year_groups(rows, groups),
    }


def prepare_before_fit(root):
    cohort = prepare(root)
    if (Path(root) / RUN).exists():
        require(bc.cohort_matches(cohort, read_json(Path(root) / COHORT), approx=True), 'a fitted battle list cannot change')
    return cohort


# ---------- v6 on battles it never saw ----------

def unseen_battles(old_rows, rows):
    """The battles v6 did not have, with v6's labels for the commanders it knew. The others count as average."""
    seen, label = {r['id'] for r in old_rows}, v6_labels(old_rows, rows)
    require(not {r[s] for r in rows for s in SIDES} & set(label.values()), 'a new label is also a v6 label')
    return [{**r, **{s: label.get(r[s], r[s]) for s in SIDES}} for r in rows if r['id'] not in seen]


def chances(train, battles, model):
    """The chance that side a wins each battle, from a model fitted to other battles. Reads no winner of `battles`."""
    fit = bc.fit_regularized_logistic(train, **rb.SPECS[model])
    return [bc.predict_regularized_logistic(fit, r) for r in battles]


def _shuffled_chances(i, shared):
    train, battles = shared
    return chances(rb.shuffle_names(train, 'decade', '/'.join(map(str, (rb.SEED, *UNSEEN_TEST, i)))), battles, 'tight')


def pass_rates(worlds, real, shuffled, draws=SIMULATED_DRAWS):
    """{world: how often the shuffled-name test would pass if the battles were decided by that world's chances}.

    All arguments are chances that side a wins; no recorded winner is read.
    """
    def parts(ps):  # log loss = base - the log-odds summed over the battles that side a won
        return -math.fsum(math.log1p(-p) for p in ps), [math.log(p / (1 - p)) for p in ps]

    (base, odds), others, out = parts(real), [parts(ps) for ps in shuffled], {}
    for world, truth in worlds.items():
        rng, passed = random.Random(f'{rb.SEED}/unseen/{world}'), 0
        for _ in range(draws):
            won = [rng.random() < p for p in truth]
            loss, losses = base - sum(compress(odds, won)), [b - sum(compress(z, won)) for b, z in others]
            passed += sum(x > loss for x in losses) >= rb.PASS_MARK * len(losses) and math.fsum(losses) / len(losses) > loss
        out[world] = passed / draws
    return out


def simulate(old_rows, rows, shuffles=SHUFFLES, draws=SIMULATED_DRAWS):
    """How well the test on unseen battles can tell the two worlds apart. Run before the fit, without any new winner."""
    train = v6.without_napoleon(old_rows)
    battles = [{k: v for k, v in r.items() if k not in ('y', 'm_loss', 'g_comp')} for r in v6.without_napoleon(unseen_battles(old_rows, rows))]
    by_model = {m: chances(train, battles, m) for m in ('nation', 'tight')}
    shuffled = pmap(_shuffled_chances, range(shuffles), (train, battles))
    return shuffled, {'draws': draws, **pass_rates({'nation_only': by_model['nation'], 'v6_is_right': by_model['tight']}, by_model['tight'], shuffled, draws)}


def score_unseen(old_rows, rows):
    """v6 as published on every battle it never saw, against simpler models fitted to the same battles."""
    battles = unseen_battles(old_rows, rows)
    by_model = {m: chances(old_rows, battles, m) for m in MODELS}
    return {'battles': len(battles), 'fitted_to': len(old_rows), 'ids': [r['id'] for r in battles], 'chances': by_model,
            'scores': {m: v6.score(battles, p) for m, p in by_model.items()},
            'commander_change': rb.contrast(battles, by_model['tight'], by_model['nation'])}


def unseen_change(old_rows, rows, shuffled):
    """(change in log loss with the real names, the same with each set of shuffled names, the battles), without Napoleon."""
    train, battles = v6.without_napoleon(old_rows), v6.without_napoleon(unseen_battles(old_rows, rows))
    nation, real = (rb.loss(battles, chances(train, battles, m)) for m in ('nation', 'tight'))
    return real - nation, [rb.loss(battles, p) - nation for p in shuffled], battles


def fresh_test(old_rows, rows, shuffles=SHUFFLES, draws=SIMULATED_DRAWS):
    shuffled, simulated = simulate(old_rows, rows, shuffles, draws)
    real, others, battles = unseen_change(old_rows, rows, shuffled)
    return {**score_unseen(old_rows, rows), 'simulated': simulated,
            'test': {'battles': len(battles), 'fitted_to': len(v6.without_napoleon(old_rows)), 'real': real, 'shuffled': others,
                     'result': v6.shuffle_result(UNSEEN_TEST, battles, real, others)}}


# ---------- run and check ----------

def published(old_rows, rows, old_run):
    """v6's rank, network, battles and estimate for each commander it knew."""
    before = {e['unit']: {k: e[k] for k in ('rank', 'network', 'battles', 'theta')} for e in old_run['estimates']}
    return {u: before[label] for u, label in v6_labels(old_rows, rows).items()}


def analyse(rows, old_rows, names, old_run):
    """Every fit and score of v7 except the shuffled-name tests, and its comparison with the published v6."""
    out, before = v6.fits(rows, names, SETTINGS, SUBSETS), published(old_rows, rows, old_run)
    old_chance = {r['id']: p if r['y'] else 1 - p for r, p in zip(old_rows, old_run['held_out']['decade']['tight'])}
    new, old, change = v6.against(rows, out['held_out']['decade']['tight'], old_chance)
    return {**out, 'estimates': [{**e, 'v6': before.get(e['unit'])} for e in out['estimates']],
            'against_v6': {'v7': new, 'v6': old, 'change': change}}


def _inputs(root):
    cohort = read_json(root / COHORT)
    require(bc.cohort_matches(prepare(root), cohort, approx=True), 'the battle list no longer matches its sources')
    return cohort, read_json(root / v6.COHORT)['rows'], read_json(root / IDENTITIES)['names'], read_json(root / v6.RUN)


def _bindings(root, cohort):
    return {**cohort['input_sha256'], COHORT: digest(root / COHORT), v6.RUN: digest(root / v6.RUN)}


def run_experiment(root):
    """The single fit. It needs a clean commit of the design, code, tests and battle list."""
    root = Path(root)
    require(not (root / RUN).exists(), 'the single v7 run already exists; preserve it')
    git = partial(subprocess.check_output, cwd=root, text=True)
    require(not git(['git', 'status', '--porcelain']), 'commit the design, code, tests and battle list first')
    cohort, old_rows, names, old_run = _inputs(root)
    tests = v6.shuffle_tests(cohort['rows'], napoleon=NAPOLEON)
    return {
        'kind': 'bodart-ratings-v7',
        'version': 7,
        'status': 'primary_verified_exploratory',
        'git_rev': git(['git', 'rev-parse', 'HEAD']).strip(),
        'input_sha256': _bindings(root, cohort),
        'priors_sd': {'force': v6.FORCE_SD, 'nation': v6.RATING['nation_sd'], 'commander': v6.RATING['theta_sd']},
        **{k: cohort[k] for k in ('changes', 'ledger', 'summary')},
        'nation_names': read_json(root / NATIONS)['names'],
        'standing': v6.standing(tests),
        'unseen': fresh_test(old_rows, cohort['rows']),
        **analyse(cohort['rows'], old_rows, names, old_run),
        'shuffle_tests': tests,
    }


def check_unseen(old_rows, rows, saved):
    """Refit v6, repeat the first few shuffles, and recompute what the saved changes say."""
    again = score_unseen(old_rows, rows)
    require(bc.approx_equal(again, {k: saved[k] for k in again}, TOLERANCE), 'v6 on unseen battles')
    train, blind = v6.without_napoleon(old_rows), v6.without_napoleon(unseen_battles(old_rows, rows))
    first = [_shuffled_chances(i, (train, blind)) for i in range(RECHECKED_SHUFFLES)]
    real, shuffled, battles = unseen_change(old_rows, rows, first)
    test = saved['test']
    require(len(test['shuffled']) == SHUFFLES
            and bc.approx_equal([real, *shuffled], [test['real'], *test['shuffled'][:RECHECKED_SHUFFLES]], TOLERANCE), 'shuffles on unseen battles')
    require(bc.approx_equal(v6.shuffle_result(UNSEEN_TEST, battles, test['real'], test['shuffled']), test['result']), 'test on unseen battles')


def verify(root):
    """Fit everything again, repeat a few shuffles, and compare with the saved run and its printed files."""
    root = Path(root)
    cohort, old_rows, names, old_run = _inputs(root)
    run, rows = read_json(root / RUN), cohort['rows']
    bc.verify_input_bindings(root, run['input_sha256'], _bindings(root, cohort), prefix='Bodart v7')
    require(all(run[k] == cohort[k] for k in ('changes', 'ledger', 'summary')), 'battle list summary')
    analysis = analyse(rows, old_rows, names, old_run)
    require(bc.approx_equal(analysis, {k: run[k] for k in analysis}, TOLERANCE), 'fits, estimates or scores differ')
    v6.check_shuffle_tests(v6.without_napoleon(rows, NAPOLEON), run)
    check_unseen(old_rows, rows, run['unseen'])
    require((root / REPORT).read_text(encoding='utf-8') == render_report(run), 'report differs')
    require((root / CSV_OUT).read_text(encoding='utf-8') == render_csv(run), 'table differs')


# ---------- report ----------

STANDING = {**v6.STANDING, 'unsettled_across_decades': (
    'The ranking is supported when predicting other years. Across decades the evidence is unsettled: this list passes a test that '
    "v6's shorter list failed, but most of the battles are the same.")}
UNSEEN = {
    True: " A fresh test supports it: v6's commander estimates also helped to predict battles v6 had never seen.",
    False: " A fresh test, on battles v6 had never seen, was inconclusive, as simulations had said it probably would be.",
}
WORSE_THAN_V6 = ' **It predicts other decades less well than v6 did, on the battles both rated.**'
SETTING_NAMES = {**v6.SENSITIVITY_NAMES, 'plain_kinds_only': 'Without mixed kinds of battle (such as "surprise attack and battle")'}
LEDGER = {
    'listed': '**In v7**',
    'reserved_for_final_test': 'Kept back for the final test (1814–1815)',
    'page_not_scanned': 'On a page we have no scan of',
    'joint_command': 'Two or more commanders on one side',
    'missing_personnel': 'No troop number for one side',
    'missing_commander': 'No commander named for one side',
    'undecided': 'Bodart calls it undecided',
}
# Worked out from the saved predictions after the fit. A test repeats every number.
NEW_BATTLES = (
    "v7's overall score is not as good as v6's `0.5741`, but only because the lists differ. The 215 new battles are harder: predicting them "
    'from other decades, v7 scores `0.6899`, against `0.6755` from troop numbers alone. v7 falls behind because of one war, that of 1877–78 '
    'between Russia and the Ottomans. The Ottomans won 9 of its 23 battles, but going by their other decades v7 gave them a 12% chance on '
    'average. Without that war, v7 scores `0.6561` on the new battles and troop numbers alone `0.6786`. (This paragraph was worked out '
    'after the fit.)')


def standing_line(run):
    return (STANDING[run['standing']] + UNSEEN[run['unseen']['test']['result']['pass']]
            + (WORSE_THAN_V6 if run['against_v6']['change']['battle']['change'] > 0 else ''))


def moved_lines(run, count=10):
    """The commanders v6 also ranked whose estimate changed most."""
    both = [e for e in run['estimates'] if e['rank'] is not None and e['v6'] and e['v6']['rank'] is not None]
    both.sort(key=lambda e: (-abs(e['theta'] - e['v6']['theta']), e['unit']))
    return ['| Commander | Battles in v6 | Battles in v7 | Estimate in v6 | Estimate in v7 |', '|---|---:|---:|---:|---:|'] + [
        f"| {e['name']} | {e['v6']['battles']} | {e['battles']} | `{e['v6']['theta']:+.2f}` | `{e['theta']:+.2f}` |" for e in both[:count]]


def newly_ranked(run):
    """Commanders v6 did not rank, by number of battles."""
    new = [e for e in run['estimates'] if e['rank'] is not None and not (e['v6'] and e['v6']['rank'] is not None)]
    return sorted(new, key=lambda e: (-e['battles'], e['name']))


def ledger_lines(run):
    return ['| Land battles found in the book | ' + f"{run['ledger']['land_battles']:,} |", '|---|---:|'] + [
        f"| {label} | {run['ledger'][key]} |" for key, label in LEDGER.items() if key in run['ledger']]


def _sweden(run, bare):
    """The clearest case of a nation taking a commander's credit."""
    e = next((e for e in run['estimates'] if e.get('name') == 'Gustavus Adolphus' and e['rank'] is not None), None)
    return '' if e is None else (
        f" Sweden's rests on {run['summary']['nation_battles']['sweden']} battles over almost two centuries. Judged against it, Gustavus "
        f"Adolphus is number {e['rank']} in his network; without nation he is number {bare[e['unit']]}.")


def render_report(run):
    s, c, order, nation, vs, new = run['summary'], run['changes'], v6.ranking(run), run['nation_names'], run['against_v6'], run['unseen']
    bare = {e['unit']: e['rank'] for e in run['sensitivities']['without_nation']['estimates']}
    known, test, simulated, fresh = c['new_by_known_commanders'], new['test'], new['simulated'], newly_ranked(run)
    lines = [
        '# Bodart ratings v7',
        '',
        standing_line(run),
        '',
        f"v7 rates {s['ranked_commanders']} commanders with at least {MIN_BATTLES} battles, from {s['battles']} battles fought between "
        f"{s['years'][0]} and {s['years'][1]}. It replaces [v6](bodart-ratings-v6.md) as the current ratings. The [design](../{DESIGN}) and "
        'battle list were fixed before the single fit. Primary-verified and exploratory: this is prediction from one compiler, Gaston '
        'Bodart (1908), not a causal effect or wins above replacement.',
        '',
        '## What is new',
        '',
        "The model is v6's: troop numbers, nation and commander together. The battle list is what changed.",
        '',
        f"- **{c['new_battles']} new battles.** v6 had {c['v6_battles']}. One of them, Mentana (1867), leaves because two men commanded one side.",
        f"- **{len(fresh)} more ranked commanders,** among them {', '.join(e['name'] for e in fresh[:8])}.",
        f"- **Bodart's own index decides who is who.** All {c['index_entries']:,} entries were read, so one man is one commander "
        'however the book spells him, and namesakes stay apart.',
        f"- **Better numbers.** {s['force_checked']} of the {s['battles']} battles now have troop numbers checked against the page or an "
        f"image-checked transcription. {c['shared_troop_numbers_changed']} battles had a wrong one in v6. Losses are known for both sides in "
        f"{s['battles_with_both_losses']} battles, up from {c['v6_battles_with_both_losses']}.",
        '- **Every land battle we found in the book is accounted for:**',
        '',
        *ledger_lines(run),
        '',
        f"v6's report said that 66 battles were missing by mistake. That was too low, because it did not count battles whose troop numbers the "
        f'machine had failed to read. The [battle list](../{COHORT}) names every battle left out and why.',
        '',
        '## The ranking',
        '',
        f"Commanders are ranked only against others linked by a chain of opponents. The largest such network has "
        f"{s['largest_network_commanders']} commanders, {len(order)} of them ranked. The estimate is in log-odds of winning, with its 95% "
        'interval; zero is an average commander for his nation. **Intervals overlap widely, so nearby ranks mean little:** '
        f'{v6.interval_note(run)}.',
        '',
        '| Rank | Commander | Nation | Won–lost | Estimate (95% interval) | Rank without nation | v6 rank |',
        '|---:|---|---|:---:|---|---:|---:|',
    ]
    for e in order[:25]:
        old = f"{e['v6']['rank']}" if e['v6'] and e['v6']['rank'] is not None and e['v6']['network'] == 1 else '—'
        lines.append(f"| {e['rank']} | {e['name']} | {v6._nations(e, nation)} | {v6._record(e)} | {v6._estimate(e)} | {bare[e['unit']]} | {old} |")
    lines += [
        '',
        f'The other {len(order) - 25} are in the [table](../{CSV_OUT}) and the interactive explorer. v6 ranked fewer commanders, so its ranks '
        'are a rough guide only; a dash means v6 had no rank for that commander in its largest network. Where several nations are shown, '
        'the commander led allied armies, which take the nation Bodart names first, or served more than one state.',
        '',
        '### Whose estimate changed most',
        '',
        'Commanders ranked in both versions. The model is the same, so the change comes from the battles.',
        '',
        *moved_lines(run),
        '',
        '### Smaller networks',
        '',
        'These cannot be compared with the list above or with one another.',
        '',
        *v6.network_lines(run),
        '',
        '### Nations',
        '',
        *v6.nation_lines(run),
        '',
        '## v6 on battles it had never seen',
        '',
        f"The {new['battles']} new battles are a fresh test of v6 as published, because it was fitted without them. v6 knew both "
        f"commanders in {known['2']} of them, one in {known['1']} and neither in {known['0']}; a commander it did not know counts as average. "
        'Lower is better; equal odds score `0.6931`.',
        '',
        f"| Fitted to v6's {new['fitted_to']} battles | Log loss | Brier | Log loss, decades equal | Brier, decades equal |",
        '|---|---:|---:|---:|---:|',
        *(v6._score_row(v6.MODEL_NAMES[m].format('v6'), new['scores'][m]) for m in MODELS),
        '',
        f"Adding commanders to troop numbers and nation changes log loss by {v6._change(new['commander_change']['battle'])} per battle, and by "
        f"{v6._change(new['commander_change']['decade'])} with decades weighted equally. Brackets are 95% intervals from resampling whole decades.",
        '',
        f"The rule was fixed in advance. Without Napoleon, the real names must beat {rb.PASS_MARK * 100:g}% of {SHUFFLES} fits with names "
        "shuffled among one nation's battles in the same decade.",
        '',
        '| Predicted | Change, real names | Average change, shuffled | Shuffles beaten | Result |',
        '|---|---:|---:|---:|---|',
        v6.shuffle_line(f"{test['battles']} new battles", test['result']),
        '',
        f"Simulations made before the fit showed this to be a weak test: if v6's estimates were exactly right, it would pass "
        f"{simulated['v6_is_right']:.0%} of the time; if commanders added nothing to nation, {simulated['nation_only']:.0%}. "
        + ("So the design counts a pass as modest support. It passed more clearly than that suggests, perhaps because v6 pulls its estimates "
           'toward zero on purpose: real differences between commanders may be larger. ' if test['result']['pass']
           else 'So a miss says almost nothing. ')
        + 'The new battles come from the same decades, and often the same campaigns, as the old ones, so the test says nothing about '
        'other decades.',
        '',
        '## How well v7 predicts',
        '',
        'Each battle is predicted by a model that never saw its decade, or its year. These numbers describe v7. They did not decide what goes '
        'into it.',
        '',
        *v6.prediction_lines(run, 'v7'),
        '',
        f"Against v6, on the {vs['change']['battles']} battles both rated and predicting from other decades, v7 changes log loss by "
        f"{v6._change(vs['change']['battle'])} per battle, from `{vs['v6']['battle_log_loss']:.4f}` to `{vs['v7']['battle_log_loss']:.4f}`. "
        f"With decades weighted equally the change is {v6._change(vs['change']['decade'])}.",
        '',
        NEW_BATTLES,
        '',
        v6.commander_gain_line(run),
        '',
        '### Do commander names still beat shuffled ones?',
        '',
        f"The two tests v6 used, repeated on this list without Napoleon ({s['without_napoleon']} battles). Three quarters of the battles are v6's, "
        'so this is mostly not new evidence.',
        '',
        *v6.shuffle_lines(run),
        '',
        '## Does the order depend on our choices?',
        '',
        *v6.sensitivity_lines(run, SETTING_NAMES),
        '',
        '## How decisive the victories were',
        '',
        v6.graded_line(run),
        '',
        '## Limits',
        '',
        "- **Nation and commander cannot be fully separated.** A commander's results also move his nation's estimate, most of all where "
        f"he led a large share of its battles: {v6.leaders(run)}. Some of what such men did is counted as their nation's.",
        '- **A nation has one estimate for the whole period.**' + _sweden(run, bare),
        '- An estimate also reflects the army, subordinates and opponents a commander had. It is not a causal effect.',
        "- **Bodart's totals are used, not the troops that fought.** Where he prints both, the larger side can change.",
        f"- {s['battles'] - s['force_checked']} battles still have machine-read numbers, and {run['ledger']['page_not_scanned']} more are missing, because "
        'their pages have not been scanned here.',
        '- Joint commands are left out, so Marlborough and Eugene lose Höchstädt (Blenheim) and Oudenarde, and Soubise loses Rossbach.',
        f"- {run['ledger']['reserved_for_final_test']} land battles of 1814–1815 are kept back for a final test, so late Napoleonic careers are incomplete.",
        '- Bodart lists only battles he judged important, and he is the only source.',
        '',
        '## Provenance',
        '',
        f'- Design: [`{DESIGN}`](../{DESIGN})',
        f'- Battle list and ledger: [`{COHORT}`](../{COHORT}), built from v6, the [page readings](bodart-page-readings-v1.md), '
        f'[`{READINGS}`](../{READINGS}), [`{LOSSES}`](../{LOSSES}), [`{INDEX}`](../{INDEX}), [`{IDENTITIES}`](../{IDENTITIES}) and '
        f'[`{NATIONS}`](../{NATIONS})',
        f'- All ranked commanders: [`{CSV_OUT}`](../{CSV_OUT}); full run: [`{RUN}`](../{RUN})',
        f"- Base Git commit before the fit: `{run['git_rev']}`",
        '',
    ]
    return '\n'.join(lines)


render_csv = partial(v6.render_csv, previous='v6')


def main(argv=None):
    return bc.run_experiment_cli(
        __doc__, prepare_fn=prepare_before_fit, run_fn=run_experiment, render_md_fn=render_report, render_csv_fn=render_csv,
        verify_fn=verify, cohort_path=COHORT, run_path=RUN, report_path=REPORT, csv_path=CSV_OUT, argv=argv)


if __name__ == '__main__':
    main()
