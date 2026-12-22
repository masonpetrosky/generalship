"""Unit tests for generalship.bodart_spreads."""

import csv
import io
import json
import math
import random
import unittest
from collections import Counter, defaultdict
from pathlib import Path
from unittest import mock

from generalship import bodart_common as bc
from generalship import bodart_nation_drift as nd
from generalship import bodart_ratings_v6 as v6
from generalship import bodart_ratings_v7 as v7
from generalship import bodart_spreads as sp
from generalship.ratings import chol_solve, cholesky
from generalship.sources import read_json

ROOT = Path(__file__).resolve().parent.parent
SMALL_RUN = {'world': (40, 10), 'all': (60, 20), 'without_napoleon': (60, 20), 'held_out': (30, 10), 'as_v7': (30, 10)}


def battle(x, year, a, b):
    """A battle between two commanders whose nation is the first letter of their name."""
    return {'x': x, 'year': year, 'a': a, 'b': b, 'nation_a': a[0], 'nation_b': b[0]}


# Every special case: commanders with one battle on one side or both, with one year only, with single battles in some years, and a nation against itself.
FEW = [battle(0.5, 1800, 'A1', 'B1'), battle(-0.2, 1800, 'A1', 'B1'), battle(0.1, 1800, 'A1', 'B2'), battle(0.3, 1802, 'A1', 'B1'),
       battle(0.0, 1802, 'A2', 'B3'), battle(-0.6, 1802, 'A2', 'B4'), battle(0.8, 1809, 'A1', 'C1'), battle(-0.1, 1809, 'A6', 'A7'),
       battle(0.4, 1810, 'A1', 'C1'), battle(-0.3, 1810, 'A1', 'C1')]


# The same with joint commands: men with other battles, one seen nowhere else (A8), and one seen only in joint commands of a single year (B5).
JOINT = [*FEW, {**battle(0.2, 1802, 'A1 + A2', 'B1'), 'joint_a': ['A1', 'A2']}, {**battle(-0.4, 1810, 'A1', 'C1 + C2 + C3'), 'joint_b': ['C1', 'C2', 'C3']},
         {**battle(0.1, 1811, 'A2 + A8', 'C3 + B5'), 'joint_a': ['A2', 'A8'], 'joint_b': ['C3', 'B5']},
         {**battle(-0.7, 1811, 'A2', 'C2 + B5'), 'joint_b': ['C2', 'B5']}]


def covariance(rows, spreads, half_life):
    """How the log-odds of the battles vary together, straight from the model's description."""
    def between(r, q):
        total = v6.FORCE_SD ** 2 * r['x'] * q['x']
        for s, u in (('a', 1), ('b', -1)):
            for t, v in (('a', 1), ('b', -1)):
                if r['nation_' + s] == q['nation_' + t]:
                    total += u * v * (spreads['nation'] ** 2 + spreads['period'] ** 2 * 0.5 ** (abs(r['year'] - q['year']) / half_life))
                one, other = r.get('joint_' + s, [r[s]]), q.get('joint_' + t, [q[t]])
                shared = len(set(one) & set(other)) / len(one) / len(other)
                total += u * v * shared * (spreads['commander'] ** 2 + (r['year'] == q['year']) * spreads['campaign'] ** 2)
        return total

    return [[between(r, q) for q in rows] for r in rows]


