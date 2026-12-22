"""Unit tests for generalship.bodart_ratings_v6."""

import copy
import csv
import io
import math
import random
import unittest
from pathlib import Path

from generalship import bodart_common as bc
from generalship import bodart_ratings_v3 as v3
from generalship import bodart_ratings_v6 as v6
from generalship.sources import read_json

ROOT = Path(__file__).resolve().parent.parent


def side(unit, personnel=1000, loss=None, nation='red'):
    return {'unit': unit, 'raw': unit.title(), 'personnel': personnel, 'loss': loss, 'loss_type': None, 'nation': nation}


def coin_flips(rows, seed=1):
    """The same battles with invented winners, so that a test never fits recorded outcomes."""
    rng, out = random.Random(seed), []
    for r in rows:
        y = int(rng.random() < 0.5)
        graded = None if r['m_loss'] is None else 0.5 * (2 * y - 1) + 0.5 * max(-1.0, min(1.0, r['m_loss'] / 0.25))
        out.append({**r, 'y': y, 'g_comp': graded})
    return out


class BattleListTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cohort = read_json(ROOT / v6.COHORT)
        cls.people, cls.fixes, cls.nations = (read_json(ROOT / p) for p in (v6.IDENTITIES, v6.CORRECTIONS, v6.NATIONS))
        cls.rows = {r['id']: r for r in cls.cohort['rows']}

    def sides(self, row_id):
        r = self.rows[row_id]
        winner, loser = v6.SIDES if r['y'] else v6.SIDES[::-1]
        return [(r[s], r['nation_' + s]) for s in (winner, loser)]

    def test_saved_list_is_current_and_matches_the_design(self):
        self.assertTrue(bc.cohort_matches(v6.prepare(ROOT), self.cohort, approx=True))
        design = ' '.join((ROOT / v6.DESIGN).read_text(encoding='utf-8').split())
        s, c = self.cohort['summary'], self.cohort['changes']
        for text in (
                f"{s['battles']} battles", f"{s['force_checked']} have troop numbers checked", f"{s['commanders']} commanders",
                f"{s['ranked_commanders']} have at least {v6.MIN_BATTLES} battles", f"{s['networks']} networks",
                f"{s['nations']} nations", f"{s['battles_with_both_losses']} have losses for both sides",
                f"{s['without_napoleon']} battles without Napoleon", f"{c['louis_xiv_added']} new battles",
                f"replace {c['louis_xiv_replaced']}", f"{c['commanders_joined']} commanders", f"{c['labels_joined']} labels",
                f"{c['nation_sides_set_by_hand']} sides", f"{c['tested_nation_sides_changed']} sides"):
            self.assertIn(text, design)
        for fix in self.fixes['years']:
            self.assertIn(f"| {fix['v5_year']} | {fix['year']} |", design)

    def test_corrections_reach_the_list(self):
        self.assertEqual({f['id']: self.rows[f['id']]['year'] for f in self.fixes['years']},
                         {'BL499-015': 1832, 'BL513-001': 1853, 'BL532-002': 1863, 'BL539-019': 1864, 'BL541-001': 1865})
        self.assertNotIn('BL520-002', self.rows)  # Melegnano, a joint command by Bodart's errata
        self.assertEqual(self.sides('BL240-002'), [('hz ferdinand v braunschweig', 'britain'), ('chevalier du muy', 'france')])
        self.assertAlmostEqual(self.rows['BL240-002']['m_loss'], 1300 / 19000 - 3700 / 17000)

    def test_people_are_joined_and_split_as_recorded(self):
        labels = {r[s] for r in self.rows.values() for s in v6.SIDES}
        for group in self.people['joined']:
            self.assertEqual(labels & set(group['members']), {group['unit']})
        fermor = {i for i, r in self.rows.items() if r['a'].startswith('gf fermor') or r['b'].startswith('gf fermor')}
        self.assertEqual(fermor, {'BL227-003', 'BL245-022'})
        self.assertNotIn('gf fermor', (self.rows['BL245-022']['a'], self.rows['BL245-022']['b']))
        self.assertNotIn('hz karl v lothringen', labels)

    def test_sides_set_by_hand_reach_the_list(self):
        for s in self.nations['sides']:
            winner, loser = self.sides(s['id'])
            self.assertEqual((winner if s['side'] == 'winner' else loser)[1], s['nation'], s['id'])

    def test_rows_are_alphabetical_and_keep_their_winner(self):
        parents = {r['id']: r for path in (v6.v5.COHORT, v6.lx.COHORT) for r in read_json(ROOT / path)['rows']}
        for i, r in self.rows.items():
            self.assertLess(r['a'], r['b'])
            self.assertAlmostEqual(r['x'], math.log(r['personnel_a'] / r['personnel_b']))
            if i in parents:
                old, won = parents[i], 'ab'[1 - r['y']]
                self.assertEqual(r[won + '_raw'], old['ab'[1 - old['y']] + '_raw'], i)

    def test_a_page_outside_the_index_entry_stops_the_build(self):
        people = copy.deepcopy(self.people)
        people['joined'][0]['index_pages'] = [1]
        with self.assertRaisesRegex(ValueError, 'index pages'):
            v6.check_identities(people, self.cohort['rows'])

    def test_citations_must_name_the_right_source(self):
        registry = {'scan-7': {'sha256': 'aa', 'path': 'data/raw/x/p007.jpg'}}
        good = {'source_id': 'scan-7', 'source_sha256': 'aa', 'printed_page': 7, 'read_from': 'scan'}
        self.assertEqual(v6.check_citations(registry, {'rows': [good, {'citation': good}]}), 2)
        for bad in ({**good, 'source_sha256': 'bb'}, {**good, 'printed_page': 8}):
            with self.assertRaises(ValueError):
                v6.check_citations(registry, [bad])


