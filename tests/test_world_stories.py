"""The longer stories (data/world/stories-v1.json and surprises-v1.json) against the passages they rest on."""
import csv
import gzip
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STORIES, PASSAGES = 'data/world/stories-v1.json', 'data/raw/wikipedia-2026-12-23/story-passages.jsonl.gz'
WORKED_OUT = {  # (general, number): how it follows from the passages
    ('Napoleon', '24'): 'born in August 1769, general in December 1793', ('Mehmed II', '21'): 'born in March 1432, May 1453', ('Mehmed II', '70'): 'over seventy',
    ('Frederick the Great', '18'): 'born in January 1712, August 1730', ('Muhammad', '300'): 'some three hundred', ('Constantine the Great', '18'): 'from 306 to 324',
    ('Georgy Zhukov', '70000'): '70,373 and 100,000 are the two counts', ('Alexander Suvorov', '70'): 'born in 1729 or 1730, 1799', ('Toyotomi Hideyoshi', '30'): '31 women and several children',
    ('Ibn Saud', '100'): 'almost one hundred children', ('Stephen the Great', '47'): 'from 1457 to 1504', ('Nurhaci', '13'): 'thirteen sets of armor', ('Nurhaci', '50000'): '50–60,000', ('Murad II', '12'): 'twelve-year-old'}
OWN_WORDS = {  # (general, name): what the passages say instead
    ('Khalid ibn al-Walid', 'Persians'): 'Sasanian', ('Ulysses S. Grant', 'United'): 'the Union', ('Ulysses S. Grant', 'Mexico'): 'Mexican–American War', ('Mehmed II', 'Rome'): 'Roman Empire', ('Nader Shah', 'Ottomans'): 'Ottoman', ('Nader Shah', 'Mughals'): 'Mughal',
    ('Maurice, Prince of Orange', 'Romans'): 'Roman tactics', ('Maurice, Prince of Orange', 'Spanish-held'): 'Spanish outposts', ('Cao Cao', 'Empire'): 'Han dynasty',
    ('Georgy Zhukov', 'First'): 'World War I', ('Nurhaci', 'Manchuria'): 'Manchu', ('Nurhaci', 'China'): 'Ming dynasty', ('Murad II', 'Kosovo'): 'the title of the article',
    ('Selim I', 'Persians'): 'Safavid', ('John Churchill, 1st Duke of Marlborough', 'Bavarians'): 'the Elector of Bavaria',
    ('George S. Patton', 'First'): 'World War I', ('George S. Patton', 'American'): 'U.S.', ('George S. Patton', 'Nazis'): 'Nazi Party members', ('George S. Patton', 'Jewish'): 'Jews',
    ('Erich von Manstein', 'French'): 'the invasion of France', ('Heinz Guderian', 'First'): 'World War I', ('Võ Nguyên Giáp', 'United'): 'U.S. withdrawal', ('Võ Nguyên Giáp', 'States'): 'U.S. withdrawal',
    ('Attila', 'Visigoths'): 'the Visigoth king', ('Pyrrhus of Epirus', 'Sicilians'): 'Sicilian cities', ('Joan of Arc', 'Frenchmen'): 'French allies of the English',
    ('William Tecumseh Sherman', 'Americans'): 'Native American warriors', ('William Tecumseh Sherman', 'South'): 'the Confederacy'}

RIVAL_WORDS = {  # (first general, name): what the passages say instead
    ('Scipio Africanus', 'Carthage'): 'Carthaginian', ('Julius Caesar', 'Rome'): 'the Roman state', ('Timur', 'Khan'): 'Urus', ('Ulysses S. Grant', 'Mexican-American'): 'Mexican–American War'}


def numbers(text):
    return [n.replace(',', '') for n in re.findall(r'\d+(?:,\d{3})*', text)]


def names(text):
    """Words with a capital that do not open a sentence."""
    return re.findall(r"(?<![.!?:]\s)(?<![.!?:][\"”]\s)(?<!^)(?<![\"“])\b([A-ZÀ-ÞİŞŌ][\w’'-]+)", text)


