"""Unit tests for generalship.bodart_ratings_v7."""

import copy
import csv
import io
import random
import unittest
from collections import Counter
from pathlib import Path

from generalship import bodart_common as bc
from generalship import bodart_ratings_v6 as v6
from generalship import bodart_ratings_v7 as v7
from generalship.sources import read_csv, read_json

ROOT = Path(__file__).resolve().parent.parent


def battle(row_id, winner, loser, pages=None):
    return {'id': row_id, 'pages': pages or [v6.page_of(row_id)], 'winner': {'raw': winner}, 'loser': {'raw': loser}}


def people(**changes):
    keys = ('one_person_two_entries', 'two_entries_fit', 'page_missing_from_entry', 'no_entry', 'entries_split')
    return {'spellings': {}, **{k: [] for k in keys}, **changes}


class IndexTests(unittest.TestCase):
    def test_names_are_compared_without_accents_case_or_points(self):
        self.assertEqual(v7.letters('Hz. Karl von Lothringen'), v7.letters('hz karl v. Lothringen'))
        self.assertEqual(v7.letters('Créquy'), 'crequy')
        self.assertEqual(v7.letters('Reuß'), 'reuss')

    def test_the_surname_ends_at_the_comma_or_the_nationality(self):
        for entry, expected in (('Moreau, V., frz. Gen.', 'moreau'), ('Johann III. (Sobieski), Kg. v. Polen', 'johanniii'),
                                ('Gardanne franz Gen.', 'gardanne'), ('Kamenskoi, russ. Gen. (2)', 'kamenskoi')):
            self.assertEqual(v7.surname(entry), expected)

    def test_the_whole_index_is_there(self):
        index = read_json(ROOT / v7.INDEX)
        entries = v7.index_entries(index)
        self.assertEqual([p['printed_page'] for p in index['pages']], list(range(917, 957)))
        self.assertEqual((len(entries), sum(map(len, entries.values()))), (1572, 3098))
        self.assertTrue(all(pages for pages in entries.values()))

    def test_an_entry_cannot_be_listed_twice(self):
        with self.assertRaisesRegex(ValueError, 'listed twice'):
            v7.index_entries({'pages': [{'entries': ['Ney, fz. Gen. | 1 2', 'Ney, fz. Gen. | 3']}]})


class IdentityTests(unittest.TestCase):
    entries = {'Wellington, engl. Gen.': [400], 'Soult, fz. Gen.': [400, 401], 'York, engl. Gen.': [401], 'York, engl. Gen. (2)': [401]}

    def test_page_and_surname_decide(self):
        known = people(spellings={'Wellesley': 'Wellington'})
        got = v7.commanders(known, self.entries, [battle('B400a', 'Gen.-Lt. Sir Wellesley', 'Marschall Soult')])
        self.assertEqual(got, {('B400a', 'winner'): 'Wellington, engl. Gen.', ('B400a', 'loser'): 'Soult, fz. Gen.'})

    def test_no_entry_or_two_entries_must_be_settled_by_hand(self):
        for printed, count in (('Ney', 0), ('Hz. v. York', 2)):
            fight = [battle('B401a', 'Marschall Soult', printed)]
            with self.assertRaisesRegex(ValueError, f'{count} index entries fit'):
                v7.commanders(people(), self.entries, fight)
            settled = people(no_entry=[{'commander': 'by hand', 'sides': ['B401a loser']}])
            self.assertEqual(v7.commanders(settled, self.entries, fight)['B401a', 'loser'], 'by hand')

    def test_a_needless_or_unknown_decision_by_hand_stops_the_build(self):
        fight = [battle('B400a', 'Lord Wellington', 'Marschall Soult')]
        for sides, message in ((['B400a loser'], '1 index entries fit'), (['B499a loser'], 'not in the list')):
            with self.assertRaisesRegex(ValueError, message):
                v7.commanders(people(no_entry=[{'commander': 'by hand', 'sides': sides}]), self.entries, fight)

    def test_one_man_cannot_command_both_sides(self):
        with self.assertRaisesRegex(ValueError, 'both sides'):
            v7.commanders(people(), self.entries, [battle('B400a', 'Marschall Soult', 'Div.-Gen. Soult')])

    def test_each_decision_by_hand_is_of_the_kind_its_list_says(self):
        fight = [battle('B400a', 'Soult', 'Wellington')]
        for wrong in (people(page_missing_from_entry=[{'commander': 'Soult, fz. Gen.', 'sides': ['B400a winner']}]),
                      people(no_entry=[{'commander': 'Soult, fz. Gen.', 'sides': ['B400a winner']}])):
            with self.assertRaises(ValueError):
                v7.check_hand_made(wrong, self.entries, fight)


class BattleListTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cohort = read_json(ROOT / v7.COHORT)
        cls.people = read_json(ROOT / v7.IDENTITIES)
        cls.rows = {r['id']: r for r in cls.cohort['rows']}
        cls.old = {r['id']: r for r in read_json(ROOT / v6.COHORT)['rows']}
        cls.table = {r['id']: r for r in read_csv(ROOT / v7.tyw.BULK_CSV)}

    def pair(self, row_id, field):
        """The field for the winner and the loser, whichever way round the row is stored."""
        r = self.rows[row_id]
        return tuple(r[field.format(s)] for s in v7.winner_first(r))

    def test_saved_list_is_current_and_matches_the_design(self):
        self.assertTrue(bc.cohort_matches(v7.prepare(ROOT), self.cohort, approx=True))
        design = ' '.join((ROOT / v7.DESIGN).read_text(encoding='utf-8').split())
        s, c, ledger = (self.cohort[k] for k in ('summary', 'changes', 'ledger'))
        known, origin = c['new_by_known_commanders'], c['new_by_origin']
        by_hand = {k: sum(len(g['sides']) for g in self.people[k]) for k in ('no_entry', 'page_missing_from_entry', 'two_entries_fit')}
        old = list(self.old.values())
        fitted, predicted = (len(v6.without_napoleon(rows)) for rows in (old, v7.unseen_battles(old, self.cohort['rows'])))
        for text in (
                f"| Land battles | {ledger['land_battles']:,} |", f"| In v7 | {ledger['listed']} |", f"final test | {ledger['reserved_for_final_test']} |",
                f"without a scan here | {ledger['page_not_scanned']} |", f"commanders on one side | {ledger['joint_command']} |",
                f"No troop number for one side | {ledger['missing_personnel']} |", f"No commander named for one side | {ledger['missing_commander']} |",
                f"| Undecided | {ledger['undecided']} |", f"**{c['new_battles']} new battles:** {origin['bodart-page-readings-v1']} from",
                f"and {origin['bodart-ratings-v7']} read for v7", f"both commanders in {known['2']}, one in {known['1']} and neither in {known['0']}",
                f"**{c['shared_read_from_pages']} shared battles**", f"{c['shared_troop_numbers_changed']} of them had a wrong troop number",
                f"{s['battles_with_both_losses']} battles now have them", f"against {c['v6_battles_with_both_losses']} in v6",
                f"v7 has {c['mixed_kinds']}", f"{s['force_checked']} battles have troop numbers checked", f"All {c['index_entries']:,} entries",
                f"{len(self.people['spellings'])} spellings", f"settles {2 * s['battles'] - c['sides_settled_by_hand']:,} of {2 * s['battles']:,} sides",
                f"the other {c['sides_settled_by_hand']} are settled by hand", f"Ney or Desaix | {by_hand['no_entry']} |",
                f"misprints it | {by_hand['page_missing_from_entry']} |", f"Two entries fit | {by_hand['two_entries_fit']} |",
                f"{s['commanders']} commanders in {s['networks']} networks; {s['ranked_commanders']} have at least {v7.MIN_BATTLES}",
                f"There are {s['nations']} nations", f"the {c['shared_battles']} battles both rated", f"the {s['without_napoleon']} battles without Napoleon",
                f"on the {s['battles_with_both_losses']} battles with both losses", f"{len(self.people['garbled_text'])} garbled names",
                f"leaves {fitted} battles to fit and {predicted} to predict", f"shuffled {v7.SHUFFLES} times",
                f"than at least {v7.rb.PASS_MARK:.0%} of the shuffles", f"registers {len(read_json(ROOT / v7.SOURCES)['sources'])} new page scans"):
            self.assertIn(text, design)
        self.assertEqual(c['dropped'], ['BL551-023'])  # Mentana

    def test_every_land_battle_is_listed_reserved_or_left_out_once(self):
        ledger, out = self.cohort['ledger'], self.cohort['left_out']
        self.assertEqual(sum(ledger.values()) - ledger['land_battles'], ledger['land_battles'])
        reserved = set(read_json(ROOT / v7.v1.RESERVATION)['reserved_final'])
        groups = [set(self.rows), {b['id'] for b in out}, reserved & v7.land_battles(self.table)]
        self.assertEqual(sum(map(len, groups)), len(set().union(*groups)))
        self.assertEqual(set().union(*groups), v7.land_battles(self.table))
        self.assertEqual({b['reason'] for b in out}, set(v7.LEDGER) - {'listed', 'reserved_for_final_test'})

    def test_battles_that_were_not_reread_keep_v6s_numbers_and_winner(self):
        kept = [r for r in self.rows.values() if r['origin'] == 'bodart-ratings-v6']
        self.assertEqual(len(kept), 540)
        for r in kept:
            old = self.old[r['id']]
            for s, t in zip(v7.winner_first(r), v7.winner_first(old)):
                self.assertEqual([r[f + s] for f in ('personnel_', 'nation_')], [old[f + t] for f in ('personnel_', 'nation_')], r['id'])
            self.assertEqual((r['year'], r['personnel_checked']), (old['year'], old['personnel_checked']))

    def test_the_winner_never_changes_and_rows_are_alphabetical(self):
        self.assertEqual(len(v7.v6_labels(self.old.values(), self.cohort['rows'])), len({r[s] for r in self.old.values() for s in 'ab'}) - 1)
        self.assertTrue(all(r['a'] < r['b'] for r in self.rows.values()))

    def test_people_the_index_joins_stay_apart(self):
        self.assertEqual(self.pair('B418a', '{}')[1], 'Kamenskoi, Nikolaus')
        self.assertEqual(self.pair('B418c', '{}')[0], 'Kamenskoi, Sergius')
        self.assertEqual(self.pair('B432a', '{}')[1], "O'Donnell, José")
        self.assertEqual(self.pair('B420a', '{}')[0], "O'Donnell, Enrique")

    def test_missing_and_wrong_losses_are_filled_from_the_text(self):
        self.assertEqual(self.pair('B443b', 'loss_{}'), (1800, 4000))  # Wolkowisk; v6 has 1,300
        self.assertEqual(self.pair('B289c', 'loss_{}'), (3000, 5500))  # Tourcoing
        self.assertEqual(self.pair('B313d', 'loss_{}'), (None, 1200))  # Cerea; the winner's is not printed
        for c in read_json(ROOT / v7.LOSSES)['entries']:
            if c['read_from'] != 'scan':
                quote = self.table[c['id']]['source_quote']
                for n in (c['winner_loss'], c['loser_loss']):
                    self.assertTrue(n is None or f'{n:,}'.replace(',', '.') in quote, c['id'])

    def test_quotations_behind_the_split_entries_are_in_their_sources(self):
        registry = v7.source_registry_with_v7(ROOT)
        quoted = [c for g in self.people['entries_split'] for c in g['citations'] if c['read_from'] == 'text']
        self.assertEqual(len(quoted), 3)
        for c in quoted:
            text = (ROOT / registry[c['source_id']]['path']).read_text(encoding='utf-8')
            self.assertIn(' '.join(c['quote'].split()), ' '.join(text.split()))

    def test_a_usable_battle_cannot_be_left_out(self):
        rows = [r for r in self.cohort['rows'] if r['id'] != 'B461a']
        with self.assertRaisesRegex(ValueError, 'usable battle is left out: B461a'):
            v7.left_out(ROOT, self.table, rows, v7.source_registry_with_v7(ROOT))


