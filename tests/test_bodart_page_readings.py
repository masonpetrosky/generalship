"""Offline checks for the page readings of Bodart's land battles, 1716-1748, 1764-1791 and 1816-1905."""

import copy
import csv
import difflib
import unittest
from collections import Counter
from pathlib import Path
from unittest import mock

from generalship import bodart_page_readings as pr
from generalship.sources import read_json

ROOT = Path(__file__).resolve().parents[1]


def forces(check):
    return check['winner_personnel'], check['loser_personnel']


class BodartPageReadingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = pr.analyse(ROOT)
        cls.checks = {c['id']: c for c in cls.data['checks']}

    def test_saved_report_and_tables_match_the_readings(self):
        pr.verify(ROOT)
        with (ROOT / pr.TABLE).open(encoding='utf-8', newline='') as f:
            self.assertEqual([r['id'] for r in csv.DictReader(f)], [c['id'] for c in self.data['checks']])

    def test_every_land_battle_in_the_three_periods_is_read_once(self):
        self.assertEqual(Counter(pr.period(c['year']) for c in self.checks.values()),
                         {'1716–1748': 45, '1764–1791': 25, '1816–1904': 221, '1905': 2})
        self.assertEqual(Counter(pr.origin(c, self.data['machine']) for c in self.checks.values()),
                         {'listed': 268, 'year_misread': 11, 'other_first_word': 11, 'after_1904': 2, 'missed': 1})
        fewer = {i: r for i, r in self.data['machine'].items() if i != 'BL532-002'}
        with mock.patch.object(pr, 'machine_rows', return_value=fewer), self.assertRaises(ValueError):
            pr.load(ROOT)

    def test_scans_cover_the_pages_and_reserved_battles_stay_unread(self):
        added = read_json(ROOT / pr.SOURCES)['sources']
        self.assertEqual((len(added), len({s['sha256'] for s in added})), (137, 137))
        self.assertTrue(all(s['archive_leaf'] == f'n{s["page"] + 1}' and s['url'].endswith(f'/{s["archive_leaf"]}.jpg')
                            for s in added))
        pages = {c['page'] for c in self.checks.values()}
        pages |= {c['continued_on']['page'] for c in self.checks.values() if c['continued_on']}
        self.assertEqual((len(pages), len({s['page'] for s in added} - pages)), (150, 2))  # The two are errata pages.
        self.assertFalse(any(1792 <= c['year'] <= 1815 for c in self.checks.values()))

    def test_troop_numbers_follow_the_scans(self):
        self.assertEqual(forces(self.checks['BL509-022']), (34000, 40000))  # Komorn: the machine has 84,000.
        self.assertEqual(forces(self.checks['BL528-002']), (25000, 22000))  # Corinth: 85,000 and 28,000.
        self.assertEqual(self.checks['BL525-002']['winner_personnel'], 94000)  # Chickahominy: 4,000.
        self.assertEqual(self.checks['BL532-002']['year'], 1863)
        francavilla = self.checks['BL177-022']
        self.assertEqual((francavilla['place'], francavilla['year'], forces(francavilla)), ('Francavilla', 1719, (29000, 21000)))

    def test_printed_percentages_fit_or_are_explained(self):
        misfits = 0
        for c in self.checks.values():
            for side in pr.SIDES:
                percent, loss = c[side + '_loss_percent'], pr.printed(c, side + '_loss')
                if percent is None:
                    continue
                base = c[side + '_engaged'] or c[side + '_personnel']
                if abs(100 * loss / base - percent) > max(0.35, 0.04 * percent):
                    misfits += 1
                    self.assertRegex(c['note'], 'share|percent|reckoned', c['id'])
        self.assertGreater(misfits, 20)

    def test_engaged_troops_never_exceed_the_total(self):
        given = {c['id'] for c in self.checks.values() if c['winner_engaged'] or c['loser_engaged']}
        self.assertEqual(len(given), 11)
        for i in given:
            for side in pr.SIDES:
                engaged = self.checks[i][side + '_engaged']
                self.assertTrue(engaged is None or engaged <= self.checks[i][side + '_personnel'], i)

    def test_bodarts_errata_keep_both_values(self):
        fixes = [(c['id'], f) for c in self.checks.values() for f in c['corrections']]
        self.assertEqual(len(fixes), 24)
        self.assertEqual(sum(f['field'] == 'size_class' for _, f in fixes), 14)
        liao_jang, melegnano = self.checks['BL597-025'], self.checks['BL520-002']
        self.assertEqual((liao_jang['winner_loss'], pr.printed(liao_jang, 'winner_loss')), (24000, 17500))
        self.assertEqual(melegnano['loser_commander'], 'die Brigaden Boér und Roden')
        self.assertEqual(pr.printed(melegnano, 'loser_commander'), 'FML. Gf. Stadion')
        # The report says that no other erratum touches a commander, a troop number or a loss total.
        rated = {s + f for s in pr.SIDES for f in ('_commander', '_personnel', '_loss')}
        self.assertEqual({i for i, f in fixes if f['field'] in rated}, {'BL597-025', 'BL520-002'})

    def test_unusable_battles_keep_their_reasons(self):
        found = {c['id']: pr.exclusion_reason(c) for c in self.checks.values() if pr.exclusion_reason(c)}
        self.assertEqual(found, {
            'BL194-015': 'undecided',
            **dict.fromkeys(('BL204-022', 'BL208-001', 'BL264-023', 'BL265-001', 'BL514-012', 'BL515-009', 'BL520-002',
                             'BL551-023'), 'joint_command'),
            **dict.fromkeys(('BL207-019', 'BL263-010', 'BL266-009', 'B268a', 'BL501-018', 'BL515-001', 'BL567-024',
                             'BL590-017'), 'missing_commander'),
            **dict.fromkeys(('BL180-008', 'BL568-001', 'BL594-020', 'BL595-016'), 'missing_personnel'),
            'BL570-026': 'other_kind',
        })

    def test_entry_rules_separate_plain_and_mixed_kinds(self):
        fresh = Counter(pr.use(c) for i, c in self.checks.items() if self.data['status'][i] != 'in_v6')
        self.assertEqual(fresh, {'ready': 129, 'mixed_kind': 16, 'not_usable': 21})
        self.assertEqual(pr.use(self.checks['BL172-029']), 'ready')  # A plain REITERGEFECHT.
        self.assertEqual(pr.use(self.checks['BL530-010']), 'mixed_kind')  # TREFFEN / KAPITULATION.

    def test_comparison_with_v6(self):
        shared = {s['id']: s for s in self.data['v6']['shared']}
        self.assertEqual((len(shared), sum(s['v6_checked'] for s in shared.values())), (127, 12))
        wrong = {i for i, s in shared.items() if s['forces'] != s['v6_forces']}
        self.assertEqual(len(wrong), 21)
        self.assertFalse(any(shared[i]['v6_checked'] for i in wrong))
        self.assertEqual([i for i, s in shared.items() if s['reason']], ['BL551-023'])  # Mentana.
        self.assertEqual((len(self.data['v6']['left_out']), self.data['v6']['left_out_total']), (41, 66))
        self.assertTrue(all(pr.use(self.checks[i]) == 'ready' for i in self.data['v6']['left_out']))
        self.assertEqual(self.data['v6']['joint'], {'BL265-001', 'BL514-012', 'BL515-009'})
        self.assertTrue(all(self.checks[i]['joint_command'] for i in self.data['v6']['joint']))

    def test_listed_changes_turn_v6_into_the_page_readings(self):
        rows = {r['id']: dict(r) for r in read_json(ROOT / pr.V6_COHORT)['rows']}
        changes = [f for s in self.data['v6']['shared'] for f in s['changes']]
        for f in changes:
            self.assertEqual(rows[f['id']][f['field']], f['v6'])
            rows[f['id']][f['field']] = f['reading']
        for i in (s['id'] for s in self.data['v6']['shared']):
            row, check = rows[i], self.checks[i]
            self.assertEqual((row['year'], row['place']), (check['year'], check['place']))
            for side, letter in zip(pr.SIDES, 'ab' if row['y'] else 'ba'):
                self.assertEqual([row[k] for k in (letter + '_raw', 'personnel_' + letter, 'loss_' + letter)],
                                 [check[side + k] for k in ('_commander', '_personnel', '_loss')], i)
        self.assertEqual(Counter((f['field'].strip('ab').strip('_'), f['change']) for f in changes), {
            ('place', 'corrected'): 17, ('place', 'spacing'): 14, ('raw', 'corrected'): 61, ('raw', 'spacing'): 31,
            ('personnel', 'corrected'): 23, ('loss', 'filled'): 250})
        self.assertTrue(all(bool(f['loss_type']) == f['field'].startswith('loss') for f in changes))
        matschin = next(r for r in rows.values() if r['id'] == 'B268c')  # The one battle here whose losses v6 already has.
        self.assertEqual({matschin['loss_type_a'], matschin['loss_type_b']},
                         {self.checks['B268c'][side + '_loss_type'] for side in pr.SIDES})

    def test_corrections_to_the_machine_table(self):
        fixes = self.data['corrections']
        self.assertEqual(Counter((f['field'], f['change']) for f in fixes if f['field'] in ('entry', 'year', 'type', 'place')), {
            ('entry', 'added'): 1, ('year', 'filled'): 10, ('year', 'corrected'): 6, ('type', 'corrected'): 2,
            ('place', 'corrected'): 54})
        self.assertEqual(Counter(f['change'] for f in fixes if f['field'].endswith('_personnel')),
                         {'filled': 133, 'corrected': 49})
        self.assertEqual({f['id'] for f in fixes if f['field'] == 'year' and f['change'] == 'corrected'},
                         {'BL499-015', 'BL513-001', 'BL519-013', 'BL532-002', 'BL539-019', 'BL541-001'})

    def test_comparison_ignores_spacing_but_not_letters(self):
        self.assertFalse(pr.differs('place', 'Bull -Run', 'Bull-Run'))
        self.assertFalse(pr.differs('date', '15/1 1.', '15./11.'))
        self.assertTrue(pr.differs('place', 'Horns', 'Homs'))
        self.assertTrue(pr.differs('winner_personnel', '', 5000))
        self.assertFalse(pr.differs('loser_commander', '', None))

    def test_machine_sides_are_not_swapped(self):
        def alike(a, b):
            return difflib.SequenceMatcher(None, a.casefold(), (b or '').casefold()).ratio()

        for i, row in self.data['machine'].items():
            names = [pr.printed(self.checks[i], side + '_commander') for side in pr.SIDES]
            old = [row[side + '_commander_text'] for side in pr.SIDES]
            if all(old):
                self.assertGreaterEqual(alike(old[0], names[0]) + alike(old[1], names[1]),
                                        alike(old[0], names[1]) + alike(old[1], names[0]), i)

    def test_broken_readings_are_refused(self):
        registry = pr.source_registry_with_page_readings(ROOT)
        pr.check_entry(self.checks['BL547-001'], registry)

        def refused(entry, **changes):
            bad = {**copy.deepcopy(self.checks[entry]), **changes}
            with self.assertRaises(ValueError):
                pr.check_entry(bad, registry)

        refused('BL547-001', source_sha256='0' * 64)
        refused('BL547-001', page=546)
        refused('BL547-001', year=1815)
        refused('BL547-001', winner_personnel=28000)
        refused('BL547-001', loser_loss_type='missing')
        refused('BL547-001', joint_command=True)
        refused('BL597-025', winner_loss=17500)


if __name__ == '__main__':
    unittest.main()
