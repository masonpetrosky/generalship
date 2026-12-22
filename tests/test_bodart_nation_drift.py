"""Unit tests for generalship.bodart_nation_drift."""

import csv
import io
import json
import math
import random
import unittest
from pathlib import Path
from unittest import mock

from generalship import bodart_common as bc
from generalship import bodart_nation_drift as nd
from generalship import bodart_ratings_v6 as v6
from generalship import bodart_ratings_v7 as v7
from generalship.sources import read_json

ROOT = Path(__file__).resolve().parent.parent


def small_list(battles=60, seed=1, decades=(1700, 1710, 1740, 1800)):
    """An invented battle list with three nations and a few commanders each."""
    rng, rows = random.Random(seed), []
    for i in range(battles):
        a, b = rng.sample(('north', 'south', 'west'), 2)
        rows.append({'id': f'B{i}', 'x': rng.gauss(0, 0.5), 'y': rng.randrange(2), 'decade': rng.choice(decades), 'year_group': i % 20,
                     'nation_a': a, 'nation_b': b, 'a': f'{a} {rng.randrange(4)}', 'b': f'{b} {rng.randrange(4)}'})
    return rows


class ModelTests(unittest.TestCase):
    def test_without_drift_it_is_v7(self):
        rows, run = read_json(ROOT / v7.COHORT)['rows'], read_json(ROOT / v7.RUN)
        model = nd.Model(rows)
        for got, published in zip(model.fit(nd.winners(rows)), nd.from_v7(model, run['model'])):
            self.assertAlmostEqual(got, published, places=6)
        for commanders, name in ((True, 'tight'), (False, 'nation')):
            got = nd.Model(rows, commanders=commanders).held_out(nd.winners(rows), nd.folds_of(rows, 'year'))
            self.assertTrue(bc.approx_equal(got, run['held_out']['year'][name], 1e-6))

    def test_the_prior_links_decades_as_described(self):
        rows = small_list()
        model = nd.Model(rows, half_life=100)
        for nation in ('north', 'south', 'west'):
            own = {d: i for (n, d), i in ((k, i) for k, i in model.place.items() if isinstance(k, tuple)) if n == nation}
            for column in own:
                covariance = [0.0] * (model.nobody + 1)
                for d, i in own.items():
                    covariance[i] = nd.PRIOR_SD['nation'] ** 2 * 0.5 ** (abs(d - column) / 100)
                unit = [float(i == own[column]) for i in range(model.nobody + 1)]
                self.assertTrue(bc.approx_equal(model.prior(covariance), unit, 1e-9))

    def test_gradient_and_curvature_match_finite_differences(self):
        rows, rng = small_list(), random.Random(2)
        for commanders in (True, False):
            model = nd.Model(rows, 100, commanders)
            at = [rng.gauss(0, 0.5) for _ in range(model.nobody)] + [0.0]
            _, slope, weights = model._state(at, model.battles, nd.winners(rows))
            target = [rng.gauss(0, 1) for _ in range(model.nobody)] + [0.0]
            step, h = model.solve(model.curvature(weights, model.battles), target), 1e-5
            ahead, behind = (model._state([a + k * h * s for a, s in zip(at, step)], model.battles, nd.winners(rows)) for k in (1, -1))
            self.assertAlmostEqual((ahead[0] - behind[0]) / (2 * h), nd.dot(slope, step), places=5)
            self.assertTrue(bc.approx_equal([(p - q) / (2 * h) for p, q in zip(ahead[1], behind[1])], target, 1e-5))

    def test_a_left_out_period_is_predicted_without_its_winners(self):
        rows = small_list()
        folds, model = nd.folds_of(rows, 'decade'), nd.Model(rows, 100)
        flipped = [1 - r['y'] if i in folds[0] else r['y'] for i, r in enumerate(rows)]
        before, after = model.held_out(nd.winners(rows), folds), model.held_out(flipped, folds)
        self.assertTrue(bc.approx_equal([before[i] for i in folds[0]], [after[i] for i in folds[0]], 1e-6))
        self.assertGreater(max(abs(before[i] - after[i]) for i in folds[1]), 1e-3)

    def test_the_order_of_the_sides_does_not_matter(self):
        rows = small_list()
        turned = [{**r, 'x': -r['x'], 'y': 1 - r['y'], 'a': r['b'], 'b': r['a'], 'nation_a': r['nation_b'], 'nation_b': r['nation_a']} for r in rows]
        one, two = (nd.Model(own, 100).held_out(nd.winners(own), nd.folds_of(own, 'decade')) for own in (rows, turned))
        self.assertTrue(bc.approx_equal(one, [1 - p for p in two], 1e-6))

    def test_a_planted_change_is_followed(self):
        rows = [{**r, 'x': 0.0, 'nation_a': 'north', 'nation_b': 'south', 'a': f'n{i}', 'b': f's{i}', 'decade': 1700 + 10 * (i % 20),
                 'y': int(i % 20 < 10)} for i, r in enumerate(small_list(200))]  # the north wins for a century, then loses for one
        model = nd.Model(rows, 100)
        ratings = model.fit(nd.winners(rows))
        north = [ratings[model.place['north', d]] for d in range(1700, 1900, 10)]
        self.assertGreater(north[0], 0.3)
        self.assertLess(north[-1], -0.3)
        drift, still = (nd.loss(nd.Model(rows, h).held_out(nd.winners(rows), nd.folds_of(rows, 'decade')), nd.winners(rows)) for h in (100, None))
        self.assertLess(drift, still - 0.1)


