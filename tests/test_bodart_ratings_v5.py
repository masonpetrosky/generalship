"""Offline invariants and saved-run verification for Bodart ratings v5."""

import unittest
from pathlib import Path

from generalship import bodart_ratings as v1
from generalship import bodart_ratings_v5 as v5
from generalship.bodart_common import cohort_matches
from generalship.sources import read_json

ROOT = Path(__file__).resolve().parents[1]


class BodartRatingsV5Tests(unittest.TestCase):
    def test_prepared_cohort_invariants(self):
        cohort = v5.prepare(ROOT)
        saved = read_json(ROOT / v5.COHORT)
        self.assertTrue(cohort_matches(cohort, saved, approx=True))
        self.assertEqual(cohort['after_v5']['engagements'], 624)
        self.assertEqual(cohort['added_tyw_rows'], 35)
        self.assertEqual(cohort['graded_summary']['engagements'], 409)
        reserved = set(read_json(ROOT / v1.RESERVATION)['reserved_final'])
        self.assertFalse(reserved & {r['id'] for r in cohort['rows']})
        # Verify Condé cross-section bridge (Seneffe 1674 linked to TYW)
        by_id = {r['id']: r for r in cohort['rows']}
        self.assertIn('a k prinz conde', (by_id['BL095-009']['a'], by_id['BL095-009']['b']))
        self.assertIn('a k prinz conde', (by_id['BL070-002']['a'], by_id['BL070-002']['b']))

    def test_saved_run_if_present(self):
        run_path = ROOT / v5.RUN
        if not run_path.exists():
            return
        cohort = read_json(ROOT / v5.COHORT)
        run = read_json(run_path)
        v5.verify(ROOT, cohort, run)


if __name__ == '__main__':
    unittest.main()
