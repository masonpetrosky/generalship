"""Wins above an average commander: the watched chains, the check on hidden years, and what the report says."""

import copy
import csv
import math
import os
import random
import unittest
from pathlib import Path
from unittest import mock

from test_bodart_ratings_v8 import battle

from generalship import bodart_common as bc
from generalship import bodart_final_test as ft
from generalship import bodart_nation_drift as nd
from generalship import bodart_ratings_v7 as v7
from generalship import bodart_ratings_v8 as v8
from generalship import bodart_spreads as sp
from generalship import bodart_wins_above_average as waa
from generalship.sources import read_json

ROOT = Path(__file__).resolve().parents[1]


class WorthTests(unittest.TestCase):
    """A fought twice in 1700, once alone and once beside B, and in 1701 on side b. B was seen in 1700 and 1702, C and D in one year each."""

    rows = [battle(1, 1700, 'A', 'C'), battle(2, 1700, ['A', 'B'], 'C'), battle(3, 1701, 'D', 'A'), battle(4, 1702, 'B', 'E')]
    odds, spreads = [0.4, -0.3, 1.1, 0.2], {'nation': 1.0, 'period': 1.0, 'commander': 1.0, 'campaign': 0.5}

    def setUp(self):
        self.model, rng = sp.Model(sp.blind(self.rows)), random.Random(8)
        self.unknowns = [rng.gauss(0, 1) for _ in self.model.kinds]

    def of(self, *who):
        return self.unknowns[self.model.place[who]]

    def noise(self, i):
        """What is left of a battle's log-odds after all that the model knows by name."""
        return self.odds[i] - sum(size * self.unknowns[j] for j, size in self.model.battles[i][0])

    def watch(self, people, steps=1, hidden=None, thin=1):
        worth = waa.Worth(self.rows, people, 'test', hidden, thin)
        for n in range(100, 100 + steps):
            worth(n, self.model, (self.odds, self.spreads, 8), self.unknowns)
        return worth

    def test_an_average_man_takes_over_a_commanders_rating_and_year_but_only_his_share_of_the_command(self):
        whole = self.of('commander', 'A') + self.of('campaign', 'A', 1700)
        (own, average), (shared, beside) = self.watch(['A']).means()[:2]
        self.assertAlmostEqual(own, bc.sigmoid(0.4), places=5)
        self.assertAlmostEqual(average, bc.sigmoid(0.4 - whole), places=5)
        self.assertAlmostEqual(shared, bc.sigmoid(-0.3), places=5)
        self.assertAlmostEqual(beside, bc.sigmoid(-0.3 - whole / 2), places=5)

    def test_a_man_seen_in_one_year_has_rating_and_form_in_one_number(self):
        self.assertEqual(self.model.kinds[self.model.place['commander', 'C']], 'both')
        self.assertAlmostEqual(self.watch(['C']).means()[0][1], bc.sigmoid(-0.4 - self.of('commander', 'C')), places=5)

    def test_the_form_in_a_years_only_battle_is_drawn_from_the_noise_of_that_battle(self):
        # Battle 3 has two sources of noise: D's only battle (rating and form, variance 1.25) and A's form of 1701 (variance 0.25).
        worth = waa.Worth(self.rows, ['A'], 'test')
        draws = [worth.parts(self.model, self.odds, self.spreads, self.unknowns)[2] - self.of('commander', 'A') for _ in range(20000)]
        mean = sum(draws) / len(draws)
        self.assertAlmostEqual(mean, -self.noise(2) * 0.25 / 1.5, delta=0.02)  # A led side b, so his share of the noise has the other sign
        self.assertAlmostEqual(sum((x - mean) ** 2 for x in draws) / len(draws), 0.25 * (1 - 0.25 / 1.5), delta=0.01)
        # In battle 4 E's only battle and B's form of 1702 share the noise in the same way; in battle 2 B's form of 1700 is the only source, so it is known.
        beside = waa.Worth(self.rows, ['B'], 'test').parts(self.model, self.odds, self.spreads, self.unknowns)[0]
        self.assertAlmostEqual(beside, self.of('commander', 'B') / 2 + self.noise(1))

    def test_of_a_hidden_year_only_the_rating_counts(self):
        worth = self.watch(['A'], hidden={0, 2})
        self.assertEqual([i for i, *_ in worth.entries], [0, 2])
        self.assertAlmostEqual(worth.means()[0][1], bc.sigmoid(0.4 - self.of('commander', 'A')), places=5)
        self.assertAlmostEqual(worth.means()[1][1], bc.sigmoid(-1.1 - self.of('commander', 'A')), places=5)

    def test_wins_above_average_add_up_the_differences_of_all_his_battles(self):
        worth = self.watch(['A', 'C'], hidden={0, 1, 2})
        by_man = [sum(own - average for (_, _, _, k), (own, average) in zip(worth.entries, worth.means()) if k == n) for n in (0, 1)]
        for total, expected in zip(worth.draws[0], by_man):
            self.assertAlmostEqual(total, expected, places=5)

    def test_the_early_step_is_kept_apart_and_only_every_nth_draw_is_saved(self):
        worth = self.watch(['A', 'C'], steps=6, thin=3)
        self.assertEqual((worth.kept, len(worth.draws), worth.early), (6, 2, []))
        worth(v8.EARLY, self.model, (self.odds, self.spreads, 8), self.unknowns)
        self.assertEqual((worth.kept, len(worth.draws), len(worth.early)), (6, 2, 2))
        self.assertAlmostEqual(worth.early[0], sum(own for own, _ in worth.means()), places=5)


