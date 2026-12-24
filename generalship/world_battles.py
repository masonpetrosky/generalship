"""One table of battles from all periods of history: Wikipedia's battle tables joined with the battles from Bodart's lexicon.

The wiki text of every battle table is kept in data/raw, everything decided by hand in data/world. `--write` rewrites
the table and the default action checks that the saved one still follows from them.
"""

import argparse
import csv
import functools
import gzip
import io
import json
import re
from collections import Counter, defaultdict
from functools import partial
from pathlib import Path

from . import army_sizes, margins
from . import bodart_common as bc
from . import wikitext as wt
from .sources import read_json

RAW = 'data/raw/wikipedia-2026-12-22/battle-tables.jsonl.gz'
ADDED = 'data/world/added-battles-v1.json'  # battles that the saved tables lack
DECISIONS = 'data/world/decisions-v1.json'
NATIONS = 'data/world/nations-v1.json'
BESIEGERS = 'data/world/besiegers-v1.json'  # who besieged whom, read from the texts of the articles
LEXICON_DATES = 'data/world/lexicon-dates-v1.json'  # only to put the battles of one year in order
BODART = 'data/bodart/ratings-v8/cohort.json'
TABLE = 'data/world/battles-v1.csv'
COLUMNS = 'id battle year kind war nation_a commander_a also_a size_a basis_a nation_b commander_b also_b size_b basis_b unit line_a line_b result margin margin_from besieger source page revision bodart'.split()

require = partial(bc.require, prefix='World battles')

BESIEGED = re.compile(r'\b(?:sieges?|fall|sack) of\b', re.I)
SIEGE = re.compile(r'\bsieges?\b|^(?:(?:First|Second|Third|Fourth|Fifth|Final|Great|Allied|French|British|\w+) )?(?:Fall|Capture|Sack|Conquest|Relief|Storming|Bombardment|Blockade|Defen[cs]e|Investment|Surrender)\b', re.I)
WHOLE_WAR = re.compile(r'\b(?:wars?|campaigns?|front|theat(?:er|re)|conflicts?|crusade|rebellion|revolt|uprising|revolution|insurgency|conquests?|invasions?|mutiny|riots?|massacre|bombing|air raids?|terror|assassination|coup|blitz'
                       r'|strikes?|airlift|crisis|intervention|expedition of|genocide|migration|settlement|list of|order of battle|disaster|pogrom|execution|history of|treaty)\b', re.I)
SINGLE = re.compile(r'\b(?:battle|siege|combat|capture|fall|storming|skirmish|action of)\b', re.I)
AT_SEA = re.compile(r'\bnaval|\bsea battle|\bat sea\b|single-ship')
NOBODY = re.compile(r'(?:(?:about |over |some )?[\d,]+ (?:killed|wounded|dead|captured|troops|men|soldiers|fighters)|unknown|none|n/?a|various|disputed|uncertain|unnamed|no (?:single )?(?:commander|leader)|\?+|see |local |several |multiple |anonymous|not known|unclear|numerous|many|leaderless|no one|others?\b|castle garrison|artillery officer|secretary general'
                    r'|(?:the )?(?:garrison|besieging force|covering force|besiegers|defenders)|overall commander|(?:first|second|third) phase|commanders?\b|units?\b|captains?$|generals?$|officers?$|chiefs?$|leaders?$|supported by|support:|naval:|land:|army:|navy:|air force|relief force)', re.I)
RANK = re.compile(r'^(?:(?:(?:supreme|overall|militia|acting|temporary|retired|1st|2nd|first|second) )*(?:commander(?:-in-chief)?|general|gen|lt|lieutenant|maj|major|brig|brigadier|col|colonel|captain|capt|king|leader|led by|(?:vice |rear )?admiral'
                  r'|adm|(?:field )?marshal|sir|commodore|cdre|commissioner)\b[\s:.-]*)+', re.I)
