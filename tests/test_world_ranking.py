"""The ranking of all generals (generalship/world_ranking.py): the model on made-up battles, then the saved list."""

import csv
import functools
import math
import operator
import random
import re
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from generalship import world_ranking as wr
from generalship import world_site as ws
from generalship.sources import digest, read_json

ROOT = Path(__file__).resolve().parents[1]
QUICK = {'chains': 2, 'sweeps': 160, 'drop': 40, 'workers': 1}


def battle(n, a, b, result, sizes=(None, None), year=1700, kind='land', nations=('', ''), guessed=False):
    return wr.Battle(f'W{n:05}', f'Battle {n}', year, kind, wr.Side(nations[0], tuple(a.split('+')), sizes[0], guessed=guessed), wr.Side(nations[1], tuple(b.split('+')), sizes[1], guessed=guessed), 'men', result, 'wikipedia', f'Battle {n}')


class Sizes(unittest.TestCase):
    def test_a_weight_of_two_means_four_wins_in_five_with_twice_the_men(self):
        self.assertEqual((wr.twice(2), wr.twice(0)), (0.8, 0.5))

    def test_the_ratio_of_the_armies_counts_for_either_side(self):
        self.assertEqual(wr.larger(battle(1, 'A', 'B', 'a', (20000, 10000))), ('land', math.log(2)))
        self.assertEqual(wr.larger(battle(1, 'A', 'B', 'a', (10000, 20000))), ('land', -math.log(2)))
        self.assertEqual(wr.larger(battle(1, 'A', 'B', 'a', (90000, 300))), wr.larger(battle(1, 'A', 'B', 'a', (3000, 300))))

    def test_unknown_sizes_and_those_before_1500_do_not_count(self):
        self.assertIsNone(wr.larger(battle(1, 'A', 'B', 'a', (90000, None))))
        self.assertIsNone(wr.larger(battle(1, 'A', 'B', 'a', (50000, 86000), year=-216)))

    def test_our_own_estimates_have_a_weight_of_their_own(self):
        self.assertEqual(wr.larger(battle(1, 'A', 'B', 'a', (2000, 1000), guessed=True)), ('estimated', math.log(2)))
        self.assertEqual(wr.sized(battle(1, 'A', 'B', 'a', (2000, 1000), guessed=True).a, 'men'), 'about 2,000')

    def test_a_large_battle_counts_up_to_twice_as_much_as_one_in_the_middle_of_its_own_time(self):
        old, new = ([battle(n, 'A', 'B', 'a', (size * n, size * n), year=year) for n in range(1, 102)] for size, year in ((100, -200), (1000, 1810)))
        worth = wr.importance(old + new)
        self.assertEqual(worth[:101], worth[101:])
        self.assertAlmostEqual(worth[50], 1)
        self.assertLess(worth[0], .02)
        self.assertGreater(worth[100], 1.98)
        self.assertEqual(wr.importance([battle(n, 'A', 'B', 'a', (500, 500)) for n in range(3)]), [1, 1, 1])

    def test_ships_are_compared_with_ships(self):
        fleet = battle(1, 'A', 'B', 'a', (30, 30), kind='sea')._replace(unit='ships')
        self.assertEqual(wr.importance([fleet, battle(2, 'A', 'B', 'a', (9000, 9000))]), [1, 1])

    def test_sieges_ships_and_the_lexicon_have_weights_of_their_own(self):
        self.assertEqual([wr.larger(battle(1, 'A', 'B', 'a', (2, 1), kind=k))[0] for k in ('land', 'siege', 'sea')], ['land', 'siege', 'sea'])
        self.assertEqual(wr.larger(battle(1, 'A', 'B', 'a', (2, 1))._replace(source='both'))[0], 'lexicon')


