"""Offline tests for the 1701-1714 graded-outcome replication (bodart-graded-1701-v1)."""

import unittest
from pathlib import Path

from generalship import bodart_graded_1701 as g17
from generalship.bodart_common import cohort_matches
from generalship.sources import read_json

ROOT = Path(__file__).resolve().parents[1]


class BodartGraded1701Tests(unittest.TestCase):
    def test_prepared_cohort_invariants(self):
        cohort = g17.prepare(ROOT)
        self.assertEqual(cohort['parent_checked_entries'], 38)
        self.assertEqual(cohort['summary']['engagements'], 38)
        self.assertEqual(cohort['summary']['both_gesamt_verlust'], 10)
        self.assertEqual(cohort['summary']['pyrrhic_wins'], 3)
        for r in cohort['rows']:
            self.assertLess(r['a'], r['b'])
            self.assertAlmostEqual(r['m_loss'], r['loss_rate_b'] - r['loss_rate_a'], places=12)
            self.assertTrue(-1.0 <= r['g_comp'] <= 1.0)
        cohort_path = ROOT / g17.COHORT
        if cohort_path.is_file():
            self.assertTrue(cohort_matches(cohort, read_json(cohort_path)))

    def test_saved_run_if_present(self):
        run_path = ROOT / g17.RUN
        if not run_path.is_file():
            return
        cohort = read_json(ROOT / g17.COHORT)
        run = read_json(run_path)
        g17.verify(ROOT, cohort, run)


if __name__ == '__main__':
    unittest.main()