class LeftOutTests(unittest.TestCase):
    def test_the_list_matches_the_ledger_that_rejected_the_battles_and_the_report_counts_it(self):
        left = read_json(ROOT / v6.LEFT_OUT)
        groups = {g['reason']: {b['id'] for b in g['battles']} for g in left['groups']}
        joint = {b['id'] for b in left['joint_commands']['battles']}
        listed = {r['id'] for r in read_json(ROOT / v6.COHORT)['rows']} | set(read_json(ROOT / v6.v1.RESERVATION)['reserved_final'])
        why = {e['id']: {r.split(':')[-1] for r in e['reasons']} for e in read_json(ROOT / v3.COHORT)['ledger'] if e['id'] not in listed}

        def only(reason):
            return {i for i, reasons in why.items() if reasons == {reason}}

        self.assertEqual(groups['label_rule'] | joint, only('joint_or_complex_command_label'))
        self.assertFalse(groups['label_rule'] & joint)
        self.assertEqual(groups['two_men_one_label'], only('command_label_span_over_60_years'))
        self.assertEqual(groups['year_not_read'], only('unknown_year'))
        report = (ROOT / v6.REPORT).read_text(encoding='utf-8')
        self.assertIn(f'{sum(map(len, groups.values()))} battles are missing', report)
        self.assertIn(f"left out {len(groups['label_rule'])} battles", report)


class RowTests(unittest.TestCase):
    def test_build_row_keeps_the_winner_whatever_the_alphabet_says(self):
        first = v6.build_row('B1a', side('adam', 2000, 100), side('zoe', 1000, 200), year=1701)
        second = v6.build_row('B1b', side('zoe', 1000, 200), side('adam', 2000, 100), year=1701)
        self.assertEqual((first['a'], first['y'], second['a'], second['y']), ('adam', 1, 'adam', 0))
        self.assertAlmostEqual(first['m_loss'], 0.2 - 0.05)
        self.assertAlmostEqual(first['g_comp'], 0.5 + 0.5 * 0.6)
        self.assertAlmostEqual(second['g_comp'], -0.5 + 0.5 * 0.6)
        self.assertEqual(first['decade'], 1700)

    def test_missing_losses_stay_missing(self):
        row = v6.build_row('B1a', side('adam', 2000, 100), side('zoe'), year=1701)
        self.assertEqual((row['loss_a'], row['loss_b'], row['m_loss'], row['g_comp']), (100, None, None, None))

    def test_page_numbers(self):
        self.assertEqual([v6.page_of(i) for i in ('B273d', 'BL059-032')], [273, 59])


class EstimateTests(unittest.TestCase):
    def test_intervals_match_a_dense_inverse(self):
        rng, rows = random.Random(4), []
        for i in range(40):
            a, b = rng.choice('pqr'), rng.choice('uvw')
            rows.append({'id': f'X{i}', 'a': a, 'b': b, 'nation_a': 'red' if a != 'r' else 'blue', 'nation_b': 'blue',
                         'x': rng.gauss(0, 0.5), 'y': int(rng.random() < 0.6), 'year': 1700, 'decade': 1700})
        fit = bc.fit_regularized_logistic(rows, **v6.RATING)
        names = ['x', 'red', 'blue', *'pqruvw']
        matrix = [[(i == j) * (v6.FORCE_SD ** -2 if i == 0 else 1.0 if i < 3 else 4.0) for j in range(9)] for i in range(9)]
        for r in rows:
            p, z = bc.predict_regularized_logistic(fit, r), [0.0] * 9
            z[0] = r['x']
            for s, sign in (('a', 1), ('b', -1)):
                z[names.index(r['nation_' + s])] += sign
                z[names.index(r[s])] += sign
            for i in range(9):
                for j in range(9):
                    matrix[i][j] += p * (1 - p) * z[i] * z[j]
        widths = v6.half_widths(rows, fit, list('pqruvw'))
        for u, width in widths.items():
            self.assertAlmostEqual(width, v6.v1.Z95 * math.sqrt(solve(matrix, names.index(u))), places=8)

    def test_v5_predictions_are_compared_on_the_same_side(self):
        rows = [{'id': 'B1a', 'y': 1, 'decade': 1700}, {'id': 'B2a', 'y': 0, 'decade': 1710}, {'id': 'B3a', 'y': 1, 'decade': 1720}]
        old = [{'id': 'B1a', 'y': 0, 'commander': 0.2}, {'id': 'B2a', 'y': 0, 'commander': 0.3}]  # v5 had B1a the other way round
        got = v6.against_v5(rows, [0.6, 0.5, 0.9], old)
        self.assertEqual(got['change']['battles'], 2)
        self.assertAlmostEqual(got['v5']['battle_log_loss'], -(math.log(0.8) + math.log(0.7)) / 2)
        self.assertAlmostEqual(got['v6']['battle_log_loss'], -(math.log(0.6) + math.log(0.5)) / 2)

    def test_standing_follows_the_fixed_rule(self):
        for year, decade, expected in ((True, False, 'other_years_only'), (True, True, 'unsettled_across_decades'),
                                       (False, True, 'unsupported'), (False, False, 'unsupported')):
            tests = {'year': {'result': {'pass': year}}, 'decade': {'result': {'pass': decade}}}
            self.assertEqual(v6.standing(tests), expected)


