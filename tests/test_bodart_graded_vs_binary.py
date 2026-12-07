"""Offline invariants and saved-run checks for graded-vs-binary head-to-head test."""

import unittest
from pathlib import Path

from generalship import bodart_graded_vs_binary as gvb
from generalship import bodart_ratings as v1
from generalship.bodart_common import cohort_matches
from generalship.sources import read_json

ROOT = Path(__file__).resolve().parents[1]


class BodartGradedVsBinaryTests(unittest.TestCase):
    def test_prepared_cohort_invariants(self):
        cohort = gvb.prepare(ROOT)
        saved = read_json(ROOT / gvb.COHORT)
        self.assertTrue(cohort_matches(cohort, saved, approx=True))
        self.assertEqual(cohort['summary']['engagements'], 409)
        reserved = set(read_json(ROOT / v1.RESERVATION)['reserved_final'])
        self.assertFalse(reserved & {r['id'] for r in cohort['rows']})

    def test_saved_run_if_present(self):
        run_path = ROOT / gvb.RUN
        if not run_path.exists():
            return
        cohort = read_json(ROOT / gvb.COHORT)
        run = read_json(run_path)
        gvb.verify(ROOT, cohort, run)


if __name__ == '__main__':
    unittest.main()
