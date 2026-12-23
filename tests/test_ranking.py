"""The full ranking (generalship/ranking.py): everyone once, in order, with the saved numbers, and the README shows its top."""

import csv
import io
import re
import unittest
from pathlib import Path
from unittest import mock

from generalship import ranking
from generalship.sources import read_csv

ROOT = Path(__file__).resolve().parents[1]


class RankingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ranking = ranking.load(ROOT)
        cls.wins = {r['bodart_label']: r for r in read_csv(ROOT / ranking.WINS)}
        cls.ratings = {r['bodart_label']: r for r in read_csv(ROOT / 'artifacts/bodart-ratings-v8.csv')}

    def test_every_rated_commander_stands_in_the_list_once_and_in_order(self):
        self.assertEqual(sorted(c.label for c in self.ranking), sorted(self.ratings))
        self.assertEqual([c.place for c in self.ranking], list(range(1, len(self.ratings) + 1)))
        above = [c.above for c in self.ranking]
        self.assertEqual(above, sorted(above, reverse=True))

    def test_the_numbers_are_the_saved_ones(self):
        for c in self.ranking:
            worth, rating = self.wins[c.label], self.ratings[c.label]
            self.assertEqual((c.above, c.low, c.high, c.wins, c.battles), (float(worth['wins_above_average']), float(worth['low_95']), float(worth['high_95']), int(rating['wins']), int(rating['battles'])), c.name)
            self.assertEqual((c.name, c.rating, c.group, c.first_year, c.last_year), (rating['commander'], float(rating['estimate']), int(rating['network']), int(rating['first_year']), int(rating['last_year'])), c.name)

    def test_report_and_table_hold_everyone(self):
        report = ranking.render_report(self.ranking)
        rows = re.findall(r'^\| (\d+) \| \[([^\]]+)\]\(([^)]+)\) \|', report, flags=re.M)
        self.assertEqual([(int(place), name) for place, name, _ in rows], [(c.place, c.name) for c in self.ranking])
        self.assertTrue(all(link.startswith(ranking.EXPLORER + '#unit-') and ' ' not in link for _, _, link in rows))
        table = list(csv.DictReader(io.StringIO(ranking.render_table(self.ranking))))
        self.assertEqual([(r['place'], r['bodart_label'], r['wins_above_average']) for r in table], [(str(c.place), c.label, self.wins[c.label]['wins_above_average']) for c in self.ranking])

    def test_readme_shows_the_top_of_the_list(self):
        readme = (ROOT / 'README.md').read_text(encoding='utf-8')
        self.assertIn(ranking.readme_table(self.ranking) + '\n\n', readme)
        self.assertIn(f'All {len(self.ranking)} commanders in one list', readme)
        self.assertLess(readme.index('## The ranking'), readme.index('## Current headline results'))

    def test_a_double_entry_or_a_sentence_that_is_no_longer_true_stops_the_list(self):
        rows = list(self.wins.values())
        first, second = (dict(r) for r in sorted(rows, key=lambda r: -float(r['wins_above_average']))[:2])
        others = [r for r in rows if r['bodart_label'] not in (first['bodart_label'], second['bodart_label'])]
        for changed, message in (([first, second, dict(first), *others], 'twice'),
                                 ([first, second | {'high_95': '15'}, *others], 'first place is no longer certain'),
                                 ([first, second | {'low_95': '1.5'}, *others], 'another place has become certain')):
            with mock.patch.object(ranking, 'read_csv', return_value=changed), self.assertRaisesRegex(Exception, message):
                ranking.load(ROOT)

    def test_small_helpers(self):
        self.assertEqual(ranking.nations('Britain; ' + ranking.UNNAMED), 'Britain')
        self.assertEqual(ranking.nations(ranking.UNNAMED), ranking.UNNAMED)
        self.assertEqual([ranking.signed(x, 1) for x in (-0.04, 0.04, -0.06, 3.41)], ['0.0', '0.0', '-0.1', '+3.4'])


if __name__ == '__main__':
    unittest.main()
