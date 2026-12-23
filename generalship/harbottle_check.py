"""What could T. B. Harbottle's "Dictionary of Battles" (1904) add to Bodart's list? Fits no model."""

import argparse
import csv
import io
import math
import random
import re
import statistics
from collections import Counter
from functools import partial
from pathlib import Path

from . import bodart_common as bc
from . import bodart_forward_test as fw
from . import bodart_ratings_v8 as v8
from .sources import digest, read_json

SOURCES = 'data/harbottle/v1/sources.json'
BATTLES = 'data/harbottle/v1/battles.json'
COHORT = 'data/bodart/ratings-v8/cohort.json'
REPORT = 'artifacts/harbottle-check-v1.md'
TABLE = 'artifacts/harbottle-check-v1.csv'

PERIODS = (('before 1618', -10_000, 1617), ('1618–1788', 1618, 1788), ('since 1789', 1789, 10_000))
OLD, EARLY, LATE = (name for name, _, _ in PERIODS)
REASONS = {'strength': 'the size of an army is missing or only described', 'commander': 'a side has no named commander',
           'ruler': 'only the ruler who owned the army is named', 'outcome': 'no clear winner',
           'siege': 'a town or fortress is taken or held', 'twice': 'the book has the battle a second time'}
NEW = 'Harbottle: '  # marks people whom ratings v8 does not have
DRAWS = 4000
SEA_WORDS = re.compile(r'\b(fleet|ships?|sail|frigates?|vessels?|triremes|quinqueremes|galleys|squadron|flotilla|cruisers?|gunboats?|'
                       r'junks|ironclads?|brig|corvettes?|Admiral|men-of-war|transports|torpedo)\b')
SIEGE_WORDS = re.compile(r'\b(besieged|besieging|siege|invested|blockaded|garrison|fortress|capitulated)\b')
LIKE_THE_OTHER = re.compile(r'equal|slightly|rather smaller')
COMPARED_SIZE = re.compile(r'equal|outnumber|(?:twice|double|half) (?:the|his|their|as)|superior|inferior')
NOT_TROOPS = re.compile(r'(kill|wound|prison|captur|guns?\b|cannon|standards|casualt|slain|drown|massacr|camels|elephants|yards|miles|feet|'
                        r'colours|hostages|perish|\bdead\b|horses\b|wagons|£|days|weeks|hours|nights)', re.I)
MONTH = r'(?:January|February|March|April|May|June|July|August|September|October|November|December)'

require = partial(bc.require, prefix='Harbottle check')


def source_registry_with_harbottle(root):
    registry = {}
    for source in read_json(Path(root) / SOURCES)['sources']:
        path = Path(root) / source['path']
        require(path.is_file() and digest(path) == source['sha256'], 'source hash mismatch: ' + source['id'])
        registry[source['id']] = source
    return registry


def year_of(text):
    """The year an entry gives first, negative for B.C.; None if it gives none. Days and troop numbers are passed over."""
    if 'B.C.' in text[:200]:
        before = re.search(r'B\.C\.\s*(\d+)|(\d+)\s*B\.C\.', text)
        return -int(before.group(1) or before.group(2)) if before else None
    plain = re.sub(r'\d+,\d{3}', '#', text)
    late = re.search(r'\b(1\d{3}|[4-9]\d{2})\b', plain)
    if late:
        return int(late.group(1))
    dayless = re.sub(rf'({MONTH})\s+\d+(?:\s*(?:,|and|to)+\s*\d{{1,2}}\b)*(?=\D)(?!\s*,?\s*(?:between|when|the)\b)', r'\1', plain[:120])
    early = re.search(rf'(?:Fought|\b[Ii]n|[Yy]ear|A\.D\.|besieged|city was besieged,|{MONTH}),?\s+(?:the\s+)?(\d{{1,3}})\b(?=[,. ])(?!\s+(?:Roman|French|ships|men)\b)', dayless)
    return int(early.group(1)) if early else None