UNIT = re.compile(r'\b(?:army group|(?:rifle|infantry|cavalry|armou?red|panzer|airborne|guards|marine) (?:division|brigade|regiment|corps)|(?:united states|route|field|red|tank|guards|\w+(?:st|nd|rd|th)) army|expeditionary force|headquarters|high command'
                  r'|air force|luftwaffe|wehrmacht|(?:pacific|atlantic|sea|home|grand|combined|seas|northern|\w+(?:th|rd|nd)) fleet)\b|\bfront$|^list of', re.I)
NOT_PEOPLE = re.compile(r'^(?:lists?|house|kingdom|order|structure|commanders?|chief|governor|(?:military )?ranks?|general officers|army|office|president|minister|secretary) (?:of|in) |^(?:regiment|second-in-command|military intelligence|quds force|cornet|hold)$'
                        r'|^[^(]* (?:family|dynasty|tribe|clan|people|armed forces|army|corps|division|brigade|battalion|company|forces|front|movement|recipients)(?: \([^)]*\))?$|\((?:family|tribe|clan|surname|given name|name|title|rank|office|disambiguation|colony)\)$', re.I)
SUPPORT = re.compile(r'(?:support|supported by|allies|with|and|commanders?|phase|first phase|co-belligerents?|in support|militar(?:y|ily) support)\b', re.I)
OFFICE = frozenset('''colonel general captain major lieutenant brigadier admiral marshal commander commodore sergeant corporal private emperor king queen sultan khan emir sheikh shah duke count earl prince baron viscount
    strategos strategoi consul roman byzantine proconsul praetor legatus legate dictator voivode hetman ataman tsar pasha bey beylerbey grand vizier shogun daimyo caliph governor president prime minister chief chieftain officer
    commanding in of the rank title and naval united states army navy air force royal field vice rear fleet staff first second third class junior lord high knight captaincy master crown killed wounded captured missing action
    pow prisoner prisoners war execution executed surrender military suicide died wounds battle capital punishment mia kia wia dow regent generals don dom honorific mercenary condottiero condottieri warlord vassal castellan burgrave bishop
    archbishop pope abbot cardinal nobility nobleman monarch monarchy republic empire kingdom flag allies commander-in-chief lieutenant-general major-general brigadier-general governor-general lieutenant-colonel samurai
    british marines and unteroffizier kombrig komdiv komkor komandarm forces armed oberleutnant leutnant hauptmann oberst oberstleutnant generalmajor generalleutnant generaloberst generalfeldmarschall obersturmführer sturmbannführer
    obersturmbannführer standartenführer oberführer brigadeführer gruppenführer obergruppenführer hauptsturmführer kapitänleutnant korvettenkapitän fregattenkapitän kapitän zur see konteradmiral vizeadmiral generaladmiral capitano tenente
    wing squadron group air vice-marshal flight naik jemadar subedar risaldar havildar emirate amir'''.split())
SHARES = 3  # at most so many allies share a command
LAST = 2017  # wars after this year are too close, and their articles still change every day
UNKNOWN = '?'  # stands for a commander nobody knows; he counts as a different person in every battle


def articles(root):
    with gzip.open(Path(root) / RAW, 'rt', encoding='utf-8') as f:
        saved = [json.loads(line) for line in f]
    return saved + [{'title': title, 'rev': a['revision'], **a} for title, a in read_json(Path(root) / ADDED)['battles'].items()]


# ---------- one article ----------

def linked(entry, links):
    """The articles about people an entry links to, not those about families, ranks, offices and fates."""
    titles = (links.get(t[0].upper() + t[1:], t[0].upper() + t[1:]) for t, _ in entry['links'])
    names = ((t, re.sub(r'\s*\([^)]*\)$', '', t)) for t in titles)
    return [t for t, name in names if t and not set(re.findall(r'[\w-]+', name.lower())) <= OFFICE and not UNIT.search(name) and not SINGLE.match(t) and not NOT_PEOPLE.search(t)]


