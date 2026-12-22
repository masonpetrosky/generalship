"""Unit tests for generalship.bodart_joint_commands."""

import copy
import unittest
from pathlib import Path
from unittest import mock

from generalship import bodart_joint_commands as jc
from generalship import bodart_louis_xiv as lx
from generalship import bodart_nation_confounding as nc
from generalship import bodart_page_readings as pr
from generalship import bodart_ratings as v1
from generalship import bodart_ratings_v6 as v6
from generalship import bodart_ratings_v7 as v7
from generalship import bodart_spreads as bs
from generalship import bodart_tyw as tyw
from generalship.sources import read_json

ROOT = Path(__file__).resolve().parent.parent
RECORD, V7, ROWS = read_json(ROOT / jc.DECISIONS), read_json(ROOT / v7.COHORT), jc.rows(ROOT)
OWN = {c['id']: c for c in read_json(ROOT / jc.READINGS)['entries']}


class ReadingTests(unittest.TestCase):
    def test_each_new_reading_names_its_scan(self):
        registry = v7.source_registry_with_v7(ROOT)
        for c in OWN.values():
            v7.check_reading(c, registry)
            self.assertTrue(c['joint_command'])
        self.assertEqual((len(OWN), v6.check_citations(registry, RECORD)), (13, 4))

    def test_six_agree_with_the_older_readings_of_the_same_pages(self):
        older = {c['id']: c for path in (tyw.CHECKS, lx.CHECKS) for c in read_json(ROOT / path)['entries'] if c['joint_command']}
        self.assertEqual(set(older), {i for i in OWN if i.startswith('BL')})
        for i, c in older.items():
            for field in ('page', 'year', 'place', 'source_id', 'source_sha256', *(
                    side + part for side in jc.RESULTS for part in ('_personnel', '_loss', '_loss_type'))):
                self.assertEqual(OWN[i][field], c[field], (i, field))
            for side in jc.RESULTS:
                self.assertEqual(OWN[i][side + '_commander'].replace(' †', ''), c[side + '_commander'])

    def test_seven_agree_with_the_transcription(self):
        frame = {e['id']: e for e in read_json(ROOT / nc.FRAME_PATH)['entries']}
        seven = [c for i, c in OWN.items() if not i.startswith('BL')]
        self.assertEqual(len(seven), 7)
        for c in seven:
            e = frame[c['id']]
            self.assertEqual((c['page'], c['year'], c['date'], c['type'], int(c['size_class'])),
                             (e['page'], e['start_year'], e['date_printed'], e['type_printed'], e['category']))
            for side in jc.RESULTS:
                self.assertEqual(c[side + '_commander'], e[side + '_commander_text'])
                self.assertEqual(nc.parse_bulk_nation(c[side]), nc.extract_frame_nation(e[side + '_nations'], '')[0])
                for field, printed in (('_personnel', '_strength_printed'), ('_loss', '_loss_printed')):
                    self.assertIn(f'{c[side + field]:,}'.replace(',', '.') if c[side + field] > 999 else str(c[side + field]), e[side + printed])


class CommanderTests(unittest.TestCase):
    entries = {'Soult, fz. Gen.': [376], 'Ney, fz. Gen.': [377], 'York, engl. Gen.': [376], 'York, engl. Gen. (2)': [376]}
    people = {'spellings': {}, 'one_person_two_entries': []}
    battle = {'id': 'B376x', 'pages': [376]}

    def find(self, name, **decision):
        return jc.commander(self.people, self.entries, self.battle, 'winner', name, decision or None)

    def test_only_the_shared_side_is_taken_apart(self):
        reading = {'winner_commander': 'Gen.-Lt. de Favrat und dem russischen GM. Denisow', 'loser_commander': 'Gf. Hervilly †, Puisaye; Sombreuil & Pfau'}
        for shared, winners, losers in (('winner', 2, 1), ('loser', 1, 4), ('both', 2, 4)):
            c = {**reading, 'joint_command_side': shared}
            self.assertEqual((len(jc.men(c, 'winner')), len(jc.men(c, 'loser'))), (winners, losers))
        self.assertEqual(jc.men(c, 'winner'), ['Gen.-Lt. de Favrat', 'russischen GM. Denisow'])
        self.assertEqual(jc.men(c, 'loser'), ['Gf. Hervilly', 'Puisaye', 'Sombreuil', 'Pfau'])

    def test_page_and_surname_decide(self):
        self.assertEqual(self.find('Marschall Soult'), 'Soult, fz. Gen.')
        for name, count in (('Marschall Ney', 0), ('Hz. v. York', 2)):
            with self.assertRaisesRegex(ValueError, f'{count} index entries fit'):
                self.find(name)

    def test_a_decision_by_hand_must_be_needed_and_of_its_kind(self):
        for name, chosen, right in (('Bernadotte', 'Bernadotte', 'no_entry'), ('Marschall Ney', 'Ney, fz. Gen.', 'page_missing_from_entry'),
                                    ('Hz. v. York', 'York, engl. Gen.', 'two_entries_fit'), ('Marschall Soult', 'Soult, fz. Gen.', None)):
            for why in ('no_entry', 'page_missing_from_entry', 'two_entries_fit'):
                if why == right:
                    self.assertEqual(self.find(name, commander=chosen, why=why), chosen)
                else:
                    with self.assertRaisesRegex(ValueError, 'not ' + why):
                        self.find(name, commander=chosen, why=why)

    def test_a_needless_decision_stops_the_list(self):
        for part, extra in (('by_hand', {'id': 'B376a', 'side': 'loser', 'printed': 'Blücher', 'commander': 'x', 'why': 'no_entry'}),
                            ('nations', {'id': 'B376b', 'side': 'loser', 'printed': 'Preußen', 'nation': 'x'})):
            changed = copy.deepcopy(RECORD)
            changed[part].append(extra)
            with mock.patch.object(jc, 'read_json', lambda path, changed=changed: changed if str(path).endswith(jc.DECISIONS) else read_json(path)):
                with self.assertRaisesRegex(ValueError, 'not used'):
                    jc.rows(ROOT)