def kind_of(text):
    if not text or re.match(r'_?See_?\s', text):
        return 'reference'
    opening = ' '.join(re.split(r'(?<=[a-z\d]\.)\s', text)[:3])
    if SEA_WORDS.search(opening) and len(SEA_WORDS.findall(text)) > 1:
        return 'sea'
    return 'siege' if not text.startswith('Fought') and SIEGE_WORDS.search(opening) else 'land'


def entries(text):
    """The book's entries by the line of their heading. A program sorts them into references, sea fights, sieges and land battles."""
    lines = text.replace('\r\n', '\n').split('\n')
    start = next(i for i, line in enumerate(lines) if line.strip() == 'DICTIONARY OF BATTLES' and 'A' in [x.strip() for x in lines[i + 1:i + 8]])
    end = next(i for i, line in enumerate(lines) if i > start and line.strip() == 'INDEX')
    blocks, i = [], start + 1
    while i < end:
        if not lines[i].strip():
            i += 1
            continue
        first = i
        while i < end and lines[i].strip():
            i += 1
        blocks.append((first + 1, lines[first:i]))
    found, current = {}, None
    for line, block in blocks:
        joined = ' '.join(' '.join(block).split())
        centred = all(x.startswith(' ') for x in block)
        # A few headings stand at the left margin, inside the entry before them.
        inside = (current and current['text'] and len(block) == 1 and len(joined) < 80 and not joined.startswith(('See', '_See'))
                  and re.search(r'(\)\.?|^[^,]{3,30}\.)$', joined))
        if centred or inside:
            current = {'line': line, 'heading': joined, 'text': ''}
            if len(joined) > 1 and not joined.startswith('$'):  # Letters, and one leftover of the typesetting.
                found[line] = current
        elif current:
            current['text'] = f'{current["text"]} {joined}'.strip()
    for e in found.values():
        e['kind'], e['year'] = kind_of(e['text']), year_of(e['text'])
    return found


def army_sizes(entry):
    """Numbers that could be the size of an army: no years, days, losses, guns or distances. It only makes sure that no battle is overlooked."""
    text, sizes = entry['text'], []
    for m in re.finditer(r'\d{1,3}(?:,\d{3})+|\d{2,4}', text):
        value, before, after = int(m.group().replace(',', '')), text[max(0, m.start() - 45):m.start()], text[m.end():m.end() + 38]
        dated = (',' not in m.group() and 100 < value < 2000 and re.match(r'[,.\s)]|$', after) and not re.match(r'\s+[A-Za-z]*\s*(men|troops|strong|[A-Z])', after)
                 and re.search(rf'({MONTH}|B\.C\.|A\.D\.|in|year|of|Fought|till|until|about|spring|summer|autumn|winter),?\s*(\d+,?\s*)?$', before))
        lost = 'strong' not in after[:20] and re.search(r'\b(loss|losing|lost|losses|killed|amounted to)\s+(of|to|more than|at least|upwards of|[a-z]+)?\s*(about|nearly|over|only|some|upwards of)?\s*$', before)
        counted = re.split(r'[.,;]|\band\b(?=\s+(?:the|a|an)?\s*\w+\s+(?:under|strong))', after)[0]
        if value >= 60 and value != abs(entry['year'] or 0) and not dated and not lost and not NOT_TROOPS.search(counted[:24]):
            sizes.append(value)
    return sizes


def period(year):
    return next(name for name, first, last in PERIODS if first <= year <= last)


def printed(numbers, text):
    return all(re.search(rf'(?<![\d,]){n:,}(?!,?\d)', text) for n in numbers)


