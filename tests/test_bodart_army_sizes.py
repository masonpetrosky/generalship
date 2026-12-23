"""How much the ratings depend on exact army sizes: the measured differences, the invented lists, the fits and what the report says."""

import contextlib
import io
import json
import math
import random
import statistics
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from test_bodart_ratings_v8 import battle

from generalship import bodart_army_sizes as az
from generalship import bodart_common as bc
from generalship import bodart_ratings_v7 as v7
from generalship import bodart_ratings_v8 as v8
from generalship import bodart_spreads as sp
from generalship.sources import digest, read_csv, read_json

ROOT = Path(__file__).resolve().parents[1]
FLAT = {'nation': 0.0, 'commander': 0.0, 'rest': 1.0, 'lean': 0.0, 'lean_error': 0.0, 'form': [-1.0, 1.0]}


def cohort():
    return read_json(ROOT / v8.COHORT)['rows']


def errors_of(rows, pattern, share=1.0, seed=1):
    return [new['x'] - r['x'] for r, new in zip(rows, az.version(rows, pattern, share, random.Random(seed)))]


class DifferenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = cohort()
        cls.by_id = {r['id']: r for r in cls.rows}
        cls.sizes = {'harbottle': az.harbottle_sizes(ROOT), 'civil_war': az.civil_war_sizes(ROOT, cls.rows)}

    def test_how_many_battles_have_other_sizes(self):
        self.assertEqual({name: len(own) for name, own in self.sizes.items()}, {'harbottle': 97, 'civil_war': 34})
        self.assertEqual(len(set.intersection(*map(set, self.sizes.values()))), 6)
        self.assertEqual(len(az.other_sizes(ROOT, self.rows)), 125)
        self.assertTrue(set(az.other_sizes(ROOT, self.rows)) <= set(self.by_id))

    def test_sizes_stand_on_the_side_of_their_army(self):
        """Three battles read in the sources: Harbottle's Leuthen and Marengo, and our own estimate for Gettysburg."""
        def sizes(own, place, year):
            r = next(r for r in self.rows if r['place'].startswith(place) and r['year'] == year)
            return {r['nation_' + s]: n for s, n in zip('ab', own[r['id']])}
        self.assertEqual(sizes(self.sizes['harbottle'], 'Leuthen', 1757), {'prussia_germany': 33000, 'austria_imperial': 90000})
        self.assertEqual(sizes(self.sizes['civil_war'], 'Gettysburg', 1863), {'usa_union': 83290, 'usa_confederate': 75050})

    def test_the_civil_war_battles_are_the_linked_ones(self):
        """Every battle has the place of the battle that Arnold's table links it with."""
        strengths = {e['battle_id']: e for e in read_json(ROOT / az.STRENGTHS)['engagements']}
        printed = {int(b['battle_id']): b for b in read_csv(ROOT / az.NUMBERED)}
        points = {tuple(sorted(e['sides'][s]['estimate']['point'] for s in ('US', 'Confederate'))): e['name'] for e in strengths.values()
                  if all((e['sides'][s]['estimate'] or {}).get('point') for s in ('US', 'Confederate'))}
        for i, own in self.sizes['civil_war'].items():
            r, name = self.by_id[i], points[tuple(sorted(own))]
            linked = [printed[x['battles_from'][0]] for x in read_json(ROOT / az.LINKS) if len(x['battles_to']) == 1 and strengths.get(x['battles_to'][0], {}).get('name') == name]
            self.assertIn((str(r['year']), True), [(b['start_date'][:4], r['place'].startswith(b['battle_name'].split('-')[0].split()[0])) for b in linked], r['place'])

    def test_a_difference_counts_from_side_a_and_the_lean_from_the_winner(self):
        won, lost = battle(1, 1700, 'A', 'B', x=0.5), battle(2, 1700, 'C', 'D', y=0, x=-0.2)
        pairs = az.differences([won, lost, battle(3, 1700, 'E', 'F')], {'T1': (200, 100), 'T2': (100, 100)})
        self.assertEqual([r['id'] for r, _ in pairs], ['T1', 'T2'])
        self.assertAlmostEqual(pairs[0][1], math.log(2) - 0.5)
        self.assertAlmostEqual(pairs[1][1], 0.2)
        self.assertEqual(az.winner_first(pairs), [pairs[0][1], -pairs[1][1]])

    def test_own_errors_are_told_apart(self):
        rng, pairs = random.Random(3), []
        for i in range(20000):
            truth, y = rng.gauss(0, 0.7), rng.randrange(2)
            bodart, other = truth + rng.gauss(0, 0.2), truth + rng.gauss(0, 0.5)
            pairs.append((battle(i, 1700, 'A', 'B', y=y, x=bodart), other - bodart))
        for own, true in zip(az.own_errors(pairs), (0.2, 0.5)):
            self.assertAlmostEqual(own, true, delta=0.03)


