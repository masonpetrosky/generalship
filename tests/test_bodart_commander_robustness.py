"""Unit tests for generalship.bodart_commander_robustness."""

import csv
import io
import random
import unittest
from collections import Counter, defaultdict
from pathlib import Path
from unittest import mock

from generalship import bodart_commander_robustness as cr
from generalship import bodart_common as bc
from generalship.sources import digest, read_json

ROOT = Path(__file__).resolve().parent.parent


def invented_battles(skill, battles=90, seed=3):
    """Battles over nine years between two nations whose commanders differ by `skill`."""
    rng, rows = random.Random(seed), []
    for i in range(battles):
        a, b = rng.choice(['a1', 'a2', 'a3']), rng.choice(['b1', 'b2', 'b3'])
        edge = {'1': skill, '2': 0.0, '3': -skill}
        rows.append({
            'id': f'X{i}', 'year': 1700 + i % 9, 'year_group': i % 9, 'decade': 1700, 'a': a, 'b': b,
            'nation_a': 'red', 'nation_b': 'blue', 'x': rng.gauss(0.0, 0.3),
            'y': int(rng.random() < bc.sigmoid(edge[a[1]] - edge[b[1]])),
        })
    return rows


def result(test, beaten=0.99, change=-0.01, **extra):
    version, folds, shuffle = test
    return {'version': version, 'folds': folds, 'shuffle': shuffle, 'battles': 573, 'shuffles': 999,
            'change': change, 'shuffled_mean': 0.002, 'advantage': 0.002 - change, 'beaten': beaten, **extra}


def results(commander=None, reach=0.99, kept=0.8, nation=None):
    return [
        result(cr.COMMANDER_TEST, **(commander or {})),
        result(cr.COMMANDER_REACH, beaten=reach),
        result(cr.NATION_TEST, **(nation or {})),
        *(result((cr.one_more(c), 'year', 'decade'), share_kept=kept if c == 'soult' else 0.9)
          for c in cr.NAMES if c != cr.NAPOLEON),
    ]


class VersionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = read_json(ROOT / cr.PARENT)['rows']
        cls.scenarios = read_json(ROOT / cr.SCENARIOS)
        cls.by_id = {s['id']: s for s in cls.scenarios['scenarios']}

    def test_saved_versions_are_current_and_match_the_design(self):
        self.assertTrue(bc.cohort_matches(cr.prepare_scenarios(ROOT), self.scenarios))
        design = (ROOT / cr.DESIGN).read_text(encoding='utf-8')
        for name, battles, by_decade, by_year in (
                ('all', 611, 298, 402), ('no_napoleon', 573, 259, 363), ('no_ottoman', 572, 278, 385)):
            s = self.by_id[name]
            self.assertEqual((s['battles'], s['testable']['decade'], s['testable']['year']), (battles, by_decade, by_year))
            self.assertIn(f"| {s['label']} | {battles} | {by_decade} | {by_year} |", design)
        self.assertEqual([m['battles'] for m in self.scenarios['major_commanders']], [38, 23, 22, 16, 13, 11, 10, 10, 10])

    def test_removed_battles_are_exactly_those_of_the_named_commander_or_nation(self):
        versions = cr.version_rows(self.rows, self.scenarios)
        self.assertEqual(set(versions), set(self.by_id))
        for name, rows in versions.items():
            s = self.by_id[name]
            left = {r[k] for r in rows for k in ('a', 'b', 'nation_a', 'nation_b')}
            self.assertFalse(left & {*s['removed_commanders'], *s['removed_nations']})
            gone = [r for r in self.rows if r['id'] in set(s['removed_ids'])]
            self.assertEqual(len(gone) + len(rows), 611)
            for r in gone:
                self.assertTrue({r['a'], r['b']} & set(s['removed_commanders'])
                                or {r['nation_a'], r['nation_b']} & set(s['removed_nations']))

    def test_versions_do_not_depend_on_outcomes(self):
        flipped = [{**r, 'y': 1 - r['y']} for r in self.rows]
        groups = self.scenarios['year_groups']
        for s in self.scenarios['scenarios']:
            self.assertEqual(cr._scenario(cr.with_year_groups(flipped, groups), s['id'], s['label'],
                                          s['removed_commanders'], s['removed_nations']), s)

    def test_years_held_out_together_are_far_apart(self):
        groups, years = self.scenarios['year_groups'], sorted({r['year'] for r in self.rows})
        self.assertEqual(sorted(y for g in groups for y in g), years)
        for g in groups:
            self.assertTrue(all(b - a >= cr.YEAR_GROUPS for a, b in zip(g, g[1:])))

    def test_design_counts_the_sides_a_shuffle_can_move(self):
        years, names = defaultdict(set), defaultdict(list)
        for r in cr.version_rows(self.rows, self.scenarios)['no_napoleon']:
            for side in cr.SIDES:
                years[r[side]].add(r['year'])
                names[r[f'nation_{side}'], r['decade']].append(r[side])
        repeat = {c for c, seen in years.items() if len(seen) > 1}
        sides = sum(c in repeat for group in names.values() for c in group)
        movable = sum(c in repeat for group in names.values() if len(set(group)) > 1 for c in group)
        design = ' '.join((ROOT / cr.DESIGN).read_text(encoding='utf-8').split())
        self.assertIn(f'{len(repeat)} commanders fought in more than one year and led {sides} sides; '
                      f'the shuffle can move {movable} of those', design)

    def test_every_major_commander_has_a_reading_name(self):
        self.assertEqual({m['commander'] for m in self.scenarios['major_commanders']}, set(cr.NAMES))