def check(data, found, cohort):
    """The readings against the text, and that no battle with army sizes is left without an answer."""
    bodart, rated = ({r['id'] for r in own} for own in (cohort['rows'] + cohort['left_out'], cohort['rows']))
    people = {u for r in cohort['rows'] for u in v8.everyone(r)}
    shared = {int(k): i for k, i in data['in_bodart'].items()}
    lines = [*(u['line'] for u in data['usable']), *shared, *(k for own in data['ruled_out'].values() for k in own)]
    require(len(set(lines)) == len(lines) and set(lines) <= set(found), 'an entry is not in the book or in two lists')
    require(set(shared.values()) <= bodart and set(data['ruled_out']) == set(REASONS), 'unknown battle or reason')
    for u in data['usable']:
        e, sides = found[u['line']], u['sides']
        require((e['heading'], e['kind'], e['year']) == (u['heading'], 'land', u['year']) and len(sides) == 2 and u['winner'] in (1, 2), f'wrong entry: {u["line"]}')
        for side in sides:
            require(side['commanders'] and all(name in e['text'] for name in side['commanders']) and printed(side['numbers'], e['text']), f'not in the text: {u["line"]}')
            require(all(who in people or who.startswith(NEW) for who in side['commanders'].values()), f'unknown commander: {u["line"]}')
        require(all(s['numbers'] for s in sides) or any(s['numbers'] for s in sides) and LIKE_THE_OTHER.search(e['text']), f'no army size: {u["line"]}')
    for c in data['compared']:
        require(shared.get(c['line']) in rated and c['winner'] in ('same', 'other', 'open'), f'nothing to compare: {c["line"]}')
        require(c['numbers'] is None or len(c['numbers']) == 2 and all(own and printed(own, found[c['line']]['text']) for own in c['numbers']), f'not in the text: {c["line"]}')
    for line in data['ruled_out']['siege']:
        require(not found[line]['text'].startswith('Fought'), f'the book tells this as a battle: {line}')
    for line in set(found) - set(lines):
        e = found[line]
        sizes = army_sizes(e) if e['kind'] == 'land' else []
        require(not sizes or e['period'] == OLD and len(sizes) == 1 and not COMPARED_SIZE.search(e['text']), f'no answer for a battle with army sizes: {line}')


def load(root):
    root = Path(root)
    data, cohort = read_json(root / BATTLES), read_json(root / COHORT)
    source = source_registry_with_harbottle(root)[data['source_id']]
    require(data['source_sha256'] == source['sha256'], 'the readings belong to another text')
    found = entries((root / source['path']).read_text(encoding='utf-8-sig'))
    for fix in data['years']:
        found[fix['line']] |= {k: fix[k] for k in ('year', 'period') if k in fix}
    for e in found.values():
        e.setdefault('period', period(e['year']) if e['year'] is not None else None)
    require(all(e['period'] for e in found.values() if e['kind'] == 'land'), 'a land battle has no year')
    check(data, found, cohort)
    return data, found, cohort


def size(sides, k):
    """The size of army k. An army that is only called equal, or somewhat larger or smaller, counts as large as the other."""
    return sum(sides[k]['numbers']) or sum(sides[1 - k]['numbers'])


def as_rows(usable):
    """The new battles in the form of v8's list, as far as counting earlier battles needs it."""
    return [{'id': f'HB{u["line"]}', 'year': u['year'], **{f'joint_{s}': list(side['commanders'].values()) for s, side in zip('ab', u['sides'])}} for u in usable]


def that_count(rows, least):
    """Battles with a commander who has at least so many battles in earlier years, counted as in the forward test: {id: how many the best-known one has}."""
    rows = fw.in_time(rows)
    return {r['id']: max(own) for r, own in zip(rows, fw.earlier_battles(rows)) if max(own) >= least}


def best_known(usable, rows):
    """For every new battle the commander with the most battles in earlier years, as the book names him, and how many he has: {line: (name, number)}."""
    out = {}
    for u in usable:
        before = Counter(who for r in rows if r['year'] < u['year'] for who in v8.everyone(r))
        out[u['line']] = max(((name, before[who]) for side in u['sides'] for name, who in side['commanders'].items()), key=lambda own: own[1])
    return out


def needed(worlds, battles, chance):
    """How many battles show that names help, with this chance if v8 is right and with a 5% risk of a false alarm. The gain grows with the number of
    battles and its scatter with the root of it."""
    (real, none), z = worlds, statistics.NormalDist().inv_cdf
    gap = statistics.mean(real) - statistics.mean(none)
    return battles * ((z(.95) * statistics.stdev(none) + z(chance) * statistics.stdev(real)) / gap) ** 2 if gap > 0 else math.inf