class SimulationTests(unittest.TestCase):
    def test_it_cannot_see_winners_or_losses(self):
        rows = read_json(ROOT / v7.COHORT)['rows']
        self.assertEqual(set(nd.blind(rows)[0]), {'x', 'decade', 'year_group', 'a', 'b', 'nation_a', 'nation_b'})
        self.assertEqual(nd.blind(rows), nd.blind([{**r, 'y': 1 - r['y']} for r in rows]))

    def test_invented_histories_vary_and_drift_as_described(self):
        model, rng = nd.Model(small_list(), 100), random.Random(3)
        first, near, far = (model.place['north', d] for d in (1700, 1710, 1800))
        for lasting in (0.0, nd.LASTING):
            drawn = [nd.invented(model, 100, 1.1, rng, lasting) for _ in range(8000)]
            for other, years in ((first, 0), (near, 10), (far, 100)):
                expected = lasting + (1 - lasting) * 0.5 ** (years / 100)
                self.assertAlmostEqual(sum(d[first] * d[other] for d in drawn) / len(drawn), expected, delta=0.05)
        commander = model.place['north 0']
        self.assertAlmostEqual(sum(d[commander] ** 2 for d in drawn) / len(drawn), nd.PRIOR_SD['commander'] ** 2, delta=0.02)
        self.assertEqual((drawn[0][0], drawn[0][model.nobody]), (1.1, 0.0))

    def test_ratings_drawn_from_their_uncertainty_have_its_spread(self):
        rows, rng = small_list(), random.Random(4)
        model = nd.Model(rows)
        ratings = model.fit(nd.winners(rows))
        ranges, drawn = nd.intervals(model, ratings), [nd.uncertain(model, ratings, rng) for _ in range(4000)]
        for key in (('north', None), 'north 0'):
            i = model.place[key]
            variance = sum((d[i] - ratings[i]) ** 2 for d in drawn) / len(drawn)
            low, high = ranges[i]
            self.assertAlmostEqual(math.sqrt(variance), (high - low) / 2 / 1.96, delta=0.03)

    def test_the_other_half_lives_are_tried_only_in_the_first_draws(self):
        rows = small_list()
        model = nd.Model(rows)
        ratings = model.fit(nd.winners(rows))
        saved = {'beta': ratings[0], 'gamma': {n: ratings[model.place[n, None]] for n in ('north', 'south', 'west')},
                 'theta': {u: ratings[i] for u, i in model.place.items() if isinstance(u, str)}}
        for number, count in ((0, 1 + len(nd.OTHER_HALF_LIVES)), (nd.SIZED, 1)):
            for world in nd.WORLDS:
                drawn = nd._draw((world, number), (nd.blind(rows), saved))
                self.assertEqual({s: len(c) for s, c in drawn.items()}, dict.fromkeys(nd.SCHEMES, count))
                self.assertEqual(drawn, nd._draw((world, number), (nd.blind(rows), saved)))