class ShuffleTests(unittest.TestCase):
    def test_shuffle_moves_only_names_and_only_within_a_nation_and_period(self):
        versions = cr.version_rows(read_json(ROOT / cr.PARENT)['rows'], read_json(ROOT / cr.SCENARIOS))
        rows = versions['no_napoleon']

        def names(battles, within):
            out = defaultdict(Counter)
            for r in battles:
                for side in cr.SIDES:
                    out[r[f'nation_{side}'], r[within]][r[side]] += 1
            return out

        for within in ('decade', 'year'):
            mixed = cr.shuffle_names(rows, within, 'seed')
            self.assertEqual(names(mixed, within), names(rows, within))
            self.assertGreater(sum(m['a'] != r['a'] for m, r in zip(mixed, rows)), 150)
            self.assertEqual([{k: v for k, v in r.items() if k not in cr.SIDES} for r in mixed],
                             [{k: v for k, v in r.items() if k not in cr.SIDES} for r in rows])
            self.assertEqual(mixed, cr.shuffle_names(rows, within, 'seed'))
            self.assertNotEqual(mixed, cr.shuffle_names(rows, within, 'other seed'))

    def test_swapping_nations_moves_only_the_nation_names_within_a_battle(self):
        rows = invented_battles(1.0)
        mixed = cr.swap_nations(rows, 'seed')
        swapped = [m['nation_a'] != r['nation_a'] for m, r in zip(mixed, rows)]
        self.assertTrue(25 < sum(swapped) < 65)
        for m, r, moved in zip(mixed, rows, swapped):
            self.assertEqual((m['nation_b'], m['nation_a']) if moved else (m['nation_a'], m['nation_b']),
                             (r['nation_a'], r['nation_b']))
            self.assertEqual({k: v for k, v in m.items() if not k.startswith('nation')},
                             {k: v for k, v in r.items() if not k.startswith('nation')})
        self.assertEqual(mixed, cr.swap_nations(rows, 'seed'))

    def test_held_out_probabilities_ignore_the_held_out_outcomes(self):
        rows = invented_battles(1.0)
        flipped = [{**r, 'y': 1 - r['y']} if r['year_group'] == 4 else r for r in rows]
        before, after = cr.held_out(rows, 'year', 'tight'), cr.held_out(flipped, 'year', 'tight')
        for r, p, q in zip(rows, before, after):
            if r['year_group'] == 4:
                self.assertEqual(p, q)
        self.assertNotEqual(before, after)

    def test_faster_fits_give_the_same_probabilities(self):
        rows = invented_battles(1.0)
        for p, q in zip(cr.held_out(rows, 'year', 'tight'), cr.held_out(rows, 'year', 'tight', tol=1e-6)):
            self.assertAlmostEqual(p, q, places=5)

    def test_real_names_beat_shuffles_only_when_commanders_differ(self):
        def beaten(skill):
            rows = invented_battles(skill)
            real = cr.loss(rows, cr.held_out(rows, 'year', 'tight', 1e-6))
            return sum(cr.shuffled_loss(rows, cr.COMMANDER_TEST, i) > real for i in range(40)) / 40

        self.assertGreaterEqual(beaten(1.5), 0.95)
        self.assertLess(beaten(0.0), 0.95)


