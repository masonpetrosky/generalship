"""Offline tests for the 1701-1714 (Spanish Succession & Great Northern War) comparison."""

import unittest
from pathlib import Path

from generalship import bodart_1701_1714 as w1701
from generalship.bodart_common import cohort_matches
from generalship.sources import read_json

ROOT = Path(__file__).resolve().parents[1]


class Bodart1701Tests(unittest.TestCase):
    def test_label_normalization_and_exclusions(self):
        self.assertEqual(w1701.normalize_label('Gen.-Cpt. Hz. v. Marlborough'), ('hz v marlborough', None))
        self.assertEqual(w1701.normalize_label('bayr. FM. Gf. Arco'), ('gf arco', None))
        self.assertEqual(w1701.normalize_label('fz. M. Hz. v. Berwick'), ('hz v berwick', None))
        self.assertEqual(w1701.normalize_label('span. Gen.-Kpt. Mqs. de Villadarias'), ('mqs de villadarias', None))
        self.assertEqual(w1701.normalize_label('G. d. K. Erbpz. v. Hessen-Kassel'), ('erbpz v hessen kassel', None))
        # Genuine joint commands must be rejected
        self.assertEqual(
            w1701.normalize_label('Gen.-Kpt. Hz. v. Marlborough, FM. Pz. Eugen v. Savoyen')[1],
            'joint_or_complex_command_label',
        )
        self.assertEqual(
            w1701.normalize_label('M. Hz. v. Tallard, Kurfürst Max Emmanuel')[1],
            'joint_or_complex_command_label',
        )

    def test_prepared_cohort_invariants(self):
        cohort = w1701.prepare(ROOT)
        self.assertEqual(cohort['parent_entries'], 140)
        self.assertEqual(cohort['field_engagement_entries'], 55)
        self.assertEqual(cohort['image_checked_entries'], 41)
        self.assertEqual(cohort['summary']['image_checked_engagements'], 38)
        for r in cohort['rows']:
            self.assertLess(r['a'], r['b'])
            self.assertGreater(r['personnel_a'], 0)
            self.assertGreater(r['personnel_b'], 0)
            self.assertIn(r['y'], (0, 1))
        # Genuine joint commands (Blenheim, Oudenarde) and indecisive (Luzzara) stay excluded
        ledger = {d['id']: d for d in cohort['ledger']}
        for excluded_id in ('BL127-012', 'BL137-012', 'BL154-002'):
            self.assertFalse(ledger[excluded_id]['included'])
            self.assertTrue(ledger[excluded_id]['image_checked'])
        cohort_path = ROOT / w1701.COHORT
        if cohort_path.is_file():
            self.assertTrue(cohort_matches(cohort, read_json(cohort_path)))

    def test_saved_run_if_present(self):
        run_path = ROOT / w1701.RUN
        if not run_path.is_file():
            return
        cohort = read_json(ROOT / w1701.COHORT)
        run = read_json(run_path)
        w1701.verify(ROOT, cohort, run)


if __name__ == '__main__':
    unittest.main()