class Besiegers(unittest.TestCase):
    @staticmethod
    def siege(besieger, sizes=(None, None), kind='siege', result='a', n=1):
        return battle(n, f'A{n % 9}', f'B{n % 7}', result, sizes, kind=kind)._replace(besieger=besieger)

    def test_the_besieger_counts_for_the_side_that_besieged_and_only_in_sieges(self):
        self.assertEqual([wr.attack(self.siege(x)) for x in ('a', 'b', '')], [('besieger, sizes unknown', 1.0), ('besieger, sizes unknown', -1.0), None])
        self.assertEqual(wr.attack(self.siege('a', (2, 1))), ('besieger, sizes known', 1.0))
        self.assertIsNone(wr.attack(self.siege('a', kind='land')))

    def test_a_besieger_who_wins_as_often_as_all_others_gains_nothing(self):
        rng, fights = random.Random(3), []
        for n in range(600):  # the besieger wins 3 times in 4, whoever it is
            side, wins = rng.choice('ab'), rng.random() < 0.75
            fights.append(self.siege(side, result=side if wins else 'ab'.replace(side, ''), n=n))
        found = wr.estimate(fights, **QUICK)
        self.assertAlmostEqual(wr.favour(found['weights']['besieger, sizes unknown']), 0.75, delta=0.06)
        self.assertLess(max(abs(r['score']) for r in found['people'].values()), 6)
        test = wr.hidden_battles(fights, sweeps=60, drop=20, workers=1)['sieges']
        self.assertEqual(test['battles'], 600)
        self.assertLess(test['with_names']['log_loss'], test['without_besieger']['log_loss'])

    def test_the_score_is_the_sum_of_the_scores_for_each_kind_of_battle(self):
        fights = [battle(n, 'A', f'B{n % 5}', 'a' if n % 3 else 'b', kind=wr.KINDS[n % 3]) for n in range(60)]
        found = wr.estimate(fights, chains=2, sweeps=40, drop=10, workers=1)['people']
        self.assertEqual(set(found['A']['by_kind']), set(wr.KINDS))
        for r in found.values():
            self.assertAlmostEqual(sum(r['by_kind'].values()), r['score'], delta=0.0021)


class Estimate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = random.Random(1)
        cls.battles = []
        for n in range(400):  # an army twice as large wins 4 times in 5; Star does better than that, Lucky always has the larger army
            leader = ('Star', 'Lucky', *(f'G{n % 7}',) * 6)[n % 8]
            size = 40000 if leader == 'Lucky' else rng.choice((10000, 20000, 40000))
            chance = 1 / (1 + math.exp(-2 * math.log(size / 20000) - (2.5 if leader == 'Star' else 0)))
            cls.battles.append(battle(n, leader, f'H{n % 11}', 'a' if rng.random() < chance else 'b', (size, 20000)))
        cls.battles.append(battle(91, 'Once', 'H1', 'a', (20000, 20000)))
        cls.found = wr.estimate(cls.battles, asked=['Asked'], **QUICK)

    def test_winning_against_the_odds_counts_and_winning_with_more_men_does_not(self):
        people = self.found['people']
        self.assertEqual(max(people, key=lambda p: people[p]['score']), 'Star')
        self.assertGreater(people['Star']['score'], 5)
        self.assertLess(abs(people['Lucky']['score']), 5)
        self.assertAlmostEqual(self.found['weights']['land'], 2, delta=0.6)

    def test_what_an_average_general_would_have_won_lies_between_none_and_all(self):
        for name, r in self.found['people'].items():
            self.assertTrue(all(0 < x < 1 for x in r['expected'].values()), name)
            self.assertLessEqual(r['low'], r['high'])
        lucky = self.found['people']['Lucky']['expected'].values()
        self.assertGreater(sum(lucky) / len(lucky), 0.7)

    def test_a_place_needs_three_battles_unless_the_owner_asked(self):
        self.assertEqual((set(self.found['others']), 'Once' in self.found['people']), ({'Once'}, False))
        self.assertIn('Once', wr.estimate(self.battles, asked=['Once'], chains=1, sweeps=20, drop=5, workers=1)['people'])

    def test_the_same_seed_gives_the_same_result(self):
        self.assertEqual(wr.estimate(self.battles, asked=['Asked'], **QUICK), self.found)

    def test_allies_share_the_credit(self):
        shared = wr.Model([battle(1, 'A+B', 'C', 'a')])
        self.assertEqual(sorted(v for _, v in shared.rows[0]), [-1.0, 0.5, 0.5])

    def test_names_help_to_predict_hidden_battles_only_if_somebody_stands_out(self):
        found = wr.hidden_battles(self.battles, sweeps=100, drop=20, workers=1)['all']
        self.assertEqual(found['battles'], 401)
        self.assertLess(found['with_names']['log_loss'], found['without_names']['log_loss'])
        self.assertEqual(sorted(n for part in wr.split(self.battles) for n in part), list(range(401)))

    def test_nobody_known_counts_as_a_new_person_every_time_and_gets_no_place(self):
        found = wr.estimate([battle(n, 'A', wr.UNKNOWN + str(n), 'a') for n in range(4)], chains=1, sweeps=20, drop=5, workers=1)
        self.assertEqual((set(found['people']), found['others']), ({'A'}, {}))