def chance_with(worlds, battles, number):
    """The chance that so many battles show it, by the same reckoning."""
    (real, none), k = worlds, number / battles
    mark = k * statistics.mean(none) + statistics.NormalDist().inv_cdf(.95) * math.sqrt(k) * statistics.stdev(none)
    return 1 - statistics.NormalDist(k * statistics.mean(real), math.sqrt(k) * statistics.stdev(real)).cdf(mark)


def outlook(worlds, alone, both):
    """What the battles before 1789 can show with Bodart alone and with both books. The ranges come from drawing the invented worlds anew."""
    kinds, rng = (worlds['like_v8'], worlds['no_names']), random.Random(1789)
    drawn = [[rng.choices(own, k=len(own)) for own in kinds] for _ in range(DRAWS)]
    out = {'mean': [statistics.mean(own) for own in kinds], 'scatter': [statistics.stdev(own) for own in kinds], 'worlds': [len(own) for own in kinds],
           'chance': [chance_with(kinds, alone, number) for number in (alone, both)], 'needed': {}}
    for chance in (.8, .9):
        ordered = sorted(needed(own, alone, chance) for own in drawn)
        out['needed'][chance] = [needed(kinds, alone, chance), ordered[round(.025 * DRAWS)], ordered[round(.975 * DRAWS)]]
    return out


def compare(data, cohort):
    """Winners and army sizes in both books, before 1789, since then, and in all compared battles."""
    rows, out = {r['id']: r for r in cohort['rows']}, {}
    pairs = [(c, rows[data['in_bodart'][str(c['line'])]]) for c in data['compared']]
    factor = lambda x: math.exp(abs(math.log(x)))
    for name in (EARLY, LATE, 'all'):
        own = [(c, r) for c, r in pairs if name in ('all', period(r['year']))]
        sizes = [(*map(sum, c['numbers']), r['personnel_a'], r['personnel_b']) for c, r in own if c['numbers']]
        ratios = [factor(a / b * d / c) for a, b, c, d in sizes]
        out[name] = {'battles': len(own), 'winner': Counter(c['winner'] for c, _ in own), 'sized': len(sizes), 'larger': sum((a - b) * (c - d) < 0 for a, b, c, d in sizes),
                     'ratio': statistics.median(ratios), 'over': {limit: sum(x > limit for x in ratios) for limit in (1.5, 2)},
                     'army': statistics.median(factor(x) for a, b, c, d in sizes for x in (a / c, b / d)), 'usual': statistics.median(factor(c / d) for _, _, c, d in sizes)}
    return out


def larger_won(battles):
    """How often the larger army won, and in how many battles one was larger. A battle is both sizes and whether the first side won."""
    won = [(a > b) == first for a, b, first in battles if a != b]
    return sum(won), len(won)


def larger_armies(data, cohort):
    """The same for the new battles (those from 501 to 1617 once more alone), for Bodart's list, and for the compared battles by the sizes of either book, where both have a larger army."""
    rows, out = {r['id']: r for r in cohort['rows']}, {}
    new = [(u['year'], (size(u['sides'], 0), size(u['sides'], 1), u['winner'] == 1)) for u in data['usable']]
    old = [(r['year'], (r['personnel_a'], r['personnel_b'], r['y'] == 1)) for r in cohort['rows']]
    for name, own in (('new', new), ('bodart', old)):
        out[name] = {'all': larger_won(b for _, b in own)} | {when: larger_won(b for year, b in own if period(year) == when) for when, _, _ in PERIODS}
    both = [(*map(sum, c['numbers']), r['personnel_a'], r['personnel_b'], r['y'] == 1) for c in data['compared'] if c['numbers'] for r in [rows[data['in_bodart'][str(c['line'])]]]]
    both = [own for own in both if own[0] != own[1] and own[2] != own[3]]
    return out | {'middle': larger_won(b for year, b in new if 500 < year < 1618), 'by_harbottle': larger_won((a, b, first) for a, b, _, _, first in both), 'by_bodart': larger_won((a, b, first) for _, _, a, b, first in both)}