class SamplerTests(unittest.TestCase):
    def test_polya_gamma_draws_have_the_known_mean_and_variance(self):
        rng, n = random.Random(1), 40000
        for z in (0.0, 0.7, 2.5, 8.0):
            draws = [sp.polya_gamma(z, rng) for _ in range(n)]
            mean = math.fsum(draws) / n
            variance = math.fsum((d - mean) ** 2 for d in draws) / n
            expected = (math.tanh(z / 2) / (2 * z), (math.sinh(z) - z) / (4 * z ** 3 * math.cosh(z / 2) ** 2)) if z else (1 / 4, 1 / 24)
            self.assertAlmostEqual(mean, expected[0], delta=4 * math.sqrt(expected[1] / n))
            self.assertAlmostEqual(variance / expected[1], 1, delta=0.05)

    def test_the_density_is_that_of_the_model_described(self):
        rng, kinds = random.Random(2), {
            10: {'both': 1, 'campaign': 4, 'commander': 3, 'force': 1, 'nation': 3, 'period': 8},
            14: {'both': 1, 'campaign': 8, 'commander': 6, 'force': 1, 'nation': 3, 'period': 10}}  # counted by hand
        for rows in (FEW, JOINT):
            model = sp.Model(rows)
            self.assertEqual({k: model.kinds.count(k) for k in sorted(set(model.kinds))}, kinds[len(rows)])
            for _ in range(4):
                spreads, half_life = {p: rng.uniform(0.1, 2) for p in sp.PARTS}, rng.choice(sp.HALF_LIVES)
                won, weights = [rng.randrange(2) for _ in rows], [rng.uniform(0.05, 0.3) for _ in rows]
                dense = covariance(rows, spreads, half_life)
                for i, w in enumerate(weights):
                    dense[i][i] += 1 / w
                low, seen = cholesky(dense), [(y - 0.5) / w for y, w in zip(won, weights)]
                expected = -sum(math.log(low[i][i]) for i in range(len(rows))) - sum(s * v for s, v in zip(seen, chol_solve(low, seen))) / 2
                expected += sum(s * s * w - math.log(w) for s, w in zip(seen, weights)) / 2
                self.assertAlmostEqual(model.level(weights, won, spreads, half_life)[0], expected, places=9)

    def test_the_order_of_the_sides_does_not_matter(self):
        other = {'a': 'b', 'b': 'a', 'nation_a': 'nation_b', 'nation_b': 'nation_a', 'joint_a': 'joint_b', 'joint_b': 'joint_a'}
        turned = [{'x': -r['x'], 'year': r['year'], **{other[k]: v for k, v in r.items() if k in other}} for r in JOINT]
        won, weights = [1, 0, 1, 1, None, 0, 1, 0, 0, 1, 0, 1, 1, 0], [0.2] * len(JOINT)
        one, two = (sp.Model(rows).level(weights, w, *sp.START)[0] for rows, w in ((JOINT, won), (turned, [w if w is None else 1 - w for w in won])))
        self.assertAlmostEqual(one, two, places=9)

    def test_a_joint_command_of_one_man_is_an_ordinary_side(self):
        alone = [{**r, 'joint_a': [r['a']], 'joint_b': [r['b']]} for r in FEW]
        self.assertEqual(sp.Model(alone).battles, sp.Model(FEW).battles)
        self.assertEqual(*(sp.invent(rows, 1.0, sp.START[0], 4, random.Random(8)) for rows in (alone, FEW)))

    def check_steps(self, rows, n):
        """Alternating one sweep with newly invented winners must keep every quantity at its starting distribution."""
        rng, model = random.Random(3), sp.Model(rows)
        spreads, half_life = {p: rng.uniform(0, sp.WIDEST) for p in sp.PARTS}, rng.choice(sp.HALF_LIVES)
        state, seen = ([0.0] * len(rows), spreads, half_life), []
        won: list[int | None] = [*sp.invent(rows, rng.gauss(0, 1), spreads, half_life, rng)]
        with mock.patch.object(v6, 'FORCE_SD', 1.0):
            for _ in range(n):
                won[4] = None  # one winner is always to be predicted
                state, ratings = model.sweep(state, won, rng)
                won = [*(int(rng.random() < bc.sigmoid(z)) for z in state[0])]
                seen.append((ratings[0], ratings[0] ** 2, *state[1].values(), math.log2(state[2]), state[0][4] ** 2))
        expected = (0, 1, *[sp.WIDEST / 2] * 4, 3, 2 * 4 * sp.WIDEST ** 2 / 3)
        for column, mean in zip(zip(*seen), expected):
            batches = [math.fsum(column[i:i + 400]) / 400 for i in range(0, n, 400)]
            got = math.fsum(batches) / len(batches)
            error = math.sqrt(math.fsum((b - got) ** 2 for b in batches) / len(batches) / (len(batches) - 1))
            self.assertLess(abs(got - mean), 4 * error)
            self.assertLess(error, 0.05 * max(1, mean))

    def test_every_step_is_exact(self):
        self.check_steps(FEW, 16000)

    def test_every_step_is_exact_with_joint_commands(self):
        self.check_steps(JOINT, 16000)

    def test_nearby_spreads_stay_in_bounds(self):
        rng, spreads, half_life = random.Random(4), dict.fromkeys(sp.PARTS, 0.05), 1
        for _ in range(3000):
            spreads, half_life = sp.nearby(spreads, half_life, rng)
            self.assertTrue(all(0 <= s <= sp.WIDEST for s in spreads.values()))
            self.assertIn(half_life, sp.HALF_LIVES)


