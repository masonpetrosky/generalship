"""Unit tests for generalship.bodart_final_test."""

import csv
import io
import math
import random
import re
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest import mock

from generalship import bodart_common as bc
from generalship import bodart_final_test as ft
from generalship import bodart_joint_commands as jc
from generalship import bodart_last_pages as lp
from generalship import bodart_ratings_v7 as v7
from generalship import bodart_spreads as sp
from generalship.sources import read_json

ROOT = Path(__file__).resolve().parent.parent


def battle(x, year, a, b, y=1):
    """A battle between two commanders whose nation is the first letter of their name."""
    return {'id': f'{a}-{b}-{year}', 'x': x, 'year': year, 'decade': year // 10 * 10, 'a': a, 'b': b, 'nation_a': a[0], 'nation_b': b[0], 'y': y}


OLD = [battle(0.3 * (i % 5 - 2), 1800 + i % 7, f'A{i % 3}', f'B{i % 4}', int(i % 3 > 0)) for i in range(40)]
NEW = [battle(0.4, 1803, 'A0', 'B1'), battle(0.4, 1803, 'A9', 'B8', 0), battle(-0.2, 1809, 'A1', 'C1'),
       {**battle(0.1, 1805, 'A1 & A2', 'B2', 0), 'joint_a': ['A1', 'A2']}]


class ModelTests(unittest.TestCase):
    def test_a_spread_that_is_held_stays_and_the_others_move(self):
        rng, model, start = random.Random(1), sp.Model(OLD), {**sp.START[0], 'commander': 0.01, 'campaign': 0.01}
        state = [0.0] * len(OLD), start, 8
        for _ in range(30):
            state, _ = model.sweep(state, [r['y'] for r in OLD], rng, True, ('commander', 'campaign'))
        self.assertEqual((state[1]['commander'], state[1]['campaign']), (0.01, 0.01))
        self.assertTrue(all(state[1][p] != start[p] for p in ('nation', 'period')))

    def test_no_model_can_see_who_won_a_new_battle(self):
        turned = [{**r, 'y': 1 - r['y'], 'loss_a': 1} for r in NEW]
        for m in ft.MODELS:
            self.assertEqual(*(ft.chain((m, 0), (OLD, new), (30, 10)) for new in (NEW, turned)))
        self.assertEqual(*(ft.v7_chances(OLD, sp.blind(new)) for new in (NEW, turned)))
        self.assertEqual(*(ft.shuffled_chances(3, (OLD, new, *sp.START), (12, 2)) for new in (NEW, turned)))

    def test_each_model_knows_only_the_parts_it_is_named_for(self):
        with mock.patch.object(ft, 'THIN', 5):
            draws = {m: ft.numbers(ft.chain((m, 0), (OLD, NEW), (260, 60))['draws']) for m in ('troops', 'nation', 'new')}
        first, second, third = (ft.NUMBERS + i for i in range(3))  # the first two differ only in their commanders, the third also in a nation

        def apart(m, one, other):
            return max(abs(d[one] - d[other]) for d in draws[m])

        self.assertLess(max(abs(d[first] - NEW[0]['x'] * d[0]) for d in draws['troops']), 0.15)
        self.assertLess(apart('nation', first, second), 0.15)
        self.assertGreater(apart('nation', first, third), 0.5)
        self.assertGreater(apart('new', first, second), 0.5)

    def test_v7s_chances_are_v7s_and_a_joint_command_is_the_average(self):
        chances = ft.v7_chances(OLD, NEW)
        self.assertTrue(bc.approx_equal(chances[:3], v7.chances(OLD, NEW[:3], 'tight'), 1e-9))
        alone = [ft.v7_chances(OLD, [battle(0.1, 1805, u, 'B2')])[0] for u in ('A1', 'A2')]
        self.assertAlmostEqual(math.log(chances[3] / (1 - chances[3])), sum(math.log(p / (1 - p)) for p in alone) / 2, places=9)

    def test_shuffled_names_come_from_the_same_nation_and_decade(self):
        used = []

        def only_look(rows):  # the names are all this test needs, so the calculation stops here
            used.append(rows)
            raise InterruptedError

        with mock.patch.object(sp, 'Model', only_look):
            for i in (None, 0):
                with self.assertRaises(InterruptedError):
                    ft.shuffled_chances(i, (OLD, NEW, *sp.START))
        (real, shuffled), n = used, len(OLD)
        self.assertEqual([(r['a'], r['b']) for r in real[:n]], [(r['a'], r['b']) for r in OLD])
        self.assertNotEqual([r['a'] for r in shuffled[:n]], [r['a'] for r in OLD])
        self.assertEqual(sorted(r['a'] for r in shuffled[:n]), sorted(r['a'] for r in OLD))
        self.assertEqual(real[n:], shuffled[n:])


class TestTests(unittest.TestCase):
    """The arithmetic of the test itself."""

    def test_a_gain_is_the_difference_in_log_loss(self):
        rng, n = random.Random(2), 12
        better, simpler = ([rng.uniform(0.05, 0.95) for _ in range(n)] for _ in range(2))
        results = [[rng.random() < 0.5 for _ in range(n)] for _ in range(5)]
        for use in (range(n), [1, 4, 5, 11]):
            for won, gain in zip(results, ft.gains(better, simpler, results, use)):
                lost = [-sum(math.log(p[i] if won[i] else 1 - p[i]) for i in use) for p in (better, simpler)]
                self.assertAlmostEqual(gain, lost[1] - lost[0], places=12)

    def test_a_yes_needs_a_gain_above_zero_and_larger_than_in_95_percent_of_worlds(self):
        worlds = [i / 100 for i in range(-90, 10)]  # 100 gains; the 95th is 0.04
        random.Random(3).shuffle(worlds)
        self.assertEqual(ft.needed(worlds), 0.04)
        self.assertEqual([ft.larger_than(g, worlds) for g in (0.04, 0.045)], [0.94, 0.95])
        self.assertEqual(ft.needed([g - 1 for g in worlds]), 0.0)

    def test_v8_goes_back_only_after_a_loss_that_95_percent_of_worlds_avoid(self):
        worlds = [i / 100 for i in range(-10, 90)]  # the sixth is -0.05; a gain below it is smaller than 95 of the 100
        self.assertEqual(ft.too_low(worlds), -0.05)
        self.assertEqual(sum(g > -0.055 for g in worlds), 95)
        self.assertEqual(ft.too_low([g + 1 for g in worlds]), 0.0)

    def test_worlds_follow_the_chances_and_vary_with_the_draws(self):
        odds = [[2.0, -1.0, 2.0], [-2.0, -1.0, -2.0]]
        made = ft.worlds(odds, 'test', 20000)
        for i, p in enumerate(ft.average_chances(odds)):
            self.assertAlmostEqual(sum(w[i] for w in made) / len(made), p, delta=0.015)
        self.assertAlmostEqual(sum(w[0] == w[2] for w in made) / len(made), bc.sigmoid(2) ** 2 + bc.sigmoid(-2) ** 2, delta=0.015)

    def test_the_share_of_beaten_shuffles(self):
        real, shuffled = [0.8, 0.3], [[0.7, 0.4], [0.9, 0.2], [0.5, 0.5], [0.8, 0.31]]
        self.assertEqual(ft.beaten_shuffles(real, shuffled, [[True, False], [False, True]], range(2)), [0.75, 0.25])

    def test_what_the_test_can_show(self):
        """Forty battles that the new model gives a 75% chance and the simpler ones 50%."""
        flat = ' '.join(['1'] * ft.NUMBERS)
        lines = {m: [flat + f' {z}' * 40] * 3 for m, z in (('new', math.log(3)), ('nation', 0.0), ('troops', 0.0), ('v7', 0.0))}
        rows = [{**battle(0, 1800, 'A', 'B'), 'a': v7.NAPOLEON if i < 10 else 'A'} for i in range(40)]
        predictions = {'draws': lines, 'v7': [0.5] * 40, 'shuffled': [' '.join(['0.75'] * 40)] + [' '.join(['0.5'] * 40)] * 4}
        with mock.patch.multiple(ft, WORLDS=4000, SHUFFLE_WORLDS=300):
            look = ft.outlook(predictions, rows)
        for q in ft.QUESTIONS:
            self.assertEqual([look['questions'][q][k]['battles'] for k in ('all', 'without_napoleon')], [40, 30])
            self.assertLessEqual(look['questions'][q]['all']['passes'][ft.QUESTIONS[q]], 0.05)
            self.assertGreater(look['questions'][q]['all']['passes']['new'], 0.85)
        self.assertLessEqual(look['back_to_v7']['happens']['new'], 0.05)
        self.assertGreater(look['back_to_v7']['happens']['v7'], 0.85)
        self.assertGreater(look['shuffle_check']['all']['new'], 0.9)


class PretendRunTests(unittest.TestCase):
    """The whole path from battles to report on the 69 known new battles, with invented winners and a short run."""

    @classmethod
    def setUpClass(cls):
        rng = random.Random(4)
        cls.old = read_json(ROOT / v7.COHORT)['rows'][::4]
        cls.rows = [{**r, 'y': rng.randrange(2), 'group': name} for name, own in (('joint', jc.rows(ROOT)), ('pages', lp.rows(ROOT)[0])) for r in own]
        with mock.patch.multiple(ft, SWEEPS=(24, 4), THIN=4, WORLDS=300, SHUFFLE_WORLDS=50):
            draws = {m: ft.chain((m, 0), (cls.old, cls.rows))['draws'] for m in ft.MODELS}
            cls.predictions = {'draws': draws, 'v7': ft.v7_chances(cls.old, cls.rows), 'agreement': {m: 1.01 for m in ft.MODELS},
                               'shuffled': [' '.join(f'{rng.uniform(0.2, 0.8):.4f}' for _ in cls.rows) for _ in range(9)]}
            cls.predictions['outlook'] = ft.outlook(cls.predictions, sp.blind(cls.rows))
            with mock.patch.multiple(ft, _listed=lambda root: cls.rows, old_battles=lambda root: cls.old):
                cls.run_ = {**ft._results(ROOT, cls.predictions), 'nation_names': read_json(ROOT / v7.RUN)['nation_names'], 'old_battles': len(cls.old),
                            'git_rev': 'b' * 40, 'predictions_git_rev': 'a' * 40}

    def test_the_answers_are_differences_between_the_scores(self):
        for name in ('all', 'without_napoleon'):
            s = self.run_['scores'][name]
            for q, simpler in ft.QUESTIONS.items():
                self.assertAlmostEqual(self.run_['answers'][q][name]['per_battle'],
                                       s['models'][simpler]['battle_log_loss'] - s['models']['new']['battle_log_loss'], places=9)
        self.assertEqual([self.run_['scores'][k]['battles'] for k in ('all', 'without_napoleon')], [69, 68])
        self.assertAlmostEqual(self.run_['scores']['all']['models']['equal']['battle_log_loss'], math.log(2))

    def test_groups_and_known_commanders_cover_every_battle_once(self):
        self.assertEqual({g: s['battles'] for g, s in self.run_['by_group'].items()}, {'joint': 31, 'pages': 38})
        self.assertEqual(sum(s['battles'] for s in self.run_['by_known'].values()), 69)
        for part in ('by_group', 'by_known'):
            right = [s['models']['new']['called_right'] for s in self.run_[part].values()]
            self.assertEqual(sum(right), self.run_['scores']['all']['models']['new']['called_right'])

    def test_the_report_and_table_can_be_written(self):
        report, table = ft.render_report(self.run_), list(csv.DictReader(io.StringIO(ft.render_csv(self.run_))))
        self.assertIn('## The three questions', report)
        self.assertNotRegex(report, r'\bnan\b|None[^ ]|\| None')
        self.assertIn(f"called {sum(b['chance_of_winner']['new'] > 0.5 for b in self.run_['battles'])} of the 69 new battles right", report)
        self.assertEqual(len(table), 69)
        row = next(r for r in table if r['id'] == self.rows[0]['id'])
        s = 'ab' if self.rows[0]['y'] else 'ba'
        self.assertEqual([row['winner_troops'], row['loser_troops']], [str(self.rows[0]['personnel_' + k]) for k in s])

    def test_each_outcome_has_the_wording_fixed_in_the_design(self):
        design = ' '.join((ROOT / ft.DESIGN).read_text(encoding='utf-8').split())
        for own in ft.VERDICTS.values():
            for sentence in own.values():
                self.assertIn(sentence.replace('**', ''), design)

        def said(every, bare, whole, better, v8):
            answers = {'commanders': (every, bare), 'whole': (whole, True), 'spreads': (better, True)}
            return ft.verdict({'answers': {q: {k: {'pass': p} for k, p in zip(ft.LISTS, own)} for q, own in answers.items()}, 'v8': v8})

        self.assertEqual(said(True, True, True, True, 'new'), ' '.join((ft.VERDICTS['commanders'][True, True], ft.VERDICTS['whole'][True], ft.VERDICTS['spreads']['better'])))
        self.assertEqual(said(False, True, False, False, 'v7'), ' '.join((ft.VERDICTS['commanders'][False, True], ft.VERDICTS['whole'][False], ft.VERDICTS['spreads']['worse'])))
        self.assertIn(ft.VERDICTS['spreads']['open'], said(True, False, True, False, 'new'))

    def test_the_report_calls_a_gain_lucky_only_if_all_three_are_above_what_was_expected(self):
        def said(*gains):
            return ft.expected_gains({'answers': {q: {'all': {'gain': g, 'battles': 100}} for q, g in zip(ft.QUESTIONS, gains)},
                                      'outlook': {'questions': {q: {'all': {'expected': {'new': 2.0}}} for q in ft.QUESTIONS}}})

        self.assertIn('`+0.0200`, `+0.0200` and `+0.0200` per battle.', said(1, 1, 1))
        self.assertEqual(['luck' in said(*gains) for gains in ((3, 3, 3), (3, 1, 3))], [True, False])


class OrderTests(unittest.TestCase):
    def test_the_design_states_the_settings(self):
        design = ' '.join((ROOT / ft.DESIGN).read_text(encoding='utf-8').split())
        for text in (f'averages over {ft.CHAINS * (ft.SWEEPS[0] - ft.SWEEPS[1]) // ft.THIN:,} draws from {ft.CHAINS} chains', f'95% of {ft.WORLDS:,} worlds',
                     f'shuffled {ft.SHUFFLES} times', 'at most 40'):
            self.assertIn(text, design)

    def test_only_one_old_troop_number_differs_from_v7(self):
        old, saved = ft.old_battles(ROOT), read_json(ROOT / v7.COHORT)['rows']
        self.assertEqual([r['id'] for r in old], [r['id'] for r in saved])
        used = ('year', 'a', 'b', 'nation_a', 'nation_b', 'personnel_a', 'personnel_b', 'x', 'y')
        changed = {r['place']: [k for k in used if r[k] != q[k]] for r, q in zip(old, saved) if any(r[k] != q[k] for k in used)}
        self.assertEqual([(place.split()[0], len(fields)) for place, fields in changed.items()], [('Lutternberg', 2)])
        self.assertEqual({r[f'personnel_{s}'] for r in old if r['place'].startswith('Lutternberg') and r['year'] == 1762 for s in 'ab' if (s == 'a') != bool(r['y'])}, {13000})

    def test_the_reserve_has_40_land_battles_and_none_is_in_the_old_list(self):
        reserved = ft.reserved_land_battles(ROOT)
        self.assertEqual(len(reserved), 40)
        self.assertFalse(reserved & {r['id'] for r in ft.old_battles(ROOT)})

    def test_predictions_and_the_run_are_made_once(self):
        with tempfile.TemporaryDirectory() as folder:
            for path, step in ((ft.PREDICTIONS, ft.predict), (ft.RUN, ft.run_experiment)):
                target = Path(folder) / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text('{}')
                with self.assertRaisesRegex(ValueError, 'preserve'):
                    step(folder)


class ListTests(unittest.TestCase):
    """The reserved battles as read from their pages, and the list they go into."""

    @classmethod
    def setUpClass(cls):
        cls.rows = {r['id']: r for r in read_json(ROOT / ft.BATTLES)['rows']}
        cls.readings = {e['id']: e for e in read_json(ROOT / ft.READINGS)['entries']}

    def test_every_group_has_its_battles_and_two_reserved_ones_print_no_troops(self):
        self.assertEqual(Counter(r['group'] for r in self.rows.values()),
                         {'joint': 31, 'pages': 38, 'liberation 1814': 28, 'peninsula 1814': 2, 'hundred-days-1815 1815': 8})
        missing = set(self.readings) - set(self.rows)
        self.assertEqual({self.readings[i]['place'] for i in missing}, {'Namur', 'Belfort'})
        self.assertTrue(all(self.readings[i][s + '_personnel'] is None for i in missing for s in v7.RESULTS))

    def test_the_readings_agree_with_the_older_transcription(self):
        frame = {e['id']: e for e in read_json(ROOT / 'data/napoleonic/frame-v1.json')['entries']}

        def letters(text):
            return re.sub(r'[^a-zäöüßéèâç]', '', (text or '').lower())

        def numbers(text):
            return [int(re.sub(r'\D', '', n)) for n in re.findall(r'\d{1,3}(?:[. ]\d{3})+|\d+', text or '')]

        for i, e in self.readings.items():
            older = frame[i]
            self.assertFalse(older['indecisive_printed'] or older['no_combat_printed'], i)
            self.assertEqual((letters(e['type']), letters(e['place'].split(' (')[0]), numbers(e['date'])),
                             (letters(older['type_printed']), letters(older['place']), numbers(older['date_printed'])), i)
            for side in v7.RESULTS:
                self.assertEqual(letters(e[side])[:5], letters(older[side + '_text'])[:5], i)
                printed, troops = numbers(older[side + '_strength_printed']), e[side + '_personnel']
                if i == 'B485d':  # Gilly: only the numbers that fought are printed, which the transcription leaves out
                    self.assertEqual((printed, troops), ([], e[side + '_engaged']))
                else:
                    self.assertTrue(troops in printed or troops is None and not printed or troops == sum(e[side + '_personnel_parts'] or ()), i)
                if (i, side) in (('B469d', 'winner'), ('B487a', 'winner')):  # the transcription misses one or both of two commanders
                    self.assertEqual(e['joint_command_side'], side)
                else:
                    self.assertEqual(letters(e[side + '_commander']), letters(older[side + '_commander_text']), i)

    def test_the_winner_of_every_reserved_battle_is_the_one_read(self):
        for i, r in self.rows.items():
            if i in self.readings:
                side = 'a' if r['y'] else 'b'
                self.assertEqual((r[f'{side}_raw'], r[f'personnel_{side}']), tuple(self.readings[i]['winner' + k] for k in ('_commander', '_personnel')))

    def test_the_two_men_kept_apart_have_one_battle_each(self):
        everyone = Counter(u for r in (*ft.old_battles(ROOT), *self.rows.values()) for s in v7.SIDES for u in sp.team(r, s))
        self.assertEqual([everyone[u] for u in ('Leslie (Marston Moor)', 'Fairfax (Marston Moor)', 'Leslie, schott. Gen.', 'Fairfax, engl. Gen.')], [1, 1, 1, 1])
        with self.assertRaisesRegex(ValueError, 'no longer matches'), mock.patch.object(ft, 'keep_apart', lambda row, apart: apart.clear() or row):
            ft._listed(ROOT)


class PublishedRunTests(unittest.TestCase):
    """The published result, recounted without the code that produced it."""

    @classmethod
    def setUpClass(cls):
        cls.run_ = read_json(ROOT / ft.RUN)
        cls.table = list(csv.DictReader(io.StringIO((ROOT / ft.CSV_OUT).read_text(encoding='utf-8'))))

    def test_the_log_loss_follows_from_the_table(self):
        self.assertEqual(len(self.table), 107)
        for name, rows in (('all', self.table), ('without_napoleon', [r for r in self.table if 'Napoleon' not in (r['winner'], r['loser'])])):
            saved = self.run_['scores'][name]
            self.assertEqual(len(rows), saved['battles'])
            for m in ft.MODELS:
                chances = [float(r[f'chance_of_winner_{m}']) for r in rows]
                self.assertAlmostEqual(-sum(map(math.log, chances)) / len(rows), saved['models'][m]['battle_log_loss'], places=3)
                self.assertEqual(sum(p > 0.5 for p in chances), saved['models'][m]['called_right'])

    def test_the_winners_in_the_table_are_those_of_the_page_readings(self):
        read = {}
        for path, key in ((ft.READINGS, 'entries'), (lp.READINGS, 'entries')):
            read.update({e['id']: e for e in read_json(ROOT / path)[key]})
        checked = [r for r in self.table if r['id'] in read]
        self.assertEqual(len(checked), 76)
        for r in checked:
            self.assertEqual([r['winner_troops'], r['loser_troops']], [str(read[r['id']][s + '_personnel']) for s in v7.RESULTS], r['id'])

    def test_every_question_was_answered_with_yes_and_v8_uses_the_new_model(self):
        self.assertTrue(all(x['pass'] and x['larger_than'] > 0.998 for own in self.run_['answers'].values() for x in own.values()))
        self.assertEqual(self.run_['v8'], 'new')
        self.assertIn('part of each is probably luck', (ROOT / ft.REPORT).read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()
