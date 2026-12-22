"""Offline invariants and saved-run checks for the Wars of Louis XIV comparison."""

import copy
import unittest
from pathlib import Path

from generalship import bodart_common as bc
from generalship import bodart_louis_xiv as lx
from generalship import bodart_ratings as v1
from generalship.sources import read_json

ROOT = Path(__file__).resolve().parents[1]


def forces(row):
    return tuple(lx.winner_loser_forces(row))


class BodartLouisXivCohortTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cohort = lx.prepare(ROOT)
        cls.rows = {r['id']: r for r in cls.cohort['rows']}
        cls.units = lx.rows_by_unit(cls.cohort['rows'])

    def test_saved_cohort_matches_its_inputs(self):
        self.assertTrue(bc.cohort_matches(self.cohort, read_json(ROOT / lx.COHORT), approx=True))

    def test_frame_counts_and_boundaries(self):
        s = self.cohort['summary']
        self.assertEqual((s['section_entries'], s['naval_entries'], s['land_field_entries']), (139, 37, 72))
        self.assertEqual((s['schlacht_entries'], s['schlacht_pages'], s['land_field_pages']), (46, 35, 38))
        self.assertEqual((s['image_checked_entries'], s['admitted_rows']), (72, 63))
        self.assertEqual((min(s['years']), max(s['years']), len(s['years'])), (1649, 1697, 36))
        self.assertNotIn('BL077-001', self.rows)  # Lens 1648 belongs to the previous section.
        self.assertTrue(all(77 <= r['page'] <= 122 for r in self.rows.values()))

    def test_exclusions_keep_their_reasons(self):
        found = {e['id']: e['reason'] for e in self.cohort['excluded']}
        self.assertEqual(found, {
            'BL083-028': 'joint_command', 'BL084-024': 'joint_command', 'BL120-001': 'joint_command',
            'BL087-016': 'missing_commander', 'BL103-018': 'missing_commander', 'BL108-001': 'missing_commander',
            'BL110-002': 'missing_commander', 'BL111-032': 'missing_commander', 'BL085-002': 'missing_personnel',
        })

    def test_forces_follow_the_scans(self):
        self.assertEqual(forces(self.rows['BL112-001']), (50000, 38000))  # Fleurus: OCR has 88,000.
        self.assertEqual(forces(self.rows['BL117-002']), (57000, 63000))  # Steenkerke: OCR has 67,000.
        self.assertEqual(forces(self.rows['BL086-015']), (6000, 6000))
        self.assertEqual(forces(self.rows['BL096-029']), (6000, 10600))  # Fehrbellin: Bodart's own erratum.
        check = next(c for c in read_json(ROOT / lx.CHECKS)['entries'] if c['id'] == 'BL096-029')
        self.assertEqual((check['correction']['page'], check['correction']['body_text_value']), (914, 6400))

    def test_uncertain_losses_stay_marked(self):
        checks = {c['id']: c for c in read_json(ROOT / lx.CHECKS)['entries']}
        self.assertEqual({i for i, c in checks.items() if c['winner_loss_queried']}, {'BL105-027', 'BL106-025'})
        self.assertEqual({i for i, c in checks.items() if c['loser_loss_type'] == 'gefg_only'}, {'BL114-019'})
        self.assertFalse(self.rows['BL106-019']['has_paired_losses'])

    def test_sides_and_outcome_agree(self):
        dunbar = self.rows['BL077-028']
        self.assertEqual((dunbar['a'], dunbar['b'], dunbar['y']), ('cromwell', 'lord leslie', 1))
        self.assertLess(dunbar['x'], 0)
        almexial = self.rows['BL087-002']
        self.assertEqual((almexial['b'], almexial['y']), ('m gf schomberg', 0))
        self.assertLess(almexial['m_loss'], 0)
        self.assertEqual(almexial['g_comp'], -1.0)

    def test_index_links_reach_v5(self):
        linked = {g['canonical_unit'] for g in read_json(ROOT / lx.ALIASES)['groups'] if g['v5_row_ids']}
        self.assertEqual(linked, {
            'a k prinz conde', 'm vicomte de turenne', 'cromwell', 'm mqs du plessis', 'gen lt mqs de caracenne',
            'markgf ludwig v baden', 'pz eugen v savoyen', 'gf ginckel'})
        self.assertEqual(len(self.units['wilhelm iii v england']), 6)
        self.assertEqual(len(self.units['konig johann iii sobieski']), 4)

    def test_dukes_of_lorraine_stay_apart(self):
        self.assertEqual(len(self.units['karl v hz v lothringen']), 9)
        self.assertNotIn('hz karl v lothringen', self.units)
        union = self.cohort['v5_union']
        self.assertEqual(union['dropped'], ['hz karl v lothringen'])
        self.assertIn('karl v hz v lothringen', union['gained'])

    def test_alias_checks_reject_unsupported_claims(self):
        registry = lx.source_registry_with_louis_xiv(ROOT)
        inside = {e['id'] for e in lx.section_entries(ROOT)}
        outside = [r for r in read_json(ROOT / lx.V5_COHORT)['rows'] if r['id'] not in inside]
        aliases = read_json(ROOT / lx.ALIASES)
        lx.check_aliases(aliases, registry, self.cohort['rows'], outside)

        def broken(change):
            bad = copy.deepcopy(aliases)
            change({g['id']: g for g in bad['groups']}, bad)
            with self.assertRaises(ValueError):
                lx.check_aliases(bad, registry, self.cohort['rows'], outside)

        broken(lambda groups, _: groups['turenne'].update(index_unlisted_battle_ids=[]))
        broken(lambda groups, _: groups['conde'].update(v5_row_ids=['BL070-002']))
        broken(lambda groups, _: groups['catinat']['citations'][0].update(source_sha256='0' * 64))
        broken(lambda groups, bad: bad['groups'].remove(groups['waldeck']))
        broken(lambda _, bad: bad['kept_apart'][0].update(v5_unit='karl i'))

    def test_union_counts(self):
        union = self.cohort['v5_union']
        self.assertEqual((union['v5_rows'], union['replaced_rows'], union['new_rows'], union['union_rows']),
                         (624, 13, 50, 674))
        self.assertEqual((union['v5_multi_decade'], union['union_multi_decade']), (63, 76))
        self.assertEqual(union['only_through_doubtful_v5_years'], ['ibrahim pascha', 'r lee'])
        self.assertTrue(all(o['same_year_and_forces'] for o in self.cohort['v5_overlap']))


class BodartLouisXivMethodTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # The published Thirty Years' War rows stand in for this cohort, so tests never refit it.
        cls.rows = read_json(ROOT / 'data/bodart/tyw-v1/cohort.json')['rows']

    def test_labels_keep_ranks_and_sharp_s(self):
        self.assertEqual(lx.command_label('Großvezier Achmed Köprili'), 'grossvezier achmed koprili')
        self.assertEqual(lx.command_label('FM. Hz. Karl v. Lothringen'), 'fm hz karl v lothringen')

    def test_decade_spans_need_two_calendar_decades(self):
        rows = [{'a': 'p', 'b': 'q', 'decade': 1650}, {'a': 'p', 'b': 'r', 'decade': 1660},
                {'a': 'q', 'b': 'r', 'decade': 1660}, {'a': 'r', 'b': 's', 'decade': 1660}]
        self.assertEqual(lx.decade_spans(rows), {'p': [1650, 1660], 'q': [1650, 1660]})

    def test_force_prior_is_sd_two(self):
        ours = v1.fit(self.rows)
        shared = bc.fit_regularized_logistic(self.rows, include_command=True, beta_sd=2.0, theta_sd=1.0)
        self.assertAlmostEqual(ours['beta'], shared['beta'], places=6)
        for unit, theta in ours['theta'].items():
            self.assertAlmostEqual(theta, shared['theta'][unit], places=6)

    def test_analysis_round_trip_and_tamper_check(self):
        run = lx.analyse(self.rows)
        lx.verify_analysis(self.rows, run)
        published = read_json(ROOT / 'artifacts/bodart-tyw-v1.json')
        self.assertTrue(bc.approx_equal(run['metrics'], published['metrics'], 1e-6))
        self.assertTrue(bc.approx_equal(run['graded']['g_comp']['metrics'],
                                        published['graded']['g_comp']['metrics'], 1e-6))
        for change in (lambda r: r['predictions'][0].update(commander=0.5),
                       lambda r: r['folds'][0]['force_only'].update(beta=0.0),
                       lambda r: r['graded']['m_loss']['metrics']['battle_weighted']['zero'].update(rmse=0.0)):
            bad = copy.deepcopy(run)
            change(bad)
            with self.assertRaises(ValueError):
                lx.verify_analysis(self.rows, bad)

    def test_saved_run_verifies_and_cannot_be_replaced(self):
        if not (ROOT / lx.RUN).exists():
            self.skipTest('historical run not published yet')
        lx.verify(ROOT)
        with self.assertRaises(ValueError):
            lx.execute(ROOT)


if __name__ == '__main__':
    unittest.main()
