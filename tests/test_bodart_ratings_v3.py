"""Offline tests for Bodart ratings v3 (anomalous-force checks + 11 alias groups)."""

import unittest
from pathlib import Path

from generalship import bodart_aliases as aliases_v1
from generalship import bodart_ratings_v3 as v3
from generalship.bodart_common import cohort_matches
from generalship.sources import read_json

ROOT = Path(__file__).resolve().parents[1]


class BodartRatingsV3Tests(unittest.TestCase):
    def test_prepared_cohort_preserves_542_ids_and_applies_checks(self):
        cohort = v3.prepare(ROOT)
        v2_cohort = read_json(ROOT / aliases_v1.COHORT)
        self.assertEqual([r['id'] for r in cohort['rows']], [r['id'] for r in v2_cohort['rows']])
        self.assertEqual(len(cohort['rows']), 542)
        self.assertEqual(cohort['force_checks_total'], 18)
        self.assertEqual(cohort['force_checks_changed'], 9)
        self.assertEqual(cohort['alias_groups_added'], 11)
        self.assertEqual(cohort['after']['personnel_checked'], 372)
        for r in cohort['rows']:
            self.assertLess(r['a'], r['b'])
            self.assertGreater(r['personnel_a'], 0)
            self.assertGreater(r['personnel_b'], 0)
            self.assertIn(r['y'], (0, 1))
        # Spot-check Faltschi (860k -> 260k) and Breslau (90k -> 30k)
        by_id = {r['id']: r for r in cohort['rows']}
        self.assertEqual(by_id['BL165-017']['personnel_a'], 260000)
        self.assertEqual(by_id['BL221-010']['personnel_b'], 30000)
        cohort_path = ROOT / v3.COHORT
        if cohort_path.is_file():
            self.assertTrue(cohort_matches(cohort, read_json(cohort_path)))

    def test_saved_v3_run_if_present(self):
        run_path = ROOT / v3.RUN
        if not run_path.is_file():
            return
        cohort = read_json(ROOT / v3.COHORT)
        run = read_json(run_path)
        v3.verify(ROOT, cohort, run)


if __name__ == '__main__':
    unittest.main()