class HeldUpTests(unittest.TestCase):
    rows = [battle(1, 1700, 'A', 'B', 1), battle(2, 1710, 'B', 'A', 1), battle(3, 1720, 'A', 'B', 1)]

    def test_what_was_promised_and_what_came(self):
        check = waa.held_up(self.rows, [['T1', 'A', 0.8, 0.5], ['T1', 'B', 0.2, 0.3], ['T2', 'A', 0.6, 0.5]])
        self.assertAlmostEqual(check['promised'], 0.3 + 0.1 + 0.1)
        self.assertAlmostEqual(check['came'], (1 - 0.5) + (0.3 - 0) + (0 - 0.5))  # A won, B lost as a man below average should, A lost
        self.assertAlmostEqual(check['ratio'], 0.3 / 0.5)
        self.assertEqual((check['battles'], check['commanders']), (2, 2))
        self.assertEqual([check['groups'][k]['cases'] for k in ('above', 'below')], [2, 1])
        self.assertAlmostEqual(check['groups']['below']['came'], 0.3)

    def test_the_interval_resamples_whole_decades(self):
        # Decade 1700 gives twice what it promises and decade 1720 nothing: every mixture of the two lies between.
        check = waa.held_up(self.rows, [['T1', 'A', 0.75, 0.5], ['T3', 'B', 0.5, 0.0]])
        self.assertEqual([round(x, 9) for x in check['interval_95']], [0.0, 2.0])

    def test_the_rule_for_the_second_paragraph(self):
        for interval, expected in (([-0.1, 1.4], 'unsure'), ([0.0, 0.9], 'unsure'), ([0.2, 0.9], 'less'), ([0.6, 1.4], 'as_promised'), ([1.1, 1.9], 'more')):
            self.assertEqual(waa.outcome({'interval_95': interval}), expected)
        self.assertEqual(set(waa.HOLDS), {'unsure', 'less', 'as_promised', 'more'})

    def test_agreement_of_two_orders(self):
        size = {'A': 3.0, 'B': 2.0, 'C': 1.0}
        self.assertEqual(waa.agreement(size, {u: 10 * x for u, x in size.items()}), 1)
        self.assertEqual(waa.agreement(size, {u: -x for u, x in size.items()}), -1)