class PatternTests(unittest.TestCase):
    def test_one_sided_parts_are_found_again(self):
        """Six times 90 battles between 12 nations and 40 commanders, with known one-sided errors."""
        true, rng, found = {'nation': 0.3, 'commander': 0.0, 'rest': 0.4}, random.Random(5), []
        for _ in range(6):
            nations, pairs = [rng.gauss(0, true['nation']) for _ in range(12)], []
            for i in range(90):
                (n, m), y = rng.sample(range(12), 2), rng.randrange(2)
                r = battle(i, 1700, f'C{rng.randrange(20)}', f'D{rng.randrange(20)}', y=y, nations=(f'n{n}', f'n{m}'))
                pairs.append((r, nations[n] - nations[m] + rng.gauss(0, true['rest']) + (-0.2 if y else 0.2)))
            model = az.OneSided(pairs)
            _, spreads = model.best()
            found.append({**spreads, 'lean': model.fit(spreads)[1]})
        for part, value in {**true, 'lean': -0.2}.items():
            self.assertAlmostEqual(statistics.fmean(own[part] for own in found), value, delta=0.1, msg=part)

    def test_the_likelihood_is_that_of_a_normal_distribution(self):
        """Three battles, two with the same nation on side a: compared with the formula written out."""
        rows = [battle(1, 1700, 'A', 'B', nations=('n', 'x')), battle(2, 1700, 'C', 'D', y=0, nations=('n', 'y')), battle(3, 1700, 'A', 'E', nations=('m', 'z'))]
        d, w, (n, c, e) = [0.3, -0.5, 0.2], [1.0, -1.0, 1.0], (0.04, 0.09, 0.16)
        k = [[2 * n + 2 * c + e, n, c], [n, 2 * n + 2 * c + e, 0.0], [c, 0.0, 2 * n + 2 * c + e]]
        det = k[0][0] * k[1][1] * k[2][2] - k[0][1] ** 2 * k[2][2] - k[0][2] ** 2 * k[1][1]
        inverse = [[(k[(j + 1) % 3][(i + 1) % 3] * k[(j + 2) % 3][(i + 2) % 3] - k[(j + 1) % 3][(i + 2) % 3] * k[(j + 2) % 3][(i + 1) % 3]) / det for j in range(3)] for i in range(3)]
        form = lambda u, v: sum(u[i] * inverse[i][j] * v[j] for i in range(3) for j in range(3))  # noqa: E731
        lean = form(w, d) / form(w, w)
        left = [x - lean * s for x, s in zip(d, w)]
        value, own, error = az.OneSided(list(zip(rows, d))).fit({'nation': 0.2, 'commander': 0.3, 'rest': 0.4})
        self.assertAlmostEqual(value, -(math.log(det) + form(left, left) + math.log(form(w, w))) / 2)
        self.assertAlmostEqual(own, lean)
        self.assertAlmostEqual(error, 1 / math.sqrt(form(w, w)))

    def test_what_a_one_sided_error_does_to_a_battle(self):
        own = az.sides_of(battle(1, 1700, ['A', 'B'], 'C', nations=('france', 'spain')))
        self.assertEqual({part: dict(x) for part, x in own.items()}, {'nation': {'france': 1.0, 'spain': -1.0}, 'commander': {'A': 0.5, 'B': 0.5, 'C': -1.0}})
        self.assertEqual(az.sides_of(battle(1, 1700, 'A', 'B', nations=('spain', 'spain')))['nation'], {'spain': 0.0})

    def test_a_place_in_the_normal_distribution_becomes_the_same_place_among_the_differences(self):
        form = [-2.0, -1.0, 0.0, 1.0, 5.0]
        self.assertAlmostEqual(az.placed(0.0, form), 0.0)
        self.assertAlmostEqual(az.placed(statistics.NormalDist().inv_cdf(0.25), form), -1.0)
        self.assertAlmostEqual(az.placed(statistics.NormalDist().inv_cdf(0.875), form), 3.0)
        self.assertAlmostEqual(az.placed(40.0, form), 5.0)
        self.assertAlmostEqual(az.placed(-40.0, form), -2.0)


class VersionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = cohort()
        cls.pattern = az.pattern_of(az.differences(cls.rows, az.harbottle_sizes(ROOT)))

    def test_only_the_sizes_change(self):
        new = az.version(self.rows, self.pattern, 1.0, az.errors(0))
        self.assertEqual([{k: v for k, v in r.items() if k != 'x'} for r in new], [{k: v for k, v in r.items() if k != 'x'} for r in self.rows])
        self.assertTrue(all(a['x'] != b['x'] for a, b in zip(new, self.rows)))
        self.assertEqual(new, az.version(self.rows, self.pattern, 1.0, az.errors(0)))
        self.assertNotEqual(new, az.version(self.rows, self.pattern, 1.0, az.errors(1)))

    def test_levels_differ_only_in_the_size_of_the_errors(self):
        whole, third = (errors_of(self.rows, self.pattern, share) for share in (1.0, 1 / 3))
        for a, b in zip(whole, third):
            self.assertAlmostEqual(a, 3 * b)

    def test_invented_differences_are_like_the_measured_ones(self):
        measured = az.compared(az.differences(self.rows, az.harbottle_sizes(ROOT)), 'test')
        lists = [errors_of(self.rows, self.pattern, seed=k) for k in range(40)]
        self.assertAlmostEqual(math.sqrt(statistics.fmean(d * d for own in lists for d in own)), measured['sd'], delta=0.03)
        self.assertAlmostEqual(statistics.median(abs(d) for own in lists for d in own), measured['typical'], delta=0.02)
        leans = [statistics.fmean(d if r['y'] else -d for r, d in zip(self.rows, own)) for own in lists]
        self.assertAlmostEqual(statistics.fmean(leans), self.pattern['lean'], delta=0.03)
        self.assertGreater(statistics.stdev(leans), 0.5 * self.pattern['lean_error'])

    def test_a_one_sided_error_follows_its_nation_and_its_commander(self):
        rows = [battle(i, 1700 + i, 'A', f'B{i}', nations=('n', f'm{i}')) for i in range(3)] + [battle(9, 1710, 'C', 'A', nations=('k', 'n'))]
        for part in ('nation', 'commander'):
            lists = [errors_of(rows, {**FLAT, part: 5.0, 'form': [k / 10 for k in range(-30, 31)]}, seed=k) for k in range(300)]
            self.assertGreater(statistics.correlation([own[0] for own in lists], [own[1] for own in lists]), 0.35)  # the same man and nation on the same side
            self.assertLess(statistics.correlation([own[0] for own in lists], [own[3] for own in lists]), -0.35)  # and on the other
        self.assertAlmostEqual(statistics.correlation(*([own[k] for own in [errors_of(rows, FLAT, seed=s) for s in range(300)]] for k in (0, 1))), 0, delta=0.15)

    def test_the_lean_follows_the_winner(self):
        rows = [battle(1, 1700, 'A', 'B'), battle(2, 1700, 'C', 'D', y=0)]
        self.assertEqual(errors_of(rows, {**FLAT, 'form': [0.0, 0.0], 'lean': -0.3}, 0.5), [-0.15, 0.15])