class WorldTests(unittest.TestCase):
    def test_the_simulation_cannot_see_winners_or_losses(self):
        rows = read_json(ROOT / v7.COHORT)['rows']
        self.assertEqual(set(sp.blind(rows)[0]), {'x', 'year', 'a', 'b', 'nation_a', 'nation_b'})
        self.assertEqual(sp.blind(rows), sp.blind([{**r, 'y': 1 - r['y']} for r in rows]))

    def test_invented_winners_follow_the_model(self):
        rng, spreads = random.Random(5), {'nation': 0.8, 'period': 1.2, 'commander': 0.6, 'campaign': 0.9}
        drawn, n = [], 20000
        with mock.patch.object(bc, 'sigmoid', side_effect=lambda z: drawn.append(z) or 0.5):
            for _ in range(n):
                sp.invent(JOINT, 0.0, spreads, 4, rng)
        with mock.patch.object(v6, 'FORCE_SD', 0.0):
            expected = covariance(JOINT, spreads, 4)
        for i, j in ((0, 0), (0, 1), (0, 3), (0, 6), (4, 5), (7, 7), (8, 9), (3, 10), (10, 10), (11, 11), (11, 12), (12, 13)):
            got = math.fsum(drawn[k + i] * drawn[k + j] for k in range(0, len(drawn), len(JOINT))) / n
            self.assertAlmostEqual(got, expected[i][j], delta=0.05 * expected[i][i] + 0.05)

    def test_each_kind_of_world_has_the_truth_it_is_named_for(self):
        rng = random.Random(6)
        self.assertEqual(sp.world_truth('no_lasting', rng)[1]['commander'], 0)
        self.assertEqual(sp.world_truth('as_v7', rng)[1], {'nation': v6.RATING['nation_sd'], 'period': 0, 'commander': v6.RATING['theta_sd'], 'campaign': 0})
        drawn = [sp.world_truth('random', rng) for _ in range(2000)]
        for p in sp.PARTS:
            self.assertAlmostEqual(sum(t[1][p] for t in drawn) / len(drawn), sp.WIDEST / 2, delta=0.05)


class SummaryTests(unittest.TestCase):
    def test_ranges_hold_the_middle_of_the_draws(self):
        values = [i / 1000 for i in range(1000)]
        random.Random(7).shuffle(values)
        self.assertTrue(bc.approx_equal(sp.middle(values), [0.025, 0.5, 0.975], 0.0011))
        self.assertTrue(bc.approx_equal(sp.middle(values, 0.5), [0.25, 0.5, 0.75], 0.0011))
        self.assertTrue(bc.approx_equal(sp.weighted_middle(values, [2.0] * 1000), sp.middle(values), 0.0021))
        self.assertTrue(bc.approx_equal(sp.weighted_middle(values, [float(v < 0.5) for v in values]), [0.0125, 0.25, 0.4875], 0.0021))

    def test_lasting_differences_must_look_clearer_than_in_worlds_without_them(self):
        self.assertEqual(sp.near_zero([0.05, 0.2, 0.3, 0.09]), 0.5)
        worlds = {'no_lasting': [{'small': i / 100} for i in range(100)]}
        self.assertEqual([sp.beaten(p, worlds) for p in (0.0, 0.04, 0.05, 1.0)], [0.99, 0.95, 0.94, 0.0])
        self.assertEqual([sp.shown(p, worlds) for p in (0.0, 0.04, 0.05, 1.0)], [True, True, False, False])

    def test_disagreeing_chains_are_noticed(self):
        rng = random.Random(8)
        alike = [[rng.gauss(0, 1) for _ in range(500)] for _ in range(4)]
        self.assertAlmostEqual(sp.disagreement(alike), 1, delta=0.01)
        self.assertGreater(sp.disagreement([*alike[:3], [v + 2 for v in alike[3]]]), 1.2)

    def test_shares_and_troops_follow_from_the_spreads(self):
        chains = [[[1.0, 1.0, 0.5, 0.5, 0.0, 8]] * 4] * 2
        with mock.patch.object(sp, 'disagreement', return_value=1.0):
            s = sp.summary(chains, [{'x': 1.0}, {'x': -1.0}])
        self.assertEqual({k: round(v[1], 9) for k, v in s['shares'].items()}, {'force': 0.25, 'nation': 0.5, 'period': 0.125, 'commander': 0.125, 'campaign': 0.0})
        self.assertAlmostEqual(s['in_troops']['commander'][1], math.exp(0.5) - 1)
        self.assertEqual((s['near_zero']['campaign'], s['near_zero']['commander'], s['half_life']['8']), (1.0, 0.0, 1.0))