def analyse(root):
    data, found, cohort = load(root)
    usable, shared = data['usable'], {int(k): i for k, i in data['in_bodart'].items()}
    answer = {line: reason for reason, own in data['ruled_out'].items() for line in own} | dict.fromkeys(shared, 'bodart') | {u['line']: 'usable' for u in usable}
    land = {name: Counter(answer.get(line, 'no_size') for line, e in found.items() if e['kind'] == 'land' and e['period'] == name) for name, _, _ in PERIODS}
    rows, new, battles = cohort['rows'], as_rows(usable), {r['id']: r for r in cohort['rows'] + cohort['left_out']}
    when, counted = {r['id']: r['year'] for r in rows + new}, {}
    for least in (3, 2, 1):
        alone, both = that_count(rows, least), that_count(rows + new, least)
        counted[least] = {'alone': Counter(period(when[i]) for i in alone), 'both': Counter(period(when[i]) for i in both),
                          'added': {name: [i for i in both if i not in alone and period(when[i]) == name] for name, _, _ in PERIODS}}
    known, everyone = best_known(usable, rows + new), {who for r in rows for who in v8.everyone(r)}
    require({f'HB{line}': n for line, (_, n) in known.items()} == {i: n for i, n in that_count(rows + new, 0).items() if i.startswith('HB')}, 'two ways of counting differ')
    dated = [(line, found[line]['year'], battles[i]['year']) for line, i in sorted(shared.items()) if line not in {fix['line'] for fix in data['years']}]
    return {'data': data, 'found': found, 'battles': battles, 'kinds': Counter(e['kind'] for e in found.values()), 'land': land, 'counted': counted, 'known': known,
            'strangers': sum(not any(who in everyone for side in u['sides'] for who in side['commanders'].values()) for u in usable if period(u['year']) == EARLY),
            'dated': len(dated), 'other_year': sorted((x for x in dated if x[1] != x[2]), key=lambda x: x[2]),
            'outlook': outlook(data['worlds'], *(counted[fw.KNOWN][k][EARLY] for k in ('alone', 'both'))), 'compare': compare(data, cohort), 'larger': larger_armies(data, cohort)}


def markdown(head, rows, words=1):
    """A table. Columns after the first few hold numbers and stand to the right."""
    return '\n'.join('| ' + ' | '.join(map(str, row)) + ' |' for row in (head, ['---'] * words + ['---:'] * (len(head) - words), *rows))


def name_of(heading):
    """The battle's name without the war. The book puts an article last: "Granicus, The"."""
    name = re.sub(r'\s*\(.*', '', heading).rstrip('.')
    return 'The ' + name[:-5] if name.endswith(', The') else name


def side_text(u, k):
    side = u['sides'][k]
    men = ' and '.join(side['commanders'])
    return (men if men == side['nation'] else f'{side["nation"]} under {men}') + f', {size(u["sides"], k):,}' + ('' if side['numbers'] else ' (called about equal)')


