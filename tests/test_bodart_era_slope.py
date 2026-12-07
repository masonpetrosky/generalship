"""Offline invariants and saved-run verification for Bodart era-slope v1."""

import unittest
from pathlib import Path

from generalship import bodart_era_slope as es
from generalship import bodart_ratings as v1
from generalship.bodart_common import cohort_matches
from generalship.sources import read_json

ROOT = Path(__file__).resolve().parents[1]


class BodartEraSlopeTests(unittest.TestCase):
    def test_prepared_cohort_invariants(self):
        cohort = es.prepare(ROOT)
        saved = read_json(ROOT / es.COHORT)
        self.assertTrue(cohort_matches(cohort, saved, approx=True))
        self.assertEqual(cohort['summary']['engagements'], 624)
        self.assertEqual(len(cohort['summary']['decades']), 28)
        reserved = set(read_json(ROOT / v1.RESERVATION)['reserved_final'])
        self.assertFalse(reserved & {r['id'] for r in cohort['rows']})

    def test_saved_run_if_present(self):
        run_path = ROOT / es.RUN
        if not run_path.exists():
            return
        cohort = read_json(ROOT / es.COHORT)
        run = read_json(run_path)
        es.verify(ROOT, cohort, run)


if __name__ == '__main__':
    unittest.main()
