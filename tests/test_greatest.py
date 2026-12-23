import json
import math
import unittest
from pathlib import Path

from generalship import greatest as gg
from generalship import world_ranking as wr

ROOT = Path(__file__).resolve().parents[1]


class GreatestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.world = wr.load(ROOT)
        cls.found = gg.load(ROOT, cls.world)
        cls.grades = json.loads((ROOT / gg.GRADES).read_text(encoding='utf-8'))['grades']

    def test_battle_points_level_off(self):
        self.assertEqual([gg.battle_points(s) for s in (0, 3, -3)], [0, 5, -5])
        self.assertTrue(9 < gg.battle_points(37.5) < 10)

    def test_the_average_counts_unless_somebody_took_a_second_look(self):
        self.assertEqual(gg.grade({'first': [8, 6], 'second': [7, 8]}), (7.5, 7))
        self.assertEqual(gg.grade({'first': [8, 6], 'second': [1, 8], 'settled': [4, 7]}), (4, 7))
        with self.assertRaises(ValueError):
            gg.grade({'first': [8, 6], 'second': [5, 6]})

    def test_every_part_gets_the_same_spread_and_the_weights_hold(self):
        self.assertAlmostEqual(sum(gg.WEIGHTS.values()), 1)
        parts = [{'battles': b, 'wars': w, 'change': c} for b, w, c in ((0, 10, 1), (2, 0, 1), (0, 0, 3), (2, 10, 3))]
        a, b, c, d = gg.total(parts)
        self.assertAlmostEqual(math.fsum((a, b, c, d)) / 4, gg.MIDDLE)
        self.assertAlmostEqual(d - a, gg.SPREAD * 2 * (.40 + .25))
        self.assertAlmostEqual(d - c, gg.SPREAD * 2 * (.40 + .35))

    def test_who_is_graded_and_how(self):
        self.assertEqual({g.key for g in self.world.generals[:200]} - set(self.grades), set())
        for key, entry in self.grades.items():
            for name in ('first', 'second', *(['settled'] if 'settled' in entry else [])):
                self.assertEqual(len(entry[name]), 2, key)
                self.assertTrue(all(isinstance(v, int) and -10 <= v <= 10 for v in entry[name]), key)
            self.assertEqual('settled' in entry, 'why_settled' in entry, key)
            self.assertTrue(entry['reason'].endswith('.') and 4 <= len(entry['reason'].split()) <= 24, key)
        self.assertEqual([x.place for x in self.found], list(range(1, len(self.grades) + 1)))

    def test_the_saved_list_and_the_readme_are_current(self):
        report = gg.render_report(self.found, self.world)
        self.assertEqual((ROOT / gg.REPORT).read_text(encoding='utf-8'), report)
        self.assertEqual((ROOT / gg.TABLE).read_text(encoding='utf-8'), gg.render_table(self.found))
        readme = (ROOT / 'README.md').read_text(encoding='utf-8')
        first = report.index('| 1 |')
        self.assertIn('\n'.join(report[first:].splitlines()[:25]), readme)
        self.assertIn(f'{len(self.found)} greatest generals', readme)


if __name__ == '__main__':
    unittest.main()