def render_report(a):
    data, land, counted, view, books = a['data'], a['land'], a['counted'][fw.KNOWN], a['outlook'], a['compare']
    alone, both, added, new = counted['alone'], counted['both'], counted['added'], {f'HB{u["line"]}': u for u in data['usable']}
    every, usable = books['all'], {name: own['usable'] for name, own in land.items()}
    judged, lacking = every['winner']['same'] + every['winner']['other'], land[EARLY].total() - land[EARLY]['bodart']
    larger, ratio = a['larger'], lambda own: own[0] / own[1]
    # The fixed sentences below say this.
    require(not both[OLD] and len(added[EARLY]) == both[EARLY] - alone[EARLY] == 2 and set(added[EARLY]) <= set(new) and round(view['needed'][.8][0], -2) == 300
            and view['needed'][.8][1] > both[EARLY] and every['winner']['same'] > .95 * judged and every['larger'] > .2 * every['sized']
            and all(ratio(larger['new'][name]) < .5 < ratio(larger['bodart'][name]) for name in (EARLY, LATE, 'all')) and ratio(larger['middle']) < ratio(larger['new'][OLD]) < .5 and ratio(larger['by_harbottle']) < ratio(larger['by_bodart']), 'the conclusion no longer fits the numbers')
    row = lambda label, *answers: [label, *(f'{sum(own[x] for x in answers):,}' for own in land.values()), f'{sum(own[x] for own in land.values() for x in answers):,}']
    battles = markdown(['Land battles', *land, 'All'], [
        ['In the book', *(f'{own.total():,}' for own in land.values()), f'{sum(own.total() for own in land.values()):,}'], row('Also on Bodart\'s list', 'bodart'),
        row('The size of an army is missing or only described', 'no_size', 'strength'), row('A side has no named commander, or only the ruler who owned the army', 'commander', 'ruler'),
        row('No clear winner', 'outcome'), row('A town or fortress is taken or held', 'siege'), row('Told a second time in the book', 'twice'),
        [f'**{x}**' for x in row('New and usable', 'usable')]])
    count = markdown(['Battles that would count', EARLY, LATE], [['Bodart\'s list alone', alone[EARLY], alone[LATE]], ['With the new battles', both[EARLY], both[LATE]]])
    told = lambda i: f'{name_of(new[i]["heading"])} {new[i]["year"]} ({a["known"][new[i]["line"]][0]}, {a["known"][new[i]["line"]][1]})'
    lifted = [f'{re.sub(r" [(].*", "", a["battles"][i]["place"])} {a["battles"][i]["year"]}' for i in added[LATE] if i not in new]
    late = [told(i) for i in added[LATE] if i in new]
    lower = {least: [a['counted'][least][k][EARLY] for k in ('alone', 'both')] for least in (2, 1)}
    line = lambda label, value: [label, *(value(books[name]) for name in (EARLY, LATE, 'all'))]
    comparison = markdown(['Battles in both books', 'before 1789', LATE, 'All'], [
        line('Compared', lambda c: c['battles']), line('Same winner', lambda c: c['winner']['same']), line('The other side wins', lambda c: c['winner']['other']),
        line('Harbottle names no clear winner', lambda c: c['winner']['open']), line('Harbottle gives both army sizes', lambda c: c['sized']),
        line('The books disagree on which army was larger', lambda c: c['larger']), line('The ratio of the armies differs more than 1.5 times', lambda c: c['over'][1.5]),
        line('… more than twice', lambda c: c['over'][2]), line('Typical difference in the ratio', lambda c: f'{c["ratio"]:.2f} times'),
        line('Typical difference in the size of one army', lambda c: f'{c["army"]:.2f} times'), line('For scale: how much larger the larger army typically is in Bodart', lambda c: f'{c["usual"]:.2f} times')])
    won = lambda label, own: [label, own[1], f'{own[0]} ({ratio(own):.0%})']
    strength = markdown(['Battles in which one army was larger', 'Number', 'The larger one won'], [
        *(won(f'New battles, {name}', larger['new'][name]) for name, _, _ in PERIODS), won('**All new battles**', larger['new']['all']),
        *(won(f'Bodart\'s list, {name}', larger['bodart'][name]) for name in (EARLY, LATE)), won('**All of Bodart\'s list**', larger['bodart']['all']),
        won('Compared battles, by Harbottle\'s sizes', larger['by_harbottle']), won('The same battles, by Bodart\'s sizes', larger['by_bodart'])])
    years = ', '.join(f'{name_of(a["found"][n]["heading"])} {ours} ({theirs})' for n, ours, theirs in a['other_year'])
    listed = markdown(['Year', 'Battle', 'First side', 'Second side', 'Winner', 'Earlier battles'], [
        [u['year'], name_of(u['heading']), side_text(u, 0), side_text(u, 1), u['sides'][u['winner'] - 1]['nation'], a['known'][u['line']][1]] for u in data['usable'] if period(u['year']) == EARLY], 5)
    fixed = {fix['line']: fix['year'] for fix in data['years']}
    return f"""# Is Harbottle's *Dictionary of Battles* enough to judge commanders before 1789?

**No. It has {usable[EARLY]} usable battles from 1618 to 1788 that Bodart lacks, but only 2 of them would count in a test of commander names.** That makes {both[EARLY]} such battles instead of {alone[EARLY]}. A clear answer needs about 300, by a rough estimate.

**It also brings {usable[OLD]} usable battles from before 1618, and none of them would count.** No commander there has {fw.KNOWN} battles in earlier years.

**The two books agree on who won, but much less on how large the armies were.** Where both name a winner, it is the same one in {every['winner']['same']} of {judged} compared battles. But in {every['larger']} of {every['sized']} they disagree on which army was the larger one.

**In the new battles the larger army rarely won: {larger['new']['all'][0]} of {larger['new']['all'][1]} times.** On Bodart's list it won {larger['bodart']['all'][0]} of {larger['bodart']['all'][1]}. Mixed into the ratings, they would make a larger army look less useful than it is in Bodart's battles.

In the [forward test](bodart-forward-test-v1.md), a commander's earlier battles helped to predict his next ones, but nearly the whole gain came from battles since 1789. For the time before, Bodart's list has too few battles. T. B. Harbottle's dictionary (London, 1904) covers all ages and was a possible second source. This check only counts what the book could add. It fits no model and changes no rating. Primary-verified.

## What the book adds

A battle is usable if it has what [v8](bodart-ratings-v8.md) needs: a year, a winner and, for both sides, a named commander and the size of the army.

{battles}

The book also has {a['kinds']['siege']} sieges, {a['kinds']['sea']} sea fights and {a['kinds']['reference']} entries that only refer to others. Sieges and sea fights do not count, as in v8. Two entries on sieges and one on an attack by a fleet also tell of a land battle (Durazzo 1081, Niagara 1759, Baltimore 1814). They are left out too. None of their commanders has {fw.KNOWN} earlier battles.

## How many would count in a test

What decides in the forward test are the battles with a commander who already has {fw.KNOWN} or more battles in earlier years.

{count}

- **1618 to 1788:** {' and '.join(map(told, added[EARLY]))}. The brackets give the best-known commander and how many earlier battles he has in both books. In {a['strangers']} of the {usable[EARLY]} new battles, Bodart's list knows neither side's commander.
- **Since 1789:** {', '.join(late[:-1])} and {late[-1]}. In addition, {len(lifted)} of Bodart's own battles count, because their commander now has enough earlier ones: {', '.join(lifted)}.
- **A lower bar would not help much.** If two earlier battles were enough, {lower[2][1]} battles before 1789 would count instead of {lower[2][0]}. If one were enough, it would be {lower[1][1]} instead of {lower[1][0]}.

## How many would be needed

The forward test was first tried on invented winners: in {view['worlds'][0]} worlds commanders matter as v8 says, and in {view['worlds'][1]} they do not matter at all. In the {alone[EARLY]} battles before 1789, names gained {view['mean'][0]:+.1f} on average in the first kind and {view['mean'][1]:+.1f} in the second, in the log score of that test. But single worlds scatter around that by {view['scatter'][0]:.1f} and {view['scatter'][1]:.1f} (standard deviation), so {alone[EARLY]} battles cannot tell the two apart.

{markdown(['To show that names help, if v8 is right', 'Battles needed', 'Range (95%)'], [[f'with a chance of {chance:.0%}', f'{own[0]:.0f}', f'{own[1]:,.0f} to {own[2]:,.0f}'] for chance, own in view['needed'].items()])}

The risk of a false alarm is set at 5%. The ranges say how much the numbers could change with other invented worlds. They are wide because there are only {sum(view['worlds'])}. With {alone[EARLY]} battles the chance is {view['chance'][0]:.0%}, with {both[EARLY]} it is {view['chance'][1]:.0%}.

Doing without troop numbers would not be enough either. The book has {lacking} land battles from 1618 to 1788 that were not found on Bodart's list. If every one of them counted, that would make {alone[EARLY] + lacking}.

## How far the two books agree

The comparison takes all battles before 1789 that are in the ratings and for which the program found two numbers in Harbottle, and a random sample of those since. Read by eye, not all of them give the sizes of both armies.

{comparison}

The ratio is the size of one army divided by that of the other. If one book gives 2 to 1 and the other 1.5 to 1, they differ 1.33 times. "Typical" is the middle value. All this shows how far the books differ, not which one is right. What it means for the ratings is shown by a [later test](bodart-army-sizes-v1.md): they hardly depend on it. Some differences come from counting different things: one day or one wing in one book, the whole army in the other (Preston 1648, Nive 1813).

**Years.** Of the {a['dated']} matched entries with a year, {a['dated'] - len(a['other_year'])} have the same year as Bodart and {len(a['other_year'])} another one. Those are, with Bodart's year in brackets: {years}. Three years of battles that Bodart lacks do not fit the book's own other entries: Morat (printed 1746, taken as {fixed[11066]}), Palermo (printed 1848, taken as {fixed[12423]}) and Kossova (printed 1747, counted as before 1618).

## How often the larger army won

{strength}

Several things may lie behind this, and the check cannot tell them apart. Many new battles come from ancient and colonial wars, where a small trained army often beat a large one. That is not the whole reason, because from 501 to 1617 the larger army won only {larger['middle'][0]} of {larger['middle'][1]} times. Harbottle may also give sizes most often where the smaller army won. And his sizes make the winner look outnumbered somewhat more often than Bodart's do, as the last two rows show. Both rows take the winner from Bodart.

## The new battles of 1618–1788

{listed}

Names and years are the book's. The last column says how many battles of earlier years the best-known of the commanders has in both books. All {sum(usable.values())} new battles are in the [table](harbottle-check-v1.csv).

## How it was done, and its limits

- **Text.** Project Gutenberg eBook 60156, produced by volunteers from page images. It was not compared with the pages here. The author died before the proofs were corrected, and the preface warns that printer's errors may remain.
- **Reading.** A program splits the text into {a['kinds'].total():,} entries and sorts them into land battles, sieges, sea fights and references. This is rough: a few towns and islands that gave up without a battle count as land battles (such as Montreal 1760). All land battles that are not on Bodart's list and for which it found an army size were read by eye. Before 1618, two sizes were required, or one and a comparison. Sieges and sea fights with two such numbers were read too. The program also makes sure that no land battle with these numbers is left without an answer.
- **Matches.** A program compared year, place and commanders with Bodart's list. Then all matches, and all battles since 1618 without one, were compared once more by the day, the years before and after and the commanders, and every doubtful case was read next to Bodart's entry. The list has land battles only, so towns that Bodart files as sieges or surrenders have no match (such as Harper's Ferry 1862).
- **Army sizes.** The printed numbers are taken as they are, however large. In {sum(not all(side['numbers'] for side in u['sides']) for u in data['usable'])} new battles one army is only called equal, or somewhat larger or smaller, and counts as large as the other.
- **The number needed** rests on v8's assumptions and on few invented worlds. It shows the order of magnitude, not more.
"""


def render_table(a):
    out = io.StringIO()
    table = csv.writer(out, lineterminator='\n')
    table.writerow(['line', 'battle', 'year', *(f'{what}_{k}' for k in (1, 2) for what in ('side', 'commanders', 'people', 'size', 'size_basis')), 'winner', 'earlier_battles', 'note'])
    for u in a['data']['usable']:
        sides = []
        for k, side in enumerate(u['sides']):
            basis = 'called about equal' if not side['numbers'] else 'printed' if len(side['numbers']) == 1 else 'sum of ' + ' and '.join(f'{n:,}' for n in side['numbers'])
            sides += [side['nation'], '; '.join(side['commanders']), '; '.join(side['commanders'].values()), size(u['sides'], k), basis]
        table.writerow([u['line'], u['heading'], u['year'], *sides, u['winner'], a['known'][u['line']][1], u['note']])
    return out.getvalue()


OUTPUTS = {REPORT: render_report, TABLE: render_table}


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
    parser.add_argument('--root', default='.')
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args(argv)
    if args.write:
        write(args.root)
    verify(args.root)
    print('Harbottle check verified')


if __name__ == '__main__':
    main()
