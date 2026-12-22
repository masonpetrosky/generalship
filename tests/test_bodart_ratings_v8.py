"""Bodart ratings v8: the full battle list, shared commands, the chains and what follows from them."""

import copy
import csv
import math
import random
import unittest
from collections import Counter
from pathlib import Path
from unittest import mock

from generalship import bodart_final_test as ft
from generalship import bodart_nation_drift as nd
from generalship import bodart_ratings_v7 as v7
from generalship import bodart_ratings_v8 as v8
from generalship import bodart_spreads as sp
from generalship.sources import read_json

ROOT = Path(__file__).resolve().parents[1]
MARLBOROUGH, EUGENE = 'Marlborough, engl. Gen.', 'Eugen, Pz. v. Savoyen, österr. Gen.'


def battle(i, year, a, b, y=1, x=0.0, nations=('france', 'austria_imperial')):
    """An invented battle. A side is one name or a list of names."""
    row = {'id': f'T{i}', 'year': year, 'decade': year // 10 * 10, 'y': y, 'x': x, 'nation_a': nations[0], 'nation_b': nations[1]}
    for s, side in (('a', a), ('b', b)):
        people = [side] if isinstance(side, str) else side
        row |= {s: ' & '.join(people), s + '_raw': ' und '.join(people), **({'joint_' + s: people} if len(people) > 1 else {})}
    return row


class ListTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cohort = read_json(ROOT / v8.COHORT)
        cls.rows = {r['id']: r for r in cls.cohort['rows']}
        cls.old = {r['id']: r for r in read_json(ROOT / v7.COHORT)['rows']}

    def find(self, place, year):
        return next(r for r in self.rows.values() if r['place'].startswith(place) and r['year'] == year)

    def test_every_land_battle_is_listed_or_lacks_something_in_the_book(self):
        ledger, out = self.cohort['ledger'], self.cohort['left_out']
        self.assertEqual((ledger['land_battles'], ledger['listed'], len(out)), (1042, 995, 47))
        self.assertEqual(Counter(b['reason'] for b in out), {'missing_personnel': 24, 'missing_commander': 18, 'undecided': 5})
        self.assertEqual(len(self.rows), 995)
        self.assertFalse(set(self.rows) & {b['id'] for b in out})
        for name in ('Zenta', 'Culloden-Moor', 'Caldiero', 'Mentana', 'Namur'):
            self.assertIn(name, {b['place'] for b in out})

    def test_only_battles_whose_page_was_read_later_change_from_v7(self):
        facts = ('a', 'b', 'year', 'y', 'nation_a', 'nation_b', 'personnel_a', 'personnel_b')
        different = [i for i, r in self.old.items() if any(self.rows[i][k] != r[k] for k in facts)]
        self.assertEqual([(self.rows[i]['place'], self.rows[i]['year']) for i in different], [('Lutternberg', 1762)])
        self.assertEqual({(r['personnel_a'], r['personnel_b']) for r in (self.old[different[0]], self.rows[different[0]])}, {(16000, 18000), (16000, 13000)})
        self.assertEqual(sum(not r['personnel_checked'] for r in self.old.values()), 13)
        self.assertTrue(all(r['personnel_checked'] for r in self.rows.values()))

    def test_a_shared_command_names_every_man_once(self):
        shared = [r for r in self.rows.values() if 'joint_a' in r or 'joint_b' in r]
        self.assertEqual(len(shared), 38)
        for r in self.rows.values():
            men = v8.everyone(r)
            self.assertEqual(len(set(men)), len(men), r['id'])
            for s in v8.SIDES:
                self.assertEqual(r[s], ' & '.join(sp.team(r, s)))
        blenheim, rossbach = self.find('Höchstädt', 1704), self.find('Rossbach', 1757)
        self.assertIn({MARLBOROUGH, EUGENE}, [set(sp.team(blenheim, s)) for s in v8.SIDES])
        self.assertIn('Soubise, franz. Gen.', v8.everyone(rossbach))
        self.assertEqual(len(v8.everyone(rossbach)), 3)

    def test_ranked_commanders_have_unique_reading_names_and_nobody_drops_out(self):
        rows, names = list(self.rows.values()), v8._names(ROOT)
        ranked, before = v8.ranked(rows), v8.ranked(list(self.old.values()))
        self.assertEqual((len(ranked), len(before), len(set(names.values()))), (186, 167, 186))
        self.assertLessEqual(set(before), set(ranked))
        self.assertEqual(sorted(set(ranked) - set(before)), sorted(read_json(ROOT / v8.NAMES)['names']))
        counts = Counter(u for r in rows for u in v8.everyone(r))
        self.assertEqual((counts[v7.NAPOLEON], counts[MARLBOROUGH], counts[EUGENE]), (66, 6, 13))

    def test_the_largest_network_reaches_from_frederick_to_napoleon(self):
        network = v8.networks(self.cohort['rows'])
        self.assertEqual(sum(n == 1 for n in network.values()), 293)
        self.assertEqual(sum(network[u] == 1 for u in v8.ranked(self.cohort['rows'])), 90)
        self.assertEqual({network[v7.NAPOLEON], network['Friedrich II., König v. Preußen']}, {1})

    def test_two_fits_leave_battles_out(self):
        sizes = {kind: sum(v8.in_list(kind, r) for r in self.rows.values()) for kind in v8.FITS}
        self.assertEqual(sizes, {'main': 995, 'without_nation': 995, 'v7_model': 995, 'one_commander': 957, 'without_napoleon': 929})


class RecordTests(unittest.TestCase):
    rows = [battle(1, 1700, ['A', 'B'], 'C'), battle(2, 1701, 'D', ['A', 'E'], 0), battle(3, 1702, 'F', 'G')]

    def test_men_who_led_together_are_linked_and_each_gets_the_battle(self):
        network, own = v8.networks(self.rows), v8.records(self.rows)
        self.assertEqual(network, {**dict.fromkeys('ABCDE', 1), 'F': 2, 'G': 2})
        self.assertEqual([(b[1], b[2], b[5]) for b in own['A']], [('T1', 1, False), ('T2', 1, False)])
        self.assertEqual([(b[1], b[2], b[5]) for b in own['D']], [('T2', 0, True)])
        self.assertEqual(own['B'][0][4], 'A und B')

    def test_equal_estimates_share_a_place_and_networks_stay_apart(self):
        network = {'A': 1, 'B': 1, 'C': 1, 'D': 2}
        self.assertEqual(v8.places({'A': 0.5, 'B': 0.5, 'C': 0.1, 'D': -3.0}, network), {'A': 1, 'B': 1, 'C': 3, 'D': 1})

    def test_the_range_of_places_holds_95_percent_of_the_draws(self):
        network = {'A': 1, 'B': 1, 'C': 1, 'D': 2}
        lines = ['1.00 0.00 -1.00 5.00'] * 97 + ['-2.00 0.00 -1.00 5.00'] * 3  # A is first in 97 of 100 draws and last in 3
        self.assertEqual(v8.place_ranges(lines, list('ABCD'), network), {'A': [1, 3], 'B': [1, 2], 'C': [2, 3], 'D': [1, 1]})
        self.assertEqual(v8.place_ranges(lines[2:98], list('ABCD'), network)['A'], [1, 1])

    def test_the_ratio_is_one_only_if_the_chains_have_one_mean(self):
        self.assertEqual(v8.ratio([[0.5, 1.25]] * 4), 1)
        self.assertAlmostEqual(v8.ratio([[0.0, 1.0], [1.0, 2.0]]), math.sqrt(1.5))  # means 0 and 1, both with variance 1
        self.assertEqual(v8.estimate([[0.0, 1.0], [1.0, 3.0]])[0], 0.5)


class ChainTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = random.Random(4)
        cls.rows = [battle(i, 1700 + i % 25, rng.choice('ABC'), rng.choice(['D', 'E', 'F', ['D', 'E']]), i % 3 != 0, rng.uniform(-1, 1)) for i in range(60)]
        cls.rows = [{**r, 'y': int(r['y']), 'year_group': r['year'] % 5} for r in cls.rows]

    def turned(self, battles):
        """The same list with other winners in these battles."""
        rows = copy.deepcopy(self.rows)
        for i in battles:
            rows[i]['y'] = 1 - rows[i]['y']
        return rows

    def test_winners_of_the_battles_to_predict_are_never_read(self):
        for model in v8.HELD_OUT:
            for scheme in v8.SCHEMES:
                fold, task = nd.folds_of(self.rows, scheme)[1], (model, f'{scheme}/1')
                told = next(i for i in range(len(self.rows)) if i not in fold)
                one, hidden, known = (v8.chain(task, rows, (24, 4)) for rows in (self.rows, self.turned(fold), self.turned([told])))
                self.assertEqual(one, hidden)
                self.assertNotEqual(one, known)
                self.assertEqual(len(one['chances']), len(fold))

    def test_a_chain_saves_the_ratings_its_means_describe(self):
        with mock.patch.object(v8, 'THIN', 1):
            chain = v8.chain(('main', '0'), self.rows, (60, 10))
        ratings = [[float(x) for x in line.split()] for line in chain['ratings']]
        self.assertEqual((len(chain['draws']), len(ratings), len(ratings[0])), (50, 50, 6))
        self.assertEqual(len(chain['moments']), 6 + 2)  # the commanders and the two nations
        for column, (mean, square) in zip(zip(*ratings), chain['moments']):
            self.assertAlmostEqual(sum(column) / 50, mean, delta=0.006)
            self.assertAlmostEqual(sum(x * x for x in column) / 50, square, delta=0.03)

    def test_every_chain_starts_the_same_way_whatever_its_length(self):
        long, short = (v8.chain(('without_nation', '1'), self.rows, length) for length in ((30, 5), (v8.EARLY, 0)))
        self.assertEqual(long['early'], short['early'])
        self.assertEqual(long['early'][1:3], [v8.ft.NONE] * 2)  # this fit holds both nation parts

    def test_the_check_repeats_the_starts_of_the_fit(self):
        # A ranked man whose battles all fall in one year: every draw that is kept takes random numbers for him.
        rows = [*self.rows, *({**battle(f'X{i}', 1712, 'G', opponent, i % 2, 0.1 * i), 'year_group': 2} for i, opponent in enumerate('DEF'))]
        short = {'FITS': {k: (1, (v8.EARLY + 6, v8.EARLY + 2), held) for k, (_, _, held) in v8.FITS.items()}, 'HELD_OUT': dict.fromkeys(v8.HELD_OUT, (v8.EARLY + 4, v8.EARLY + 1))}
        with mock.patch.multiple(v8, **short):
            early = {'/'.join(task): v8.chain(task, rows)['early'] for task in v8.tasks_of(rows)}
            v8.check_starts(rows, {'early': early})
            self.assertNotEqual(early['main/0'], v8.chain(('main', '0'), rows, (v8.EARLY, 0))['early'])
            with self.assertRaisesRegex(ValueError, 'the start of chain main/0'):
                v8.check_starts(rows, {'early': {**early, 'main/0': [x + 0.01 for x in early['main/0']]}})

    def test_one_years_battles_leave_open_how_much_of_a_rating_lasts(self):
        model, spreads, rng = mock.Mock(kinds=['force', 'both', 'commander']), {'commander': 1.0, 'campaign': 2.0}, random.Random(1)
        draws = [v8.lasting(model, [1, 2], [0.0, 3.0, 0.7], spreads, rng) for _ in range(20000)]
        self.assertEqual({own[1] for own in draws}, {0.7})
        mean = sum(own[0] for own in draws) / len(draws)
        self.assertAlmostEqual(mean, 3 * 1 / 5, delta=0.02)  # the lasting part has a fifth of the variance
        self.assertAlmostEqual(sum((own[0] - mean) ** 2 for own in draws) / len(draws), 4 / 5, delta=0.03)


class OpeningTests(unittest.TestCase):
    """The rules of the design for the opening of the report."""

    def say(self, change, high, decade=-0.1, year=-0.1, equal=-0.001):
        part = {'battle': {'change': change, 'high': high}, 'decade': {'high': equal}}
        return v8.far_line({'changes_in_loss': {'commanders': {'decade': part}, 'against_v7': {'decade': {'battle': {'change': decade}}, 'year': {'battle': {'change': year}}}}})

    def test_distant_years(self):
        self.assertTrue(self.say(-0.02, -0.001).startswith('They also help'))
        self.assertTrue(self.say(-0.02, 0.0).endswith('is not certain.'))
        self.assertTrue(self.say(0.0, 0.1).startswith('They do not help'))

    def test_a_gain_that_needs_the_large_decades_is_qualified(self):
        self.assertEqual(self.say(-0.02, -0.001), v8.FAR['clear'])
        self.assertTrue(self.say(-0.02, -0.001, equal=0.01).endswith('If every decade counts the same, this gain is not clear.'))
        self.assertNotIn('counts the same', self.say(-0.02, 0.001, equal=0.01))

    def test_a_model_worse_than_v7s_is_named(self):
        self.assertNotIn("v7's", self.say(-0.02, -0.001))
        self.assertIn('predicts other decades less well', self.say(-0.02, -0.001, decade=0.01))
        self.assertIn('predicts other decades and other years less well', self.say(-0.02, -0.001, 0.0, 0.0))


class PublishedRunTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.run_file, cls.rows = read_json(ROOT / v8.RUN), {r['id']: r for r in read_json(ROOT / v8.COHORT)['rows']}
        cls.report = (ROOT / v8.REPORT).read_text(encoding='utf-8')
        cls.table = list(csv.DictReader((ROOT / v8.CSV_OUT).read_text(encoding='utf-8').splitlines()))
        cls.by_name = {e['name']: e for e in cls.run_file['estimates'] if e['rank'] is not None}

    def test_the_opening_gives_the_verdict_of_the_test_and_then_the_rule_on_distant_years(self):
        _, verdict, second = self.report.split('\n\n')[:3]
        self.assertEqual(verdict, ft.verdict(read_json(ROOT / ft.RUN)))
        adding = self.run_file['changes_in_loss']['commanders']['decade']['battle']
        expected = 'They do not help' if adding['change'] >= 0 else 'They also help' if adding['high'] < 0 else 'Whether they help'
        self.assertEqual([text for text in ('They do not help', 'They also help', 'Whether they help') if text in second], [expected])
        self.assertIn('The chains agree' if max(self.run_file['agreement'].values()) <= 1.05 else 'The chains do not agree well enough', self.report)

    def test_every_battle_of_the_test_lay_within_two_years_of_a_known_one(self):
        known = {r['year'] for r in read_json(ROOT / v7.COHORT)['rows']}
        self.assertEqual(max(min(abs(r['year'] - y) for y in known) for r in read_json(ROOT / ft.BATTLES)['rows']), 2)

    def test_the_table_ranks_every_commander_with_three_battles_by_his_estimate(self):
        self.assertEqual(len(self.table), 186)
        for n in {row['network'] for row in self.table}:
            own = [row for row in self.table if row['network'] == n]
            self.assertEqual([int(row['rank']) for row in own], list(range(1, len(own) + 1)))
            self.assertEqual(own, sorted(own, key=lambda row: -float(row['estimate'])))
        for row in self.table:
            self.assertGreaterEqual(int(row['battles']), 3)
            self.assertLessEqual(int(row['rank_low_95']), int(row['rank_high_95']))

    def test_the_saved_draws_have_the_published_means(self):
        lines = [[float(x) for x in line.split()] for line in self.run_file['rating_draws']]
        people = [e for e in sorted(self.by_name.values(), key=lambda e: e['unit'])]
        self.assertEqual({len(line) for line in lines}, {186})
        for e, column in zip(people, zip(*lines)):
            self.assertAlmostEqual(sum(column) / len(column), e['theta'], delta=0.2)

    def test_shared_battles_named_in_the_report_belong_to_the_men_it_names(self):
        def fought(name, place, year):
            return [i for i in self.by_name[name]['battle_ids'] if self.rows[i]['place'].startswith(place) and self.rows[i]['year'] == year]

        self.assertEqual(len(fought('Marlborough', 'Höchstädt', 1704)), 1)
        self.assertEqual(fought('Marlborough', 'Höchstädt', 1704), fought('Eugene of Savoy', 'Höchstädt', 1704))
        self.assertEqual(len(fought('Soubise', 'Rossbach', 1757)), 1)
        self.assertIn('Marlborough and Eugene now have Höchstädt (Blenheim), and Soubise has Rossbach', self.report)

    def test_what_the_report_says_about_surprising_places(self):
        self.assertIn(v8.SURPRISES[0], self.report)
        men = [self.by_name[name] for name in ('Bianchi', 'Alvinczy', 'Wellington', 'Napoleon')]
        bianchi, alvinczy, wellington, napoleon = men
        self.assertEqual([(e['rank'], e['wins'], e['battles']) for e in men[:3]], [(3, 3, 3), (7, 2, 4), (2, 18, 18)])
        self.assertGreater(bianchi['ranks_95'][1] - bianchi['ranks_95'][0], 60)
        sides = [(r, 'a' if bianchi['unit'] in sp.team(r, 'a') else 'b') for r in map(self.rows.get, bianchi['battle_ids'])]
        self.assertEqual(sum(r['personnel_' + {'a': 'b', 'b': 'a'}[s]] > 2 * r['personnel_' + s] for r, s in sides), 2)
        for i in alvinczy['battle_ids']:
            self.assertIn(i, napoleon['battle_ids'])
            self.assertEqual({self.rows[i]['a'], self.rows[i]['b']}, {alvinczy['unit'], napoleon['unit']})
        bare = {e['unit']: e['rank'] for e in self.run_file['sensitivities']['without_nation']['estimates']}
        self.assertLess(bare[wellington['unit']], bare[napoleon['unit']])

    def test_the_ranges_of_the_spreads_end_close_to_the_limit(self):
        ranges = self.run_file['spreads']['main']['range_95']
        self.assertTrue(all(sp.WIDEST - 0.15 < ranges[part][2] < sp.WIDEST for part in ('nation', 'period', 'commander')), ranges)

    def test_the_fit_is_made_once(self):
        with self.assertRaisesRegex(Exception, 'already exists'):
            v8.run_experiment(ROOT)


if __name__ == '__main__':
    unittest.main()
