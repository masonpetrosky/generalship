"""Offline tests for the graded-outcome exploratory pilot (bodart-graded-v1)."""

import unittest
from pathlib import Path

from generalship import bodart_graded as graded
from generalship.bodart_common import cohort_matches
from generalship.sources import read_json

ROOT = Path(__file__).resolve().parents[1]


class BodartGradedTests(unittest.TestCase):
    def test_prepared_cohort_and_symmetry(self):
        cohort = graded.prepare(ROOT)
        self.assertEqual(cohort['parent_checked_entries'], 32)
        self.assertEqual(cohort['summary']['engagements'], 31)
        self.assertEqual(cohort['summary']['both_gesamt_verlust'], 18)
        self.assertEqual(cohort['summary']['pyrrhic_wins'], 3)
        ledger = {d['id']: d for d in cohort['ledger']}
        self.assertFalse(ledger['BL246-013']['included'])
        self.assertEqual(ledger['BL246-013']['reasons'], ['winner:missing_loss'])
        for r in cohort['rows']:
            self.assertLess(r['a'], r['b'])
            self.assertAlmostEqual(r['m_loss'], r['loss_rate_b'] - r['loss_rate_a'], places=12)
            self.assertTrue(-1.0 <= r['g_comp'] <= 1.0)
        # Side-swap invariance on toy ridge fit
        rows = cohort['rows'][:6]
        m1 = graded.fit_ridge(rows, 'm_loss')
        swapped = [{**r, 'a': r['b'], 'b': r['a'], 'x': -r['x'], 'm_loss': -r['m_loss']} for r in rows]
        m2 = graded.fit_ridge(swapped, 'm_loss')
        self.assertAlmostEqual(m1['beta'], m2['beta'], places=10)
        for u in m1['theta']:
            self.assertAlmostEqual(m1['theta'][u], m2['theta'][u], places=10)
        cohort_path = ROOT / graded.COHORT
        if cohort_path.is_file():
            self.assertTrue(cohort_matches(cohort, read_json(cohort_path)))

    def test_saved_run_if_present(self):
        run_path = ROOT / graded.RUN
        if not run_path.is_file():
            return
        cohort = read_json(ROOT / graded.COHORT)
        run = read_json(run_path)
        graded.verify(ROOT, cohort, run)


if __name__ == '__main__':
    unittest.main()
