"""The forward test: every battle is predicted from earlier years only, and what the report says about it."""

import contextlib
import csv
import io
import json
import math
import random
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest import mock

from test_bodart_ratings_v8 import battle

from generalship import bodart_common as bc
from generalship import bodart_final_test as ft
from generalship import bodart_forward_test as fw
from generalship import bodart_ratings_v7 as v7
from generalship import bodart_ratings_v8 as v8
from generalship import bodart_spreads as sp
from generalship import bodart_wins_above_average as waa
from generalship.sources import digest, read_json

ROOT = Path(__file__).resolve().parents[1]


class Secret:
    """A winner that must not be looked at."""

    def __getattribute__(self, name):
        raise AssertionError('a hidden winner was read')

    __sub__ = __bool__ = __eq__ = __float__ = __int__ = lambda *_: (_ for _ in ()).throw(AssertionError('a hidden winner was read'))


def small_list():
    """Four years. A wins his first four battles and D loses his; both fight again in 1703, A on side b."""
    rows = [battle(n, year, *people) for n, (year, *people) in enumerate([
        (1700, 'A', 'D'), (1700, 'A', 'E'), (1701, 'A', 'D'), (1701, 'B', 'D'), (1702, 'A', 'F'), (1702, 'B', 'D'), (1703, 'G', 'A'), (1703, 'D', 'H'), (1703, ['A', 'B'], 'D')])]
    return sp.blind(rows), [1, 1, 1, 1, 1, 1, 0, 0, 1]


class PassTests(unittest.TestCase):
    def test_years_are_taken_in_order_and_whole(self):
        rows = fw.in_time([battle(3, 1702, 'A', 'B'), battle(2, 1700, 'A', 'B'), battle(1, 1701, 'A', 'B'), battle(4, 1700, 'A', 'B')])
        self.assertEqual([r['year'] for r in rows], [1700, 1700, 1701, 1702])
        self.assertEqual(fw.calendar(rows), [(0, 2), (2, 3), (3, 4)])
        self.assertEqual(fw.calendar([]), [])

    def test_years_with_many_battles_get_more_steps(self):
        self.assertEqual(fw.steps_for(0, 4), fw.EFFORT)
        self.assertEqual(fw.steps_for(300, 400), round(fw.EFFORT / 2))
        self.assertEqual(fw.steps_for(994, 995), fw.LEAST)

    def test_a_chance_is_the_average_over_the_normal_distribution(self):
        self.assertAlmostEqual(fw.chance(0.7, 0.0), bc.sigmoid(0.7))
        self.assertAlmostEqual(fw.chance(0.0, 4.0), 0.5)
        self.assertAlmostEqual(fw.chance(1.0, 9.0) + fw.chance(-1.0, 9.0), 1.0)
        step = 0.01
        for mean, variance in ((1.0, 2.0), (-2.0, 9.0), (3.0, 25.0)):
            points = [mean + math.sqrt(variance) * k * step for k in range(-900, 901)]
            exact = math.fsum(bc.sigmoid(z) * math.exp(-(z - mean) ** 2 / (2 * variance)) for z in points) * step / math.sqrt(2 * math.pi)
            self.assertAlmostEqual(fw.chance(mean, variance), exact, places=4)

    def test_what_stays_open_in_a_sum_is_the_variance_of_its_draws(self):
        rows, won = small_list()
        model, rng = sp.Model(rows), random.Random(4)
        level = model.level([0.2] * len(rows), won, sp.START[0], 8)
        turn, own = {i: n for n, (i, *_) in enumerate(model.steps)}, model.battles[6][0]
        draws = [sum(size * x[i] for i, size in own) for x in (model.ratings(level, rng) for _ in range(20000))]
        mean = sum(draws) / len(draws)
        self.assertAlmostEqual(sum((x - mean) ** 2 for x in draws) / len(draws) / fw.looseness(model, turn, level, own), 1, delta=0.03)
        middle = model.ratings(level, fw.Mean)
        self.assertAlmostEqual(mean, sum(size * middle[i] for i, size in own), delta=0.05)

    def test_no_winner_of_the_same_or_a_later_year_is_read(self):
        rows, won = small_list()
        for held in ft.MODELS.values():
            first, compared = fw.go_forward(rows, won, held, random.Random(1), years=3)
            hidden = won[:4] + [Secret()] * 5
            self.assertEqual(fw.go_forward(rows, hidden, held, random.Random(1), years=3), (first, compared))
            self.assertEqual(len(first), 6)
            # Nor does it matter what the list holds after these years, or how the third year ended.
            self.assertEqual(fw.go_forward(rows[:6], won[:4] + [0, 0], held, random.Random(1)), (first, compared))

    def test_earlier_winners_do_count(self):
        rows, won = small_list()
        other = [1 - y for y in won]
        one, two = (fw.go_forward(rows, w, {}, random.Random(1))[0] for w in (won, other))
        self.assertEqual(one[:2], two[:2])
        self.assertGreater(one[4], two[4] + 0.1)  # A had won three times or lost three times

    def test_the_chances_are_those_of_v8s_own_sampler(self):
        # With the spreads held fixed both ways are precise. Estimating them adds noise in so short a list: 0.735 +- 0.001 and 0.738 +- 0.004 in a long comparison.
        rows, won = small_list()
        told, model = won[:6] + [None] * 3, sp.Model(rows)
        for held, passes, near in (({'nation': 1.0, 'period': 0.5, 'commander': 1.2, 'campaign': 0.4}, 3, 0.015), (ft.MODELS['new'], 8, 0.06)):
            state, sums, steps, rng = ([0.0] * 9, {**sp.START[0], **held}, sp.START[1]), [0.0] * 3, 12000, random.Random(2)
            for n in range(steps + 500):
                state, _ = model.sweep(state, told, rng, len(held) < 4, held)
                if n >= 500:
                    sums = [x + bc.sigmoid(z) for x, z in zip(sums, state[0][6:])]
            own = list(zip(*(fw.go_forward(rows, won, held, random.Random(k))[0] for k in range(passes))))[6:]
            for plain, chances in zip(sums, own):
                self.assertAlmostEqual(plain / steps, sum(chances) / passes, delta=near)

    def test_only_commanders_with_three_battles_in_earlier_years_are_rated(self):
        rows, won = small_list()
        self.assertEqual(fw.rated(rows, 4, 6), [(4, 'a', 'A'), (5, 'b', 'D')])
        self.assertEqual(fw.rated(rows, 2, 4), [])
        compared = fw.go_forward(rows, won, {}, random.Random(3))[1]
        self.assertEqual([(i, u) for i, u, *_ in compared], [(4, 'A'), (5, 'D'), (6, 'A'), (7, 'D'), (8, 'A'), (8, 'D')])
        for i, u, own, average in compared:
            self.assertEqual(own > average, u == 'A', (i, u))  # one always won, the other always lost, whichever side they are on
        self.assertEqual(fw.go_forward(rows, won, ft.MODELS['nation'], random.Random(3))[1], [])

    def test_the_chance_with_a_commander_is_that_of_his_side(self):
        rows, won = small_list()
        chances, compared = fw.go_forward(rows, won, {}, random.Random(3))
        for i, u, own, _ in compared:
            self.assertAlmostEqual(own, chances[i] if u in sp.team(rows[i], 'a') else 1 - chances[i])

    def test_an_average_man_takes_over_the_rating_only(self):
        # Where commanders do not differ in what lasts, an average one changes nothing, however much single years differ.
        rows, won = small_list()
        for lasting, least, most in ((1e-6, 0.0, 1e-5), (1.0, 0.02, 1.0)):
            held = {'nation': 1.0, 'period': 0.5, 'commander': 1.0, 'campaign': 0.8} | {'commander': lasting}
            with mock.patch.dict(ft.MODELS, {'new': held}):
                compared = fw.one_pass('test', 'new', rows, won)[1]
            sizes = {(i, u): abs(own - average) for i, u, own, average in compared}
            self.assertTrue(all(least <= x <= most for x in sizes.values()), sizes)
        self.assertLess(sizes[8, 'A'], sizes[6, 'A'])  # half of a shared command counts for less than a whole one


