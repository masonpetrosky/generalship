"""The table of battles from all of history (generalship/world_battles.py): rules on made-up articles, then the saved table."""

import csv
import gzip
import json
import re
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from generalship import army_sizes
from generalship import wikitext as wt
from generalship import world_battles as wb
from generalship.sources import read_json

ROOT = Path(__file__).resolve().parents[1]
NOTHING = {'links': {}, 'left_out': {}, 'winners': {}, 'commanders': {}, 'sizes': {}, 'years': {}, 'namesakes': {}, 'nations': {}, 'kinds': {}, 'not_in_charge': [], 'under': {}, 'is_a_battle': [], 'parts': {},
           'bodart_people': {}, 'bodart_battles': {}, 'bodart_names': {}, 'bodart_left_out': {}, 'bodart_sizes': {}, 'lexicon_stands': []}


def article(title, year, led_a, led_b, result='French victory', a='[[Kingdom of France]]', b='[[Spanish Empire]]', part='', size_a='20,000', size_b='10,000'):
    box = '\n'.join(('{{Infobox military conflict', f'| partof = {part}', f'| date = 5 May {year}', f'| result = {result}', f'| combatant1 = {a}', f'| combatant2 = {b}', f'| commander1 = {led_a}', f'| commander2 = {led_b}',
                     f'| strength1 = {size_a}', f'| strength2 = {size_b}', '}}'))
    return {'title': title, 'rev': 1, 'description': '', 'box': box}


def lexicon(**fields):
    return {'id': 'B1', 'year': 1643, 'place': 'Rocroi', 'y': 1, 'a': 'Enghien', 'b': 'Melo', 'nation_a': 'France', 'nation_b': 'Spain', 'personnel_a': 22000, 'personnel_b': 27000} | fields