def coin_flips(rows, flipped):
    """The same battles with the winner changed where `flipped` says so, so that no test fits recorded outcomes."""
    out = []
    for r in rows:
        y = r['y'] ^ flipped[r['id']]
        graded = None if r['m_loss'] is None else 0.5 * (2 * y - 1) + 0.5 * max(-1.0, min(1.0, r['m_loss'] / 0.25))
        out.append({**r, 'y': y, 'g_comp': graded})
    return out


def invented(first, last, seed=1):
    """(v6's battles, v7's battles, v6's run) for some years, with the same invented winners in both lists."""
    rng = random.Random(seed)
    new, old = (read_json(ROOT / p)['rows'] for p in (v7.COHORT, v6.COHORT))
    flipped = {i: int(rng.random() < 0.5) for i in sorted({r['id'] for r in (*new, *old)})}
    run = read_json(ROOT / v6.RUN)
    chances = [p for r, p in zip(old, run['held_out']['decade']['tight']) if first <= r['year'] <= last]
    run = {'estimates': run['estimates'], 'held_out': {'decade': {'tight': chances}}}
    return (*(coin_flips([r for r in rows if first <= r['year'] <= last], flipped) for rows in (old, new)), run)


class UnseenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old, cls.rows, _ = invented(1792, 1800)

    def test_new_battles_carry_v6s_labels(self):
        new = v7.unseen_battles(self.old, self.rows)
        self.assertEqual({r['id'] for r in new}, {r['id'] for r in self.rows} - {r['id'] for r in self.old})
        labels = {r[s] for r in new for s in 'ab'}
        self.assertIn('napoleon i', labels)
        self.assertNotIn(v7.NAPOLEON, labels)

    def test_neither_the_simulation_nor_the_chances_read_a_new_winner(self):
        fresh = {r['id'] for r in v7.unseen_battles(self.old, self.rows)}
        other = [{**r, 'y': 1 - r['y']} if r['id'] in fresh else r for r in self.rows]
        first, second = (v7.simulate(self.old, rows, 3, 20) for rows in (self.rows, other))
        self.assertEqual(first, second)
        self.assertNotEqual(*(v7.score_unseen(self.old, rows)['scores'] for rows in (self.rows, other)))

    def test_pass_rates_tell_a_strong_signal_from_noise(self):
        rng = random.Random(3)
        truth = [rng.choice((0.05, 0.95)) for _ in range(60)]
        noise = [[rng.choice((0.3, 0.7)) for _ in truth] for _ in range(40)]
        rates = v7.pass_rates({'right': truth, 'even': [0.5] * 60}, truth, noise, 100)
        self.assertGreater(rates['right'], 0.95)
        self.assertLess(rates['even'], 0.1)

    def test_the_log_loss_shortcut_matches_the_scorer(self):
        rows = [{'y': 1, 'decade': 1700}, {'y': 0, 'decade': 1710}]
        chances = [0.8, 0.3]
        # One draw decides every battle for the real names, so they must beat names that say the opposite.
        self.assertEqual(v7.pass_rates({'sure': [1 - 1e-12, 1e-12]}, chances, [[0.2, 0.7]], 5), {'sure': 1.0})
        self.assertLess(v6.rb.loss(rows, chances), v6.rb.loss(rows, [0.2, 0.7]))


