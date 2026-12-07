"""Unit tests for generalship.bodart_nation_era."""

import unittest
from pathlib import Path

from generalship import bodart_common as bc
from generalship import bodart_nation_era as ne

ROOT = Path(__file__).resolve().parent.parent


class BodartNationEraTests(unittest.TestCase):
    def test_era_partition_boundaries(self):
        self.assertEqual(ne.era_of(1619), '17th_c_1619_1699')
        self.assertEqual(ne.era_of(1699), '17th_c_1619_1699')
        self.assertEqual(ne.era_of(1700), '18th_c_1700_1790')
        self.assertEqual(ne.era_of(1790), '18th_c_1700_1790')
        self.assertEqual(ne.era_of(1791), 'napoleonic_1791_1815')
        self.assertEqual(ne.era_of(1815), 'napoleonic_1791_1815')
        self.assertEqual(ne.era_of(1816), 'post_1815_1816_1904')

    def test_prepared_cohort_matches_parent_611_rows(self):
        cohort = ne.prepare_cohort(ROOT)
        self.assertEqual(cohort['mapped_rows'], 611)
        self.assertEqual(cohort['parent_v5_rows'], 624)
        self.assertEqual(sum(cohort['era_counts'].values()), 611)
        self.assertGreater(cohort['unique_nation_eras'], cohort['unique_nations'])
        if (ROOT / ne.COHORT).exists():
            self.assertTrue(bc.cohort_matches(cohort, bc.read_json(ROOT / ne.COHORT)))

    def test_hierarchical_nation_era_solver_separates_era_shifts(self):
        rows = [
            {'a': 'c1', 'b': 'c2', 'nation_a': 'fr', 'nation_b': 'at', 'nation_era_a': 'fr__e1', 'nation_era_b': 'at__e1', 'era': 'e1', 'x': 0.0, 'y': 0},
            {'a': 'c3', 'b': 'c4', 'nation_a': 'fr', 'nation_b': 'at', 'nation_era_a': 'fr__e1', 'nation_era_b': 'at__e1', 'era': 'e1', 'x': 0.0, 'y': 0},
            {'a': 'c5', 'b': 'c6', 'nation_a': 'fr', 'nation_b': 'at', 'nation_era_a': 'fr__e2', 'nation_era_b': 'at__e2', 'era': 'e2', 'x': 0.0, 'y': 1},
            {'a': 'c7', 'b': 'c8', 'nation_a': 'fr', 'nation_b': 'at', 'nation_era_a': 'fr__e2', 'nation_era_b': 'at__e2', 'era': 'e2', 'x': 0.0, 'y': 1},
        ]
        fit = bc.fit_regularized_logistic(rows, include_nation=True, include_nation_era=True, include_command=True)
        self.assertGreater(fit['phi']['fr__e2'], fit['phi']['fr__e1'])

    def test_saved_artifacts_verify_when_present(self):
        if (ROOT / ne.RUN).exists():
            ne.verify(ROOT)


if __name__ == '__main__':
    unittest.main()
