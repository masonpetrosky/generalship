"""Unit tests for generalship.bodart_common."""

import math
import random
import unittest

from generalship import bodart_common as bc


class BodartCommonTests(unittest.TestCase):
    def test_sigmoid_and_softplus_numerical_stability(self):
        self.assertAlmostEqual(bc.sigmoid(0.0), 0.5)
        self.assertGreater(bc.sigmoid(500.0), 0.999999)
        self.assertLess(bc.sigmoid(-500.0), 1e-6)
        self.assertAlmostEqual(bc.softplus(0.0), math.log(2.0))
        self.assertAlmostEqual(bc.softplus(500.0), 500.0)
        self.assertAlmostEqual(bc.softplus(-500.0), 0.0)

    def test_approx_equal_handles_nested_and_numeric_types(self):
        self.assertTrue(bc.approx_equal({'a': [1.0, 2]}, {'a': [1.0 + 1e-13, 2.0]}))
        self.assertFalse(bc.approx_equal({'a': 1.0}, {'a': 1.0 + 1e-9}))
        self.assertFalse(bc.approx_equal(True, 1))
        self.assertFalse(bc.approx_equal([1, 2], [1, 2, 3]))

    def test_fit_regularized_logistic_supports_era_nation_and_command(self):
        rows = [
            {'a': 'c1', 'b': 'c2', 'nation_a': 'n1', 'nation_b': 'n2', 'era': 'e1', 'x': 0.5, 'y': 1, 'decade': 1700},
            {'a': 'c1', 'b': 'c2', 'nation_a': 'n1', 'nation_b': 'n2', 'era': 'e1', 'x': 0.2, 'y': 1, 'decade': 1700},
            {'a': 'c2', 'b': 'c1', 'nation_a': 'n2', 'nation_b': 'n1', 'era': 'e2', 'x': -0.5, 'y': 0, 'decade': 1800},
            {'a': 'c1', 'b': 'c3', 'nation_a': 'n1', 'nation_b': 'n1', 'era': 'e2', 'x': 0.0, 'y': 1, 'decade': 1800},
            {'a': 'c3', 'b': 'c1', 'nation_a': 'n1', 'nation_b': 'n1', 'era': 'e2', 'x': 0.0, 'y': 0, 'decade': 1800},
        ]
        fit = bc.fit_regularized_logistic(
            rows,
            include_nation=True,
            include_command=True,
            era_key='era',
            eras=('e1', 'e2'),
        )
        self.assertGreater(fit['gamma']['n1'], fit['gamma']['n2'])
        self.assertGreater(fit['theta']['c1'], fit['theta']['c3'])
        probs = [bc.predict_regularized_logistic(fit, r) for r in rows]
        scores = bc.score_binary_predictions(rows, probs, cluster_key='decade')
        self.assertLess(scores['battle_log_loss'], math.log(2.0))
        boot = bc.bootstrap_cluster_diff(rows, probs, [0.5] * len(rows), cluster_key='decade', reps=200, seed=42)
        self.assertLess(boot['battle_log_loss_delta']['mean'], 0.0)

    def test_solver_finishes_when_rounding_error_hides_the_last_step(self):
        # On these invented battles the last useful Newton step lowers the objective by less than its rounding
        # error. The line search used to reject that step and the fit was reported as not converged.
        rng, rows = random.Random(204), []
        for _ in range(400):
            a, b = rng.sample('abcdef', 2)
            x = rng.gauss(0, 0.6)
            rows.append({'nation_a': a, 'nation_b': b, 'x': x,
                         'y': int(rng.random() < bc.sigmoid(1.2 * x + (ord(a) - ord(b)) * 0.3))})
        fit = bc.fit_regularized_logistic(rows, include_nation=True)
        slope = math.fsum((bc.predict_regularized_logistic(fit, r) - r['y']) * r['x'] for r in rows) + fit['beta'] / 100
        self.assertLess(abs(slope), 1e-6)

        again = bc.fit_regularized_logistic(rows, include_nation=True, start=fit)
        self.assertAlmostEqual(again['beta'], fit['beta'], places=7)
        for nation, value in fit['gamma'].items():
            self.assertAlmostEqual(again['gamma'][nation], value, places=7)


if __name__ == '__main__':
    unittest.main()
