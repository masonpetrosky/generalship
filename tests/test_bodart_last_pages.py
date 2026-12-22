"""Unit tests for generalship.bodart_last_pages."""

import copy
import unittest
from collections import Counter
from pathlib import Path
from unittest import mock

from generalship import bodart_joint_commands as jc
from generalship import bodart_last_pages as lp
from generalship import bodart_louis_xiv as lx
from generalship import bodart_ratings as v1
from generalship import bodart_ratings_v6 as v6
from generalship import bodart_ratings_v7 as v7
from generalship import bodart_spreads as bs
from generalship import bodart_tyw as tyw
from generalship.sources import read_csv, read_json

ROOT = Path(__file__).resolve().parent.parent
READINGS = {c['id']: c for c in read_json(ROOT / lp.READINGS)['entries']}
RECORD, V7, TABLE = read_json(ROOT / lp.DECISIONS), read_json(ROOT / v7.COHORT), {r['id']: r for r in read_csv(ROOT / tyw.BULK_CSV)}
NEW, CHECKED = lp.rows(ROOT)


class ReadingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry = lp.source_registry(ROOT)

    def test_each_reading_fits_its_scan_and_bodarts_own_arithmetic(self):
        for c in READINGS.values():
            lp.check_reading(c, self.registry)
        self.assertEqual(v6.check_citations(self.registry, read_json(ROOT / lp.READINGS), RECORD), 3)

    def test_the_scans_are_the_pages_that_had_none(self):
        sources = read_json(ROOT / lp.SOURCES)['sources']
        unscanned = {b['page'] for b in V7['left_out'] if b['reason'] == 'page_not_scanned'} | {v6.page_of(r['id']) for r in V7['rows'] if not r['personnel_checked']}
        self.assertEqual({s['page'] for s in sources}, unscanned | {v6.page_of(lp.MISSED)})
        self.assertEqual(len(sources), 30)
        for s in sources:
            self.assertEqual((s['archive_leaf'], s['url'].rpartition('/')[2]), (f'n{s["page"] + 1}', f'n{s["page"] + 1}.jpg'))

    def test_every_land_battle_on_them_is_read_and_none_is_reserved(self):
        pages = {s['page'] for s in read_json(ROOT / lp.SOURCES)['sources']}
        self.assertEqual(set(READINGS), {i for i in v7.land_battles(TABLE) if v6.page_of(i) in pages} | {lp.MISSED})
        self.assertNotIn(lp.MISSED, TABLE)
        self.assertFalse(set(READINGS) & set(read_json(ROOT / v1.RESERVATION)['reserved_final']))

    def test_the_machine_table_misreads_two_troop_numbers(self):
        differs = {}
        for i, c in READINGS.items():
            for side in v7.RESULTS:
                machine = TABLE[i][side + '_personnel'] if i in TABLE else ''
                if machine and int(machine) != c[side + '_personnel']:
                    differs[c['place'], side] = int(machine), c[side + '_personnel']
        self.assertEqual(differs, {('Ticonderoga (= Carillon)', 'winner'): (3000, 3600), ('Lutternberg', 'loser'): (18000, 13000)})

    def test_wrong_numbers_are_noticed(self):
        for i, field, value, message in (('BL247-011', 'loser_personnel', 18000, 'percentage'), ('BL237-002', 'winner_personnel', 28000, 'sum'),
                                         ('BL060-003', 'loser_loss', 4500, 'numbers'), ('BL060-011', 'winner_loss', 100, 'numbers')):
            with self.assertRaisesRegex(ValueError, message):
                lp.check_reading({**READINGS[i], field: value}, self.registry)


