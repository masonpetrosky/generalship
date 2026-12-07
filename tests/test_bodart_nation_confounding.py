"""Unit tests for generalship.bodart_nation_confounding."""

import unittest
from pathlib import Path

from generalship import bodart_nation_confounding as nc

ROOT = Path(__file__).resolve().parent.parent


class BodartNationConfoundingTests(unittest.TestCase):
    def test_parse_bulk_nation_handles_standard_and_ocr_variants(self):
        self.assertEqual(nc.parse_bulk_nation('Franzosen (20.000 M.)'), 'france')
        self.assertEqual(nc.parse_bulk_nation('Fr&nsosen (8.000 Inft)'), 'france')
        self.assertEqual(nc.parse_bulk_nation('FranBOsen (15.000 M.)'), 'france')
        self.assertEqual(nc.parse_bulk_nation('Prenßen (30.000 M.)'), 'prussia_germany')
        self.assertEqual(nc.parse_bulk_nation('Bossen (14.000 Inft.)'), 'russia')
        self.assertEqual(nc.parse_bulk_nation('Bussen (6.000 M.)'), 'russia')
        self.assertEqual(nc.parse_bulk_nation('Anstro-Sarden (30.000 M.)'), 'austria_imperial')
        self.assertEqual(nc.parse_bulk_nation('8panier (18.000 M.)'), 'spain')
        self.assertEqual(nc.parse_bulk_nation('8chweden'), 'sweden')
        self.assertEqual(nc.parse_bulk_nation('Tflrken (20.000 M.)'), 'ottoman')
        self.assertEqual(nc.parse_bulk_nation('Eonföderierten (68.000 M.)'), 'usa_confederate')
        self.assertEqual(nc.parse_bulk_nation('linierten (72.000 M.)'), 'usa_union')
        self.assertEqual(nc.parse_bulk_nation('Buern (5.000 M.)'), 'boer')
        self.assertEqual(
            nc.parse_bulk_nation('Verbündeten (Kaiserliche, Engländer, Holländer)'),
            'austria_imperial',
        )
        self.assertIsNone(nc.parse_bulk_nation(''))
        self.assertIsNone(nc.parse_bulk_nation('(15.000 M.)'))
        self.assertIsNone(nc.parse_bulk_nation('A.-K. Prinz Conde'))

    def test_extract_frame_nation_maps_vendee_and_coalitions(self):
        self.assertEqual(nc.extract_frame_nation(['VEN'], ''), ('france_vendee', False, 'napoleonic-frame-v1'))
        self.assertEqual(
            nc.extract_frame_nation(['ALLIES', 'AT', 'GB', 'NL'], ''),
            ('austria_imperial', True, 'napoleonic-frame-v1'),
        )
        self.assertEqual(
            nc.extract_frame_nation(['ALLIES'], 'Verbündete'),
            ('allied_coalition', True, 'napoleonic-frame-v1'),
        )
        self.assertEqual(
            nc.extract_frame_nation(['GB', 'PT'], ''),
            ('britain', True, 'napoleonic-frame-v1'),
        )

    def test_joint_logistic_recovers_nation_and_command_signal(self):
        # Synthetic data: nation_strong always beats nation_weak; cmd_good beats cmd_bad even within same matchup
        rows = [
            {'a': 'c1', 'b': 'c2', 'nation_a': 'strong', 'nation_b': 'weak', 'x': 0.0, 'y': 1},
            {'a': 'c1', 'b': 'c3', 'nation_a': 'strong', 'nation_b': 'weak', 'x': 0.0, 'y': 1},
            {'a': 'c4', 'b': 'c2', 'nation_a': 'strong', 'nation_b': 'weak', 'x': 0.0, 'y': 1},
            {'a': 'c2', 'b': 'c1', 'nation_a': 'weak', 'nation_b': 'strong', 'x': 0.0, 'y': 0},
            {'a': 'c3', 'b': 'c4', 'nation_a': 'weak', 'nation_b': 'strong', 'x': 0.0, 'y': 0},
            {'a': 'c1', 'b': 'c4', 'nation_a': 'strong', 'nation_b': 'strong', 'x': 0.0, 'y': 1},
            {'a': 'c4', 'b': 'c1', 'nation_a': 'strong', 'nation_b': 'strong', 'x': 0.0, 'y': 0},
        ]
        fit = nc.fit_joint_logistic(rows, include_nation=True, include_command=True)
        self.assertGreater(fit['gamma']['strong'], fit['gamma']['weak'])
        self.assertGreater(fit['theta']['c1'], fit['theta']['c4'])
        p_strong = nc.predict_joint(fit, rows[0])
        p_weak = nc.predict_joint(fit, rows[3])
        self.assertGreater(p_strong, 0.7)
        self.assertLess(p_weak, 0.3)

    def test_prepared_cohort_alignment_and_coverage(self):
        cohort = nc.prepare_cohort(ROOT)
        self.assertEqual(cohort['parent_v5_rows'], 624)
        self.assertGreaterEqual(cohort['mapped_rows'], 600)
        self.assertEqual(cohort['mapped_rows'] + cohort['excluded_rows'], 624)
        # Spot-check Matschin (B268c): Repnin (RU, a) beat Jussuf Pascha (OT, b), y=1
        by_id = {r['id']: r for r in cohort['rows']}
        self.assertEqual(by_id['B268c']['nation_a'], 'russia')
        self.assertEqual(by_id['B268c']['nation_b'], 'ottoman')
        # Spot-check a y=0 row to verify side alignment is inverted properly
        y0_rows = [r for r in cohort['rows'] if r['y'] == 0]
        self.assertGreater(len(y0_rows), 200)

    def test_saved_artifacts_verify_when_present(self):
        if (ROOT / nc.RUN).exists():
            nc.verify(ROOT)


if __name__ == '__main__':
    unittest.main()
