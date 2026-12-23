"""The descriptions of the generals (data/world/people-v1.json) against the texts they rest on."""
import csv
import gzip
import hashlib
import json
import re
import unittest
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PEOPLE, BATTLES = 'data/world/people-v1.json', 'data/world/battles-v1.csv'
TEXTS = [f'data/raw/wikipedia-2026-12-{day}/introductions.jsonl.gz' for day in ('22', '23')] + ['data/raw/wikipedia-2026-12-23/more-introductions.jsonl.gz']
BEGAN_BEFORE = {'Fazıl Ahmed Pasha'}  # he was a boy when the siege of Candia began and took it over later
WORKED_OUT = {('Tokugawa Ieyasu', '250'), ('Jan Karol Chodkiewicz', '11000'), ('Almanzor', '56')}  # from 1603 to 1868; 'almost 11,000' for 10,868; 'about fifty-six campaigns'


def years(life):
    """(year of birth, year of death) of 'c. 1084/88–1146', '356–323 BC', '63 BC–AD 14', 'died 1530' or 'born 1948'; None for the one that is missing."""
    first = [int(re.search(r'\d+', part)[0]) for part in life.split('–')]
    known = [y * -1 if 'BC' in life and 'AD' not in part else y for y, part in zip(first, life.split('–'))]
    return (None, known[0]) if life.startswith('died') else (known[0], known[1] if len(known) > 1 else None)


@unittest.skipUnless(all((ROOT / path).exists() for path in TEXTS), 'the introductions are not here')
class Descriptions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.people = json.loads((ROOT / PEOPLE).read_text(encoding='utf-8'))
        cls.texts = {}
        for path in TEXTS:
            with gzip.open(ROOT / path, 'rt', encoding='utf-8') as lines:
                cls.texts |= {t['title']: t for t in map(json.loads, lines)}
        cls.fights = defaultdict(list)
        with (ROOT / BATTLES).open(encoding='utf-8', newline='') as f:
            for row in csv.DictReader(f):
                for side in 'ab':
                    for column in ('commander_', 'also_'):
                        for person in row[column + side].split(' | '):
                            cls.fights[person].append(row)

    def test_every_number_in_a_description_stands_in_a_source(self):
        """In the introduction of the article, a saved passage or the battle table. A decade needs one of its years, an age two years that lie so far apart."""
        checked, wrong = 0, []
        for key, person in self.people['people'].items():
            if 'read' not in person:
                continue
            read = ' '.join(' '.join([self.texts[t]['description'], self.texts[t]['introduction'], *self.texts[t].get('passages', ())]) for t in person['read']).replace(',', '')
            table = ' '.join(' '.join(row[c] for c in ('battle', 'war', 'year', 'size_a', 'size_b')) for row in self.fights[key])
            years = {int(y) for y in re.findall(r'(?<!\d)\d{3,4}(?!\d)', read + ' ' + table)}
            led = sum(key in (row['commander_a'] + ' | ' + row['commander_b']).split(' | ') for row in self.fights[key])
            for number, ending in re.findall(r'(\d[\d,.]*)(s|th|st|nd|rd)?', f'{person["who"]} {person["story"]}'):
                number = number.rstrip('.,').replace(',', '')
                checked += 1
                fine = (re.search(rf'(?<!\d){re.escape(number)}(?!\d)', f'{read} {table}') or int(number) == led or (person['name'], number) in WORKED_OUT
                        or ending == 's' and any(y // 10 == int(number) // 10 for y in years) or ending == 'th' and any(y // 100 + 1 == int(number) for y in years)
                        or not ending and int(number) < 100 and any(abs(b - a - int(number)) <= 1 for a in years for b in years))
                if not fine:
                    wrong.append((person['name'], number))
        self.assertEqual(wrong, [])
        self.assertGreater(checked, 800)

    def test_the_descriptions_are_short_and_plain(self):
        for person in self.people['people'].values():
            if 'read' in person:
                self.assertTrue(person['who'] and not person['who'].endswith('.'), person)
                self.assertLessEqual(len(person['who'].split()), 20, person)
                self.assertLessEqual(len(person['story'].split()), 75, person)
                self.assertFalse(re.search(r'[\[\]{}|¦<>]|https?:', person['who'] + person['story']), person)

    def test_the_years_of_a_life_stand_in_the_article(self):
        lives = {key: p for key, p in self.people['people'].items() if 'life' in p}
        self.assertGreater(len(lives), 2400)
        for key, person in lives.items():
            text = self.texts[person.get('article', key)]
            read = ' '.join(text.get(part, '') for part in ('description', 'introduction', 'opening'))
            for year in re.findall(r'\d+', person['life']):
                self.assertRegex(read, rf'(?<!\d){year}(?!\d)', (key, person['life']))

    def test_nobody_leads_a_battle_as_a_child_or_after_death(self):
        """A battle outside the years of a life would mean that the article is about somebody else of the same name."""
        self.assertEqual([years(t) for t in ('c. 1084/88–1146', '356–323 BC', '63 BC–AD 14', 'died 1530', 'born 1948', '1320s–1405', 'died 73/72 BC')], [(1084, 1146), (-356, -323), (-63, 14), (None, 1530), (1948, None), (1320, 1405), (None, -73)])
        checked, wrong = 0, []
        for key, person in self.people['people'].items():
            if 'life' not in person or key in BEGAN_BEFORE:
                continue
            born, died = years(person['life'])
            for row in self.fights[key]:
                if key in (row['commander_a'] + ' | ' + row['commander_b']).split(' | '):
                    checked += 1
                    if born is not None and int(row['year']) < born + 13 or died is not None and int(row['year']) > died + 1:
                        wrong.append((key, person['life'], row['battle'], row['year']))
        self.assertEqual(wrong, [])
        self.assertGreater(checked, 11000)

    def test_the_saved_texts_are_the_recorded_ones(self):
        recorded = json.loads((ROOT / 'data/world/sources.json').read_text(encoding='utf-8'))['sources']
        self.assertEqual({s['path'] for s in recorded}, {p.relative_to(ROOT).as_posix() for p in (ROOT / 'data/raw').glob('wikipedia-*/*')})
        for source in recorded:
            self.assertEqual(hashlib.sha256((ROOT / source['path']).read_bytes()).hexdigest(), source['sha256'], source['path'])

    def test_each_text_is_used(self):
        people = self.people['people'].items()
        self.assertEqual({t for _, p in people for t in p.get('read', ())} | {p.get('article', key) for key, p in people if 'life' in p}, set(self.texts))


if __name__ == '__main__':
    unittest.main()