class CloserLookTests(unittest.TestCase):
    """The part of the report that was worked out after the run: who is known from later years only?"""
    # A wins three battles in three decades and then loses to B, who fights on for three more. C and D fight once each.
    years = [(1700, 'A', 'X', 1), (1710, 'A', 'Y', 1), (1720, 'A', 'Z', 1), (1730, 'A', 'B', 0), (1740, 'B', 'P', 1), (1750, 'B', 'Q', 1), (1760, 'B', 'R', 1), (1770, 'C', 'D', 1)]
    rows = [{**battle(i, year, a, b, y), 'year_group': i} for i, (year, a, b, y) in enumerate(years)]

    def look(self, hidden):
        halves = {'new': [0.8] * 8, 'nation': [0.5] * 8}
        test = {'battles': [{'id': r['id'], 'chance_of_winner': {'new': 0.6, 'nation': 0.5}} for r in (*self.rows[3:5], self.rows[7])]}
        return waa.closer_look(self.rows, {'halves': {m: {s: [p, p] for s in v8.SCHEMES} for m, p in halves.items()}}, test, dict.fromkeys(v8.SCHEMES, hidden))

    def test_a_battle_of_the_same_year_is_not_a_later_one(self):
        self.assertFalse(waa.fought_on(self.rows[3], 'a', {'A': [1700, 1730]}))
        self.assertTrue(waa.fought_on(self.rows[3], 'a', {'A': [1731]}))
        self.assertFalse(waa.fought_on(self.rows[3], 'b', {'A': [1731]}))

    def test_a_career_is_known_without_the_hidden_battles(self):
        for scheme in v8.SCHEMES:
            known = waa.known_careers(self.rows, scheme)
            self.assertEqual(known[3], {'A': [1700, 1710, 1720], 'B': [1740, 1750, 1760], 'C': [1770], 'D': [1770], **{u: [y] for y, _, u, _ in self.years[:3]}, **{u: [y] for y, _, u, _ in self.years[4:7]}})
            self.assertEqual(known[0]['A'], [1710, 1720, 1730])
            self.assertNotIn('C', known[7])

    def test_only_battles_from_earlier_years_make_a_case_fair(self):
        # In 1730 A was known from three earlier battles, B only from three later ones.
        look = self.look([[self.rows[3]['id'], 'A', 0.7, 0.4], [self.rows[3]['id'], 'B', 0.3, 0.2]])
        for scheme in v8.SCHEMES:
            fair, later = look['enough_before'][scheme]['all'], look['needs_later'][scheme]
            self.assertEqual((fair['battles'], fair['commanders'], fair['groups']['above']['cases'], later['cases']), (1, 1, 1, 1))
            self.assertAlmostEqual(fair['promised'], 0.3)
            self.assertAlmostEqual(fair['came'], -0.4)  # A lost
            self.assertAlmostEqual(later['promised'], 0.1)
            self.assertAlmostEqual(later['came'], 0.8)  # B won

    def test_the_hint_is_there_when_only_one_side_fought_again(self):
        look = self.look([[self.rows[3]['id'], 'A', 0.7, 0.4]])
        # Only A fights again after his first three battles, only B after that of 1730 and his next two, and nobody after the last two of the list.
        self.assertEqual(look['one_fought_on'], {'battles': 6, 'won': 6})
        for scheme in v8.SCHEMES:
            self.assertEqual({k: c['battles'] for k, c in look['names'][scheme].items()}, {'all': 8, 'hint': 6, 'no_hint': 2})
        unseen = look['names']['unseen']  # the battles of 1730, 1740 and 1770: B is known from 1750 and 1760
        self.assertEqual({k: c['battles'] for k, c in unseen.items()}, {'all': 3, 'hint': 2, 'no_hint': 1})
        self.assertAlmostEqual(unseen['all']['change'], math.log(0.5 / 0.6))