class ShuffleTests(unittest.TestCase):
    rows = [battle(1, 1700, 'A', 'P'), battle(2, 1701, ['B', 'C'], 'Q'), battle(3, 1709, 'D', 'R'), battle(4, 1710, 'E', 'S')]

    def test_sides_are_dealt_out_within_nation_and_decade_and_joint_commands_stay_together(self):
        seen = Counter()
        for seed in range(60):
            out = fw.shuffled(self.rows, seed)
            self.assertEqual([{k: r[k] for k in ('id', 'year', 'x', 'y', 'nation_a', 'nation_b')} for r in out], [{k: r[k] for k in ('id', 'year', 'x', 'y', 'nation_a', 'nation_b')} for r in self.rows])
            own = [tuple(sp.team(r, s)) for r in out for s in 'ab']
            self.assertEqual(sorted(own), sorted(tuple(sp.team(r, s)) for r in self.rows for s in 'ab'))
            seen[tuple(sp.team(out[3], 'a'))] += 1
            seen[tuple(sp.team(out[0], 'a'))] += 1
        self.assertEqual(seen['E',], 60)  # the only side of its nation in that decade
        self.assertTrue(all(seen[who] > 5 for who in (('A',), ('B', 'C'), ('D',))))


class EvaluationTests(unittest.TestCase):
    """Seven battles: Napoleon (the name v7 uses) wins in 1800 and 1801, A meets him twice, and B and C fight each other in 1801 and 1802."""

    rows = [battle(1, 1800, v7.NAPOLEON, 'A'), battle(2, 1800, 'P', 'Q', 0), battle(3, 1801, ['R', v7.NAPOLEON], 'S'), battle(4, 1801, 'B', 'C', 0), battle(5, 1801, 'T', 'A'),
            battle(6, 1802, 'B', 'C', 0), battle(7, 1802, 'V', 'W')]

    def test_only_earlier_years_make_a_commander_known(self):
        self.assertEqual(fw.earlier_battles(self.rows), [[0, 0], [0, 0], [1, 0], [0, 0], [0, 1], [1, 1], [0, 0]])
        self.assertEqual(fw.uses(self.rows), {'rated': [], 'rated_without_napoleon': [], 'all': list(range(7)), 'all_without_napoleon': [1, 3, 4, 5, 6]})
        with mock.patch.object(fw, 'KNOWN', 1):
            self.assertEqual((fw.uses(self.rows)['rated'], fw.uses(self.rows)['rated_without_napoleon']), ([2, 4, 5], [4, 5]))

    def test_the_battles_that_decide_are_those_with_a_rated_commander(self):
        rows, _ = small_list()
        self.assertEqual(fw.uses(rows)['rated'], sorted({i for first, last in fw.calendar(rows) for i, *_ in fw.rated(rows, first, last)}))

    def test_the_log_score_counts_the_chance_of_the_winner(self):
        chances = [0.8, 0.8, 0.5, 0.1, 0.9, 0.25, 0.6]
        self.assertAlmostEqual(fw.total(self.rows, chances, [0, 1, 3]), math.log(0.8) + math.log(0.2) + math.log(0.9))
        self.assertEqual(fw.total(self.rows, chances, []), 0)

    def test_the_mark_is_the_largest_gain_without_real_commanders_and_never_below_zero(self):
        def world(gain, shuffled=None, ratio=1.0):
            own = {'held_up': {'ratio': ratio, 'interval_95': [0.5, 1.5]}}
            return own | {name: {'gain': gain + n, 'high': -0.01, **({} if shuffled is None else {'shuffled': shuffled + n})} for n, name in enumerate(fw.USES)}
        ahead = fw.outlook({'like_v8': [world(2.0, 1.0), world(-1.5, -1.0, ratio=3.0), world(5.0, 0.0)], 'no_names': [world(-3.0), world(-0.5), world(-7.0)]})
        self.assertEqual([ahead[name]['mark'] for name in fw.USES], [0.0, 0.5, 1.5, 2.5])
        self.assertEqual(ahead['rated'], {'mark': 0.0, 'empty': [-7.0, -3.0, -0.5], 'real': [-1.5, 2.0, 5.0], 'above': 2, 'steady': 3, 'shuffled': [-1.0, 0.0, 1.0], 'worse': 2})
        self.assertEqual((ahead['worlds'], ahead['ratio']), ({'like_v8': 3, 'no_names': 3}, [1.0, 1.0, 3.0]))
        self.assertEqual((ahead['holds'], ahead['false_promises']), ({'as_promised': 2, 'unsure': 1}, 3))  # the second world does not pass, and all three intervals exclude zero

    def test_names_are_shuffled_only_where_they_matter(self):
        tasks = fw.world_tasks()
        self.assertEqual(Counter((world.split('/')[0], kind) for world, kind in tasks),
                         {(world, kind): 20 for world, kind in (('like_v8', 'new'), ('like_v8', 'nation'), ('like_v8', 'shuffled'), ('no_names', 'new'), ('no_names', 'nation'))})
        self.assertEqual(len(set(tasks)), len(tasks))

    def answer(self, new, nation, shuffled, mark=0.0):
        """What the rule says if every pass gives each battle one and the same chance."""
        def each(chances):
            return [[p if r['y'] else 1 - p for r in self.rows] for p in chances]
        passes = {'new': each(new), 'nation': each(nation), 'shuffled': each(shuffled), 'troops': each([0.5])}
        return fw.answer(self.rows, passes, {k: own[0] for k, own in passes.items()}, [2, 4, 5], mark)

    def test_names_pass_if_they_gain_more_than_chance_and_more_than_every_shuffled_list(self):
        own = self.answer([0.8, 0.9], [0.6, 0.7], [0.7, 0.75])
        self.assertAlmostEqual(own['gain'], 3 * (math.log(0.8) + math.log(0.9) - math.log(0.6) - math.log(0.7)) / 2)
        self.assertAlmostEqual(own['shuffled'][1], 3 * (math.log(0.75) - (math.log(0.6) + math.log(0.7)) / 2))
        self.assertEqual((own['battles'], own['conditions'], own['pass']), (3, {'chance': True, 'names': True}, True))
        self.assertEqual(self.answer([0.8, 0.9], [0.6, 0.7], [0.7, 0.75], mark=1.0)['conditions'], {'chance': False, 'names': True})
        self.assertEqual(self.answer([0.8, 0.9], [0.6, 0.7], [0.7, 0.86])['conditions'], {'chance': True, 'names': False})
        self.assertFalse(self.answer([0.6, 0.6], [0.7, 0.7], [0.5])['pass'])  # better than shuffled names, but worse than no names

    def test_the_error_is_what_more_passes_could_change(self):
        own = self.answer([0.8, 0.9], [0.6, 0.7], [0.7])
        spread = [3 * abs(math.log(a) - math.log(b)) / 2 for a, b in ((0.8, 0.9), (0.6, 0.7))]  # the standard error of a mean of two is half their distance
        self.assertAlmostEqual(own['error'], math.hypot(*spread))

    def test_a_gain_has_its_place_among_the_worlds_in_which_v8_is_right(self):
        gains = [float(k) for k in range(20)]
        for gain, more, size in ((-0.1, 20, 'smallest'), (0.5, 19, 'small'), (1.5, 18, 'small'), (2.5, 17, 'expected'), (16.5, 3, 'expected'), (17.5, 2, 'large'), (19.5, 0, 'large')):
            own = fw.size_of(gain, gains)
            self.assertEqual(own, {'more': more, 'lists': 20, 'size': size})
            self.assertIn('all 20 lists' if size == 'smallest' else f'{more} of 20 lists', fw.SIZE[size].format(**own))

    def test_promises_count_only_if_the_names_pass(self):
        for interval, sentence in (([0.2, 1.4], 'as_promised'), ([0.2, 0.9], 'less'), ([1.1, 2.0], 'more'), ([-0.1, 1.5], 'unsure')):
            self.assertEqual(fw.promise({'rated': {'pass': True}}, {'interval_95': interval}), sentence)
            self.assertEqual(fw.promise({'rated': {'pass': False}}, {'interval_95': interval}), 'unsure')

    def test_favourites_are_counted_on_either_side(self):
        table = fw.calibration(self.rows, [0.85, 0.15, 0.55, 0.45, 0.2, 0.999, 1.0])
        self.assertEqual([(e['from'], e['battles'], e['won']) for e in table], [(0.5, 2, 2), (0.8, 3, 2), (0.9, 2, 1)])
        self.assertAlmostEqual(table[1]['expected'], 0.85 + 0.85 + 0.8)

    def test_a_commanders_battles_add_up(self):
        his = fw.by_commander(self.rows, [['T3', v7.NAPOLEON, 0.8, 0.6], ['T5', 'A', 0.3, 0.4], ['T1', v7.NAPOLEON, 0.7, 0.5]])
        self.assertEqual([(e['unit'], e['battles'], e['won']) for e in his], [(v7.NAPOLEON, 2, 2), ('A', 1, 0)])
        self.assertAlmostEqual(his[0]['expected'], 1.5)
        self.assertAlmostEqual(his[0]['average'], 1.1)

    def test_the_first_sentence_follows_from_the_sets_that_pass(self):
        for passed, sentence in (((1, 1, 1, 1), 'rated'), ((1, 1, 0, 0), 'rated'), ((1, 0, 1, 1), 'napoleon'), ((0, 1, 1, 0), 'indirect'), ((0, 1, 0, 1), 'none'), ((0, 0, 0, 0), 'none')):
            self.assertEqual(fw.verdict({'answers': {name: {'pass': bool(x)} for name, x in zip(fw.USES, passed)}}), fw.VERDICTS[sentence])