class DesignTests(unittest.TestCase):
    """The design states the numbers of the saved simulation."""

    @classmethod
    def setUpClass(cls):
        cls.design = ' '.join((ROOT / sp.DESIGN).read_text(encoding='utf-8').split())
        cls.simulation = read_json(ROOT / sp.SIMULATION)

    def test_how_often_the_ranges_held_the_truth(self):
        self.assertIn(f'Then {sum(sp.WORLDS.values())} worlds were invented', self.design)
        self.assertIn(f"In {sp.WORLDS['random']} worlds the spreads", self.design)
        for part in sp.PARTS:
            r = self.simulation['reliability']['ranges'][part]
            self.assertIn(f"| {sp.PART_NAMES[part]} | {r['in_95']:.0%} | {r['in_50']:.0%} | `{r['width_95']:.2f}` | `{r['error']:.2f}` |", self.design)

    def test_how_often_lasting_differences_were_shown(self):
        worlds, found = self.simulation['worlds'], self.simulation['reliability']['lasting_shown']
        self.assertIn(f"in {len(worlds['no_lasting'])} worlds in which commanders do not differ in a lasting way", self.design)
        self.assertIn(f"spread 0.5 | {found['as_v7']['shown']} of {found['as_v7']['worlds']} |", self.design)
        for low, high in sp.TRUE_SPREADS:
            own = found[f'{low:g} to {high:g}']
            self.assertIn(f"this one from {low:g} to {high:g} | {own['shown']} of {own['worlds']} |", self.design)
        mark = max(w['small'] for w in worlds['no_lasting'] if sp.shown(w['small'] - 1e-9, worlds))
        self.assertEqual([sp.shown(mark + step, worlds) for step in (-1e-9, 0)], [True, False])
        self.assertIn(f'It must therefore be below {mark:.1%}.', self.design)

    def test_what_the_method_finds_if_v7_is_right(self):
        found = self.simulation['reliability']['as_v7_median']
        self.assertIn(f"in the {sp.WORLDS['as_v7']} worlds of that kind the typical estimates were {found['nation']:.2f}, {found['period']:.2f}, "
                      f"{found['commander']:.2f} and {found['campaign']:.2f}, where v7 has 1.0, 0, 0.5 and 0.", self.design)

    def test_the_counts_of_commanders(self):
        rows, years, battles = read_json(ROOT / v7.COHORT)['rows'], defaultdict(set), Counter()
        for r in rows:
            for s in 'ab':
                years[r[s]].add(r['year'])
                battles[r[s]] += 1
        self.assertIn(f'{sum(len(y) > 1 for y in years.values())} of {len(years)} commanders fought in two or more years', self.design)
        self.assertGreater(sum(n < 3 for n in battles.values()), len(years) / 2)  # 'most commanders have one or two battles'