def person(entry, links):
    """Who an entry stands for: the article it links to, else the name with a ~ in front; None if it names nobody."""
    if people := linked(entry, links):
        return people[0]
    name = RANK.sub('', re.sub(r'\([^)]*\)', '', entry['text']).strip(' ,;:.-'))
    return None if len(name) < 3 or len(name) > 60 or NOBODY.match(name) or UNIT.search(name) else links.get('~' + name, '~' + name)


def in_charge(entries, links, skipped):
    """The commander named first and, where flags show several nations, the first one of each other nation."""
    out, flags = [], set()
    bold = [e for e in entries if e['bold'] and e['links']]
    for e in bold if 0 < len(bold) < len(entries) else entries:
        who = person(e, links)
        if who is None or who in skipped or re.search(r'legend', e['text'], re.I):
            continue
        flag = wt.fold(re.sub(r'[\d|{}]+.*', '', e['flags'][0])).strip() if e['flags'] else ''
        if not out or (flag and flag not in flags and '' not in flags):
            out.append(who)
        flags.add(flag)
    return list(dict.fromkeys(out))[:SHARES]


def nation(entries):
    for e in entries:
        if not SUPPORT.match(e['text']):
            return e['links'][0][0] if e['links'] else e['flags'][0] if e['flags'] and e['flags'][0] and len(e['text']) < 3 else e['text']
    return ''


def kind(article, box):
    if BESIEGED.search(article['title']):  # also with ships, such as Tyre and Gibraltar
        return 'siege'
    sizes = [wt.read_size(box.get(f'strength{k}', '')) for k in '12']
    if AT_SEA.search(article.get('description', '').lower()) or re.search(r'\b(?:naval|sea)\b', article['title'], re.I) or all(s and s[1] == 'ships' for s in sizes) or all(wt.counts_ships(box.get(f'strength{k}', '')) for k in '12'):
        return 'sea'
    return 'siege' if SIEGE.search(article['title']) else 'land'


def is_battle(title):
    name = re.sub(r'\([^)]*\)', '', title)
    return not re.search(r'\borders? of battle\b', name) and (bool(SINGLE.search(name)) or not WHOLE_WAR.search(name))


