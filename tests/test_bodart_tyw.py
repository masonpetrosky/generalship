"""Offline invariants and saved-run checks for Bodart Thirty Years' War v1."""

import unittest
from pathlib import Path

from generalship import bodart_tyw as tyw
from generalship.bodart_common import cohort_matches
from generalship.sources import read_json

ROOT = Path(__file__).resolve().parents[1]


class BodartTywTests(unittest.TestCase):
    def test_prepared_cohort_invariants(self):
        cohort = tyw.prepare(ROOT)
        saved = read_json(ROOT / tyw.COHORT)
        self.assertTrue(cohort_matches(cohort, saved, approx=True))
        s = cohort['summary']
        self.assertEqual(s['image_checked_entries'], 53)
        self.assertEqual(s['image_checked_admitted'], 49)
        self.assertEqual(s['alias_groups'], 10)
        # Verify genuine joint commands and Wolfenbüttel stay excluded
        admitted_ids = {r['id'] for r in cohort['rows']}
        for excluded_id in ('BL067-009', 'BL071-030', 'BL073-029', 'BL076-010', 'BL077-017', 'BL077-028'):
            self.assertNotIn(excluded_id, admitted_ids)
        # Verify key OCR fixes
        by_id = {r['id']: r for r in cohort['rows']}
        self.assertEqual(sorted([by_id['BL055-002']['personnel_a'], by_id['BL055-002']['personnel_b']]), [34000, 36000])
        self.assertEqual(sorted([by_id['BL071-001']['personnel_a'], by_id['BL071-001']['personnel_b']]), [18000, 22000])
        self.assertEqual(by_id['BL056-001']['year'], 1632)
        self.assertEqual(by_id['BL074-008']['year'], 1645)
        self.assertEqual(by_id['BL077-001']['year'], 1648)

    def test_saved_run_if_present(self):
        run_path = ROOT / tyw.RUN
        if not run_path.exists():
            return
        cohort = read_json(ROOT / tyw.COHORT)
        run = read_json(run_path)
        tyw.verify(ROOT, cohort, run)


if __name__ == '__main__':
    unittest.main()