class RuleTests(unittest.TestCase):
    def test_drift_must_lower_the_loss_by_more_than_constant_nations_explain(self):
        constant = [i / 1000 - 0.01 for i in range(100)]  # -0.010, -0.009, ...
        self.assertTrue(nd.judge(-0.0061, constant)['pass'])  # beats 96 of 100
        self.assertFalse(nd.judge(-0.0041, constant)['pass'])  # beats 94 of 100
        self.assertFalse(nd.judge(0.001, [0.01] * 100)['pass'])  # beats them all, but raises the loss

    def test_the_verdict_needs_both_parts_and_no_single_war(self):
        def verdict(decade, year, war_decade=-0.01, war_year=-0.01):
            return nd.verdict({'decade': {'pass': decade}, 'year': {'pass': year}},
                              {'decade': {'battle': {'change': war_decade}}, 'year': {'battle': {'change': war_year}}})

        self.assertEqual(verdict(True, True), 'supported')
        self.assertEqual(verdict(True, True, war_decade=0.001), 'mixed')
        self.assertEqual(verdict(True, True, war_year=0.001), 'mixed')
        self.assertEqual((verdict(True, False), verdict(False, True)), ('mixed', 'mixed'))
        self.assertEqual(verdict(False, False), 'not_supported')

    def test_a_mixed_verdict_says_what_passed(self):
        def line(verdict, decade, year):
            return nd.verdict_line({'verdict': verdict, 'tests': {'decade': {'pass': decade}, 'year': {'pass': year}}})

        self.assertIn('helps to predict other years, by more than chance would explain, but not other decades.', line('mixed', False, True))
        self.assertIn('helps to predict other decades, by more than chance would explain, but not other years.', line('mixed', True, False))
        self.assertIn('but not without the war', line('mixed', True, True))
        self.assertEqual((line('supported', True, True), line('not_supported', False, False)), (nd.VERDICT['supported'], nd.VERDICT['not_supported']))

    def test_the_war_is_the_one_named(self):
        war = [r for r in read_json(ROOT / v7.COHORT)['rows'] if nd.in_the_war(r)]
        self.assertEqual(len(war), 23)
        self.assertEqual({r['decade'] for r in war}, {1870})


class DesignTests(unittest.TestCase):
    """The design states the numbers of the saved simulation."""

    @classmethod
    def setUpClass(cls):
        cls.design = ' '.join((ROOT / nd.DESIGN).read_text(encoding='utf-8').split())
        cls.simulation = read_json(ROOT / nd.SIMULATION)

    def test_pass_rates_and_the_choice_of_half_life(self):
        for rates in self.simulation['pass_rates'].values():
            self.assertIn(' | '.join(f'{rates[k]:.0%}' for k in (*nd.SCHEMES, 'both')), self.design)
        sizing = self.simulation['mean_change_by_half_life']
        self.assertIn(f"over {sizing['draws']} draws", self.design)
        for world in nd.WORLDS:
            self.assertIn(' | '.join(f'`{sizing[world][s][h]:+.4f}`' for s in nd.SCHEMES for h in ('50', '100', '200')), self.design)

    def test_the_mark_a_real_change_must_pass(self):
        for scheme, period in (('decade', 'for other decades and below'), ('year', 'for other years.')):
            constant = self.simulation['changes']['constant'][scheme]
            line = sorted(constant)[len(constant) - math.ceil(0.95 * len(constant))]
            self.assertLess(line, 0)
            self.assertEqual([nd.judge(line + step, constant)['pass'] for step in (-1e-6, 0.0)], [True, False])
            self.assertIn(f'below `{line:+.4f}` {period}', self.design)


class RunTests(unittest.TestCase):
    """What the report says about the saved run beyond its tables."""

    def test_why_the_two_answers_differ(self):
        text, run, rows = ' '.join(nd.WHY_THEY_DIFFER), read_json(ROOT / nd.RUN), read_json(ROOT / v7.COHORT)['rows']
        war, met = [(r['decade'], *sorted((r['nation_a'], r['nation_b']))) for r in rows], {}
        for w, r in zip(war, rows):
            met.setdefault(w, set()).add(r['year_group'])
        old, new = read_json(ROOT / v7.RUN)['held_out']['year']['tight'], run['held_out']['year']['drift']
        change = [math.log(o / n if r['y'] else (1 - o) / (1 - n)) for r, o, n in zip(rows, old, new)]
        seen, alone = ([c for w, c in zip(war, change) if (len(met[w]) > 1) == more] for more in (True, False))
        self.assertIn(f'In {len(seen)} battles', text)
        self.assertIn(f'lowers log loss by `{-sum(seen) / len(seen):.4f}`', text)
        self.assertIn(f'In the other {len(alone)} battles it raises it by `{sum(alone) / len(alone):.4f}`', text)
        prussia, russia = (next(w for w in run['by_war']['year'] if (w['decade'], w['nations']) == (1870, nations))
                           for nations in (['france', 'prussia_germany'], ['ottoman', 'russia']))
        self.assertIn(f"1870–71 (`{prussia['change']:.2f}` over {prussia['battles']} battles)", text)
        self.assertIn(f"1877–78 (`{russia['change']:.2f}` over {russia['battles']})", text)
        self.assertIn(f"supply {(prussia['change'] + russia['change']) / sum(change):.0%} of the total gain for other years", text)
        real = {s: run['tests'][s]['change'] for s in nd.SCHEMES}
        draws = [pair for own in read_json(ROOT / nd.SIMULATION)['changes'].values() for pair in zip(own['year'], own['decade'])]
        self.assertGreater(real['decade'], 0)
        alike = sum(year <= real['year'] and decade >= 0 for year, decade in draws)
        self.assertIn(f'in {alike} of {len(draws):,} draws', text)