class PipelineTests(unittest.TestCase):
    """The whole run on part of the battle list, with invented winners and very short chains."""

    @classmethod
    def setUpClass(cls):
        rng, published = random.Random(9), read_json(ROOT / v7.RUN)
        cls.rows = [{**r, 'y': int(rng.random() < bc.sigmoid(r['x']))} for r in read_json(ROOT / v7.COHORT)['rows'] if r['decade'] in (1800, 1850)]
        cls.published = {**published, **v6.fits(cls.rows, read_json(ROOT / v7.IDENTITIES)['names'], {}, {})}
        small = {'random': 3, 'no_lasting': 2, 'as_v7': 2}
        with mock.patch.dict('os.environ', {'GENERALSHIP_WORKERS': '1'}), mock.patch.multiple(sp, SWEEPS=SMALL_RUN, WORLDS=small, CHAINS={'all': 2, 'without_napoleon': 2}):
            cls.raw = sp.make_chains(cls.rows, cls.published)
            worlds = {kind: [sp._world((kind, i), sp.blind(cls.rows)) for i in range(count)] for kind, count in small.items()}
            cls.simulation = {'worlds': worlds, 'reliability': sp.reliability(worlds)}
            cls.run_data = json.loads(json.dumps({
                'git_rev': 'invented', 'battles': len(cls.rows), 'nation_names': published['nation_names'], 'reliability': cls.simulation['reliability'],
                **sp.analyse(cls.rows, cls.published, cls.raw, worlds), **cls.raw}))

    def again(self, task, rows=None):
        with mock.patch.multiple(sp, SWEEPS=SMALL_RUN):
            return sp.chain(task, (rows or self.rows, sp.ranked(self.published)))

    def test_a_chain_can_be_repeated_and_its_start_is_checked(self):
        with mock.patch.multiple(sp, WORLDS={'random': 3, 'no_lasting': 2, 'as_v7': 2}, CHAINS={'all': 2, 'without_napoleon': 2}):
            sp.check_starts(self.rows, self.published, self.run_data)
            sp.check_simulation(self.rows, self.simulation)
            wrong = {**self.run_data, 'early': {k: [v + (k == 'held_out/year/0') * 1e-4 for v in e] for k, e in self.run_data['early'].items()}}
            with self.assertRaisesRegex(ValueError, 'the start of chain held_out/year/0'):
                sp.check_starts(self.rows, self.published, wrong)
        self.assertEqual([round(v, 5) for v in self.again(('all', '1'))['draws'][sp.THIN - 1]], self.run_data['draws']['all'][1][0])

    def test_the_winners_of_a_fold_are_hidden_from_its_chain(self):
        fold = nd.folds_of(self.rows, 'decade')[0]
        for kind in ('held_out', 'as_v7'):
            before = self.again((kind, 'decade/0'))['chances']
            self.assertEqual(before, [[half[i] for half in self.raw['halves'][kind]['decade']] for i in fold])
            inside = [{**r, 'y': 1 - r['y']} if i in fold else r for i, r in enumerate(self.rows)]
            outside = [{**r, 'y': 1 - r['y']} if i not in fold else r for i, r in enumerate(self.rows)]
            self.assertEqual(before, self.again((kind, 'decade/0'), inside)['chances'])
            self.assertNotEqual(before, self.again((kind, 'decade/0'), outside)['chances'])

    def test_the_spreads_stay_put_only_in_the_comparison_with_v7(self):
        kept, moved = (self.again((kind, 'year/0'))['draws'] for kind in ('as_v7', 'held_out'))
        self.assertEqual({tuple(d[1:]) for d in kept}, {(*sp.AS_V7[0].values(), sp.AS_V7[1])})
        self.assertGreater(len({tuple(d[1:]) for d in moved}), 3)

    def test_commanders_keep_their_record_and_their_ranks_follow_the_estimates(self):
        before = {e['unit']: e for e in self.published['estimates'] if e['rank'] is not None}
        self.assertEqual({e['unit'] for e in self.run_data['commanders']}, set(before))
        for e in self.run_data['commanders']:
            self.assertEqual((e['battles'], e['wins'], e['network']), tuple(before[e['unit']][k] for k in ('battles', 'wins', 'network')))
            self.assertAlmostEqual(sum(e['interval_95']) / 2, e['theta'])
            self.assertEqual(e['rank'], 1 + sum(o['network'] == e['network'] and o['theta'] > e['theta'] for o in self.run_data['commanders']))
        self.assertEqual(len(list(csv.reader(io.StringIO(sp.render_csv(self.run_data))))), len(before) + 1)

    def test_the_next_version_uses_estimated_spreads_only_if_both_predictions_improve(self):
        truth = [float(r['y']) * 0.98 + 0.01 for r in self.rows]
        fair = [0.5] * len(self.rows)
        for decade, year, expected in ((truth, truth, 'estimated'), (truth, fair, 'as_v7'), (fair, truth, 'as_v7'), (fair, fair, 'as_v7')):
            raw = {**self.raw, 'halves': {**self.raw['halves'], 'held_out': {'decade': [decade, decade], 'year': [year, year]}}}
            old = {s: {**p, 'tight': [0.5 + 0.1 * (y - 0.5) for y in truth]} for s, p in self.published['held_out'].items()}
            self.assertEqual(sp.analyse(self.rows, {**self.published, 'held_out': old}, raw, self.simulation['worlds'])['next_version'], expected)

    def test_the_report_can_state_every_outcome(self):
        def report(shown, commander, troops, decade, year):
            data = json.loads(json.dumps(self.run_data))
            data['lasting']['shown'] = shown
            data['spreads']['all']['range_95']['commander'], data['spreads']['all']['in_troops']['commander'] = commander, troops
            for scheme, change in (('decade', decade), ('year', year)):
                data['changes']['against_v7'][scheme]['battle'] = dict(zip(('low', 'change', 'high'), change))
            data['next_version'] = 'estimated' if max(decade[1], year[1]) < 0 else 'as_v7'
            return sp.render_report(data)

        gain, unsure, loss = (-0.03, -0.02, -0.01), (-0.03, -0.01, 0.01), (0.01, 0.02, 0.03)
        text = report(True, [0.3, 0.6, 0.9], [0.6, 0.8, 1.0], gain, gain)
        for part in ('**Commanders differ in a lasting way.**', 'which lies inside that range', 'was worth 57%, which is below the new range', 'better than v7. By the rule',
                     'estimates its spreads.'):
            self.assertIn(part, text)
        text = report(False, [0.01, 0.2, 0.4], [0.1, 0.2, 0.5], loss, unsure)
        for part in ('are not shown', 'which is too high', 'which is above the new range', 'battles of other years better than v7, but not battles of other decades. '
                     'This is not certain: the 95% interval for other years includes zero. By the rule', "keeps v7's assumptions."):
            self.assertIn(part, text)
        self.assertIn('battles of other decades better than v7, but not battles of other years.', report(False, [0.6, 0.8, 1.0], [0.1, 0.2, 0.5], gain, loss))
        self.assertIn('better than v7. This is not certain: both 95% intervals include zero. By the rule',
                      report(True, [0.6, 0.8, 1.0], [0.5, 0.8, 1.0], unsure, unsure))
        text = report(True, [0.6, 0.8, 1.0], [0.5, 0.8, 1.0], loss, loss)
        for part in ('which is too low', 'which is inside the new range', 'neither battles of other decades nor of other years', "keeps v7's assumptions."):
            self.assertIn(part, text)

    def test_the_change_without_the_group_that_gains_most(self):
        wars = [{'battles': 3, 'change': -3.0}, {'battles': 2, 'change': -0.5}, {'battles': 2, 'change': 0.1}]
        self.assertAlmostEqual(sp.without_the_best({'by_war': {'year': wars}}, 'year'), -0.1)
        with self.assertRaisesRegex(ValueError, 'order of the wars'):
            sp.without_the_best({'by_war': {'year': wars[::-1]}}, 'year')


class RunTests(unittest.TestCase):
    """What the report says beyond the saved run."""

    def test_the_scale_of_v7(self):
        slope = read_json(ROOT / v7.RUN)['model']['beta']
        self.assertEqual(round(slope, 4), sp.V7_SLOPE)
        self.assertEqual(f"{2.718281828 ** (0.5 / slope) - 1:.0%}", '57%')


if __name__ == '__main__':
    unittest.main()