class Armies(unittest.TestCase):
    """The army of a general is judged by how it did under others."""

    @staticmethod
    def wars(others_win):
        """King leads every battle of Alone and wins them all. Chief does the same for Shared, which others lead too."""
        rng, fights = random.Random(4), []
        for n in range(16):
            fights.append(battle(n, 'King', f'E{n}', 'a', nations=('Alone', '')))
            fights.append(battle(100 + n, 'Chief', f'F{n}', 'a', nations=('Shared', '')))
        fights += [battle(200 + n, f'O{n % 12}', f'H{n}', 'a' if rng.random() < others_win else 'b', nations=('Shared', '')) for n in range(60)]
        return wr.estimate(fights, chains=2, sweeps=400, drop=60, workers=1)['people']

    def test_nobody_loses_credit_to_an_army_that_only_won_under_them(self):
        found = self.wars(.9)
        average = {p: sum(found[p]['expected'].values()) / 16 for p in ('King', 'Chief')}
        self.assertAlmostEqual(average['King'], .5, delta=.12)
        self.assertGreater(average['Chief'], average['King'] + .15)
        self.assertGreater(found['King']['score'], found['Chief']['score'] + 2)

    def test_winning_with_an_army_that_others_lost_with_counts_for_more(self):
        self.assertGreater(self.wars(.2)['Chief']['score'], self.wars(.9)['Chief']['score'] + 2)

    def test_what_heirs_do_with_an_army_later_says_nothing_about_its_founder(self):
        def founder(when, others):  # what an average general would have won with this army, which others led to that many wins in 20
            fights = [battle(n, 'Founder', f'E{n}', 'a', year=1700, nations=('Realm', '')) for n in range(12)]
            fights += [battle(100 + n, f'O{n % 30}', f'H{n}', 'a' if n % 20 < others else 'b', year=when, nations=('Realm', '')) for n in range(60)]
            return sum(wr.estimate(fights, chains=2, sweeps=600, drop=60, workers=1)['people']['Founder']['expected'].values()) / 12
        for wins in (2, 18):
            self.assertAlmostEqual(founder(1705, wins), .5, delta=.1)  # later
        self.assertGreater(founder(1700, 18), founder(1700, 2) + .4)  # at the same time
        self.assertGreater(founder(1690, 18), founder(1690, 2) + .03)  # before, in another quarter century

    def test_the_two_sides_of_a_civil_war_have_no_army_to_judge(self):
        model = wr.Model([battle(1, 'A', 'B', 'a', nations=('Rome', 'Rome')), battle(2, 'A', 'C', 'a', nations=('Rome', 'Gaul'))])
        led = {model.names[i]: [side and side[2] for *_, side in own] for i, own in model.led.items()}
        self.assertEqual(led, {'A': [None, 1.0], 'B': [None], 'C': [-1.0]})


class Words(unittest.TestCase):
    def test_numbers_years_and_names(self):
        self.assertEqual([wr.number(x, 'men') for x in (None, 850, 12345, 236000)], ['', '850', '12,300', '236,000'])
        self.assertEqual(wr.number(27, 'ships'), '27 ships')
        self.assertEqual([wr.signed(x) for x in (0.04, -0.04, 33.51, -2.26)], ['0.0', '0.0', '+33.5', '−2.3'])
        self.assertEqual([wr.slug(x) for x in ('Đặng Dung', 'Bolesław III Wrymouth', "Jean d'Arc")], ['dang-dung', 'boleslaw-iii-wrymouth', 'jean-d-arc'])
        self.assertEqual((wr.plain_name('~Ali Pasha (1773)'), wr.battle_name(battle(1, 'A', 'B', 'a')._replace(name='Battle of Nola (214 BC)'))), ('Ali Pasha', 'Battle of Nola'))

    def test_a_nation_goes_by_the_name_of_its_time(self):
        self.assertEqual([wr.country(*x) for x in (('Britain', 1415), ('Britain', 1707), ('Germany', 1757), ('Germany', 1914), ('France', 1415), ('Roman Republic (x)', -216), ('', 1500))],
                         ['England', 'Britain', 'Prussia', 'Germany', 'France', 'Roman Republic', ''])

    def test_a_general_belongs_to_the_age_of_most_of_the_battles(self):
        self.assertEqual([wr.age_of(y) for y in ([-218, -216, -202], [1499, 1503, 1509], [1793, 1812, 1815], [1938, 1944])], ['ancient', 'gunpowder', 'napoleonic', 'world-wars'])