@unittest.skipUnless((ROOT / PASSAGES).exists(), 'the passages are not here')
class Stories(unittest.TestCase):
    maxDiff = None
    file, least = STORIES, (150, 450)
    passages_files: tuple[str, ...] = (PASSAGES, 'data/raw/wikipedia-2026-12-23/more-story-passages.jsonl.gz', 'data/raw/wikipedia-2026-12-23/later-story-passages.jsonl.gz',
                                       'data/raw/wikipedia-2026-12-23/genghis-story-passages.jsonl.gz')

    @classmethod
    def setUpClass(cls):
        cls.stories = json.loads((ROOT / cls.file).read_text(encoding='utf-8'))['stories']
        cls.passages = {}
        for path in cls.passages_files:
            with gzip.open(ROOT / path, 'rt', encoding='utf-8') as lines:
                own = {t['title']: t['passages'] for t in map(json.loads, lines)}
            for title, more in own.items():  # an article in a later file goes on where the earlier one stopped
                cls.passages[title] = cls.passages.get(title, []) + more
        cls.people = json.loads((ROOT / 'data/world/people-v1.json').read_text(encoding='utf-8'))['people']

    def behind(self, paragraph):
        return ' '.join(self.passages[title][i] for title, own in paragraph['rests_on'].items() for i in own)

    def test_every_number_stands_in_the_passages_of_its_paragraph(self):
        checked, wrong = 0, []
        for key, story in self.stories.items():
            for paragraph in story:
                read = set(numbers(self.behind(paragraph)))
                for n in numbers(paragraph['text']):
                    checked += 1
                    if n not in read and (key, n) not in WORKED_OUT:
                        wrong.append((key, n))
        self.assertEqual(wrong, [])
        self.assertGreater(checked, self.least[0])

    def test_every_name_stands_in_the_passages_of_its_story(self):
        checked, wrong = 0, []
        for key, story in self.stories.items():
            read = ' '.join([key, self.people[key]['name'], *map(self.behind, story)]).replace('’', "'")
            for paragraph in story:
                for name in names(paragraph['text']):
                    name = re.sub(r"'s?$", '', name.replace('’', "'"))
                    checked += 1
                    if name not in read and (key, name) not in OWN_WORDS:
                        wrong.append((key, name))
        self.assertEqual(wrong, [])
        self.assertGreater(checked, self.least[1])

    def test_the_stories_are_easy_to_read(self):
        for key, story in self.stories.items():
            self.assertEqual(len(story), 4, key)
            self.assertTrue(200 <= sum(len(p['text'].split()) for p in story) <= 300, key)
            for paragraph in story:
                self.assertLessEqual(len(paragraph['text'].split()), 100, key)
                self.assertFalse(re.search(r'[\[\]{}|<>*]|https?:|==', paragraph['text']), key)

    def test_the_stories_are_for_the_right_people(self):
        with (ROOT / 'artifacts/greatest-generals.csv').open(encoding='utf-8', newline='') as f:
            first = {row['general'] for row in list(csv.DictReader(f))[:25]}
        self.assertLessEqual(first, {self.people[key]['name'] for key in self.stories})
        for key, story in self.stories.items():
            self.assertIn('high because' if key not in {'Muhammad', 'Maurice, Prince of Orange'} else 'ranks this high', story[-1]['text'], key)

    def test_every_passage_is_used(self):
        used = {(title, i) for story in self.stories.values() for p in story for title, own in p['rests_on'].items() for i in own}
        self.assertEqual(used, {(title, i) for title, own in self.passages.items() for i in range(len(own))})



class Surprises(Stories):
    """The stories of famous names further down, which say why these people are not higher."""
    file = 'data/world/surprises-v1.json'
    passages_files = ('data/raw/wikipedia-2026-12-23/famous-story-passages.jsonl.gz', 'data/raw/wikipedia-2026-12-23/hannibal-story-passages.jsonl.gz')

    def test_the_stories_are_for_the_right_people(self):
        self.assertEqual(len(self.stories), 25)
        self.assertFalse(self.stories.keys() & json.loads((ROOT / STORIES).read_text(encoding='utf-8'))['stories'].keys())
        for key, story in self.stories.items():
            self.assertIn('high because' if key == 'Võ Nguyên Giáp' else 'not higher because', story[-1]['text'], key)  # Giáp has moved up since


class Rivals(unittest.TestCase):
    """The short stories of famous rivals."""
    @classmethod
    def setUpClass(cls):
        cls.stories = json.loads((ROOT / 'data/world/rivals-v1.json').read_text(encoding='utf-8'))['stories']
        with gzip.open(ROOT / 'data/raw/wikipedia-2026-12-23/rival-story-passages.jsonl.gz', 'rt', encoding='utf-8') as lines:
            cls.passages = {t['title']: t['passages'] for t in map(json.loads, lines)}
        cls.people = json.loads((ROOT / 'data/world/people-v1.json').read_text(encoding='utf-8'))['people']

    def test_every_number_and_name_stands_in_the_passages(self):
        checked, wrong = 0, []
        for story in self.stories:
            behind = [' '.join(self.passages[title][i] for title, own in p['rests_on'].items() for i in own) for p in story['story']]
            read = ' '.join([*story['generals'], *(self.people[key]['name'] for key in story['generals']), *(title for p in story['story'] for title in p['rests_on']), *behind]).replace('’', "'")
            for paragraph, own in zip(story['story'], behind, strict=True):
                found = numbers(paragraph['text'])
                wrong += [(story['generals'], n) for n in found if n not in numbers(own)]
                named = [re.sub(r"'s?$", '', name.replace('’', "'")) for name in names(paragraph['text'])]
                wrong += [(story['generals'], name) for name in named if name not in read and (story['generals'][0], name) not in RIVAL_WORDS]
                checked += len(found) + len(named)
        self.assertEqual(wrong, [])
        self.assertGreater(checked, 150)

    def test_the_stories_are_short_and_plain_and_every_passage_is_used(self):
        used = set()
        for story in self.stories:
            self.assertEqual(len(story['story']), 2)
            self.assertTrue(80 <= sum(len(p['text'].split()) for p in story['story']) <= 160, story['generals'])
            for paragraph in story['story']:
                self.assertFalse(re.search(r'[\[\]{}|<>*—]|https?:|==', paragraph['text']), story['generals'])
                used |= {(title, i) for title, own in paragraph['rests_on'].items() for i in own}
        self.assertEqual(used, {(title, i) for title, own in self.passages.items() for i in range(len(own))})


if __name__ == '__main__':
    unittest.main()
