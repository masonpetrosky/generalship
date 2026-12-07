"""Offline checks for the multi-era graded-outcome model (bodart-graded-multi-v1)."""

import unittest
from pathlib import Path

from generalship import bodart_graded_multi as gm
from generalship.bodart_common import cohort_matches
from generalship.sources import read_json

ROOT = Path(__file__).resolve().parents[1]


class BodartGradedMultiTests(unittest.TestCase):
    def test_prepared_cohort_invariants(self):
        cohort = gm.prepare(ROOT)
        saved = read_json(ROOT / gm.COHORT)
        self.assertTrue(cohort_matches(cohort, saved))
        s = cohort['summary']
        self.assertEqual(s['engagements'], 364)
        self.assertEqual(s['by_origin'], {
            'graded-1701-v1': 38,
            'graded-v1-syw': 31,
            'napoleonic-frame-v1': 295,
        })
        self.assertEqual(s['both_gesamt_verlust'], 100)
        self.assertEqual(s['both_gesamt_verlust'] + s['mixed_composition'], 364)
        # Verify zero overlap with reserved-final 1814-1815 French-war entries
        frame = read_json(ROOT / gm.NAP_FRAME)['entries']
        reserved = {e['id'] for e in frame if e.get('in_frame') and e.get('start_year') in (1814, 1815)}
        self.assertFalse(reserved & {r['id'] for r in cohort['rows']})
        # Verify every row has valid positive loss <= force
        for r in cohort['rows']:
            self.assertGreater(r['loss_a'], 0)
            self.assertLessEqual(r['loss_a'], r['personnel_a'])
            self.assertGreater(r['loss_b'], 0)
            self.assertLessEqual(r['loss_b'], r['personnel_b'])

    def test_saved_run_if_present(self):
        run_path = ROOT / gm.RUN
        if not run_path.exists():
            return
        cohort = read_json(ROOT / gm.COHORT)
        run = read_json(run_path)
        gm.verify(ROOT, cohort, run)


if __name__ == '__main__':
    unittest.main()
