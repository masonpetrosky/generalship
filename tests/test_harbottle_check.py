"""Offline checks for the count of what Harbottle's Dictionary of Battles could add to Bodart's list."""

import copy
import csv
import unittest
from collections import Counter
from pathlib import Path

from generalship import bodart_forward_test as fw
from generalship import harbottle_check as h

ROOT = Path(__file__).resolve().parents[1]
BOOK = """A note before the book.

                         DICTIONARY OF BATTLES

                                   A

                    Aba (War of the Two Kings).

Fought May 4, 1650, between 5,000 Reds, under Red, and 6,000 Blues,
under Blue. The Blues were defeated.

Second Aba.

Fought B.C. 12, between the Reds and the Blues.

                                Abbey.

_See_ Aba.

                                  INDEX

                    Nothing of this belongs to it.
"""


class HarbottleCheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data, cls.found, cls.cohort = h.load(ROOT)
        cls.result = h.analyse(ROOT)

    def changed(self):
        """Readings that can be spoiled, with a place to find a new battle by its name."""
        data = copy.deepcopy(self.data)
        return data, {h.name_of(u['heading']): u for u in data['usable']}

    def assert_refused(self, data, message):
        with self.assertRaisesRegex(ValueError, message):
            h.check(data, self.found, self.cohort)

    def test_saved_report_and_table_match_the_readings(self):
        h.verify(ROOT)
        with (ROOT / h.TABLE).open(encoding='utf-8', newline='') as f:
            rows = list(csv.DictReader(f))
        self.assertEqual([int(r['line']) for r in rows], [u['line'] for u in self.data['usable']])
        crimisus = next(r for r in rows if r['battle'].startswith('Crimisus'))
        self.assertEqual((crimisus['year'], crimisus['commanders_2'], crimisus['size_2'], crimisus['winner']), ('-340', 'Hamilcar; Hasdrubal', '70000', '1'))

    def test_entries_are_split_at_their_headings(self):
        found = h.entries(BOOK)
        self.assertEqual([(e['heading'], e['kind'], e['year']) for e in found.values()],
                         [('Aba (War of the Two Kings).', 'land', 1650), ('Second Aba.', 'land', -12), ('Abbey.', 'reference', None)])
        for line, e in found.items():
            self.assertEqual(BOOK.split('\n')[line - 1].strip(), e['heading'])
        self.assertEqual(found, h.entries(BOOK.replace('\n', '\r\n')))

    def test_years_are_read_in_every_form_the_book_uses(self):
        for text, year in (('Fought B.C. 480, between', -480), ('Fought 480 B.C., between', -480), ('Fought July 30, 101 B.C., between 50,000 Romans', -101),
                           ('Fought in 69 between the revolted legionaries, 70,000 strong', 69), ('Fought December 69, between the Vitellians', 69),
                           ('Fought October 8, 315, between Constantine the Great, with 20,000 men', 315), ('Fought 740 between', 740),
                           ('Fought May 20 and 21, 1813, between 150,000 French', 1813), ('Fought January 10, 11, and 12, between the Germans, 50,000 strong', None)):
            with self.subTest(text=text):
                self.assertEqual(h.year_of(text), year)

    def test_sieges_sea_fights_and_references_are_told_apart(self):
        for text, kind in (('_See_ Aba.', 'reference'), ('', 'reference'), ('This city was besieged by 9,000 men.', 'siege'),
                           ('Fought 1653, between an English fleet of 70 sail and a Dutch fleet of 73 ships.', 'sea'),
                           ('Fought 1649, between two armies. The garrison of the town looked on.', 'land')):
            with self.subTest(text=text):
                self.assertEqual(h.kind_of(text), kind)

    def test_army_sizes_are_not_years_losses_guns_or_distances(self):
        text = ('Fought June 3, 1650, between 5,000 Reds, with 20 guns, under Red, and 60,000 Blues, 300 miles from home. '
                'The Blues lost 7,000 killed and 3,000 prisoners.')
        self.assertEqual(h.army_sizes({'text': text, 'year': 1650}), [5000, 60000])
        self.assertEqual(h.army_sizes({'text': 'Fought in 1526, between 30,000 men, and an army of over 100,000, with a loss of over 2,000.', 'year': 1526}), [30000, 100000])

    def test_every_reading_stands_in_the_text(self):
        for name, spoil, message in (('Werben', lambda u: u['sides'][0]['numbers'].append(16001), 'not in the text'), ('Werben', lambda u: u['sides'][0]['commanders'].update(Caesar='Harbottle: Caesar'), 'not in the text'),
                                     ('Werben', lambda u: u['sides'][0]['commanders'].update({'Tilly': 'Nobody'}), 'unknown commander'), ('Werben', lambda u: u.update(year=1632), 'wrong entry'),
                                     ('Werben', lambda u: u['sides'][0].update(numbers=[]), 'no army size'), ('Werben', lambda u: u.update(winner=0), 'wrong entry')):
            data, battles = self.changed()
            spoil(battles[name])
            with self.subTest(message=message):
                self.assert_refused(data, message)
        # 16,000 must not be found in 116,000 or in 16,0001.
        self.assertFalse(h.printed([16000], 'between 116,000 men and 16,0001 others'))

    def test_every_land_battle_with_army_sizes_has_one_answer(self):
        data, _ = self.changed()
        line = data['ruled_out']['strength'].pop()
        self.assert_refused(data, f'no answer for a battle with army sizes: {line}')
        data['ruled_out']['commander'] += [line, line]
        self.assert_refused(data, 'in two lists')
        data, _ = self.changed()
        data['ruled_out']['siege'].append(data['ruled_out']['outcome'].pop())
        self.assert_refused(data, 'the book tells this as a battle')

    def test_counts_of_new_battles(self):
        self.assertEqual({name: own['usable'] for name, own in self.result['land'].items()}, {'before 1618': 86, '1618–1788': 31, 'since 1789': 56})
        self.assertEqual(sum(own.total() for own in self.result['land'].values()), self.result['kinds']['land'])
        self.assertEqual(self.result['kinds'], {'land': 1374, 'siege': 272, 'sea': 195, 'reference': 61})

    def test_how_often_the_larger_army_won(self):
        self.assertEqual(h.larger_won([(5, 3, True), (3, 5, True), (3, 5, False), (4, 4, True)]), (2, 3))
        with (ROOT / h.TABLE).open(encoding='utf-8', newline='') as f:
            uneven = [r for r in csv.DictReader(f) if r['size_1'] != r['size_2']]
        won = lambda rows: (sum((int(r['size_1']) > int(r['size_2'])) == (r['winner'] == '1') for r in rows), len(rows))
        self.assertEqual(self.result['larger']['new']['all'], won(uneven))
        self.assertEqual(self.result['larger']['middle'], won([r for r in uneven if 500 < int(r['year']) < 1618]))
        rated = [r for r in self.cohort['rows'] if r['x']]  # x is the logarithm of the ratio of the armies
        self.assertEqual(self.result['larger']['bodart']['all'], (sum((r['x'] > 0) == (r['y'] == 1) for r in rated), len(rated)))

    def test_two_battles_at_one_place_have_their_own_match(self):
        shared = self.data['in_bodart']
        # Oporto in March and in May 1809, Polotsk in August and in October 1812. Bodart lacks Komorn in April 1849.
        self.assertEqual([shared[k] for k in ('12225', '5312', '13203', '13213')], ['B395b', 'B403a', 'B435c', 'B440b'])
        self.assertNotIn('8586', shared)

    def test_new_battles_are_not_on_bodarts_list(self):
        same = lambda r: (r['year'], frozenset(fw.v8.everyone(r)))
        listed = {same(r) for r in self.cohort['rows']}
        names = {f'HB{u["line"]}': h.name_of(u['heading']) for u in self.data['usable']}
        # Three times the same commanders met again in the same year, and Bodart has only the other battle: Breitenfeld (September 1631),
        # Quebec (September 1759), and Winchester and Cedar Creek (September and October 1864).
        self.assertEqual([names[r['id']] for r in h.as_rows(self.data['usable']) if same(r) in listed], ['Werben', 'Montmorenci', 'Fisher’s Hill'])

    def test_only_two_new_battles_would_count_before_1789(self):
        rows = fw.in_time(self.cohort['rows'])
        published = Counter(h.period(rows[i]['year']) for i in fw.uses(rows)['rated'])
        counted = self.result['counted'][3]
        self.assertEqual(counted['alone'], published)
        self.assertEqual((published[h.EARLY], published[h.LATE]), (78, 221))
        self.assertEqual(counted['both'], {h.EARLY: 80, h.LATE: 229})
        lines = {h.name_of(u['heading']): u['line'] for u in self.data['usable']}
        self.assertEqual(counted['added'][h.EARLY], [f'HB{lines[name]}' for name in ('Werben', 'Splitter')])
        self.assertEqual(self.result['known'][lines['Werben']], ('Tilly', 5))

    def test_the_number_needed_fits_the_chance_it_gives(self):
        worlds = self.data['worlds']['like_v8'], self.data['worlds']['no_names']
        self.assertEqual([len(own) for own in worlds], [20, 20])
        for chance in (.8, .9):
            self.assertAlmostEqual(h.chance_with(worlds, 78, h.needed(worlds, 78, chance)), chance)
        self.assertLess(h.needed(worlds, 78, .8), h.needed(worlds, 78, .9))
        self.assertEqual(h.needed((worlds[1], worlds[0]), 78, .8), float('inf'))

    def test_books_are_compared_side_by_side(self):
        rows = [{'id': str(k), 'year': year, 'personnel_a': a, 'personnel_b': b} for k, (year, a, b) in enumerate([(1700, 20000, 10000), (1700, 10000, 10000), (1800, 10000, 20000)])]
        compared = [{'line': 0, 'numbers': [[20000, 10000], [10000]], 'winner': 'same'}, {'line': 1, 'numbers': None, 'winner': 'open'}, {'line': 2, 'numbers': [[20000], [10000]], 'winner': 'other'}]
        got = h.compare({'compared': compared, 'in_bodart': {r['id']: r['id'] for r in rows}}, {'rows': rows})
        self.assertEqual([(c['battles'], c['sized'], c['larger']) for c in got.values()], [(2, 1, 0), (1, 1, 1), (3, 2, 1)])
        self.assertAlmostEqual(got[h.EARLY]['ratio'], 1.5)
        self.assertAlmostEqual(got[h.LATE]['ratio'], 4)
        self.assertEqual(got[h.LATE]['winner'], {'other': 1})


if __name__ == '__main__':
    unittest.main()