def read_article(article, decided, group):
    """The fields of one battle. 'problem' says why it cannot be used by itself, or is None."""
    title, box, links = article['title'], wt.read_box(article['box']), decided['links']
    if namesakes := decided['namesakes'].get(title):  # links that lead to somebody else of the same name
        links = links | {name: namesakes[who] for name, who in links.items() if who in namesakes} | namesakes
    date, where = wt.plain(box.get('date', '')), decided['kinds'].get(title) or kind(article, box)
    year = decided['years'].get(title) or wt.read_year(date, title) or wt.read_year('', article.get('description', ''))
    row = {'battle': article.get('name', title), 'page': title, 'revision': article['rev'], 'year': year, 'day': wt.read_day(date), 'kind': where, 'besieger': decided['besiegers'].get(title, '') if where == 'siege' else '', 'war': wt.read_war(box, year), 'bodart': '', 'source': 'wikipedia',
           'part_of': [links.get(t, t) for e in wt.entries(box.get('partof', '')) for t, _ in e['links']]}
    for k, side in zip('12', 'ab'):
        listed = wt.entries(box.get('commander' + k, ''))
        given = decided['commanders'].get(title, {}).get(side)
        first = [links.get(p, p) or '~' + p for p in given] if given is not None else in_charge(listed, links, decided['not_in_charge'])
        row['commander_' + side] = first if given is not None else [p for p in first if not set(decided['under'].get(p, ())) & set(first)]  # led the troops of an ally, but under the other's command
        row['named_' + side] = list(dict.fromkeys(t for e in listed for t in linked(e, links)[:1]))
        row['given_' + side] = given is not None
        own = decided['nations'].get(title, {}).get(side)
        row['nation_' + side] = group(own or nation(wt.entries(wt.unfolded(box.get('combatant' + k, '')))))
        row['nation_given_' + side] = own is not None
        size = wt.read_size(box.get('strength' + k, ''), year, where == 'sea')
        if side in decided['sizes'].get(title, {}):
            number = decided['sizes'][title][side]
            size = None if number is None else (number, 'ships' if where == 'sea' else 'men', False)
        row |= {'size_' + side: size, 'strength_' + side: box.get('strength' + k, ''), 'toll_' + side: margins.toll(box.get('casualties' + k, ''), year)}
    row['losses'] = losses(box, year)
    row['result'] = decided['winners'].get(title) or {1: 'a', 2: 'b', 0: 'draw', None: None}[wt.read_winner(box)]
    a, b = row['commander_a'], row['commander_b']
    problems = ((title in decided['left_out'], decided['left_out'].get(title)), (title in decided['part_of'], 'part of a longer battle that is counted as a whole'),
                (not is_battle(title) and title not in decided['is_a_battle'], 'a war or campaign'), (year is None, 'year unknown'), (year is not None and year > LAST, f'after {LAST}'), (row['result'] == 'none', 'no winner can be named'),
                (row['result'] is None, 'winner unclear'), (not a and not b, 'neither commander is known'), (bool(set(a) & set(b)), 'the same commander on both sides'))
    return row | {'commander_a': a or [UNKNOWN], 'commander_b': b or [UNKNOWN], 'problem': next((reason for wrong, reason in problems if wrong), None)}


def losses(box, year):
    """The largest number for each side in the fields for casualties, added up. None if there is none."""
    most = [max((n['value'] for line in wt.lines(box.get('casualties' + k, '')) for n in wt.numbers(line, year) if n['kind'] in ('men', 'bare') or margins.LOST.match(n['words'] or '')), default=0) for k in '12']
    return sum(most) or None


# ---------- all of them ----------

def nation_groups(root):
    patterns = [(name, re.compile(pattern)) for name, pattern in read_json(Path(root) / NATIONS)['groups']]

    @functools.cache
    def group(name):
        name = re.sub(r'\s+', ' ', name)
        text = re.sub(r'^the ', '', wt.fold(name).strip())
        return next((g for g, pattern in patterns if pattern.search(text)), re.sub(r'\s*\([^)]*\)$', '', name).strip())
    return group


def same_people(rows):
    """Commanders named without a link get the article of the same name, if somebody of that name led other battles at about that time."""
    known = defaultdict(lambda: defaultdict(list))
    for r in rows:
        for p in (*r['commander_a'], *r['commander_b']):
            if not p.startswith(('~', UNKNOWN)):
                known[wt.fold(re.sub(r'\s*\([^)]*\)$', '', p))][p].append(r['year'])
    for r in rows:
        for side in ('commander_a', 'commander_b'):
            r[side] = [next((q for q, years in known.get(wt.fold(p[1:]), {}).items() if min(abs(y - r['year']) for y in years) < 30), p) if p.startswith('~') else p for p in r[side]]
    years = defaultdict(set)
    for r in rows:
        for p in (*r['commander_a'], *r['commander_b']):
            years[p].add(r['year'])
    groups = {}
    for p in years:
        if p.startswith('~'):  # an Ali Pasha of 1444 is not the one of 1773
            starts = [y for last, y in zip([-9999, *sorted(years[p])], sorted(years[p])) if y - last > 25]
            groups[p] = {y: f'{p} ({max(s for s in starts if s <= y)})' if len(starts) > 1 else p for y in years[p]}
    for r in rows:
        for side in ('commander_a', 'commander_b'):
            r[side] = [groups[p][r['year']] if p in groups else p for p in r[side]]