class FitTests(unittest.TestCase):
    """Short chains on 60 invented battles."""

    @classmethod
    def setUpClass(cls):
        rng = random.Random(11)
        cls.rows = [battle(i, 1700 + i // 3, *rng.sample('ABCDEFGH', 2), y=rng.randrange(2), x=rng.gauss(0, 0.7), nations=rng.sample(['france', 'austria_imperial', 'spain'], 2)) for i in range(60)]

    def test_it_is_v8s_chain_with_steadier_averages(self):
        """With the same random numbers and the same start, both go through the same steps. Only the averages of the ratings are formed in another way."""
        same = random.Random
        with mock.patch.object(random, 'Random', lambda _: same(7)), mock.patch.multiple(az, START=sp.START, EARLY=v8.EARLY):
            ours, theirs = az.chain(self.rows, 'test', (800, 40)), v8.chain(('main', 'test'), self.rows, (800, 40))
            self.assertEqual(ours['early'], theirs['early'])
            ours_only = az.chain(self.rows, 'test', (40, 40))
            self.assertEqual(ours_only['early'], theirs['early'])
        for (a, a2), (b, b2) in zip(ours['moments'], theirs['moments']):
            self.assertAlmostEqual(a, b, delta=0.15)
            self.assertAlmostEqual(math.sqrt(a2 - a * a), math.sqrt(b2 - b * b), delta=0.15)

    def test_the_start_of_a_chain_can_be_repeated(self):
        whole, start = az.chain(self.rows, 'test', (60, 30)), az.chain(self.rows, 'test', (az.EARLY, az.EARLY))
        self.assertEqual(whole['early'], start['early'])
        self.assertNotEqual(whole['early'], az.chain(self.rows, 'other', (az.EARLY, az.EARLY))['early'])
        self.assertEqual((len(whole['draws']), start['draws']), (3, []))


class MeasureTests(unittest.TestCase):
    def test_agreement_of_two_orders(self):
        own = {'A': 3.0, 'B': 2.0, 'C': 1.0, 'D': 0.0}
        self.assertEqual(az.spearman(own, own), 1)
        self.assertEqual(az.spearman(own, {u: -x for u, x in own.items()}), -1)
        self.assertAlmostEqual(az.spearman(own, {'A': 2.0, 'B': 3.0, 'C': 1.0, 'D': 0.0, 'E': 9.0}), 0.8)  # E is not in the first order

    def test_the_noise_of_a_chain(self):
        rng = random.Random(2)
        fits = [[[m := 1 + rng.gauss(0, 0.2), m * m + 4.0] for _ in range(400)] for _ in range(10)]
        self.assertAlmostEqual(az.own_noise(fits), 0.2 ** 2 / 4.0, delta=0.001)

    def test_the_first_and_the_places(self):
        ratings = {'A': 1.0, 'B': 3.0, 'C': 2.0, 'D': 5.0}
        self.assertEqual(az.first(ratings, 2), {'B', 'D'})
        self.assertEqual(az.places_of(ratings, {'A': 1, 'B': 1, 'C': 1, 'D': 2}), {'A': 3, 'B': 1, 'C': 2, 'D': 1})



class RuleTests(unittest.TestCase):
    def test_which_sentence_applies(self):
        self.assertEqual([az.moves(x) for x in (0.0, 1 / 3, 0.34, 2 / 3, 0.67, 2)], [az.MOVES[k] for k in ('hardly', 'hardly', 'somewhat', 'somewhat', 'strongly', 'strongly')])
        others = {'v7_model': 0.94, 'without_nation': 0.90, 'without_napoleon': 0.99}
        self.assertEqual([az.order(x, others) for x in (0.95, 0.94, 0.93, 0.90, 0.89)], [az.ORDER[k] for k in ('less', 'less', 'alike', 'alike', 'more')])
        self.assertEqual([az.worth(x) for x in (1.2, 0.9, 0.89, 2 / 3, 0.66, -0.1)], [az.WORTH[k] for k in ('hardly', 'hardly', 'somewhat', 'somewhat', 'strongly', 'strongly')])
        self.assertAlmostEqual(az.twice(1.0), 2 / 3)

    def test_an_interval_grows_as_the_design_says(self):
        self.assertAlmostEqual(math.sqrt(1 + (1 / 3) ** 2), 1.05, delta=0.005)
        self.assertAlmostEqual(math.sqrt(1 + (2 / 3) ** 2), 1.20, delta=0.005)


class ListsOfTheRunTests(unittest.TestCase):
    def setUp(self):
        self.rows = [battle(1, 1800, v7.NAPOLEON, 'B', x=0.1), battle(2, 1801, 'C', [v7.NAPOLEON, 'D'], y=0, x=0.2), battle(3, 1802, 'C', 'B', x=0.3)]
        self.pattern, self.others = {**FLAT, 'form': [0.4, 0.4]}, {'T3': (300, 100)}

    def sizes(self, task):
        return [round(r['x'], 6) for r in az.changed(task, self.rows, self.pattern, self.others)]

    def test_every_kind_of_list(self):
        self.assertEqual(self.sizes(('same', 1)), [0.1, 0.2, 0.3])
        self.assertEqual(self.sizes(('whole', 1)), [0.5, 0.6, 0.7])
        self.assertEqual(self.sizes(('equal', 1)), [0.38, 0.48, 0.58])
        self.assertEqual(self.sizes(('other_books', 1)), [0.1, 0.2, round(math.log(3), 6)])
        self.assertEqual(self.sizes(('same_battles', 1)), [0.1, 0.2, 0.7])
        self.assertEqual(self.sizes(('napoleon/2', 1)), [round(0.1 + math.log(2), 6), round(0.2 - math.log(2), 6), 0.3])
        with self.assertRaisesRegex(ValueError, 'unknown fit'):
            self.sizes(('other', 1))

    def test_the_run_makes_every_chain_of_the_design(self):
        self.assertEqual(len(az.tasks_of()), 184)
        self.assertEqual(len(set(az.tasks_of())), 184)


class SummaryTests(unittest.TestCase):
    """Three commanders with known ratings in four lists."""

    def setUp(self):
        self.before, self.network = {'A': (1.0, 0.5), 'B': (0.0, 0.5), 'C': (-1.0, 0.5)}, {'A': 1, 'B': 1, 'C': 1}
        self.moments = [[[m, m * m + 0.25] for m in own] for own in ((1.2, 0.0, -1.0), (0.8, 0.0, -1.0), (-0.3, 0.3, -1.0), (0.7, 0.9, -1.0))]
        self.draws = [[[slope, 1, 1, 1.3, 0.2, 8]] for slope in (1.0, 1.2, 0.8, 1.1)]

    def test_each_commander(self):
        own = az.by_commander(self.moments, self.before, self.network, 0.0)
        self.assertAlmostEqual(own['A']['theta'], 0.6)
        self.assertAlmostEqual(own['A']['moved'], math.sqrt((0.04 + 0.04 + 1.69 + 0.09) / 4))
        self.assertAlmostEqual(own['A']['interval_95'][1] - 0.6, v8.v1.Z95 * math.sqrt(0.25 + statistics.variance([1.2, 0.8, -0.3, 0.7])))
        self.assertEqual((own['A']['places_90'], own['C']['places_90'], own['C']['first_ten'], own['C']['moved']), ([1, 2], [3, 3], 4, 0.0))
        self.assertAlmostEqual(az.by_commander(self.moments, self.before, self.network, 0.4)['A']['moved'], math.sqrt(1.86 / 4 - 0.4 * 0.25))
        self.assertEqual({u: x['place'] for u, x in own.items()}, {'A': 1, 'B': 2, 'C': 3})

    def test_all_together(self):
        with mock.patch.object(az, 'TEN', 1):
            own = az.overall(self.moments, self.draws, self.before, self.network, 0.0)
        self.assertEqual((own['lists'], own['best'], own['first_ten']), (4, {'A': 2, 'B': 2}, 0.5))
        self.assertAlmostEqual(own['moved'], math.sqrt((0.04 + 0.04 + 1.69 + 0.09 + 0.09 + 0.81) / 0.25 / 12))
        self.assertEqual(own['agreement'], [0.5, 0.75, 1.0])
        self.assertEqual(own['slope'], [0.8, 1.1, 1.2])

    def test_repeated_fits_to_one_list_count_together(self):
        own = az.overall(self.moments, self.draws, self.before, self.network, 0.0, repeats=4)
        self.assertEqual((own['lists'], own['best']), (1, {'A': 1}))
        self.assertAlmostEqual(own['moved'], math.sqrt((0.4 ** 2 + 0.3 ** 2) / 0.25 / 3))
        self.assertAlmostEqual(az.refitted(self.moments, self.before, self.network)['A']['theta'], 0.6)
        self.assertEqual({u: own['place'] for u, own in az.refitted(self.moments, self.before, self.network).items()}, {'A': 1, 'B': 2, 'C': 3})

    def test_the_slope_without_the_lean(self):
        pattern = {**FLAT, 'lean': -0.1, 'lean_error': 0.05}
        draws = [[[2.0 + 3 * az.lean_of(pattern, az.errors(k)), 0, 0, 0, 0, 0]] for k in range(5)]
        self.assertAlmostEqual(az.without_lean(draws, pattern), 2.0)


class DesignTests(unittest.TestCase):
    """The numbers and sentences of the design are those of the code, the sources and the trial."""

    @classmethod
    def setUpClass(cls):
        cls.design, cls.simulation, cls.rows = (ROOT / az.DESIGN).read_text(encoding='utf-8'), read_json(ROOT / az.SIMULATION), cohort()
        cls.flat = ' '.join(cls.design.split())

    def worlds(self, level):
        """What the rules see in every invented world: (move, agreement, share of the slope)."""
        noise = 2 * self.simulation['noise']
        return [(math.sqrt(max(0.0, own['moved'] - noise)), own['agreement'], own['slope'] / w['levels']['same']['slope']) for w in self.simulation['worlds'] for own in [w['levels'][level]]]

    def test_the_fixed_sentences_are_the_same(self):
        for sentence in (*az.MOVES.values(), *az.ORDER.values(), *az.WORTH.values()):
            self.assertIn(f"| {sentence.replace('**', '')} |", self.design)

    def test_the_measured_differences(self):
        measured = az._measured(ROOT, self.rows)
        self.assertTrue(bc.approx_equal(measured, {k: self.simulation[k] for k in measured}, 1e-9))
        self.assertIn('\n'.join(az.compared_lines(self.simulation)), self.design)
        pattern, nations = self.simulation['pattern'], self.simulation['nations']
        self.assertIn(f"part for each nation (spread {pattern['nation']:.2f}), one for each commander ({pattern['commander']:.2f}) and one for the battle alone ({pattern['rest']:.2f}), and a lean of "
                      f"{-pattern['lean']:.2f} ± {pattern['lean_error']:.2f} against the winner", self.flat)
        self.assertTrue(all(nations[n][0] >= 10 and nations[n][1] < -0.2 for n in ('britain', 'prussia_germany')))
        self.assertTrue(all(nations[n][0] >= 10 and nations[n][1] > 0.3 for n in ('russia', 'ottoman')))
        for level, share in az.LEVELS.items():
            self.assertRegex(self.design, rf"\| {share * self.simulation['compared']['harbottle']['sd']:.2f} \| (Bodart's own error|what the ratings)", level)

    def test_the_trial(self):
        self.assertEqual(self.simulation['settings'], json.loads(json.dumps(az._settings())))
        self.assertEqual(len(self.simulation['worlds']), az.WORLDS)
        self.assertTrue(bc.approx_equal(az.outlook(self.simulation['worlds'], self.simulation['noise']), self.simulation['outlook'], 1e-9))
        self.assertIn('\n'.join(az.trial_lines(self.simulation['outlook'])), self.design)

    def test_what_the_text_says_about_the_trial(self):
        ahead, worlds = self.simulation['outlook'], self.worlds('whole')
        self.assertTrue(all(az.moves(a) == az.MOVES['hardly'] and az.order(b, {'v7_model': 0.940, 'without_nation': 0.903}) == az.ORDER['less'] for a, b, _ in worlds))
        said = [az.worth(c) for *_, c in worlds]
        self.assertEqual(said.count(az.WORTH['strongly']) + said.count(az.WORTH['somewhat']), 22)
        self.assertIn('"hardly" in 22 of 22 worlds, for question 2 "less than with v7\'s assumptions" in 22, and for question 3 '
                      f'"strongly" in {said.count(az.WORTH["strongly"])} and "somewhat" in {said.count(az.WORTH["somewhat"])}.', self.flat)
        self.assertLess(abs(ahead['whole']['error'][1] - ahead['same']['error'][1]), 0.05)
        self.assertLess(abs(ahead['whole']['inside'][1] - ahead['same']['inside'][1]), 0.02)
        self.assertIn(f"falls to about {ahead['whole']['slope'][1]:.1f} of its value", self.flat)
        self.assertIn(f"by {ahead['on_commanders']['moved'][1]:.2f} of its uncertainty instead of {ahead['whole']['moved'][1]:.2f}", self.flat)
        self.assertIn(f"typically varies by {math.sqrt(self.simulation['noise']):.2f} of its uncertainty", self.flat)

    def test_in_how_many_civil_war_battles_our_estimate_also_uses_bodart(self):
        rows, used = {r['id']: r for r in self.rows}, az.civil_war_sizes(ROOT, self.rows)
        sides, printed = {e['battle_id']: e['sides'] for e in read_json(ROOT / az.STRENGTHS)['engagements']}, {int(b['battle_id']): b for b in read_csv(ROOT / az.NUMBERED)}
        shared = set()
        for link in read_json(ROOT / az.LINKS):
            if any('bodart' in (i['source_id'] or '') for to in link['battles_to'] if to in sides for side in sides[to].values() for i in side.get('inputs', [])):
                b = printed[link['battles_from'][0]]
                shared |= {i for i in used if rows[i]['year'] == int(b['start_date'][:4]) and rows[i]['place'].split()[0].split('-')[0] == b['battle_name'].split()[0].split('-')[0]}
        self.assertIn(f'In {len(shared)} of the {len(used)} Civil War battles', az.NOT_INDEPENDENT)

    def test_how_many_battles_commanders_and_sources(self):
        strengths = read_json(ROOT / az.STRENGTHS)['engagements']
        sources = {i['source_id'] for e in strengths for side in e['sides'].values() for i in side.get('inputs', []) if i['source_id'] and 'bodart' not in i['source_id']}
        self.assertIn(f'which draw on {len(sources)} other sources', self.flat)
        other = 0
        for path in (ROOT / 'data/napoleonic/evidence').glob('*.json'):
            dossier = read_json(path)
            other += dossier.get('battle_id') in {r['id'] for r in self.rows} and any(c['dimension'] == 'strength' and any('bodart' not in x['source_id'] for x in c['citations']) for c in dossier['claims'])
        self.assertIn(f'hold strengths from other sources for {other} battles of v8', self.flat)
        run = read_json(ROOT / v8.RUN)
        self.assertEqual((len(self.rows), sum(e['rank'] is not None for e in run['estimates']), len(v8.v6.ranking(run))), (995, 186, 90))
        for kind, value in (('v7_model', '0.940'), ('without_nation', '0.903')):
            self.assertEqual(f'{v8.v6.rank_agreement(run, kind)[1]:.3f}', value)
        self.assertEqual(min(v8.v6.rank_agreement(run, kind)[1] for kind in run['sensitivities']), v8.v6.rank_agreement(run, 'without_nation')[1])


SHORT = {'WORLDS': 2, 'REPEATS': 2, 'LENGTH': (24, 4), 'THIN': 5, 'DRAWS': 20, 'INPUTS': (v8.COHORT, v8.RUN),
         'FITS': {'same': 2, 'third': 2, 'equal': 2, 'whole': 3, 'other_books': 2, 'same_battles': 2, 'napoleon/1.25': 1, 'napoleon/1.5': 1, 'napoleon/2': 1}}


def serial(fn, items, shared=None):
    return [fn(x, shared) for x in items]


class WholeFlowTests(unittest.TestCase):
    """The trial, the single run and the check, with very short chains on 60 invented battles."""

    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.root, rng, people = Path(folder.name), random.Random(8), [v7.NAPOLEON, *'BCDEFGH']
        rows = [{**battle(i, 1700 + i // 3, *rng.sample(people, 2), y=rng.randrange(2), x=rng.gauss(0, 0.7), nations=rng.sample(['france', 'austria_imperial', 'spain'], 2)), 'place': f'Place {i}'} for i in range(60)]
        ratings = [{'unit': u, 'name': u.split(',')[0], 'network': 1, 'battles': 15, 'wins': 7, 'rank': n + 1, 'theta': 1 - n / 4, 'interval_95': [-n / 4, 2 - n / 4]} for n, u in enumerate(sorted(people))]
        old = {'estimates': ratings, 'draws': {'main': [[[1.9, 0.8, 0.5, 1.3, 0.3, 8], [1.7, 1.0, 0.4, 1.1, 0.2, 16]]]}, 'spreads': {'main': {'range_95': {'force': [1.5, 1.97, 2.5]}}},
               'sensitivities': {kind: {'estimates': ratings} for kind in ('v7_model', 'without_nation')}}
        for path, content in ((v8.COHORT, {'rows': rows}), (v8.RUN, old), (az.SIMULATION, {}), (az.DESIGN, {}), (az.RUN, {})):
            (cls.root / path).parent.mkdir(parents=True, exist_ok=True)
            (cls.root / path).write_text(json.dumps(content), encoding='utf-8')
        (cls.root / az.RUN).unlink()
        sizes = {r['id']: (rng.randrange(10000, 90000), rng.randrange(10000, 90000)) for r in rows}
        cls.patches = {**SHORT, 'pmap': serial, 'harbottle_sizes': lambda _: {i: own for i, own in sizes.items() if int(i[1:]) < 30}, 'civil_war_sizes': lambda *_: {i: own for i, own in sizes.items() if 25 <= int(i[1:]) < 40}}
        cls.git = {'status': '', 'rev-parse': 'abc'}
        with mock.patch.multiple(az, **cls.patches), mock.patch('subprocess.check_output', lambda command, **_: cls.git[command[1]]), contextlib.redirect_stdout(io.StringIO()):
            az.main(['--root', folder.name, '--prepare'])
            az.main(['--root', folder.name, '--run'])

    def check(self):
        with mock.patch.multiple(az, **self.patches):
            az.verify(self.root)

    def changed(self, path, change):
        """The file with a change, until the end of the test."""
        whole = (self.root / path).read_text(encoding='utf-8')
        self.addCleanup((self.root / path).write_text, whole, encoding='utf-8')
        (self.root / path).write_text(change(whole), encoding='utf-8')

    def changed_json(self, path, change):
        def edit(text):
            content = json.loads(text)
            change(content)
            return json.dumps(content)
        self.changed(path, edit)

    def test_the_check_accepts_the_files_as_they_were_written(self):
        self.check()

    def test_an_invented_world_never_sees_a_real_winner(self):
        rows, *_ = az._shared(self.root, {'pattern': None, 'on_commanders': None})
        self.assertEqual(len(rows), 60)
        self.assertFalse(any('y' in r for r in rows))

    def test_a_changed_rating_is_noticed(self):
        self.changed_json(az.RUN, lambda run: run['moments']['whole'][1][0].__setitem__(0, 0.5))
        with self.assertRaisesRegex(ValueError, 'summaries differ'):
            self.check()

    def test_a_changed_start_is_noticed(self):
        for kind in az.FITS:
            with self.subTest(kind):
                self.changed_json(az.RUN, lambda run, kind=kind: run['early'][kind][0].__setitem__(0, 9.0))
                with self.assertRaisesRegex(ValueError, 'the start of a chain: ' + kind):
                    self.check()
                self.doCleanups()

    def test_a_changed_trial_is_noticed(self):
        for change, message in ((lambda own: own['worlds'][0]['levels']['whole'].update(error=0.0), 'what the invented worlds add up to'), (lambda own: own['pattern'].update(nation=0.5), 'the measured differences'),
                                (lambda own: own['worlds'][0]['early']['whole'].__setitem__(0, 9.0), 'the start of a chain of the trial: whole')):
            with self.subTest(message):
                self.changed_json(az.SIMULATION, change)
                self.changed_json(az.RUN, lambda run: run['input_sha256'].update({az.SIMULATION: digest(self.root / az.SIMULATION)}))
                with self.assertRaisesRegex(ValueError, message):
                    self.check()
                self.doCleanups()

    def test_changed_files_are_noticed(self):
        for path, message in ((az.DESIGN, 'input binding mismatch'), (az.REPORT, 'report differs'), (az.CSV_OUT, 'table differs')):
            with self.subTest(path):
                self.changed(path, lambda text: text + ' ')
                with self.assertRaisesRegex(ValueError, message):
                    self.check()
                self.doCleanups()

    def test_the_run_cannot_be_repeated_or_prepared_again(self):
        for action in (az.run_experiment, az.prepare_before_run):
            with self.assertRaisesRegex(ValueError, 'the single run'):
                action(self.root)

    def test_the_run_needs_a_clean_commit(self):
        (self.root / az.RUN).rename(self.root / 'kept.json')
        self.addCleanup((self.root / 'kept.json').rename, self.root / az.RUN)
        with mock.patch('subprocess.check_output', lambda *_, **__: ' M file'), self.assertRaisesRegex(ValueError, 'commit the design'):
            az.run_experiment(self.root)


class PublishedRunTests(unittest.TestCase):
    """The single run on the real winners, recomputed here without the module's own evaluation."""

    @classmethod
    def setUpClass(cls):
        cls.run_file, cls.old = read_json(ROOT / az.RUN), read_json(ROOT / v8.RUN)
        cls.report = (ROOT / az.REPORT).read_text(encoding='utf-8')
        cls.people = [e for e in cls.old['estimates'] if e['rank'] is not None]
        cls.sd = [(e['interval_95'][1] - e['theta']) / 1.959964 for e in cls.people]
        cls.noise = statistics.fmean(statistics.variance([own[n][0] for own in cls.run_file['moments']['same']]) / statistics.fmean(own[n][1] - own[n][0] ** 2 for own in cls.run_file['moments']['same'])
                                     for n in range(len(cls.people)))

    def ranks(self, values):
        return [sum(x > v for x in values) for v in values]

    def test_every_chain_of_the_design(self):
        self.assertEqual({kind: len(own) for kind, own in self.run_file['moments'].items()}, az.FITS)
        for kind, chains in self.run_file['moments'].items():
            self.assertTrue(all(len(own) == 186 for own in chains), kind)
            self.assertTrue(all(len(own) == 30 for own in self.run_file['draws'][kind]), kind)

    def test_the_opening_follows_from_the_saved_chains_by_the_rules_of_the_design(self):
        chains, big = self.run_file['moments']['whole'], [n for n, e in enumerate(self.people) if e['network'] == 1]
        moved = math.sqrt(statistics.fmean((own[n][0] - e['theta']) ** 2 / sd ** 2 for own in chains for n, (e, sd) in enumerate(zip(self.people, self.sd))) - self.noise)
        agreement = statistics.median(statistics.correlation(self.ranks([self.people[n]['theta'] for n in big]), self.ranks([own[n][0] for n in big])) for own in chains)
        slope = statistics.median(d[0] for own in self.run_file['draws']['whole'] for d in own) / self.old['spreads']['main']['range_95']['force'][1]
        said = [az.MOVES['hardly' if moved <= 1 / 3 else 'somewhat' if moved <= 2 / 3 else 'strongly'], az.ORDER['less' if agreement >= 0.940 else 'alike' if agreement >= 0.903 else 'more'],
                az.WORTH['hardly' if slope >= 0.9 else 'somewhat' if slope >= 2 / 3 else 'strongly']]
        opening = self.report.split('\n\n')
        self.assertTrue(opening[1].startswith(said[0]))
        self.assertIn(said[1], opening[1])
        self.assertTrue(opening[2].startswith(said[2]))
        self.assertAlmostEqual(self.run_file['levels']['whole']['moved'], moved, places=5)
        self.assertAlmostEqual(self.run_file['levels']['whole']['agreement'][1], agreement, places=6)
        napoleon = next(n for n, e in enumerate(self.people) if e['unit'] == v7.NAPOLEON)
        self.assertIn(f'Napoleon stays first in {sum(own[napoleon][0] == max(own[n][0] for n in big) for own in chains)} of 40 lists.', opening[1])

    def test_short_chains_repeat_v8_on_the_unchanged_list(self):
        chains, big = self.run_file['moments']['same'], [n for n, e in enumerate(self.people) if e['network'] == 1]
        mean = [statistics.fmean(own[n][0] for own in chains) for n in range(len(self.people))]
        self.assertLess(math.sqrt(statistics.fmean(((m - e['theta']) / sd) ** 2 for m, e, sd in zip(mean, self.people, self.sd))), 0.04)
        self.assertGreater(statistics.correlation(self.ranks([mean[n] for n in big]), self.ranks([self.people[n]['theta'] for n in big])), 0.998)

    def test_what_the_report_says_in_words(self):
        whole, by_unit = self.run_file['commanders']['whole'], {e['unit']: e for e in self.people}
        big = sorted((e for e in self.people if e['network'] == 1), key=lambda e: -whole[e['unit']]['theta'])
        self.assertIn(', '.join(e['name'] for e in big[:9]) + ' and ' + big[9]['name'], self.report)
        self.assertEqual([(e['name'], e['rank'], n) for n, e in enumerate(big, 1) if (n <= 10) != (e['rank'] <= 10)], [('Schwarzenberg', 16, 7), ('Abercromby', 10, 11)])
        self.assertIn('Schwarzenberg rises from rank 16 to 7. Abercromby falls from 10 to 11.', self.report)
        clear = {u for u, own in whole.items() if own['interval_95'][0] > 0 or own['interval_95'][1] < 0}
        self.assertEqual({u for u in clear if by_unit[u]['interval_95'][0] > 0}, {v7.NAPOLEON})
        self.assertIn('the intervals of Eugene of Savoy, Napoleon, Suvorov and Wellington exclude zero, in v8 only that of Napoleon.', self.report)
        self.assertEqual({u.split(',')[0] for u in clear}, {'Eugen', 'Napoleon I.', 'Suworow', 'Wellington'})
        own = az.large_armies(self.run_file)
        self.assertGreater(own['correlation'], 0.7)
        self.assertGreater(own['large'][1], 0.2)
        self.assertLess(own['small'][1], 0)
        napoleon = self.run_file['napoleon']
        self.assertEqual([own['place'] for own in napoleon.values()], [1, 3, 5])
        self.assertTrue(all(own['interval_95'][0] > 0 for own in napoleon.values()))
        self.assertIn('So he would no longer be first if they were 1.5 times as large, but his interval would exclude zero even at 2 times.', self.report)

    def test_the_result_is_what_the_trial_led_to_expect(self):
        level, ahead = self.run_file['levels']['whole'], self.run_file['outlook']['whole']
        for name, value in (('moved', level['moved']), ('agreement', level['agreement'][1]), ('slope', level['slope'][1] / self.run_file['v8']['slope'][1])):
            self.assertTrue(ahead[name][0] < value < ahead[name][2], name)

    def test_what_other_reports_say_about_this_test(self):
        opening, ratings = self.report.split('\n\n'), (ROOT / v8.REPORT).read_text(encoding='utf-8')
        self.assertTrue(opening[1].startswith(az.MOVES['hardly']) and az.ORDER['less'] in opening[1] and opening[2].startswith(az.WORTH['strongly']))
        self.assertIn(v8.LATER_SIZES_WHY, ratings[ratings.index('## Does the order depend on our choices?'):ratings.index('## How decisive the victories were')])
        self.assertEqual(v8.LATER_SIZES_AT, Path(az.REPORT).name)
        self.assertIn('by a [later test](bodart-army-sizes-v1.md): they hardly depend on it.', (ROOT / 'artifacts/harbottle-check-v1.md').read_text(encoding='utf-8'))

    def test_the_numbers_in_the_overview_and_the_roadmap(self):
        level, books = self.run_file['levels']['whole'], self.run_file['levels']['other_books']
        readme, roadmap = (' '.join((ROOT / path).read_text(encoding='utf-8').split()) for path in ('docs/research-overview.md', 'docs/roadmap.md'))
        moves = f"a typical rating moves by {az.typical_move(self.run_file, 'whole'):.2f} points, "
        self.assertIn(moves + f'its own uncertainty being {az.typical_uncertainty(self.run_file):.1f}, and Napoleon stays first.', readme)
        self.assertIn(f"`{level['agreement'][1]:.3f}` (rank correlation), but what troop numbers count for falls to {level['slope'][1] / self.run_file['v8']['slope'][1]:.0%} |", readme)
        self.assertIn(moves.replace('a typical', 'A typical') + f'while its own uncertainty is {az.typical_uncertainty(self.run_file):.1f}.', roadmap)
        self.assertIn(f"falls from {self.run_file['v8']['slope'][1]:.2f} to {level['slope'][1]:.2f}, and to about {level['slope_without_lean']:.2f} if", roadmap)
        low, _, high = self.run_file['levels']['same_battles']['moves']
        self.assertTrue(low < books['moved'] < high)  # 'about as much as invented ones there'
        self.assertEqual(round(level['first_ten']), 9)


if __name__ == '__main__':
    unittest.main()