class SavedRunTests(unittest.TestCase):
    """What the documents say about the single run."""

    @classmethod
    def setUpClass(cls):
        cls.run_data, cls.rows = read_json(ROOT / v7.RUN), read_json(ROOT / v7.COHORT)['rows']

    def test_the_run_simulated_what_the_design_announced(self):
        design = ' '.join((ROOT / v7.DESIGN).read_text(encoding='utf-8').split())
        simulated = self.run_data['unseen']['simulated']
        self.assertIn(f"exactly right, the test would pass only {simulated['v6_is_right']:.0%} of the time", design)
        self.assertIn(f"added nothing to nation, it would pass {simulated['nation_only']:.0%} of the time", design)

    def test_the_paragraph_on_the_new_battles_repeats_the_saved_predictions(self):
        held_out, new = self.run_data['held_out']['decade'], set(self.run_data['unseen']['ids'])
        war = [i for i, r in enumerate(self.rows) if r['year'] in (1877, 1878) and {r['nation_a'], r['nation_b']} == {'ottoman', 'russia'}]
        self.assertEqual(len(war), sum(r['decade'] == 1870 and 'ottoman' in (r['nation_a'], r['nation_b']) for r in self.rows))

        def loss(keep, model):
            return v6.rb.loss([self.rows[i] for i in keep], [held_out[model][i] for i in keep])

        fresh = [i for i, r in enumerate(self.rows) if r['id'] in new]
        without = [i for i in fresh if i not in war]
        side = {i: 'a' if self.rows[i]['nation_a'] == 'ottoman' else 'b' for i in war}
        won = sum((side[i] == 'a') == bool(self.rows[i]['y']) for i in war)
        chance = sum(held_out['tight'][i] if side[i] == 'a' else 1 - held_out['tight'][i] for i in war) / len(war)
        old = read_json(ROOT / v6.RUN)['scores']['decade']['tight']['battle_log_loss']
        for text in (f"v6's `{old:.4f}`", f'The {len(fresh)} new battles', f"v7 scores `{loss(fresh, 'tight'):.4f}`, against `{loss(fresh, 'force'):.4f}`",
                     f'won {won} of its {len(war)} battles', f'a {chance:.0%} chance',
                     f"v7 scores `{loss(without, 'tight'):.4f}` on the new battles and troop numbers alone `{loss(without, 'force'):.4f}`"):
            self.assertIn(text, v7.NEW_BATTLES)