SHORT = {'FITS': {k: (2, (v8.EARLY + 12, v8.EARLY + 2), held) for k, (_, _, held) in v8.FITS.items()},
         'HELD_OUT': dict.fromkeys(v8.HELD_OUT, (v8.EARLY + 6, v8.EARLY + 2)), 'THIN': 2}


class PipelineTests(unittest.TestCase):
    """The whole way from the chains to the report, on a small battle list with invented winners and very short chains."""

    @classmethod
    def setUpClass(cls):
        rng = random.Random(4)
        cls.rows = [battle(i, 1700 + i % 25, rng.choice('ABC'), rng.choice(['D', 'E', 'F', ['D', 'E']]), rng.randrange(2), rng.uniform(-1, 1)) for i in range(60)]
        cls.rows += [battle(f'X{i}', 1712, 'G', 'H', i % 2) for i in range(3)]  # a second network, seen in one year only
        cls.rows += [battle('Y', 1703, 'A', 'I', 1)]  # I never fights again
        cls.rows = [{**r, 'year_group': r['year'] % 5} for r in cls.rows]
        with mock.patch.multiple(v8, **SHORT), mock.patch.dict(os.environ, {'GENERALSHIP_WORKERS': '1'}):
            raw = v8.make_chains(cls.rows)
            cls.old = {**raw, 'estimates': v8.estimates(cls.rows, {}, {'estimates': []}, raw), 'nation_names': {'france': 'France', 'austria_imperial': 'Austria'},
                       'summary': {'networks': 2}}
            cls.raw = waa.make_chains(cls.rows, cls.old)
            shared = waa._shared(cls.rows, cls.old)
            cls.worlds = {kind: [waa.world((kind, k), shared, (v8.EARLY + 10, v8.EARLY + 1)) for k in range(2)] for kind in waa.WORLDS}
        with mock.patch.object(waa, '_bindings', return_value={}):
            cls.run_file = waa.assemble(ROOT, 'abc', cls.rows, cls.old, {'reliability': waa.reliability(cls.worlds)}, cls.raw)
        test = {'battles': [{'id': r['id'], 'chance_of_winner': {'new': 0.6, 'nation': 0.5}} for r in (*cls.rows[::4], cls.rows[-1])]}
        cls.shown = cls.run_file | {'closer_look': waa.closer_look(cls.rows, cls.old, test, cls.run_file['hidden'])}

    def test_watching_changes_nothing(self):
        with mock.patch.multiple(v8, **SHORT):
            for task in (('main', '1'), ('v7_model', '0'), ('new', 'year/2')):
                chain, watch = waa.replay(task, self.rows)
                self.assertEqual(chain, v8.chain(task, self.rows))
                self.assertTrue(waa.repeats(task, chain, self.rows, self.old))
                self.assertGreater(watch.kept, 0)
                other = copy.deepcopy(chain)
                (other['chances'] if task[0] == 'new' else other['moments'])[0][0] += 1e-6
                self.assertFalse(waa.repeats(task, other, self.rows, self.old))

    def test_hidden_winners_are_never_read_and_only_hidden_battles_count(self):
        with mock.patch.multiple(v8, **SHORT):
            for scheme in v8.SCHEMES:
                fold, task = nd.folds_of(self.rows, scheme)[1], ('new', f'{scheme}/1')
                turned = [{**r, 'y': 1 - r['y']} if i in fold else r for i, r in enumerate(self.rows)]
                one, other = (waa.replay(task, rows)[1] for rows in (self.rows, turned))
                self.assertEqual((one.means(), one.early), (other.means(), other.early))
                self.assertLessEqual({i for i, *_ in one.entries}, set(fold))
                self.assertEqual(one.people, v8.ranked([r for i, r in enumerate(self.rows) if i not in fold]))

    def test_his_wins_are_the_sum_of_three_parts(self):
        chances = {}
        for _, u, own, average in self.raw['chances']:
            chances.setdefault(u, []).append((own, average))
        for e in self.run_file['commanders']:
            own, average = map(sum, zip(*chances[e['unit']]))
            self.assertEqual(len(chances[e['unit']]), e['battles'])
            self.assertAlmostEqual(e['average'] + e['above'] + e['rest'], e['wins'])
            self.assertAlmostEqual(e['average'], average, places=4)
            self.assertAlmostEqual(e['above'], own - average, places=4)
            self.assertLessEqual(e['range_95'][0], e['range_95'][1])

    def test_places_are_given_within_each_network(self):
        first, second = waa.ranking(self.run_file), waa.ranking(self.run_file, 2)
        self.assertEqual([e['rank'] for e in first], list(range(1, 7)))
        self.assertEqual({e['unit'] for e in second}, {'G', 'H'})
        self.assertEqual([e['above'] for e in first], sorted((e['above'] for e in first), reverse=True))

    def test_report_and_table_can_be_written(self):
        report, table = waa.render_report(self.shown), list(csv.DictReader(waa.render_csv(self.run_file).splitlines()))
        self.assertIn(waa.HOLDS[waa.outcome(self.run_file['held_up']['year']['all'])], report.split('\n\n')[2])
        self.assertEqual(len(table), 8)
        for row in table:
            self.assertAlmostEqual(sum(float(row[k]) for k in ('wins_average_commander', 'wins_above_average', 'rest')), int(row['wins']), delta=0.002)
        self.assertNotIn('-0.0*', report)
        self.assertNotIn('-0.0 ', report)

    def test_the_closer_look_leaves_no_case_out(self):
        for scheme, chances in self.run_file['hidden'].items():
            fair, later = self.shown['closer_look']['enough_before'][scheme]['all'], self.shown['closer_look']['needs_later'][scheme]
            self.assertEqual(sum(g['cases'] for g in fair['groups'].values()) + later['cases'], len(chances))
            names = self.shown['closer_look']['names'][scheme]
            self.assertEqual((names['all']['battles'], names['hint']['battles'] + names['no_hint']['battles']), (len(self.rows), len(self.rows)))

    def test_an_invented_world_starts_the_same_way_whatever_its_length(self):
        with mock.patch.multiple(v8, **SHORT):
            for kind, own in self.worlds.items():
                start = waa.world((kind, 0), waa._shared(self.rows, self.old), (v8.EARLY, v8.EARLY))
                self.assertEqual(start, {k: own[0][k] for k in ('numbers', 'early')})
                self.assertNotEqual(own[0]['numbers'], own[1]['numbers'])
                self.assertLessEqual(own[0]['inside'], own[0]['commanders'])
        self.assertIn(self.worlds['like_v8'][0]['numbers'], [d for own in self.old['draws']['main'] for d in own])

    def test_what_the_worlds_add_up_to(self):
        one = {'commanders': 4, 'inside': 4, 'size': 8.0, 'error': 1.0, 'plain_error': 4.0, 'together': 6.0, 'estimated': 5.0, 'order': 0.5}
        other = {**one, 'inside': 2, 'size': 24.0, 'error': 1.0, 'plain_error': 12.0, 'order': 0.9}
        self.assertEqual(waa.reliability({'like_v8': [one, other]})['like_v8'],
                         {'worlds': 2, 'cases': 8, 'inside': 0.75, 'size': 2.0, 'error': 0.5, 'plain_error': 2 ** 0.5, 'true_per_estimated': 1.2, 'order': 0.7})