class ListTests(unittest.TestCase):
    def test_it_accounts_for_every_joint_command_v7_left_out(self):
        waiting, listed = {b['id'] for b in V7['left_out'] if b['reason'] == 'joint_command'}, {r['id'] for r in ROWS}
        out = {d['id']: d['reason'] for d in RECORD['left_out']}
        self.assertEqual((len(waiting), len(listed), out), (33, 31, {'BL053-030': 'page_not_scanned', 'BL551-023': 'missing_personnel'}))
        self.assertEqual((listed | set(out), listed & set(out)), (waiting, set()))
        self.assertFalse(waiting & set(read_json(ROOT / v1.RESERVATION)['reserved_final']))
        self.assertIn('papal troops alone', next(c['note'] for c in read_json(ROOT / pr.CHECKS)['entries'] if c['id'] == 'BL551-023'))

    def test_the_rows_have_the_form_of_v7s_list(self):
        fields = set(V7['rows'][0]) - {'year_group'}
        for r in ROWS:
            shared = {'joint_' + s for s in 'ab' if ' & ' in r[s]}
            self.assertTrue(shared)
            self.assertEqual(set(r), fields | shared)
            for name in shared:
                self.assertEqual(' & '.join(r[name]), r[name[-1]])
                self.assertGreater(len(r[name]), 1)
        self.assertEqual(sum(len(bs.team(r, s)) > 1 for r in ROWS for s in 'ab'), 33)  # both sides at Blenheim and at Bassignana
        self.assertEqual({r['nation_' + s] for r in ROWS for s in 'ab'} - set(read_json(ROOT / v7.NATIONS)['names']), {'rhine_confederation'})

    def test_some_known_teams(self):
        teams = {r['place']: [set(bs.team(r, s)) for s in (('a', 'b') if r['y'] else ('b', 'a'))] for r in ROWS}
        self.assertEqual(teams['Naseby'], [{'Cromwell, engl. Gen', 'Fairfax, engl. Gen.'}, {'Karl I., König v. England'}])
        self.assertEqual(teams['Höchstädt (= Blindheim)'], [{'Marlborough, engl. Gen.', 'Eugen, Pz. v. Savoyen, österr. Gen.'},
                                                            {'Tallard, franz. Gen.', 'Max Emmanuel v. Bayern'}])
        self.assertEqual(teams['Mantua (= La Favorita)'][0], {v7.NAPOLEON})

    def test_the_model_takes_them_beside_v7s_battles(self):
        rows = V7['rows'] + ROWS
        model, place = bs.Model(rows), [r['place'] for r in rows].index('Zusmarshausen')
        sizes = dict(model.battles[place][0])
        self.assertEqual(abs(sizes[model.place['commander', 'Turenne, franz. Gen.']]), 0.5)
        self.assertGreater(model.place['commander', 'Speckbacher, Tiroler Freiheitskämpfer'], 0)  # ranked nowhere before, twice here
        self.assertEqual(model.battles[place][1], 0.25 + 1.0)  # Wrangel's and Holzapfel's only battle


if __name__ == '__main__':
    unittest.main()