class Rules(unittest.TestCase):
    def derive(self, articles, bodart=(), besiegers=None, added=(), days=None, **decided):
        """The table that follows from a few articles, a few battles of the lexicon and some decisions, by name of the battle."""
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for path in (wb.RAW, wb.DECISIONS, wb.BODART):
                (root / path).parent.mkdir(parents=True, exist_ok=True)
            with gzip.open(root / wb.RAW, 'wt', encoding='utf-8') as f:
                f.writelines(json.dumps(a) + '\n' for a in articles)
            (root / wb.DECISIONS).write_text(json.dumps(NOTHING | decided))
            (root / wb.ADDED).write_text(json.dumps({'battles': {a['title']: {'name': a['name'], 'revision': 1, 'description': '', 'box': a['box']} for a in added}}))
            (root / wb.BESIEGERS).write_text(json.dumps({'besiegers': besiegers or {}}))
            (root / wb.LEXICON_DATES).write_text(json.dumps({'days': days or {}}))
            (root / wb.NATIONS).write_text(json.dumps({'groups': [['France', 'fr[ae]n'], ['Spain', 'spa[in]']]}))
            (root / wb.BODART).write_text(json.dumps({'rows': list(bodart)}))
            rows, why = wb.derive(root)
        return {r['battle']: r for r in rows}, why

    def test_added_battles_count_like_the_saved_ones_and_keep_their_own_name(self):
        rows, _ = self.derive([article('Battle of Rocroi', 1643, '[[Condé]]', '[[Melo]]')], added=[article('Sieges of Lens#Second siege', 1648, '[[Condé]]', '[[Leopold]]') | {'name': 'Second siege of Lens'}])
        self.assertEqual({name: (r['page'], r['commander_a'], r['commander_b']) for name, r in rows.items()},
                         {'Battle of Rocroi': ('Battle of Rocroi', 'Condé', 'Melo'), 'Second siege of Lens': ('Sieges of Lens#Second siege', 'Condé', 'Leopold')})

    def test_the_first_name_of_a_side_is_in_charge_and_the_others_are_only_named(self):
        rows, _ = self.derive([article('Battle of A', 1643, '[[Louis, Grand Condé]]<br>[[Jean de Gassion]]', '[[Francisco de Melo]]')])
        r = rows['Battle of A']
        self.assertEqual((r['commander_a'], r['also_a'], r['commander_b'], r['nation_a'], r['nation_b'], r['size_a'], r['size_b'], r['result']), ('Louis, Grand Condé', 'Jean de Gassion', 'Francisco de Melo', 'France', 'Spain', '20000', '10000', 'a'))

    def test_allies_under_different_flags_share_the_command(self):
        rows, _ = self.derive([article('Battle of A', 1709, '{{flagicon|England}} [[Marlborough]]<br>{{flagicon|England}} [[Lord Orkney]]<br>{{flagicon|Austria}} [[Prince Eugene]]', '[[Villars]]')])
        self.assertEqual((rows['Battle of A']['commander_a'], rows['Battle of A']['also_a']), ('Marlborough | Prince Eugene', 'Lord Orkney'))

    def test_a_link_to_a_namesake_can_be_put_right_for_one_battle(self):
        both = [article('Battle of A', 1217, '[[Simon the Younger]]', '[[Raymond]]'), article('Battle of B', 1265, '[[Simon the Younger]]<br>[[Peter]]', '[[Edward]]'), article('Battle of C', 1767, '[[Harry Calvert]]', '[[Hyder Ali]]')]
        table, _ = self.derive(both, namesakes={'Battle of A': {'Simon the Younger': 'Simon the Elder'}, 'Battle of C': {'Harry Calvert': '~Captain Calvert'}})
        self.assertEqual([table[f'Battle of {x}']['commander_a'] for x in 'ABC'], ['Simon the Elder', 'Simon the Younger', '~Captain Calvert'])
        self.assertEqual(self.derive(both[:1], namesakes={'Battle of A': {'Simon the Younger': ''}})[0]['Battle of A']['commander_a'], '~Simon the Younger')

    def test_somebody_known_to_have_served_under_the_other_is_not_in_charge(self):
        leaders = '{{flagicon|Netherlands}} [[Maurice, Prince of Orange]]<br>{{flagicon|England}} [[Francis Vere]]'
        rows, _ = self.derive([article('Siege of A', 1591, leaders, '[[X]]'), article('Siege of B', 1602, '[[Francis Vere]]', '[[X]]')], under={'Francis Vere': ['Maurice, Prince of Orange']})
        self.assertEqual((rows['Siege of A']['commander_a'], rows['Siege of A']['also_a'], rows['Siege of B']['commander_a']), ('Maurice, Prince of Orange', 'Francis Vere', 'Francis Vere'))

    def test_rulers_far_away_families_ranks_and_lists_are_not_in_charge(self):
        rows, _ = self.derive([article('Battle of A', 1643, '[[Louis XIII]]<br>[[Louis, Grand Condé]]', '[[House of Croÿ|Philippe de Croÿ]]<br>[[Major General]] [[Somebody Else]]')], not_in_charge=['Louis XIII'])
        self.assertEqual((rows['Battle of A']['commander_a'], rows['Battle of A']['commander_b']), ('Louis, Grand Condé', '~Philippe de Croÿ'))

    def test_what_cannot_be_used_is_counted_with_its_reason(self):
        rows, why = self.derive([article('Battle of A', 1643, '[[X]]', '[[Y]]', result='See below'), article('Battle of B', 1643, 'Unknown', ''), article('Second War of C', 1643, '[[X]]', '[[Y]]'),
                                 article('Battle of D', 2022, '[[X]]', '[[Y]]'), article('Battle of E', 1643, '[[X]]', 'Unknown')])
        self.assertEqual(list(rows), ['Battle of E'])
        self.assertEqual({k: v for k, v in why.items() if v}, {'winner unclear': ['Battle of A'], 'neither commander is known': ['Battle of B'], 'a war or campaign': ['Second War of C'], 'after 2017': ['Battle of D']})
        self.assertEqual(rows['Battle of E']['commander_b'], wb.UNKNOWN)

    def test_a_fight_within_a_longer_battle_of_the_same_general_counts_once(self):
        whole, part = article('Siege of A', 1643, '[[X]]', '[[Y]]'), article('Battle of B', 1643, '[[X]]', '[[Z]]', part='[[Siege of A]]')
        rows, why = self.derive([whole, part])
        self.assertEqual((list(rows), why['part of a longer battle that the same general led']), (['Siege of A'], ['Battle of B']))
        self.assertEqual(set(self.derive([whole, part], is_a_battle=['Battle of B'])[0]), {'Siege of A', 'Battle of B'})
        self.assertEqual(set(self.derive([whole, article('Battle of B', 1643, '[[W]]', '[[Z]]', part='[[Siege of A]]')])[0]), {'Siege of A', 'Battle of B'})

    def test_only_a_siege_has_a_besieger_and_an_unknown_one_stays_empty(self):
        """Ships took part in many sieges, such as Tyre and Gibraltar; they are sieges all the same."""
        pages = [article(f'{what} of {x}', 1643, '[[X]]', '[[Y]]') for what, x in (('Siege', 'A'), ('Siege', 'B'), ('Battle', 'C'))]
        pages[1]['description'] = 'Naval battle'
        rows, _ = self.derive(pages, besiegers={'Siege of A': 'b', 'Battle of C': 'a'})
        self.assertEqual([(rows[p['title']]['kind'], rows[p['title']]['besieger']) for p in pages], [('siege', 'b'), ('siege', ''), ('land', '')])

    def test_an_operation_gives_way_to_its_battles(self):
        parts = [article(f'Battle of {x}', 1944, f'[[{x}]]', '[[Y]]', part='[[Operation O]]') for x in 'AB']
        self.assertEqual(set(self.derive([article('Operation O', 1944, '[[X]]', '[[Y]]'), *parts])[0]), {'Battle of A', 'Battle of B'})

    def test_battles_only_the_lexicon_has_do_not_count_as_containers(self):
        parts = [article(f'Battle of {t}', 1643, '[[X]]', '[[Y]]', part='[[Some family]]') for t in 'AB']
        rows, why = self.derive(parts, [lexicon()], links={'Some family': ''})
        self.assertEqual((set(rows), why['contains other battles of the table']), ({'Battle of A', 'Battle of B', 'Rocroi'}, []))

    def test_people_of_the_same_name_in_other_times_are_different_people(self):
        rows, _ = self.derive([article('Battle of A', 1444, 'Ali Pasha', '[[X]]'), article('Battle of B', 1450, 'Ali Pasha', '[[X]]'), article('Battle of C', 1773, 'Ali Pasha', '[[Y]]')])
        self.assertEqual([rows[f'Battle of {x}']['commander_a'] for x in 'ABC'], ['~Ali Pasha (1444)', '~Ali Pasha (1444)', '~Ali Pasha (1773)'])

    def test_a_plain_name_joins_the_article_of_somebody_of_that_time(self):
        rows, _ = self.derive([article('Battle of A', 1643, '[[Jean de Gassion]]', '[[X]]'), article('Battle of B', 1645, 'Jean de Gassion', '[[X]]'), article('Battle of C', 1745, 'Jean de Gassion', '[[Y]]')])
        self.assertEqual([rows[f'Battle of {x}']['commander_a'] for x in 'ABC'], ['Jean de Gassion', 'Jean de Gassion', '~Jean de Gassion'])

    def test_a_battle_in_both_sources_counts_once_with_the_sizes_of_the_lexicon(self):
        page = article('Battle of Rocroi', 1643, '[[Louis, Grand Condé]]', '[[Francisco de Melo]]')
        people = {'Enghien': 'Louis, Grand Condé', 'Melo': 'Francisco de Melo'}
        rows, _ = self.derive([page], [lexicon()], bodart_people=people, bodart_battles={'B1': 'Battle of Rocroi'})
        r = rows['Battle of Rocroi']
        self.assertEqual((len(rows), r['source'], r['size_a'], r['size_b'], r['result']), (1, 'both', '22000', '27000', 'a'))

    def test_a_size_of_the_lexicon_can_be_put_right(self):
        rows, _ = self.derive([], [lexicon()], bodart_sizes={'B1': {'b': 9000}})
        r = next(iter(rows.values()))
        self.assertEqual((r['size_a'], r['size_b']), ('22000', '9000'))

    def test_battles_of_the_lexicon_stand_in_the_order_of_their_dates(self):
        two = [lexicon(id='B1', place='Later'), lexicon(id='B2', place='Earlier')]
        self.assertEqual(list(self.derive([], two, days={'B1': 618, 'B2': 616})[0]), ['Earlier', 'Later'])

    def test_a_side_whose_leader_is_only_a_legend_has_nobody_in_charge(self):
        rows, _ = self.derive([article('Battle of A', 1643, '[[Condé]]', '[[Melo]]')], commanders={'Battle of A': {'b': []}})
        self.assertEqual((rows['Battle of A']['commander_a'], rows['Battle of A']['commander_b']), ('Condé', wb.UNKNOWN))

    def test_a_disputed_winner_counts_as_undecided(self):
        page = article('Battle of Rocroi', 1643, '[[Louis, Grand Condé]]', '[[Francisco de Melo]]', result='Spanish victory')
        rows, _ = self.derive([page], [lexicon()], bodart_people={'Enghien': 'Louis, Grand Condé', 'Melo': 'Francisco de Melo'}, bodart_battles={'B1': 'Battle of Rocroi'})
        self.assertEqual(rows['Battle of Rocroi']['result'], 'draw')

    def test_nations_tell_the_sides_apart_where_the_sources_name_different_commanders(self):
        page = article('Battle of Rocroi', 1643, '[[Francisco de Melo]]', '[[Jean de Gassion]]', result='Spanish victory', a='[[Spanish Empire]]', b='[[Kingdom of France]]')
        self.assertEqual(self.derive([page], [lexicon()], bodart_battles={'B1': 'Battle of Rocroi'})[0]['Battle of Rocroi']['result'], 'draw')
        page = article('Battle of Rocroi', 1643, '[[Francisco de Melo]]', '[[Jean de Gassion]]', a='[[Spanish Empire]]', b='[[Kingdom of France]]')
        r = self.derive([page], [lexicon()], bodart_battles={'B1': 'Battle of Rocroi'})[0]['Battle of Rocroi']
        self.assertEqual((r['result'], r['nation_a'], r['also_a']), ('a', 'France', 'Jean de Gassion'))

    def test_commanders_given_by_hand_win_over_both_sources(self):
        page = article('Battle of Rocroi', 1643, '[[Louis XIV]]', '[[Francisco de Melo]]')
        rows, _ = self.derive([page], [lexicon(a='Ludwig XIV.')], commanders={'Battle of Rocroi': {'a': ['Louis, Grand Condé']}}, bodart_people={'Melo': 'Francisco de Melo'}, bodart_battles={'B1': 'Battle of Rocroi'})
        self.assertEqual(rows['Battle of Rocroi']['commander_a'], 'Louis, Grand Condé')

    def test_where_the_lexicon_stands_its_winner_counts_but_a_leader_given_by_hand_still_does(self):
        page = article('Battle of Rocroi', 1643, '[[Louis, Grand Condé]]', '[[Francisco de Melo]]', result='Spanish victory')
        same = {'bodart_people': {'Enghien': 'Louis, Grand Condé', 'Melo': 'Francisco de Melo'}, 'bodart_battles': {'B1': 'Battle of Rocroi'}, 'commanders': {'Battle of Rocroi': {'a': ['Jean de Gassion']}}}
        found = [self.derive([page], [lexicon()], lexicon_stands=stands, **same)[0]['Battle of Rocroi'] for stands in ([], ['B1'])]
        self.assertEqual([(r['result'], r['commander_a']) for r in found], [('draw', 'Jean de Gassion'), ('a', 'Jean de Gassion')])

    def test_a_nation_given_by_hand_wins_over_both_sources(self):
        page = article('Battle of Rocroi', 1643, '[[Louis, Grand Condé]]', '[[Francisco de Melo]]', b='The allies')
        same = {'bodart_people': {'Enghien': 'Louis, Grand Condé', 'Melo': 'Francisco de Melo'}, 'bodart_battles': {'B1': 'Battle of Rocroi'}}
        nations = [self.derive([page], [lexicon(nation_b='Austria')], nations=given, **same)[0]['Battle of Rocroi']['nation_b'] for given in ({}, {'Battle of Rocroi': {'b': 'Spain'}})]
        self.assertEqual(nations, ['Austria', 'Spain'])