class PipelineTests(unittest.TestCase):
    """The whole analysis and both printed files, on a slice of the battle list with invented winners."""

    @classmethod
    def setUpClass(cls):
        cohort = read_json(ROOT / v7.COHORT)
        cls.old, cls.rows, old_run = invented(1794, 1802)
        tests = v6.shuffle_tests(cls.rows, 5, v7.NAPOLEON)
        cls.run_data = {
            'git_rev': '0' * 40, **{k: cohort[k] for k in ('changes', 'ledger')}, 'summary': v6.summary_of(cls.rows, v7.NAPOLEON),
            'nation_names': read_json(ROOT / v7.NATIONS)['names'], 'standing': v6.standing(tests),
            'unseen': v7.fresh_test(cls.old, cls.rows, 5, 20),
            **v7.analyse(cls.rows, cls.old, read_json(ROOT / v7.IDENTITIES)['names'], old_run), 'shuffle_tests': tests,
        }

    def test_napoleon_is_left_out_of_the_shuffles(self):
        with_napoleon = sum(v7.NAPOLEON in (r['a'], r['b']) for r in self.rows)
        self.assertGreater(with_napoleon, 0)
        self.assertEqual(self.run_data['shuffle_tests']['year']['battles'], len(self.rows) - with_napoleon)
        self.assertLess(self.run_data['unseen']['test']['battles'], self.run_data['unseen']['battles'])

    def test_v6_is_compared_on_the_shared_battles_only(self):
        shared = {r['id'] for r in self.old} & {r['id'] for r in self.rows}
        self.assertEqual(self.run_data['against_v6']['change']['battles'], len(shared))
        known = Counter(bool(e['v6']) for e in self.run_data['estimates'])
        self.assertEqual(known[True], len(v7.v6_labels(self.old, self.rows)))

    def test_plain_kinds_are_one_of_the_checks(self):
        plain = sum(r['kind'] in v7.v1.TYPES for r in self.rows)
        self.assertLess(plain, len(self.rows))
        self.assertEqual(self.run_data['sensitivities']['plain_kinds_only']['battles'], plain)
        self.assertEqual(set(v7.SETTING_NAMES), set(self.run_data['sensitivities']))

    def test_report_opens_with_the_result_of_each_rule(self):
        run = copy.deepcopy(self.run_data)
        for standing, words in (('other_years_only', 'not shown to hold across decades'), ('unsupported', 'not supported'),
                                ('unsettled_across_decades', 'unsettled')):
            for passed, change in ((True, 0.01), (False, -0.01)):
                run['standing'], run['against_v6']['change']['battle']['change'] = standing, change
                run['unseen']['test']['result']['pass'] = passed
                opening = v7.render_report(run).split('\n\n')[1]
                self.assertIn(words, opening)
                self.assertEqual('fresh test supports it' in opening, passed)
                self.assertEqual('inconclusive' in opening, not passed)
                self.assertEqual('less well than v6' in opening, change > 0)

    def test_table_has_one_line_per_ranked_commander(self):
        table = list(csv.DictReader(io.StringIO(v7.render_csv(self.run_data))))
        self.assertEqual(len(table), self.run_data['summary']['ranked_commanders'])
        self.assertIn('v6_rank', table[0])
        self.assertIn('rank_plain_kinds_only', table[0])
        self.assertTrue(all(row['commander'] and row['nations'] and row['rank_without_nation'] for row in table))


if __name__ == '__main__':
    unittest.main()
