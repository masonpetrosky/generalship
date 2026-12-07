"""Offline tests for Bodart ratings v4 (589-row expanded multi-century rerun)."""

import unittest
from pathlib import Path

from generalship import bodart_ratings_v3 as v3
from generalship import bodart_ratings_v4 as v4
from generalship.bodart_common import cohort_matches
from generalship.sources import read_json

ROOT = Path(__file__).resolve().parents[1]


class BodartRatingsV4Tests(unittest.TestCase):
    def test_prepared_cohort_superset_and_bridges(self):
        cohort = v4.prepare(ROOT)
        v3_ids = {r['id'] for r in read_json(ROOT / v3.COHORT)['rows']}
        v4_ids = {r['id'] for r in cohort['rows']}
        self.assertTrue(v3_ids < v4_ids)
        self.assertEqual(len(cohort['rows']), 589)
        self.assertEqual(cohort['added_verified_rows'], 47)
        for r in cohort['rows']:
            self.assertLess(r['a'], r['b'])
            self.assertGreater(r['personnel_a'], 0)
            self.assertGreater(r['personnel_b'], 0)
            self.assertIn(r['y'], (0, 1))
        # Cross-section bridges consolidated Karl von Lothringen and Karl Wilhelm von Braunschweig
        units = {r[s] for r in cohort['rows'] for s in ('a', 'b')}
        self.assertNotIn('prinz karl v lothringen', units)
        self.assertNotIn('erbprinz v braunschweig', units)
        self.assertIn('fm prinz karl v lothringen', units)
        self.assertIn('hz v braunschweig', units)
        cohort_path = ROOT / v4.COHORT
        if cohort_path.is_file():
            self.assertTrue(cohort_matches(cohort, read_json(cohort_path)))

    def test_saved_v4_run_if_present(self):
        run_path = ROOT / v4.RUN
        if not run_path.is_file():
            return
        cohort = read_json(ROOT / v4.COHORT)
        run = read_json(run_path)
        v4.verify(ROOT, cohort, run)


if __name__ == '__main__':
    unittest.main()