class Sentences(unittest.TestCase):
    """What the page of a general says about the score."""

    @staticmethod
    def say(won, lost, expected, score, low, high, drawn=0, worth=1.0):
        return ws.WorldPages.verdict(None, SimpleNamespace(battles=won + lost + drawn, won=won, lost=lost, drawn=drawn, expected=expected, score=score, low=low, high=high, worth=worth, more=worth * (won + drawn / 2 - expected)))

    def test_one_or_two_battles_say_little(self):
        self.assertRegex(self.say(1, 0, .5, .1, -.3, .5), 'would have won this battle about half the time. One battle says little')
        self.assertRegex(self.say(0, 2, .3, -.1, -.6, .4), 'most likely have lost both battles too. Two battles say little')

    def test_luck_is_named_and_no_range_is_given(self):
        clear, open_, bad, plain = self.say(70, 11, 42, 26.3, 19.8, 32.7, 3), self.say(8, 1, 5, 1.2, -.4, 2.8), self.say(6, 4, 7.6, -.7, -2.6, 1.2, 2), self.say(20, 10, 15, .01, -3, 3)
        self.assertIn('After taking off a share for luck the score is +26.3.', clear)
        self.assertIn('After taking off a share for luck, which is larger with so few battles, the score is +1.2.', open_)
        self.assertIn('After taking off a share for bad luck the score is −0.7.', bad)
        for text in (clear, open_, bad, plain):
            self.assertNotRegex(text, 'anywhere|true value|unlikely')
        self.assertIn('That is more than were won here.', bad)
        self.assertIn('the record is worth more than it looks: the score is +2.4.', self.say(17, 14, 17.9, 2.4, -1, 5, 5))
        self.assertIn('That makes this record an average one.', plain)

    def test_large_and_small_battles_are_explained(self):
        self.assertIn('Most of them were large for their time or ended in a crushing victory for one side, so they count for more.', self.say(20, 5, 14, 7, 2, 12, worth=1.6))
        self.assertIn('Most of them were small for their time or barely won, so they count for less.', self.say(20, 5, 14, 2, .2, 4, worth=.5))
        self.assertNotIn('for their time', self.say(20, 5, 14, 4, 1, 7))

    def test_the_range_of_places_is_worked_out_from_the_draws(self):
        self.assertEqual(wr.likely_places([[3, 1, 9, 2], [1, 3, 9, 2]], [0, 1, 3]), {0: [1, 3], 1: [1, 3], 3: [2, 2]})

    def test_a_record_that_looks_better_than_the_score_is_explained(self):
        self.assertIn('Judging by all the other battles of the time, the score is still slightly below average.', self.say(5, 3, 4.6, -.2, -1.5, 1.1))