@unittest.skipUnless((ROOT / wb.TABLE).is_file(), 'no table yet')
class SavedTable(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (ROOT / wb.TABLE).open(encoding='utf-8', newline='') as f:
            cls.rows = list(csv.DictReader(f))
        cls.by_page = {r['page']: r for r in cls.rows if r['page']}

    def test_every_battle_appears_once_with_a_year_and_somebody_in_charge(self):
        self.assertEqual(len({r['id'] for r in self.rows}), len(self.rows))
        self.assertEqual([p for p, n in Counter(r['page'] for r in self.rows if r['source'] != 'bodart').items() if n > 1], [])  # only the lexicon has several battles for one article, such as Jena and Auerstedt
        self.assertEqual([p for p, n in Counter(r['bodart'] for r in self.rows if r['bodart']).items() if n > 1], [])
        for r in self.rows:
            self.assertTrue(-1500 < int(r['year']) <= wb.LAST and int(r['year']) != 0, r['battle'])
            self.assertIn(r['result'], ('a', 'b', 'draw'))
            self.assertIn(r['kind'], ('land', 'siege', 'sea'))
            self.assertNotEqual((r['commander_a'], r['commander_b']), (wb.UNKNOWN, wb.UNKNOWN))
            for s in 'ab':
                self.assertGreater(float(r['size_' + s]), 0)
                self.assertIn(r['basis_' + s], army_sizes.BASES)

    def test_the_countries_of_the_lexicon_go_by_the_same_names_as_wikipedias(self):
        groups = {name for name, _ in read_json(ROOT / wb.NATIONS)['groups']}
        self.assertEqual({r[f'nation_{side}'] for r in self.rows if r['bodart'] for side in 'ab'} - groups, set())

    def test_every_usable_battle_of_the_lexicon_is_there(self):
        cohort = {b['id'] for b in read_json(ROOT / wb.BODART)['rows']}
        there, left_out = {r['bodart'] for r in self.rows if r['bodart']}, set(read_json(ROOT / wb.DECISIONS)['bodart_left_out'])
        self.assertTrue(there <= cohort and there.isdisjoint(left_out))
        self.assertLessEqual(len(cohort - there - left_out), 5)  # parts of longer battles

    def test_famous_battles_have_the_right_people_and_winner(self):
        for page, year, winner, loser in (
                ('Battle of Stamford Bridge', 1066, 'Harold Godwinson', 'Harald Hardrada'), ('Battle of Bouvines', 1214, 'Philip II of France', 'Otto IV, Holy Roman Emperor'), ('Battle of Taillebourg', 1242, 'Louis IX of France', 'Henry III of England'),
                ('Battle of Cannae', -216, 'Hannibal', 'Gaius Terentius Varro'), ('Battle of Zama', -202, 'Scipio Africanus', 'Hannibal'), ('Battle of Gaugamela', -331, 'Alexander the Great', 'Darius III'), ('Battle of Alesia', -52, 'Julius Caesar', 'Vercingetorix'),
                ('Battle of Hastings', 1066, 'William the Conqueror', 'Harold Godwinson'), ('Battle of Agincourt', 1415, 'Henry V of England', "Charles I d'Albret"), ('Battle of Austerlitz', 1805, 'Napoleon', 'Mikhail Kutuzov'),
                ('Battle of Waterloo', 1815, 'Arthur Wellesley, 1st Duke of Wellington', 'Napoleon'), ('Battle of Trafalgar', 1805, 'Horatio Nelson, 1st Viscount Nelson', 'Pierre-Charles Villeneuve'), ('Battle of Gettysburg', 1863, 'George Meade', 'Robert E. Lee'),
                ('Battle of Stalingrad', 1942, 'Georgy Zhukov', 'Friedrich Paulus'), ('Battle of Leuthen', 1757, 'Frederick the Great', 'Prince Charles Alexander of Lorraine')):
            r = self.by_page[page]
            won, lost = ('a', 'b') if r['result'] == 'a' else ('b', 'a')
            self.assertEqual((int(r['year']), r['result'] != 'draw'), (year, True), page)
            self.assertIn(winner, r['commander_' + won].split(' | '), page)
            self.assertIn(loser, r['commander_' + lost].split(' | '), page)

    def test_the_battles_of_famous_years_stand_in_the_right_order(self):
        for leader, year, names in (('Robert E. Lee', 1862, ("Gaines' Mill", 'Second Battle of Bull Run', 'South Mountain', 'Antietam', 'Fredericksburg')), ('Napoleon', 1815, ('Ligny', 'Waterloo'))):
            own = [r['battle'] for r in self.rows if int(r['year']) == year and leader in (r['commander_a'] + ' | ' + r['commander_b']).split(' | ')]
            places = [next(i for i, b in enumerate(own) if name in b) for name in names]
            self.assertEqual(places, sorted(places), own)

    def test_what_was_decided_by_hand_belongs_to_a_battle(self):
        decided = read_json(ROOT / wb.DECISIONS)
        articles = {a['title'] for a in wb.articles(ROOT)}
        self.assertEqual(set(decided['sizes']) - articles, set())
        self.assertEqual({part for parts in decided['parts'].values() for part in parts} - articles, set())
        lexicon_ids = {b['id'] for b in read_json(ROOT / wb.BODART)['rows']}
        self.assertEqual((set(decided['bodart_sizes']) | set(decided['bodart_left_out'])) - lexicon_ids, set())

    def test_the_leaders_set_by_hand_are_named_in_the_saved_sources(self):
        decided = read_json(ROOT / wb.DECISIONS)
        tables = {a['title']: a['box'] for a in wb.articles(ROOT)}
        texts = {}
        for name in ('22/battle-introductions', '23/battle-introductions', '23/top-100-battle-introductions', '23/places-101-200-battle-introductions', '23/famous-battle-introductions', '23/newcomer-battle-introductions'):
            with gzip.open(ROOT / f'data/raw/wikipedia-2026-12-{name}.jsonl.gz', 'rt', encoding='utf-8') as f:
                for a in map(json.loads, f):  # an article may be in two files, with other passages in each
                    a['passages'] = [*texts.get(a['title'], {}).get('passages', ()), *a.get('passages', ())]
                    texts[a['title']] = a
        named = {page for page, sides in decided['commanders'].items() if any(sides.values())}  # nobody is in charge where even the table is not sure
        # The first article has only a table. The tables of the other two name the leader.
        self.assertEqual((named | set(decided['winners'])) - set(texts), {'Battle of Oum Souigh', 'Ambush near the Bay of Manila', 'Siege of Paris (845)'})

        def words(text):
            return set(re.findall(r'[^\W\d_]{2,}', wt.fold(text)))

        titles, unnamed = words('the of von van der den del de du la le bin ibn al duke count earl prince king lord sir pasha bey khan general baron marquess first second third ii iii iv st nd rd th'), []
        for page, sides in decided['commanders'].items():
            text = texts.get(page, {'introduction': ''})
            linked = {decided['links'].get(t.strip(), t.strip()) for t in re.findall(r'\[\[([^\]|#]+)', tables[page])}
            there = words(' '.join((text['introduction'], tables[page], *(p['text'] for p in text.get('passages', ())))))
            for person in (p for side in sides.values() for p in side if p != wb.UNKNOWN and p not in linked):
                name = words(re.sub(r'\([^)]*\)', '', person))
                if not (name - titles or name) & there:
                    unnamed.append((page, person))
        self.assertEqual(unnamed, [])

    def test_the_added_battles_are_in_the_table_and_their_articles_are_saved(self):
        added = read_json(ROOT / wb.ADDED)
        texts = {}
        for path in added['texts']:
            with gzip.open(ROOT / path, 'rt', encoding='utf-8') as f:
                texts |= {a['title']: a for a in map(json.loads, f)}
        with gzip.open(ROOT / wb.RAW, 'rt', encoding='utf-8') as f:
            self.assertEqual({json.loads(line)['title'] for line in f} & set(added['battles']), set())
        for page, battle in added['battles'].items():
            self.assertEqual((self.by_page[page]['battle'], self.by_page[page]['revision']), (battle['name'], str(battle['revision'])), page)
            self.assertEqual(texts[page]['revision'], battle['revision'], page)
            self.assertTrue(texts[page]['introduction'], page)

    def test_every_siege_has_a_besieger_or_a_reason_why_not(self):
        saved, sieges = read_json(ROOT / wb.BESIEGERS), {r['page'] or r['bodart']: r for r in self.rows if r['kind'] == 'siege'}
        self.assertEqual((set(saved['besiegers']) | set(saved['unclear']), set(saved['besiegers']) & set(saved['unclear'])), (set(sieges), set()))
        self.assertEqual({r['besieger'] for r in self.rows if r['kind'] != 'siege'}, {''})
        self.assertEqual({page: r['besieger'] for page, r in sieges.items() if r['besieger']}, saved['besiegers'])
        self.assertLess(len(saved['unclear']), 0.02 * len(sieges))
        texts = {}
        for name in ('newcomer-battle-introductions', 'famous-battle-introductions', 'places-101-200-battle-introductions', 'top-100-battle-introductions', 'siege-introductions'):
            with gzip.open(ROOT / f'data/raw/wikipedia-2026-12-23/{name}.jsonl.gz', 'rt', encoding='utf-8') as f:
                texts |= {a['title']: a['introduction'] or a['text'] for a in map(json.loads, f)}
        self.assertEqual({page for page, r in sieges.items() if not texts.get(page) and r['page']}, set())

    def test_famous_sieges_have_the_right_besieger(self):
        for page, besieger in (('Siege of Tyre (332 BC)', 'Alexander the Great'), ('Siege of Syracuse (213–212 BC)', 'Marcus Claudius Marcellus'), ('Fall of Constantinople', 'Mehmed II'), ('Siege of Vienna (1529)', 'Suleiman the Magnificent'),
                               ('Great Siege of Malta', 'Mustafa Pasha'), ('Siege of Orléans (1428–1429)', 'Thomas Montagu, 4th Earl of Salisbury'), ('Siege of Vicksburg', 'Ulysses S. Grant'), ('Siege of Acre (1799)', 'Napoleon'), ('Siege of Kut', 'Nureddin Pasha'), ('Siege of Yorktown', 'George Washington')):
            r = self.by_page.get(page)
            if r is None:
                self.fail(page)
            self.assertIn(besieger, r['commander_' + r['besieger']], page)

    def test_results_that_also_fit_the_other_side_have_the_right_winner(self):
        for page, winner in (('Battle of Imus', 'Emilio Aguinaldo'), ('Battle of Great Bridge', 'William Woodford'), ('Siege of Syracuse (343 BC)', 'Timoleon'), ('Siege of San Sebastián', 'Thomas Graham, 1st Baron Lynedoch')):
            r = self.by_page[page]
            self.assertIn(winner, r['commander_' + r['result']].split(' | '), page)


if __name__ == '__main__':
    unittest.main()
