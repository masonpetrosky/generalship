"""Offline tests for the Seven Years' War (bodart-syw-v1) compact comparison."""

import unittest
from pathlib import Path

from generalship import bodart_syw as syw
from generalship.bodart_common import cohort_matches
from generalship.sources import read_json

ROOT = Path(__file__).resolve().parents[1]


class BodartSywTests(unittest.TestCase):
    def test_label_normalization_and_joint_rejection(self):
        self.assertEqual(syw.normalize_label('Gen. d. Inft. Pz. Heinrich v. Preußen'), ('pz heinrich v preussen', None))
        self.assertEqual(syw.normalize_label("M. Graf d'Estrées"), ('graf d estrées', None))
        self.assertEqual(syw.normalize_label('engl. FM. Hz. v. Cumberland'), ('hz v cumberland', None))
        self.assertEqual(syw.normalize_label('M. d. C. de Lévis'), ('de lévis', None))
        self.assertEqual(syw.normalize_label('GM. Wolfe †'), ('wolfe', None))
        self.assertEqual(syw.normalize_label('hessischen Gcn.-Lt. v. Gilsa'), ('v gilsa', None))
        # Genuine joint commands and missing labels must be rejected
        self.assertEqual(
            syw.normalize_label('Gen.-Lt. Pz. v. Soubise und FM. Pz. v. Sachsen-Hildburghausen')[1],
            'joint_or_complex_command_label',
        )
        self.assertEqual(
            syw.normalize_label('FM. Gf. Soltykow, FML. Fh. v. Laudon')[1],
            'joint_or_complex_command_label',
        )
        self.assertEqual(
            syw.normalize_label('M. Hz. v. Broglie und M. Pz. v. Sonbise')[1],
            'joint_or_complex_command_label',
        )
        self.assertEqual(syw.normalize_label(None)[1], 'missing_command_label')
        self.assertEqual(syw.normalize_label('')[1], 'missing_command_label')

    def test_prepared_cohort_invariants(self):
        cohort = syw.prepare(ROOT)
        self.assertEqual(cohort['parent_entries'], 112)
        self.assertEqual(cohort['field_engagement_entries'], 59)
        self.assertEqual(cohort['image_checked_entries'], 36)
        self.assertEqual(cohort['summary']['engagements'], 40)
        self.assertEqual(cohort['summary']['image_checked_engagements'], 32)
        self.assertEqual(cohort['summary']['ocr_candidate_engagements'], 8)
        # Orientation symmetry & canonical ordering
        for r in cohort['rows']:
            self.assertLess(r['a'], r['b'])
            self.assertGreater(r['personnel_a'], 0)
            self.assertGreater(r['personnel_b'], 0)
            self.assertIn(r['y'], (0, 1))
        # Genuine joint/missing exclusions stay excluded
        ledger = {d['id']: d for d in cohort['ledger']}
        for excluded_id in ('BL220-016', 'BL232-001', 'BL244-014', 'BL240-002'):
            self.assertFalse(ledger[excluded_id]['included'])
            self.assertTrue(ledger[excluded_id]['image_checked'])
        # If cohort.json is already written, prepare() reproduces it exactly
        cohort_path = ROOT / syw.COHORT
        if cohort_path.is_file():
            self.assertTrue(cohort_matches(cohort, read_json(cohort_path)))

    def test_saved_run_if_present(self):
        run_path = ROOT / syw.RUN
        if not run_path.is_file():
            return
        cohort = read_json(ROOT / syw.COHORT)
        run = read_json(run_path)
        syw.verify(ROOT, cohort, run)


if __name__ == '__main__':
    unittest.main()
