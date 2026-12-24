"""How clear every victory was (generalship/margins.py), on made-up battles and on the saved table."""

import csv
import random
import unittest
from pathlib import Path
from statistics import mean, pvariance

from generalship import margins as m
from generalship import world_battles as wb
from generalship import world_ranking as wr
from generalship.bodart_spreads import polya_gamma
from generalship.sources import read_json

ROOT = Path(__file__).resolve().parents[1]


def row(result, lost_a, lost_b, size=10000, page='', kind='land', unit='men', year=1700):
    toll = [x if isinstance(x, dict) else {'men': x, 'ships': None, 'share': None} for x in (lost_a, lost_b)]
    return {'result': result, 'toll_a': toll[0], 'toll_b': toll[1], 'size_a': size, 'size_b': size, 'line_a': '', 'line_b': '', 'page': page, 'kind': kind, 'unit': unit, 'year': year}


class Margins(unittest.TestCase):
    def test_the_more_the_loser_lost_compared_with_the_winner_the_clearer_the_victory(self):
        rows = [row('a', 1000, 1000 * n) for n in range(1, 10)] + [row('b', 9000, 100)]
        m.fill(rows, {})
        found = [r['margin'] for r in rows]
        self.assertEqual(found[:9], sorted(found[:9]))
        self.assertEqual(max(found), found[-1])  # just as many lost, for a tenth of the price
        self.assertAlmostEqual(mean(found), 1, 2)
        self.assertTrue(all(m.NARROWEST <= x <= m.WIDEST for x in found))

    def test_a_draw_and_a_battle_without_losses_count_once(self):
        rows = [row('draw', 10, 9000), row('a', None, None), row('a', 10, 9000), row('a', 9000, 10)]
        m.fill(rows, {})
        self.assertEqual([r['margin'] for r in rows][:2], [1, 1])

    def test_the_introduction_decides_only_where_the_losses_do_not(self):
        rows = [row('a', None, None, page='X'), row('a', 100, 5000, page='Y')]
        m.fill(rows, {'X': 'crushing', 'Y': 'narrow'})
        self.assertEqual([r['margin_from'] for r in rows], ['introduction', 'losses'])
        self.assertEqual(rows[0]['margin'], m.SAID['crushing'])

    def test_words_stand_for_a_share_of_the_army_and_civilians_do_not_count(self):
        self.assertEqual([m.toll(t, 1700)['share'] for t in ('Entire army', 'Heavy', 'Minimal', 'Unknown')], [0.9, 0.35, 0.03, None])
        self.assertEqual(m.toll('2,000 killed<br>90,000 civilians killed', 1700)['men'], 2000)

    def test_damaged_ships_are_not_lost(self):
        self.assertEqual(m.toll('2 ships of the line captured<br>1 frigate sunk<br>5 ships damaged', 1800)['ships'], 2.5)

    def test_a_boat_is_no_ship_of_the_line(self):
        self.assertEqual(m.fleet('6 ships of the line<br>4 frigates<br>10 gunboats', 1800, 6), 9)
        self.assertEqual(m.fleet('27 ships of the line<br>10 other vessels', 1800, 27), 28)
        self.assertEqual(m.fleet('30 ships', 1800, 30), 30)


class Weights(unittest.TestCase):
    def test_the_quick_random_numbers_have_the_mean_and_spread_of_the_exact_ones(self):
        rng = random.Random(1)
        for z in (0, 1, 4):
            exact, quick = [polya_gamma(z, rng) for _ in range(20000)], [wr.helper(1, z, rng) for _ in range(20000)]
            self.assertAlmostEqual(mean(quick) / mean(exact), 1, 1)
            self.assertAlmostEqual(pvariance(quick) / pvariance(exact), 1, 1)

    def test_a_battle_of_weight_two_is_like_two_battles(self):
        rng = random.Random(2)
        once = [wr.helper(2, 1.5, rng) for _ in range(20000)]
        twice = [wr.helper(1, 1.5, rng) + wr.helper(1, 1.5, rng) for _ in range(20000)]
        self.assertAlmostEqual(mean(once) / mean(twice), 1, 1)
        self.assertAlmostEqual(pvariance(once) / pvariance(twice), 1, 1)

    def test_a_crushing_win_helps_more_and_a_crushing_defeat_costs_more(self):
        def fight(n, a, b, result, margin):
            return wr.Battle(f'W{n:05}', '', 1700, 'land', wr.Side('', (a,), 100), wr.Side('', (b,), 100), 'men', result, 'wikipedia', '', margin=margin)
        battles = []
        for _n in range(24):
            for who, result, margin in (('hammer', 'a', 1.5), ('hammer', 'b', .5), ('edge', 'a', .5), ('edge', 'b', 1.5)):
                battles.append(fight(len(battles), who, f'~{len(battles)}', result, margin))
        people = wr.estimate(battles, chains=2, sweeps=200, drop=50, workers=1)['people']
        self.assertGreater(people['hammer']['score'], 0)
        self.assertLess(people['edge']['score'], 0)


class Saved(unittest.TestCase):
    def test_every_battle_has_a_margin_and_the_average_is_one(self):
        with (ROOT / wb.TABLE).open(encoding='utf-8', newline='') as f:
            rows = list(csv.DictReader(f))
        found = [float(r['margin']) for r in rows]
        self.assertTrue(all(m.NARROWEST <= x <= m.WIDEST for x in found))
        self.assertAlmostEqual(mean(found), 1, 1)
        self.assertTrue(all(float(r['margin']) == 1 for r in rows if r['result'] == 'draw'))
        hand, pages = read_json(ROOT / m.HAND)['margins'], {r['page'] for r in rows}
        self.assertLessEqual({*hand}, pages)
        self.assertLessEqual({*hand.values()}, {*m.SAID})


if __name__ == '__main__':
    unittest.main()