def same_wars(rows):
    """One spelling for every war: the most common one."""
    def key(name):
        return wt.fold(name).replace('–', '-').replace('-', ' ')
    spellings = defaultdict(Counter)
    for r in rows:
        sides = {r['nation_a'], r['nation_b']}
        if 'Confederate States' in sides:  # Wikipedia often names only the campaign
            r['war'] = 'American Civil War'
        elif 'United States' in sides and 1775 <= r['year'] <= 1783 and not re.search(r'\bwars?\b', r['war'], re.I):
            r['war'] = 'American Revolutionary War'
        spellings[key(r['war'])][r['war']] += 1
    for r in rows:
        r['war'] = max(spellings[key(r['war'])].items(), key=lambda t: (t[1], t[0]))[0]


def without_containers(rows, own):
    """An operation or offensive that contains at least two other battles of the table would count them twice, so it goes."""
    parts = Counter(t for r in rows for t in set(r['part_of']) if t and t != r['page'])
    double = {r['page'] for r in rows if r['page'] and parts[r['page']] >= 2 and not SINGLE.search(r['page']) and r['page'] not in own}
    return [r for r in rows if r['page'] not in double], sorted(double)


def without_parts(rows, own):
    """A fight within a longer battle that the same general led counts once: the longer battle stays, the part goes ('own' lists the exceptions)."""
    leaders = {r['page']: {p for p in (*r['commander_a'], *r['commander_b']) if p != UNKNOWN} for r in rows if r['page']}
    part = {r['page'] for r in rows if r['page'] not in own and any(leaders[r['page']] & leaders[t] for t in r['part_of'] if t in leaders and t != r['page'])}
    return [r for r in rows if r['page'] not in part], sorted(part)


def from_bodart(b, page, name, decided, group):
    """A battle from Bodart's lexicon. If Wikipedia has it too and names another winner, it counts as undecided ('lexicon_stands' lists articles about several fights, of which the lexicon means one)."""
    people = decided['bodart_people']
    row = {'battle': name or b['place'], 'page': '', 'revision': '', 'day': 0, 'war': '', 'part_of': [], 'named_a': [], 'named_b': []}
    if page:
        row |= {k: page[k] for k in ('page', 'revision', 'day', 'war', 'part_of')} | {'battle': name or page['battle']}
    row['day'] = 0 if name else row['day']  # the article is about several fights
    row['day'] = row['day'] or decided['days'].get(b['id'], 0)
    row['kind'] = 'siege' if BESIEGED.search(row['battle']) else 'land'  # mostly fights with an army that came to the rescue
    row |= {'besieger': decided['besiegers'].get(row['page'] or b['id'], '') if row['kind'] == 'siege' else ''}
    row |= {'year': b['year'], 'bodart': b['id'], 'source': 'both' if page and not name else 'bodart', 'result': {1: 'a', 0: 'b'}[b['y']], 'problem': None}
    for side in 'ab':
        row['commander_' + side] = list(dict.fromkeys(people.get(x) or '~' + x for x in b.get('joint_' + side) or [b[side]]))
        row['nation_' + side] = group(b['nation_' + side])
        row['size_' + side] = (decided['bodart_sizes'].get(b['id'], {}).get(side, b['personnel_' + side]), 'men', False)  # by hand where the lexicon counts troops that were not there
        row['toll_' + side] = {'men': b.get('loss_' + side), 'ships': None, 'share': None}
    if page and not name:
        def fit(x, y):
            return len(set(row['commander_' + x]) & {*page['named_' + y], *page['commander_' + y]})
        same, other = fit('a', 'a') + fit('b', 'b'), fit('a', 'b') + fit('b', 'a')
        if same == other:  # no commander in common: the nations tell which side is which
            same, other = (sum(row['nation_' + x] == page['nation_' + y] for x, y in pairs) for pairs in (('aa', 'bb'), ('ab', 'ba')))
        winner = page['result'] if same > other else {'a': 'b', 'b': 'a'}.get(page['result'], page['result'])  # None where the article is unclear: the lexicon decides
        if winner and b['id'] not in decided['lexicon_stands'] and (winner == 'draw' or same != other and winner != row['result']):
            row['result'] = 'draw'
        if same != other:
            for side, there in zip('ab', 'ab' if same > other else 'ba'):
                row['named_' + side] = page['named_' + there]
                if page['given_' + there]:  # decided by hand, so better than the lexicon's one name
                    row['commander_' + side] = page['commander_' + there]
                if page['nation_given_' + there]:
                    row['nation_' + side] = page['nation_' + there]
    return row