class ReportTests(unittest.TestCase):
    """A whole report from made-up winners and chances on the real battle list."""

    @classmethod
    def setUpClass(cls):
        rng = random.Random(11)
        cls.rows = [{**r, 'y': int(rng.random() < bc.sigmoid(1.5 * r['x']))} for r in fw.in_time(read_json(ROOT / v8.COHORT)['rows'])]
        cls.old = read_json(ROOT / v8.RUN)
        use = fw.uses(cls.rows)

        def chances(weight, noise):
            return [bc.sigmoid(weight * r['x'] + noise * rng.gauss(0, 1)) for r in cls.rows]

        def world(kind):
            gain = {name: rng.gauss(6 if kind == 'like_v8' else -1, 1) for name in fw.USES}
            return {name: {'gain': g, 'change': 0.0, 'low': -0.1, 'high': rng.choice((-0.01, 0.01)), **({'shuffled': g - 1} if kind == 'like_v8' else {})} for name, g in gain.items()} | {
                'held_up': {'ratio': 1.1, 'interval_95': [0.4, 1.8]}}
        worlds = {kind: [world(kind) for _ in range(count)] for kind, count in fw.WORLDS.items()}
        passes = {'new': [chances(1.5, 0.1) for _ in range(3)], 'nation': [chances(0.7, 0.3) for _ in range(3)], 'troops': [chances(1.0, 0.0)], 'shuffled': [chances(1.0, 0.6) for _ in range(19)]}
        compared = [[cls.rows[i]['id'], u, 0.6, 0.5] for first, last in fw.calendar(cls.rows) for i, _, u in fw.rated(cls.rows, first, last)]
        raw = {'passes': {kind: [fw._line(p) for p in own] for kind, own in passes.items()}, 'compared': compared}
        with mock.patch.object(fw, '_bindings', lambda root: {}):
            cls.run_ = fw.assemble(ROOT, 'abc', cls.rows, cls.old, {'worlds': worlds, 'outlook': fw.outlook(worlds)}, raw)
        cls.worlds = worlds
        cls.use, cls.report, cls.table = use, fw.render_report(cls.run_ | {'closer_look': fw.closer_look(cls.rows, cls.run_)}), list(csv.DictReader(fw.render_csv(cls.run_).splitlines()))

    def test_every_battle_is_in_the_table_with_the_chance_of_its_winner(self):
        self.assertEqual([b['id'] for b in self.table], [r['id'] for r in self.rows])
        gain = sum(math.log(float(b['chance_of_winner_new']) / float(b['chance_of_winner_nation'])) for b in self.table)
        self.assertAlmostEqual(-gain / len(self.rows), self.run_['answers']['all']['change']['change'], places=3)
        for b, r in zip(self.table, self.rows):
            if len(sp.team(r, 'a')) == 1 and len(sp.team(r, 'b')) == 1:
                names = {self.run_['names'][r['a']], self.run_['names'][r['b']]}
                self.assertEqual({b['winner'], b['loser']}, names)
                self.assertEqual(b['winner'], self.run_['names'][r['a' if r['y'] else 'b']])
                self.assertEqual(int(b['winner_troops']), r['personnel_' + ('a' if r['y'] else 'b')])
        self.assertEqual(sum(max(int(b['winner_earlier_battles']), int(b['loser_earlier_battles'])) >= 3 for b in self.table), 299)

    def test_the_opening_follows_from_the_numbers(self):
        verdict, numbers, promise = self.report.split('\n\n')[1:4]
        more = sum(w['rated']['gain'] > self.run_['answers']['rated']['gain'] for w in self.worlds['like_v8'])
        self.assertEqual(self.run_['size']['more'], more)
        self.assertEqual(verdict, f"{fw.verdict(self.run_)} {fw.SIZE[self.run_['size']['size']].format(more=more, lists=20)}")
        own = [self.rows[i] for i in self.use['rated']]
        named = sum((p > 0.5) == bool(r['y']) for p, r in ((sum(c) / 3, self.rows[i]) for i, c in enumerate(zip(*map(fw._numbers, self.run_['passes']['new'])))) if r in own)
        self.assertIn(f'In 299 of 995 battles at least one commander was rated: he had 3 or more battles in earlier years. There the model named {named} winners with commander names', numbers)
        self.assertIn(fw.HOLDS[fw.promise(self.run_['answers'], self.run_['held_up']['all'])], promise)
        self.assertIn(f"add up to {self.run_['held_up']['all']['promised']:.0f} wins, and they came to {self.run_['held_up']['all']['came']:.0f}.", promise)

    def test_v8s_own_tests_are_shown_for_the_same_battles(self):
        rows = {r['id']: r for r in self.rows}
        for scheme, published in ((k, self.old['changes_in_loss']['commanders'][k]['battle']) for k in v8.SCHEMES):
            real = [{**r, 'y': y['y']} for y in read_json(ROOT / v8.COHORT)['rows'] for r in [rows[y['id']]]]
            again = fw.earlier_tests(ROOT, fw.in_time(real), self.old)[scheme]
            for k in ('change', 'low', 'high'):
                self.assertAlmostEqual(again['all'][k], published[k])  # with the real winners these are v8's published numbers
        self.assertEqual(self.report.count("## Compared with v8's own tests"), 1)

    def test_groups_cover_every_battle_once(self):
        for groups in ('by_known', 'by_period'):
            self.assertEqual(sum(g['scores']['battles'] for g in self.run_[groups].values()), 995)
        self.assertEqual([g['scores']['battles'] for g in self.run_['by_known'].values()], [299, 249, 447])
        self.assertEqual(sum(e['battles'] for e in self.run_['calibration']['new']), 995)
        self.assertEqual(sum(e['battles'] for e in self.run_['commanders']), 389)

    def test_the_run_holds_no_number_that_json_cannot_keep(self):
        again = json.loads(json.dumps(self.run_))
        self.assertEqual(fw.render_report(again | {'closer_look': fw.closer_look(self.rows, again)}), self.report)

    def test_the_closer_look_adds_up(self):
        look, answers = fw.closer_look(self.rows, self.run_), self.run_['answers']
        self.assertEqual(sum(p['battles'] for p in look['periods'].values()), 299)
        self.assertAlmostEqual(sum(p['gain'] for p in look['periods'].values()), answers['rated']['gain'])
        self.assertAlmostEqual(look['with_napoleon']['gain'] + answers['rated_without_napoleon']['gain'], answers['rated']['gain'])
        self.assertEqual(look['with_napoleon']['battles'], 299 - 245)
        self.assertEqual(look['before_1789']['battles'], sum(look['periods'][name]['battles'] for name in ('1619–1700', '1701–1788')))
        wellington = next(u for u, name in self.run_['names'].items() if name == 'Wellington')
        chosen = [i for i in self.use['rated_without_napoleon'] if wellington not in v8.everyone(self.rows[i])]
        own = fw.answer(self.rows, {k: [fw._numbers(x) for x in p] for k, p in self.run_['passes'].items()}, {k: fw._numbers(self.run_['passes'][k][0]) for k in ('new', 'nation')}, chosen, 0.0)
        self.assertAlmostEqual(look['one_more_left_out'][wellington]['gain'], own['gain'])
        self.assertEqual(look['one_more_left_out'][wellington]['beaten'], sum(x < own['gain'] for x in own['shuffled']))
        below = [entry for entry in self.run_['compared'] if entry[2] <= entry[3]]
        self.assertEqual((look['below']['cases'], look['below']['of']), (len(below), 389))