class WorldTests(unittest.TestCase):
    def test_a_world_keeps_the_parts_its_winners_were_drawn_from(self):
        rows, spreads = [battle(i, 1700 + i % 7, 'ABC'[i % 3], ['D', 'E'] if i % 2 else 'F') for i in range(40)], dict.fromkeys(sp.PARTS, 0.8)
        won, odds, parts = sp.imagine(rows, 1.5, spreads, 8, random.Random(3))
        self.assertEqual(won, sp.invent(rows, 1.5, spreads, 8, random.Random(3)))
        self.assertEqual({u for kind, u, *_ in parts if kind == 'commander'}, set('ABCDEF'))
        flat = sp.imagine(rows, 1.5, dict.fromkeys(sp.PARTS, 0.0), 8, random.Random(3))[1]
        self.assertEqual(flat, [1.5 * r['x'] for r in rows])
        self.assertNotEqual(odds, flat)



class PublishedRunTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.run_file, cls.old = read_json(ROOT / waa.RUN), read_json(ROOT / v8.RUN)
        cls.rows = {r['id']: r for r in read_json(ROOT / v8.COHORT)['rows']}
        cls.report, cls.look = (ROOT / waa.REPORT).read_text(encoding='utf-8'), waa.complete(ROOT, cls.run_file)['closer_look']
        cls.by_name = {e['name']: e for e in cls.run_file['commanders']}
        cls.table = list(csv.DictReader((ROOT / waa.CSV_OUT).read_text(encoding='utf-8').splitlines()))

    def test_every_ranked_commander_has_his_record_of_v8_in_three_parts(self):
        ranked = {e['unit']: e for e in self.old['estimates'] if e['rank'] is not None}
        self.assertEqual((len(self.run_file['commanders']), {e['unit'] for e in self.run_file['commanders']}), (186, set(ranked)))
        for e in self.run_file['commanders']:
            self.assertEqual([e[k] for k in ('battles', 'wins', 'network')], [ranked[e['unit']][k] for k in ('battles', 'wins', 'network')])
            self.assertAlmostEqual(e['average'] + e['above'] + e['rest'], e['wins'])
            self.assertTrue(0 < e['average'] < e['battles'] and e['range_95'][0] <= e['above'] <= e['range_95'][1], e['name'])
        self.assertEqual(sum(int(row['battles']) for row in self.table), len(self.run_file['chances']))

    def test_the_chances_of_the_two_sides_add_up_to_one(self):
        sides = {}
        for i, u, own, _ in self.run_file['chances']:
            sides.setdefault(i, {})['a' if u in sp.team(self.rows[i], 'a') else 'b'] = own
        both = [own for own in sides.values() if len(own) == 2]
        self.assertGreater(len(both), 200)
        for own in both:
            self.assertAlmostEqual(own['a'] + own['b'], 1, delta=2e-6)

    def test_hidden_battles_count_only_men_with_three_other_battles(self):
        for scheme, chances in self.run_file['hidden'].items():
            folds = nd.folds_of(list(self.rows.values()), scheme)
            ids = list(self.rows)
            fold_of = {ids[i]: n for n, fold in enumerate(folds) for i in fold}
            seen = {}
            for i, r in self.rows.items():
                for u in v8.everyone(r):
                    seen.setdefault(u, []).append(fold_of[i])
            expected = {(i, u) for i, r in self.rows.items() for u in v8.everyone(r) if sum(n != fold_of[i] for n in seen[u]) >= v8.MIN_BATTLES}
            self.assertEqual({(i, u) for i, u, *_ in chances}, expected)
            self.assertEqual(len(chances), len(expected))

    def test_the_opening_names_the_first_and_then_follows_the_rule(self):
        _, first, second = self.report.split('\n\n')[:3]
        self.assertTrue(first.startswith(f"**{waa.ranking(self.run_file)[0]['name']} comes first"), first)
        self.assertTrue(second.startswith(f"**{waa.HOLDS[waa.outcome(self.run_file['held_up']['year']['all'])]}**"), second)
        self.assertEqual('The chains are long enough' in self.report, self.run_file['largest_error'] <= waa.PRECISE)

    def test_the_table_ranks_every_commander_by_wins_above_average(self):
        self.assertEqual(len(self.table), 186)
        for n in {row['network'] for row in self.table}:
            own = [row for row in self.table if row['network'] == n]
            self.assertEqual([int(row['rank']) for row in own], list(range(1, len(own) + 1)))
            self.assertEqual(own, sorted(own, key=lambda row: -float(row['wins_above_average'])))

    def test_the_saved_run_does_not_contain_what_was_worked_out_later(self):
        self.assertNotIn('closer_look', self.run_file)
        self.assertIn('This part was worked out after the run.', self.report)

    def test_what_the_report_says_about_surprising_places(self):
        self.assertIn(waa.PLACES, self.report)
        karl, massena, bianchi = (self.by_name[name] for name in ('Archduke Karl', 'Masséna', 'Bianchi'))
        self.assertEqual([(e['rank'], e['wins'], e['battles'], round(e['average'])) for e in (karl, massena)], [(4, 11, 22, 8), (90, 13, 24, 14)])
        self.assertEqual((bianchi['rating_rank'], bianchi['rank'], bianchi['battles']), (3, 20, 3))
        self.assertEqual(massena['rank'], len(waa.ranking(self.run_file)))
        self.assertTrue(massena['range_95'][0] < 0 < massena['range_95'][1])
        self.assertGreater(self.run_file['other_fits']['without_nation']['above'][massena['unit']], 0)
        his = [(r, s) for i, u, *_ in self.run_file['chances'] if u == karl['unit'] for r in [self.rows[i]] for s in 'ab' if u in sp.team(r, s)]
        self.assertEqual(sum(v7.NAPOLEON in v8.everyone(r) for r, _ in his), 6)
        self.assertEqual({(r['nation_' + s], r['nation_' + ('b' if s == 'a' else 'a')]) for r, s in his}, {('austria_imperial', 'france')})
        rating = {n['nation']: n['theta'] for n in self.old['nations']}
        self.assertGreater(rating['france'], rating['austria_imperial'])

    def test_what_the_report_says_about_the_closer_look(self):
        design, fair = self.run_file['held_up'], self.look['enough_before']
        for checks in (design, fair):
            groups = checks['year']['all']['groups']
            self.assertTrue(groups['above']['came'] > 0 > groups['below']['came'])  # those below average won more than average men
            self.assertLessEqual(checks['decade']['without_napoleon']['interval_95'][0], 0)
        self.assertEqual(waa.outcome(fair['year']['all']), waa.outcome(design['year']['all']))
        one = self.look['one_fought_on']
        self.assertIn(f"that side had won {one['won']} of them ({one['won'] / one['battles']:.0%})", self.report)
        self.assertGreater(one['won'], 0.7 * one['battles'])

    def test_what_is_said_about_the_hint_in_v8s_tests(self):
        names, report = self.look['names'], (ROOT / v8.REPORT).read_text(encoding='utf-8')
        for scheme in v8.SCHEMES:
            for k in ('change', 'low', 'high'):  # the first column is what v8 itself published
                self.assertAlmostEqual(names[scheme]['all'][k], self.old['changes_in_loss']['commanders'][scheme]['battle'][k])
            self.assertLess(names[scheme]['all']['change'], names[scheme]['no_hint']['change'])
            self.assertTrue(names[scheme]['no_hint']['change'] < 0 < names[scheme]['no_hint']['high'])
        gain = read_json(ROOT / ft.RUN)['answers']['commanders']['all']
        self.assertAlmostEqual(-names['unseen']['all']['change'], gain['per_battle'], places=5)
        self.assertLessEqual(names['unseen']['no_hint']['change'], names['unseen']['all']['change'])
        self.assertIn(v8.LATER_LOOK.replace('a hint', f'[a hint]({v8.LATER_LOOK_AT})'), report.split('\n\n')[2])
        self.assertIn(v8.LATER_LOOK_WHY, report)
        self.assertIn("\n### The same hint in v8's tests\n", self.report)  # where both links of v8's report lead

    def test_the_run_is_made_once(self):
        with self.assertRaisesRegex(Exception, 'already exists'):
            waa.run_experiment(ROOT)


if __name__ == '__main__':
    unittest.main()