class BattleTests(unittest.TestCase):
    def test_the_battles_that_cannot_be_used(self):
        reasons = {i: lx.exclusion_reason(c) for i, c in READINGS.items() if lx.exclusion_reason(c) and not c['joint_command']}
        self.assertEqual({b['id']: b['reason'] for b in RECORD['left_out']}, reasons)
        self.assertEqual(len(reasons), 4)
        self.assertEqual({i for i, c in READINGS.items() if c['joint_command']}, {'BL053-030', lp.MISSED})

    def test_they_fill_v7s_gap(self):
        waiting = {b['id'] for b in V7['left_out'] if b['reason'] == 'page_not_scanned'}
        new = {r['id'] for r in NEW}
        self.assertEqual((len(NEW), len(CHECKED), len(waiting)), (38, 13, 40))
        self.assertEqual(new | {b['id'] for b in RECORD['left_out']}, waiting | {'BL053-030', lp.MISSED})
        self.assertEqual({r['id'] for r in CHECKED}, {r['id'] for r in V7['rows'] if not r['personnel_checked']})

    def test_every_land_battle_of_the_book_is_now_accounted_for(self):
        ids = [r['id'] for r in V7['rows'] + NEW + jc.rows(ROOT)]
        self.assertEqual((len(ids), len(set(ids))), (957, 957))
        frame, reserved = v7.land_battles(TABLE) | {lp.MISSED}, set(read_json(ROOT / v1.RESERVATION)['reserved_final'])
        records = [*V7['left_out'], *read_json(ROOT / jc.DECISIONS)['left_out'], *RECORD['left_out']]  # the later record counts
        reasons = Counter({b['id']: b['reason'] for b in records}[i] for i in frame - set(ids) - reserved)
        self.assertEqual((len(frame), len(frame & reserved), dict(reasons)),
                         (1042, 40, {'missing_commander': 18, 'missing_personnel': 22, 'undecided': 5}))

    def test_the_checked_battles_change_one_troop_number_in_v7(self):
        old, changed = {r['id']: r for r in V7['rows']}, []
        for r in CHECKED:
            for field in ('a', 'b', 'nation_a', 'nation_b', 'y', 'year', 'place', 'kind', 'personnel_a', 'personnel_b'):
                if r[field] != old[r['id']][field]:
                    changed.append((r['place'], field, old[r['id']][field], r[field]))
            self.assertTrue(r['personnel_checked'] and old[r['id']]['m_loss'] is None)
        self.assertEqual(changed, [('Lutternberg', 'personnel_b', 18000, 13000)])

    def test_the_rows_have_the_form_of_v7s_list(self):
        fields, nations = set(V7['rows'][0]) - {'year_group'}, set(read_json(ROOT / v7.NATIONS)['names'])
        for r in NEW + CHECKED:
            self.assertEqual(set(r) - fields, {'joint_' + s for s in 'ab' if ' & ' in r[s]})
            self.assertTrue(fields <= set(r) and {r['nation_a'], r['nation_b']} <= nations)

    def test_some_known_battles(self):
        rows = {r['place']: r for r in NEW}
        self.assertEqual(set(bs.team(rows['Malplaquet'], 'a')) | set(bs.team(rows['Malplaquet'], 'b')),
                         {'Marlborough, engl. Gen.', 'Eugen, Pz. v. Savoyen, österr. Gen.', 'Villars, franz. Gen.'})
        self.assertEqual({rows['Kloster Camp'][s] for s in 'ab'}, {'Castries, franz. Gen.', 'Braunschweig, Hz. Karl Wilhelm, preuß. Gen.'})
        self.assertEqual((rows['Kloster Camp']['year'], TABLE['BL242-025']['year']), (1760, '1759'))  # misprinted, see the note
        self.assertIn('Kniphausen, schwed. Gen.', (rows['Haaselünne']['a'], rows['Haaselünne']['b']))

    def test_a_needless_decision_stops_the_list(self):
        changed = copy.deepcopy(RECORD)
        changed['by_hand'].append({'id': 'BL247-001', 'side': 'loser', 'printed': 'FM. Gf. Daun', 'commander': 'x', 'why': 'no_entry'})
        with mock.patch.object(lp, 'read_json', lambda path: changed if str(path).endswith(lp.DECISIONS) else read_json(path)):
            with self.assertRaisesRegex(ValueError, 'not no_entry'):
                lp.rows(ROOT)


if __name__ == '__main__':
    unittest.main()