class DesignTests(unittest.TestCase):
    """The design says what the code does."""

    @classmethod
    def setUpClass(cls):
        cls.design, cls.simulation = (ROOT / fw.DESIGN).read_text(encoding='utf-8'), read_json(ROOT / fw.SIMULATION)

    def test_the_fixed_sentences_are_the_same(self):
        for sentence in (*fw.VERDICTS.values(), *(text.format(more='n', lists=20) for text in fw.SIZE.values()), *fw.HOLDS.values()):
            self.assertIn(f"| {sentence.replace('**', '')} |", self.design)
        self.assertEqual(fw.EDGE, 2)

    def test_the_marks_and_the_trial_are_those_of_the_simulation(self):
        self.assertEqual(self.simulation['settings'], fw._settings())
        self.assertEqual({kind: len(own) for kind, own in self.simulation['worlds'].items()}, fw.WORLDS)
        for name, label in fw.SET_NAMES.items():
            mark = max(0.0, *(w[name]['gain'] for w in self.simulation['worlds']['no_names']))
            self.assertEqual(self.simulation['outlook'][name]['mark'], mark)
            self.assertIn(f'| {label} | {mark:+.2f} |', self.design)
        ahead = self.simulation['outlook']
        self.assertIn('\n'.join(fw.trial_lines({'outlook': ahead})), self.design)
        self.assertIn(f"in {ahead['false_promises']} of the 20 worlds in which commanders do not matter it would have spoken for the ratings.", self.design)

    def test_the_numbers_of_battles_are_right(self):
        rows = fw.in_time(read_json(ROOT / v8.COHORT)['rows'])
        use, earlier = fw.uses(rows), [max(own) for own in fw.earlier_battles(rows)]
        others = set(use['all_without_napoleon'])
        for label, own in (('| **With a rated commander:** at least 3 of his battles lie in earlier years |', use['rated']),
                           ('| Only commanders with one or two earlier battles |', [i for i, n in enumerate(earlier) if 0 < n < 3]),
                           ('| Nobody known yet |', [i for i, n in enumerate(earlier) if not n]), ('| All |', use['all'])):
            self.assertIn(f'{label} {len(own)} | {len(others.intersection(own))} |', self.design)
        self.assertIn(f'For each of the {len(fw.calendar(rows))} years with a battle, from {rows[0]["year"]} to {rows[-1]["year"]},', self.design)
        self.assertAlmostEqual(sum(1790 <= rows[i]['year'] <= 1819 for i in use['rated']) / len(use['rated']), 2 / 3, delta=0.02)


