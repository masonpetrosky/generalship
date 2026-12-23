"""The best estimates for army sizes (generalship/army_sizes.py)."""

import random
import unittest
from pathlib import Path

from generalship import army_sizes as a
from generalship import world_battles as wb

ROOT = Path(__file__).resolve().parents[1]


def row(page='Battle', year=1700, kind='land', war='', size_a=None, size_b=None, **fields):
    return {'page': page, 'year': year, 'kind': kind, 'war': war, 'nation_a': '', 'nation_b': '', 'commander_a': ['?'], 'commander_b': ['?'], 'losses': None, 'size_a': size_a, 'size_b': size_b} | fields


def men(n, units=False):
    return n, 'men', units


class Old(unittest.TestCase):
    def test_large_old_numbers_are_made_smaller_and_the_order_stays(self):
        self.assertEqual([a.shrink(n, -300, 'Herodotus') for n in (15000, 20000, 80000)], [15000, 20000, 40000])
        self.assertEqual([a.shrink(n, 1200) for n in (60000, 240000)], [60000, 120000])
        self.assertLess(a.shrink(300000, 1200), a.shrink(600000, 1200))

    def test_modern_estimates_and_later_numbers_stay(self):
        self.assertEqual((a.shrink(150000, -300, 'modern estimate'), a.shrink(600000, 1812, 'claimed')), (150000, 600000))
        self.assertEqual(a.shrink(240000, -300, '50,000 (modern), 1,000,000 (ancient sources)'), 120000)  # read as the middle of both


class Fill(unittest.TestCase):
    def test_every_side_gets_a_size_and_says_where_it_comes_from(self):
        rows = [row('A', size_a=men(9000), size_b=men(8000, True)), row('B', size_a=men(500000), year=900), row('C'), row('D', kind='sea', size_a=(30, 'ships', False))]
        a.fill(rows, {'C': {'b': 7000}})
        self.assertEqual([(r['basis_a'], r['basis_b']) for r in rows], [('table', 'units'), ('shrunk', 'estimate'), ('estimate', 'ours'), ('table', 'estimate')])
        self.assertEqual((rows[0]['size_a'], rows[2]['size_b'], rows[3]['unit']), (9000, 7000, 'ships'))
        self.assertTrue(all(r['size_' + s] >= 1 for r in rows for s in 'ab'))

    def test_a_number_of_men_is_not_taken_for_ships(self):
        rows = [row(kind='sea', size_a=men(5000), size_b=(20, 'ships', False))]
        a.fill(rows, {})
        self.assertEqual((rows[0]['unit'], rows[0]['basis_a'], rows[0]['size_b']), ('ships', 'estimate', 20))

    def test_the_enemy_and_the_war_say_how_large_an_army_was(self):
        rng = random.Random(1)
        rows = [row(f'{war}{n}', war=war, size_a=men(size * rng.uniform(.7, 1.4)), size_b=men(size * rng.uniform(.7, 1.4))) for war, size in (('Small', 1000), ('Large', 80000)) for n in range(20)]
        rows += [row('unknown', war='Small'), row('unknown', war='Large'), row('one side', war='Small', size_a=men(20000))]
        a.fill(rows, {})
        small, large, one = (r['size_b'] for r in rows[-3:])
        self.assertLess(small, 3000)
        self.assertGreater(large, 30000)
        self.assertGreater(one, 3 * small)

    def test_estimates_are_rounded(self):
        self.assertEqual([a.rounded(x) for x in (.2, 7.4, 23456, 987)], [1, 7, 23000, 990])


class Saved(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, _ = wb.derive(ROOT)

    def test_every_estimate_made_by_hand_belongs_to_a_battle_and_is_used(self):
        pages = {r['page']: r for r in self.rows}
        for page, sides in a.by_hand(ROOT).items():
            for side in sides:
                self.assertIn('ours', (pages[page]['basis_a'], pages[page]['basis_b']), (page, side))

    def test_hidden_sizes_are_usually_met_within_a_factor_of_two_and_a_half(self):
        rows = [r | {f'commander_{s}': r[f'commander_{s}'].split(' | ') for s in 'ab'} | {f'size_{s}': float(r[f'size_{s}']) for s in 'ab'} for r in self.rows]
        found = a.hidden_sizes(rows)
        self.assertLess(found['enemy known']['factor'], 2.1)
        self.assertLess(found['enemy unknown']['factor'], 2.5)


if __name__ == '__main__':
    unittest.main()