class SummaryTests(unittest.TestCase):
    def test_reported_change_is_the_observed_difference(self):
        rows = invented_battles(1.0)
        for i, r in enumerate(rows):
            r['decade'] = 1700 + 10 * (i % 4)
        new, ref = cr.held_out(rows, 'year', 'tight'), [0.5] * len(rows)
        got = cr.contrast(rows, new, ref)
        after, before = (bc.score_binary_predictions(rows, p) for p in (new, ref))
        for w in cr.WEIGHTINGS:
            self.assertAlmostEqual(got[w]['change'], after[f'{w}_log_loss'] - before[f'{w}_log_loss'], places=12)
            self.assertLessEqual(got[w]['low'], got[w]['high'])

    def test_shuffle_result_counts_shuffles_the_real_names_beat(self):
        got = cr.shuffle_result({'version': 'v', 'folds': 'year', 'shuffle': 'decade', 'battles': 5,
                                 'real': -0.01, 'shuffled': [0.0, -0.02, 0.01, -0.01]})
        self.assertEqual(got['beaten'], 0.5)  # a tie does not count as beaten
        self.assertAlmostEqual(got['advantage'], 0.005)

    def test_pass_mark_is_a_one_in_twenty_chance_under_shuffling(self):
        for n in {*cr.SHUFFLES.values()}:
            needed = min(k for k in range(n + 1) if k / n >= cr.PASS_MARK)
            self.assertLessEqual((1 + n - needed) / (1 + n), 0.05)

    def test_commanders_pass_only_when_every_condition_holds(self):
        def verdict(**changed):
            return cr.decide(results(**changed))['commanders']

        self.assertTrue(verdict()['pass'] and verdict()['reach_other_decades'])
        near = verdict(reach=0.5)
        self.assertTrue(near['pass'])
        self.assertFalse(near['reach_other_decades'])
        self.assertFalse(verdict(commander={'beaten': cr.PASS_MARK - 0.001})['pass'])
        self.assertFalse(verdict(commander={'change': 0.001})['pass'])
        leaning = verdict(kept=0.49)
        self.assertFalse(leaning['pass'])
        self.assertEqual(leaning['versions_below_half'], ['no_napoleon+soult'])

    def test_no_advantage_over_shuffles_is_a_failure_without_shares(self):
        found = results({'beaten': 0.96, 'change': 0.004, 'advantage': -0.002})
        for r in found:
            r.pop('share_kept', None)
        verdict = cr.decide(found)['commanders']
        self.assertFalse(verdict['pass'] or verdict['real_names_beat_shuffles'])
        self.assertEqual(verdict['versions_below_half'], [])

    def test_nation_needs_real_names_to_matter_and_loss_to_fall(self):
        self.assertTrue(cr.decide(results())['nation']['pass'])
        self.assertFalse(cr.decide(results(nation={'beaten': 0.94}))['nation']['pass'])
        self.assertFalse(cr.decide(results(nation={'change': 0.001}))['nation']['pass'])

    def test_a_near_miss_is_never_shown_as_reaching_the_mark(self):
        self.assertEqual([cr._beaten({'beaten': n / 999}) for n in (949, 950, 999)], ['`94.9%`', '`95.0%`', '`100.0%`'])
        self.assertEqual(cr._count({'beaten': 949 / 999, 'shuffles': 999}), '949 of 999')

    def test_every_verdict_is_stated_in_words(self):
        def words(**changed):
            found = results(**changed)
            return '\n'.join(cr.verdict_lines(
                {'verdict': cr.decide(found), 'shuffle_results': found, 'pass_mark': cr.PASS_MARK}))

        self.assertIn('**Commanders pass.**', words())
        self.assertIn('**Commanders pass, for other years but not across decades.**', words(reach=0.5))
        for changed, reason in (({'commander': {'beaten': 0.6}}, 'did not beat 95% of shuffles'),
                                ({'commander': {'change': 0.001}}, 'adding commanders did not lower'),
                                ({'kept': 0.2}, 'without Soult')):
            text = words(**changed)
            self.assertIn('**Commanders fail.**', text)
            self.assertIn(reason, text)
            self.assertIn('do not rank commanders', text)
        self.assertIn('**Nation passes.**', words())
        for changed, reason in (({'beaten': 0.5}, 'did not beat 95% of shuffles'), ({'change': 0.001}, 'adding nation did not lower')):
            text = words(nation=changed)
            self.assertIn('**Nation fails.**', text)
            self.assertIn(reason, text)
            self.assertIn("nation's place goes back to the owner", text)

    def test_run_must_reproduce_the_published_losses(self):
        published = read_json(ROOT / cr.PUBLISHED)
        losses = {'all': {'decade': {m: {w: published['metrics'][name][f'{w}_log_loss'] for w in cr.WEIGHTINGS}
                                     for m, name in cr.PUBLISHED_NAMES.items()}}}
        cr.check_published(published, losses)
        losses['all']['decade']['joint']['battle'] += 1e-4
        with self.assertRaisesRegex(ValueError, 'does not reproduce'):
            cr.check_published(published, losses)

    def test_whole_pipeline_on_invented_battles(self):
        rng, rows, names = random.Random(8), [], list(cr.NAMES)
        for i in range(160):
            a, b = rng.sample(names, 2)
            rows.append({'id': f'X{i}', 'year': 1700 + i % 40, 'decade': 1700 + 10 * (i % 40 // 10), 'place': 'X',
                         'a': a, 'b': b, 'nation_a': rng.choice(['red', cr.OTTOMANS]), 'nation_b': 'blue',
                         'x': rng.gauss(0, 0.4), 'y': rng.randrange(2)})
        years = sorted({r['year'] for r in rows})
        scenarios = {'year_groups': [years[g::cr.YEAR_GROUPS] for g in range(cr.YEAR_GROUPS)]}
        grouped = cr.with_year_groups(rows, scenarios['year_groups'])
        scenarios['scenarios'] = [
            cr._scenario(grouped, 'all', 'All battles'),
            cr._scenario(grouped, 'no_napoleon', 'Without Napoleon', [cr.NAPOLEON]),
            cr._scenario(grouped, 'no_ottoman', 'Without the Ottomans', nations=[cr.OTTOMANS]),
            *(cr._scenario(grouped, cr.one_more(c), c, [cr.NAPOLEON, c]) for c in names[1:]),
        ]
        versions = cr.version_rows(rows, scenarios)
        with mock.patch.dict(cr.SHUFFLES, dict.fromkeys(cr.SHUFFLES, 2)), mock.patch.object(cr, 'SHUFFLES_ONE_MORE', 1):
            predictions, tests = cr.compute(versions, names, workers=1)
        summary = cr.summarise(versions, predictions, tests, names)
        for t in tests:
            real, without = cr.COMPARED[t['shuffle']]
            if t['version'] in cr.MAIN:
                losses = summary['log_loss'][t['version']][t['folds']]
                self.assertAlmostEqual(t['real'], losses[real]['battle'] - losses[without]['battle'], places=12)
        run = {**summary, 'scenarios': scenarios['scenarios'], 'predictions': predictions, 'battles': versions['all'],
               'pass_mark': cr.PASS_MARK, 'seed': cr.SEED, 'bootstrap_reps': cr.BOOT_REPS, 'git_rev': 'none'}
        report, table = cr.render_report(run), list(csv.DictReader(io.StringIO(cr.render_csv(run))))
        self.assertNotIn('None', report)
        self.assertEqual(len(table), 2 * sum(len(versions[v]) for v in cr.MAIN))
        for row in table:
            self.assertTrue(all(0 < float(row[f'p_{m}']) < 1 for m in cr.MODELS))
        within_year = cr._find(run['shuffle_results'], ('no_napoleon', 'year', 'year'))
        for within_year['beaten'] in (0.5, 0.97):
            self.assertEqual('when a commander served' in cr.render_report(run), within_year['beaten'] < cr.PASS_MARK)


class SavedFileTests(unittest.TestCase):
    def test_design_quotes_the_published_predictions_correctly(self):
        design, rows = (ROOT / cr.DESIGN).read_text(encoding='utf-8'), read_json(ROOT / cr.PUBLISHED)['battle_rows']
        seen = [(r, s) for r, s in zip(rows, cr.testable(rows, 'decade'))]
        for label, chosen in (
                ('All battles', rows),
                ("Without Napoleon's battles", [r for r in rows if cr.NAPOLEON not in (r['a'], r['b'])]),
                ('Testable battles only', [r for r, s in seen if s]),
                ("Testable, without Napoleon's", [r for r, s in seen if s and cr.NAPOLEON not in (r['a'], r['b'])])):
            c = cr.contrast(chosen, *([r[f'p_{cr.PUBLISHED_NAMES[m]}'] for r in chosen] for m in ('joint', 'nation')))
            cells = [f"{c[w]['change']:+.4f} [{c[w]['low']:+.4f}, {c[w]['high']:+.4f}]" for w in cr.WEIGHTINGS]
            self.assertIn(f"| {label} | {len(chosen)} | {' | '.join(cells)} |", design)

    def test_simulation_is_bound_to_current_inputs_and_quoted_correctly(self):
        saved = read_json(ROOT / cr.SIMULATION)
        self.assertFalse(saved['reads_recorded_outcomes'])
        for path, sha in saved['input_sha256'].items():
            self.assertEqual(digest(ROOT / path), sha)
        design = (ROOT / cr.DESIGN).read_text(encoding='utf-8')
        for w in saved['worlds']:
            row = [w['world'][0].upper() + w['world'][1:], f"{w['passes_shuffles_and_lowers_loss']} of {w['draws']}",
                   f"{w['interval_rule_passes']} of {w['draws']}"]
            self.assertIn(f"| {' | '.join(row)} |", design)

    def test_saved_run_verifies_when_present(self):
        if (ROOT / cr.RUN).exists():
            cr.verify(ROOT)


if __name__ == '__main__':
    unittest.main()