SHORT = {'WARM_UP': 2, 'SETTLE': 1, 'LEAST': 1, 'EFFORT': 2, 'WORLDS': {'like_v8': 2, 'no_names': 2}, 'PASSES': {'new': 2, 'nation': 2, 'troops': 1, 'shuffled': 2}, 'FIRST_YEARS': 6}


def serial(fn, items, shared=None):
    return [fn(x, shared) for x in items]


class WholeFlowTests(unittest.TestCase):
    """The trial, the single run and the check, with very short passes over the battles of 1619–1664."""

    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.root, in_time = Path(folder.name), fw.in_time
        for path in (v8.COHORT, v8.RUN):
            (cls.root / path).parent.mkdir(parents=True, exist_ok=True)
            (cls.root / path).symlink_to(ROOT / path)
        for path in (fw.DESIGN, fw.SIMULATION):
            (cls.root / path).parent.mkdir(parents=True, exist_ok=True)
        (cls.root / fw.DESIGN).write_text('design', encoding='utf-8')
        cls.patches = {**SHORT, 'pmap': serial, 'in_time': lambda rows: in_time(rows)[:80]}
        cls.git = {'status': '', 'rev-parse': 'abc'}
        with mock.patch.multiple(fw, **cls.patches), mock.patch('subprocess.check_output', lambda command, **_: cls.git[command[1]]), contextlib.redirect_stdout(io.StringIO()):
            fw.main(['--root', folder.name, '--prepare'])
            fw.main(['--root', folder.name, '--run'])

    def check(self):
        with mock.patch.multiple(fw, **self.patches):
            fw.verify(self.root)

    def changed(self, path, change):
        """The file with a change, until the end of the test."""
        whole = (self.root / path).read_text(encoding='utf-8')
        self.addCleanup((self.root / path).write_text, whole, encoding='utf-8')
        (self.root / path).write_text(change(whole), encoding='utf-8')

    def changed_run(self, change):
        def edit(text):
            run = json.loads(text)
            change(run)
            return json.dumps(run)
        self.changed(fw.RUN, edit)

    def test_the_check_accepts_the_files_as_they_were_written(self):
        self.check()

    def test_an_invented_world_never_sees_a_real_winner(self):
        rows, _ = fw._shared(self.root)
        self.assertEqual(len(rows), 995)
        self.assertFalse(any('y' in r for r in rows))

    def test_a_changed_chance_is_noticed(self):
        def first_year(run):
            chances = run['passes']['nation'][0].split()
            run['passes']['nation'][0] = ' '.join(['0.123456', *chances[1:]])
        self.changed_run(first_year)
        with self.assertRaisesRegex(ValueError, 'summaries differ'):
            self.check()

    def test_changed_chances_are_noticed_even_if_every_summary_follows(self):
        def first_year(run):
            chances = run['passes']['nation'][0].split()
            run['passes']['nation'][0] = ' '.join(['0.123456', *chances[1:]])

        def last_pass(run):
            chances = run['passes']['new'][-1].split()
            run['passes']['new'][-1] = ' '.join(['0.123456', *chances[1:]])

        def first_comparison(run):
            run['compared'][0][3] = 0.123456
        for change, message in ((first_year, 'the first years of a pass: nation'), (last_pass, 'the first years of a pass: new'), (first_comparison, 'the first comparisons with average commanders')):
            def follow(run, change=change):
                change(run)
                with mock.patch.multiple(fw, **self.patches):
                    rows, old, simulation = fw._inputs(self.root)
                    run.update(fw.assemble(self.root, 'abc', rows, old, simulation, {k: run[k] for k in ('passes', 'compared')}))
            with self.subTest(message):
                self.changed_run(follow)
                with self.assertRaisesRegex(ValueError, message):
                    self.check()
                self.doCleanups()

    def test_changed_files_are_noticed(self):
        for path, message in ((fw.DESIGN, 'input binding mismatch'), (fw.REPORT, 'report differs'), (fw.CSV_OUT, 'table differs')):
            with self.subTest(path):
                self.changed(path, lambda text: text + ' ')
                with self.assertRaisesRegex(ValueError, message):
                    self.check()
                self.doCleanups()

    def test_the_marks_follow_from_the_invented_worlds(self):
        def easier(text):
            simulation = json.loads(text)
            simulation['outlook']['rated']['mark'] = 0.0
            simulation['worlds']['no_names'][0]['rated']['gain'] = 9.0
            return json.dumps(simulation)
        self.changed(fw.SIMULATION, easier)
        self.changed_run(lambda run: run['input_sha256'].update({fw.SIMULATION: digest(self.root / fw.SIMULATION)}))
        with self.assertRaisesRegex(ValueError, 'what the invented worlds add up to'):
            self.check()

    def test_the_run_cannot_be_repeated_or_prepared_again(self):
        for action in (fw.run_experiment, fw.prepare_before_run):
            with self.assertRaisesRegex(ValueError, 'the single run'):
                action(self.root)

    def test_the_run_needs_a_clean_commit(self):
        (self.root / fw.RUN).rename(self.root / 'kept.json')
        self.addCleanup((self.root / 'kept.json').rename, self.root / fw.RUN)
        with mock.patch('subprocess.check_output', lambda *_, **__: ' M file'), self.assertRaisesRegex(ValueError, 'commit the design'):
            fw.run_experiment(self.root)