class PipelineTests(unittest.TestCase):
    """The whole run on part of the battle list, with invented winners."""

    @classmethod
    def setUpClass(cls):
        rng, published = random.Random(5), read_json(ROOT / v7.RUN)
        rows = [{**r, 'y': int(rng.random() < bc.sigmoid(r['x']))} for r in read_json(ROOT / v7.COHORT)['rows'] if r['decade'] >= 1850]
        fits = v6.fits(rows, read_json(ROOT / v7.IDENTITIES)['names'], {}, {})
        published = {**published, **fits}
        with mock.patch.dict('os.environ', {'GENERALSHIP_WORKERS': '1'}):
            names = nd.name_tests(v6.without_napoleon(rows, v7.NAPOLEON), shuffles=2)
        analysis = nd.analyse(rows, published)
        simulation = {'changes': {'constant': {s: [0.001, 0.002] for s in nd.SCHEMES}}}
        cls.run_data = json.loads(json.dumps({
            'git_rev': 'invented', 'half_life': nd.HALF_LIFE, 'battles': len(rows), 'war_battles': sum(map(nd.in_the_war, rows)),
            'nation_names': published['nation_names'], 'v7_nations': fits['model']['gamma'], **nd.judged(analysis, simulation),
            'pass_rates': {w: {'both': 0.5} for w in nd.WORLDS}, **analysis, 'name_tests': names, 'standing': v6.standing(names)}))
        cls.rows, cls.published = rows, published

    def test_the_report_can_state_every_outcome(self):
        for verdict, passed in {'supported': (True, True), 'mixed': (False, True), 'not_supported': (False, False)}.items():
            text, tests = nd.VERDICT[verdict], {s: {**self.run_data['tests'][s], 'pass': p} for s, p in zip(nd.SCHEMES, passed)}
            for standing in nd.NAMES_STANDING:
                report = nd.render_report({**self.run_data, 'verdict': verdict, 'tests': tests, 'standing': standing})
                self.assertIn(text, report)
                self.assertIn(nd.NAMES_STANDING[standing], report)
        self.assertEqual(set(nd.NAMES_STANDING), set(v6.STANDING))
        self.assertIn(f"Without its {self.run_data['war_battles']} battles", report)

    def test_the_table_holds_every_nation_and_decade_once(self):
        table = list(csv.DictReader(io.StringIO(nd.render_csv(self.run_data))))
        self.assertEqual(len({(t['nation'], t['decade']) for t in table}), len(table))
        self.assertEqual(sum(int(t['battles']) for t in table), 2 * len(self.rows))
        self.assertEqual(sum(int(t['wins']) for t in table), len(self.rows))

    def test_the_wars_add_up_to_the_whole_change(self):
        for scheme, wars in self.run_data['by_war'].items():
            self.assertEqual(sum(w['battles'] for w in wars), len(self.rows))
            self.assertAlmostEqual(sum(w['change'] for w in wars) / len(self.rows), self.run_data['drift_change'][scheme]['battle']['change'], places=9)
            self.assertEqual([w['change'] for w in wars], sorted(w['change'] for w in wars))

    def test_commanders_keep_their_record_and_network(self):
        before = {e['unit']: e for e in self.published['estimates'] if e['rank'] is not None}
        self.assertEqual({e['unit'] for e in self.run_data['commanders']}, set(before))
        for e in self.run_data['commanders']:
            self.assertEqual((e['battles'], e['wins'], e['network']), tuple(before[e['unit']][k] for k in ('battles', 'wins', 'network')))
            self.assertAlmostEqual(sum(e['interval_95']) / 2, e['theta'], places=6)

    def test_a_model_that_is_not_v7_is_refused(self):
        still = {s: {**p, 'tight': [0.5] * len(p['tight'])} for s, p in self.published['held_out'].items()}
        with self.assertRaisesRegex(ValueError, 'the model is not v7'):
            nd.analyse(self.rows, {**self.published, 'held_out': still})


if __name__ == '__main__':
    unittest.main()