def solve(matrix, i):
    """Diagonal element i of the inverse, by Gauss-Jordan elimination."""
    n = len(matrix)
    work = [row[:] + [float(k == i)] for k, row in enumerate(matrix)]
    for c in range(n):
        pivot = max(range(c, n), key=lambda k: abs(work[k][c]))
        work[c], work[pivot] = work[pivot], work[c]
        for k in range(n):
            if k != c:
                f = work[k][c] / work[c][c]
                work[k] = [x - f * y for x, y in zip(work[k], work[c])]
    return work[i][n] / work[i][i]


class PipelineTests(unittest.TestCase):
    """The whole analysis and both printed files, on a slice of the battle list with invented winners."""

    @classmethod
    def setUpClass(cls):
        cohort = read_json(ROOT / v6.COHORT)
        rows = coin_flips([r for r in cohort['rows'] if 1794 <= r['year'] <= 1802])
        cls.rows, winner = rows, {r['id']: r['y'] for r in rows}
        old = read_json(ROOT / v6.v5.RUN)
        old = {**old, 'predictions': [{**p, 'y': winner[p['id']]} for p in old['predictions'] if p['id'] in winner]}
        tests = v6.shuffle_tests(rows, 5)
        cls.run_data = {
            'git_rev': '0' * 40, 'changes': cohort['changes'], 'summary': v6.summary_of(rows),
            'nation_names': read_json(ROOT / v6.NATIONS)['names'], 'standing': v6.standing(tests),
            **v6.analyse(rows, read_json(ROOT / v6.IDENTITIES), old), 'shuffle_tests': tests,
        }

    def test_shuffles_keep_everything_but_the_names(self):
        t = self.run_data['shuffle_tests']['year']
        self.assertEqual(len(t['shuffled']), 5)
        self.assertEqual(t['battles'], len(v6.without_napoleon(self.rows)))
        self.assertAlmostEqual(t['real'], self.held_out_change('year'), places=7)

    def held_out_change(self, scheme):
        rows = v6.without_napoleon(self.rows)
        nation, both = (v6.rb.loss(rows, v6.rb.held_out(rows, scheme, m)) for m in ('nation', 'tight'))
        return both - nation

    def test_ranks_run_from_one_within_each_network(self):
        s = self.run_data['summary']
        ranked = [e for e in self.run_data['estimates'] if e['rank'] is not None]
        self.assertEqual(len(ranked), s['ranked_commanders'])
        self.assertTrue(all(e['battles'] >= v6.MIN_BATTLES and e['interval_95'] for e in ranked))
        order = v6.ranking(self.run_data)
        self.assertEqual([e['rank'] for e in order], sorted(e['rank'] for e in order))
        self.assertEqual(order[0]['rank'], 1)
        self.assertEqual([e['theta'] for e in order], sorted((e['theta'] for e in order), reverse=True))

    def test_report_opens_with_the_limits(self):
        run = copy.deepcopy(self.run_data)
        for standing, words in (('other_years_only', 'not shown to hold across decades'), ('unsupported', 'not supported')):
            for change, warned in ((0.01, True), (-0.01, False)):
                run['standing'], run['against_v5']['change']['battle']['change'] = standing, change
                opening = v6.render_report(run).split('\n\n')[1]
                self.assertIn(words, opening)
                self.assertEqual('less well than v5' in opening, warned)

    def test_table_has_one_line_per_ranked_commander(self):
        table = list(csv.DictReader(io.StringIO(v6.render_csv(self.run_data))))
        self.assertEqual(len(table), self.run_data['summary']['ranked_commanders'])
        self.assertTrue(all(row['commander'] and row['nations'] and row['rank_without_nation'] for row in table))


if __name__ == '__main__':
    unittest.main()