class PublishedRunTests(unittest.TestCase):
    """The single run on the real winners, recomputed here without the module's own evaluation."""

    @classmethod
    def setUpClass(cls):
        cls.run_file, cls.simulation = read_json(ROOT / fw.RUN), read_json(ROOT / fw.SIMULATION)
        cls.rows, cls.report = fw.in_time(read_json(ROOT / v8.COHORT)['rows']), (ROOT / fw.REPORT).read_text(encoding='utf-8')
        cls.use = fw.uses(cls.rows)
        cls.passes = {kind: [[float(x) for x in line.split()] for line in own] for kind, own in cls.run_file['passes'].items()}

    def scores(self, kind, use):
        """The log score of every pass of this kind."""
        return [math.fsum(math.log(p[i] if self.rows[i]['y'] else 1 - p[i]) for i in use) for p in self.passes[kind]]

    def test_every_pass_of_the_design_gave_every_battle_a_chance(self):
        self.assertEqual({kind: len(own) for kind, own in self.passes.items()}, {'new': 10, 'nation': 10, 'troops': 2, 'shuffled': 19})
        for own in self.passes.values():
            for chances in own:
                self.assertEqual(len(chances), 995)
                self.assertTrue(all(0 < p < 1 for p in chances))
                self.assertEqual(chances[0], 0.5)  # nothing was known before the first battle

    def test_the_answer_follows_from_the_saved_chances_by_the_rule_of_the_design(self):
        passed = {}
        for name in fw.USES:
            new, simple, shuffled = (self.scores(kind, self.use[name]) for kind in ('new', 'nation', 'shuffled'))
            without = sum(simple) / 10
            gain, own = sum(new) / 10 - without, self.run_file['answers'][name]
            mark = max(0.0, *(w[name]['gain'] for w in self.simulation['worlds']['no_names']))
            passed[name] = gain > mark and all(gain > x - without for x in shuffled)
            self.assertAlmostEqual(own['gain'], gain)
            self.assertEqual((own['mark'], own['pass']), (mark, passed[name]))
        first = 'rated' if passed['rated'] and passed['rated_without_napoleon'] else 'napoleon' if passed['rated'] else 'indirect' if passed['all'] else 'none'
        more = sum(w['rated']['gain'] > self.run_file['answers']['rated']['gain'] for w in self.simulation['worlds']['like_v8'])
        size = 'smallest' if more == 20 else 'small' if more >= 18 else 'large' if more <= 2 else 'expected'
        self.assertEqual(self.report.split('\n\n')[1], f'{fw.VERDICTS[first]} {fw.SIZE[size].format(more=more, lists=20)}')

    def test_what_the_ratings_promised_and_what_came(self):
        rows, promised, came = {r['id']: r for r in self.rows}, 0.0, 0.0
        for i, u, own, average in self.run_file['compared']:
            result = (rows[i]['y'] == 1) == (u in sp.team(rows[i], 'a'))
            way = 1 if own > average else -1
            promised += way * (own - average)
            came += way * (result - average)
        check = self.run_file['held_up']['all']
        self.assertAlmostEqual(check['promised'], promised)
        self.assertAlmostEqual(check['came'], came)
        self.assertEqual({i for i, *_ in self.run_file['compared']}, {self.rows[i]['id'] for i in self.use['rated']})
        self.assertIn(f'add up to {promised:.0f} wins, and they came to {came:.0f}.', self.report.split('\n\n')[3])

    def test_what_other_reports_say_about_this_test(self):
        self.assertTrue(all(own['pass'] and own['change']['high'] < 0 for own in self.run_file['answers'].values()))  # 'names help clearly'
        ratings, wins = ((ROOT / path).read_text(encoding='utf-8') for path in (v8.REPORT, waa.REPORT))
        self.assertIn(v8.LATER_TEST.replace('A test without this hint', f'[A test without this hint]({v8.LATER_TEST_AT})'), ratings.split('\n\n')[2])
        for report in (ratings, wins):
            self.assertIn(f'A [later test]({v8.LATER_TEST_AT}) predicts every battle from earlier years only, so it has no such hint', report)
        self.assertEqual(v8.LATER_TEST_AT, Path(fw.REPORT).name)

    def test_the_numbers_in_the_overview(self):
        readme, scores, check = (ROOT / 'docs/research-overview.md').read_text(encoding='utf-8'), self.run_file['scores'], self.run_file['held_up']['all']
        own = readme[readme.index('(`bodart-forward-test-v1`)'):readme.index('(`bodart-wins-above-average-v1`)')]
        for name in ('rated', 'rated_without_napoleon'):
            with_names, without = (scores[name]['models'][m]['battle_log_loss'] for m in ('new', 'nation'))
            self.assertIn(f'`{with_names:.4f}` instead of `{without:.4f}`', ' '.join(own.split()))
        self.assertIn(f"promised {check['promised']:.1f} wins above average, and {check['came']:.1f} came", ' '.join(own.split()))
        row = next(line for line in readme.splitlines() if line.startswith('| **Forward in time `v1`**'))
        for name in ('rated', 'all'):
            for m in ('new', 'nation', 'troops'):
                self.assertIn(f"`{scores[name]['models'][m]['battle_log_loss']:.4f}`", row)

    def test_what_the_closer_look_says(self):
        look, names = fw.complete(ROOT, self.run_file)['closer_look'], self.run_file['names']
        early, late, below = look['before_1789'], look['periods']['1789–1815'], look['below']
        self.assertLess(early['gain'], 0.1 * self.run_file['answers']['rated']['gain'])  # nearly the whole gain comes later
        self.assertLess(early['beaten'], 19)
        self.assertEqual(late['beaten'], 19)
        for name in ('Turenne', 'Eugene of Savoy', 'Frederick the Great'):  # named as commanders for whom the question stays open
            unit = next(u for u, own in names.items() if own == name)
            own = [r['year'] for r in self.rows for i, u, *_ in self.run_file['compared'] if i == r['id'] and u == unit]
            self.assertTrue(len(own) >= 8 and max(own) < 1789, name)
        self.assertTrue(all(p['beaten'] == 19 for p in look['one_more_left_out'].values()))
        self.assertEqual(len(look['one_more_left_out']), 87)
        self.assertGreater(look['with_napoleon']['gain'], 0.5 * self.run_file['answers']['rated']['gain'])
        self.assertLess(below['cases'], 0.2 * below['of'])
        self.assertLess((below['average'] - below['expected']) / below['cases'], 0.05)  # mostly by little
        self.assertGreater(below['won'], below['average'])
        self.assertLess(below['won'] - below['expected'], 2 * below['luck'])
        self.assertIn("\n### Why men below average did better than promised\n", (ROOT / waa.REPORT).read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()