def decisions(root):
    """Everything decided by hand."""
    decided = read_json(Path(root) / DECISIONS)
    return decided | {k: set(decided[k]) for k in ('not_in_charge', 'is_a_battle')} | {
        'part_of': {part for parts in decided['parts'].values() for part in parts}, 'besiegers': read_json(Path(root) / BESIEGERS)['besiegers'],
        'days': read_json(Path(root) / LEXICON_DATES)['days']}


def derive(root):
    """(rows of the table, why the other articles are not in it)"""
    decided, group = decisions(root), nation_groups(root)
    pages, why, rows = {r['page']: r for r in (read_article(a, decided, group) for a in articles(root))}, defaultdict(list), []
    for b in read_json(Path(root) / BODART)['rows']:
        if b['id'] in decided['bodart_left_out']:
            why['in the lexicon, but ' + decided['bodart_left_out'][b['id']]].append(b['id'])
        else:
            rows.append(from_bodart(b, pages.get(decided['bodart_battles'].get(b['id'], '')), decided['bodart_names'].get(b['id']), decided, group))
    twice = set(decided['bodart_battles'].values())
    for r in pages.values():
        if r['page'] in twice:
            continue
        if r['problem']:
            why[r['problem']].append(r['page'])
        else:
            rows.append(r)
    same_people(rows)
    same_wars(rows)
    rows, why['contains other battles of the table'] = without_containers(rows, decided['is_a_battle'])
    rows, why['part of a longer battle that the same general led'] = without_parts(rows, decided['is_a_battle'])
    rows.sort(key=lambda r: (r['year'], r['day'] or 1300, r['battle']))
    army_sizes.fill(rows, army_sizes.by_hand(root))
    for r in rows:
        r |= {'line_' + s: margins.fleet(r.get('strength_' + s, ''), r['year'], r['size_' + s]) if r['kind'] == 'sea' and r['unit'] == 'ships' and r['basis_' + s] == 'table' else '' for s in 'ab'}
    margins.fill(rows, margins.by_hand(root))
    for n, r in enumerate(rows, 1):
        r['id'] = f'W{n:05}'
        r |= {**{f'size_{s}': f'{r[f"size_{s}"]:.0f}' for s in 'ab'},
              **{f'also_{s}': ' | '.join(p for p in r['named_' + s] if p not in (*r['commander_a'], *r['commander_b']) and p not in decided['not_in_charge']) for s in 'ab'}}
        r |= {f'commander_{s}': ' | '.join(r['commander_' + s]) for s in 'ab'}
    return rows, why


def render(rows):
    out = io.StringIO()
    writer = csv.DictWriter(out, COLUMNS, extrasaction='ignore', lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args(argv)
    rows, why = derive(args.root)
    path = args.root / TABLE
    if args.write:
        path.write_text(render(rows), encoding='utf-8')
    require(path.read_text(encoding='utf-8') == render(rows), 'the saved table does not follow from its sources')
    print(f'World battles: {len(rows):,} battles ({Counter(r["source"] for r in rows)}); not used: ' + '; '.join(f'{k} {len(v):,}' for k, v in sorted(why.items(), key=lambda t: -len(t[1]))))


if __name__ == '__main__':
    main()