@unittest.skipUnless((ROOT / wr.RESULT).is_file(), 'no saved result yet')
class SavedList(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.world, cls.saved, cls.about = wr.load(ROOT), read_json(ROOT / wr.RESULT), read_json(ROOT / wr.PEOPLE)

    def test_the_result_belongs_to_the_saved_battles_and_settings(self):
        self.assertEqual((self.saved['battles_sha256'], self.saved['settings']), (digest(ROOT / wr.BATTLES), wr.settings()))

    def test_places_follow_the_scores_and_every_battle_of_a_general_is_listed(self):
        scores = [g.score for g in self.world.generals]
        self.assertEqual(scores, sorted(scores, reverse=True))
        self.assertEqual([g.place for g in self.world.generals], list(range(1, len(scores) + 1)))
        self.assertEqual(len({g.slug for g in self.world.generals}), len(scores))
        for g in self.world.generals:
            self.assertEqual((g.battles, g.won + g.lost + g.drawn), (len(g.fights), len(g.fights)), g.name)
            self.assertAlmostEqual(g.expected, sum(self.saved['people'][g.key]['expected'].values()), places=6)

    def test_each_kind_of_battle_has_its_own_places(self):
        for kind, ranked in self.world.ranked.items():
            self.assertEqual([g.kinds[kind].place for g in ranked], list(range(1, len(ranked) + 1)))
            self.assertEqual([g.kinds[kind].score for g in ranked], sorted((g.kinds[kind].score for g in ranked), reverse=True))
            self.assertEqual({g.key for g in ranked}, {g.key for g in self.world.generals if sum(f.kind == kind for f in g.fights) >= wr.NEEDED})
        for key, r in self.saved['people'].items():
            self.assertAlmostEqual(sum(r['by_kind'].values()), r['score'], delta=0.0021, msg=key)

    def test_the_besieger_is_worth_more_where_the_armies_are_unknown_and_both_help(self):
        known, unknown = (self.saved['weights'][f'besieger, sizes {x}'] for x in ('known', 'unknown'))
        self.assertGreater(min(known, unknown), 0)
        self.assertEqual(self.saved['test']['sieges']['battles'], sum(b.kind == 'siege' and b.result != 'draw' for b in self.world.battles))

    def test_nobody_the_owner_asked_for_is_missing(self):
        self.assertEqual(self.world.summary['asked_missing'], ['Mike Inveso'])  # no battle and no article knows him
        places, others = {g.key for g in self.world.generals}, {g.key for g in self.world.others}
        for p in self.about['asked_for']:
            self.assertTrue(p in places | others or p == '~Mike Inveso', p)

    def test_famous_people_need_only_one_battle_of_their_own(self):
        welcome, places = wr.welcome(ROOT), {g.key: g for g in self.world.generals}
        self.assertLessEqual({p for p, languages in self.about['famous'].items() if languages >= wr.FAMOUS} | set(self.about['asked_for']), welcome)
        self.assertEqual({key for key, g in places.items() if g.battles < wr.NEEDED} - welcome, set())
        self.assertFalse(welcome & {g.key for g in self.world.others if g.battles})

    def test_what_the_pages_say_about_three_famous_names_is_true(self):
        """Alexander won all battles, the Mongols won under others too, and so did British ships without Nelson."""
        def tally(country, first, last, leader, sea=False):
            out = {'won': 0, 'lost': 0}
            for b in self.world.battles:
                for own, sign in ((b.a, 'a'), (b.b, 'b')):
                    if own.nation == country and first <= b.year <= last and (not sea or b.kind == 'sea') and b.a.nation != b.b.nation:
                        led = leader in own.people
                        out['won'] += not led and b.result == sign
                        out['lost'] += not led and b.result not in (sign, 'draw')
            return out
        alexander, genghis, nelson = (next(g for g in self.world.generals if g.key == k) for k in ('Alexander the Great', 'Genghis Khan', 'Horatio Nelson, 1st Viscount Nelson'))
        mongols, ships = tally('Mongols', 1200, 1227, genghis.key), tally('Britain', 1780, 1805, nelson.key, True)
        self.assertGreater(mongols['won'], 2 * mongols['lost'])
        self.assertGreater(ships['won'], 2 * ships['lost'])
        self.assertEqual((alexander.won, alexander.battles), (17, 17))
        lost = ' '.join(f.name for f in nelson.fights if f.result == 'lost')
        self.assertIn('Tenerife', lost)
        self.assertIn('Boulogne', lost)

    def test_every_battle_has_a_size_and_the_range_of_places_holds_the_place_of_most(self):
        self.assertTrue(all(b.a.size and b.b.size for b in self.world.battles))
        self.assertTrue(all(1 <= g.places[0] <= g.places[1] <= len(self.world.generals) for g in self.world.generals))
        self.assertTrue(all(g.places[0] <= g.place <= g.places[1] for g in self.world.generals[:50]))

    def test_the_draws_agree_with_each_other(self):
        noise = [r['noise'] / (0.25 + 0.05 * abs(r['score'])) for r in self.saved['people'].values()]
        self.assertLess(max(noise), 0.6)

    def test_the_lists_for_readers_follow_from_the_result(self):
        report = (ROOT / wr.REPORT).read_text(encoding='utf-8')
        self.assertEqual(report, wr.render_report(self.world))
        self.assertEqual(len(re.findall(r'^\| [\d,]+ \|', report, re.M)), len(self.world.generals))
        with (ROOT / wr.TABLE).open(encoding='utf-8', newline='') as f:
            self.assertEqual([r['general'] for r in csv.DictReader(f)], [g.name for g in self.world.generals])

    def test_the_lists_are_the_same_in_every_version_of_python(self):
        """Only since Python 3.12 does sum() correct rounding errors, so a half could go up in one version and down in another."""
        with mock.patch('builtins.sum', lambda items, start=0: functools.reduce(operator.add, items, start)):
            world = wr.load(ROOT)
            self.assertEqual((ROOT / wr.REPORT).read_text(encoding='utf-8'), wr.render_report(world))
            self.assertEqual((ROOT / wr.TABLE).read_text(encoding='utf-8'), wr.render_table(world))


if __name__ == '__main__':
    unittest.main()
