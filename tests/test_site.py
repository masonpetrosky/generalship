"""The static explorer (generalship/site.py): it builds offline and every internal link and anchor resolves."""

import csv
import html
import json
import re
import tempfile
import unittest
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

from generalship import greatest as gg
from generalship import rivals as rv
from generalship import world_compare as cp
from generalship import world_ranking as wr
from generalship.site import build_site, markdown, slug
from generalship.sources import read_json

ROOT = Path(__file__).resolve().parents[1]


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs, self.ids = [], set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get('id'):
            self.ids.add(a['id'])
        for key in ('href', 'src'):
            if a.get(key):
                self.hrefs.append(a[key])


class SiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name).resolve() / 'site'
        cls.result = build_site(ROOT, str(cls.out), 'abc123')
        cls.pages = {}
        for path in cls.out.rglob('*.html'):
            parser = Links()
            parser.feed(path.read_text(encoding='utf-8'))
            cls.pages[path] = parser

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_every_engagement_commander_and_campaign_has_a_page(self):
        cohort = read_json(ROOT / 'data/pilot/cohort-v2.json')['battle_ids']
        for b in cohort:
            self.assertTrue((self.out / f'engagements/{b}.html').is_file(), b)
        credited = {e['sides'][s]['commander_id'] for e in read_json(ROOT / 'data/command/responsibility-v2.json')['engagements']
                    for s in ('US', 'Confederate')} - {None}
        for c in credited:
            self.assertTrue((self.out / f'commanders/{c}.html').is_file(), c)
        self.assertEqual(self.result['pages'], len(self.pages))

    def test_every_internal_link_and_anchor_resolves(self):
        broken = []
        for path, parser in self.pages.items():
            for href in parser.hrefs:
                if href.startswith(('http://', 'https://', 'mailto:', 'data:')):
                    continue
                parsed = urlsplit(href)
                target, frag = unquote(parsed.path), parsed.fragment
                dest = (path.parent / target).resolve() if target else path
                if not dest.is_file():
                    broken.append((str(path.relative_to(self.out)), href))
                elif frag and dest.suffix == '.html' and frag not in self.pages[dest].ids:
                    broken.append((str(path.relative_to(self.out)), href))
        self.assertEqual(broken, [])

    def test_the_first_page_answers_the_question_and_the_menu_is_short(self):
        page, world = (self.out / 'index.html').read_text(encoding='utf-8'), wr.load(ROOT)
        self.assertIn('<h1>Who was the greatest general in history?</h1>', page)
        found = gg.load(ROOT, world)
        self.assertIn(f'By our count, <a href="generals/{found[0].general.slug}.html">{html.escape(found[0].general.name)}</a>.', page)
        self.assertEqual(re.findall(r'<span class="name"><a href="generals/([^"]+)\.html">', page), [x.general.slug for x in found[:25]])
        self.assertEqual(page.count('<li data-p='), 25)
        menu = page[page.index('<header'):page.index('</header>')]
        self.assertEqual(re.findall(r'>([^<]+)</a>', menu), ['Generalship', 'The greatest', 'Best in battle', 'Rivals', 'How it works'])

    def test_the_greatest_have_their_own_page_and_a_reason_on_each_generals_page(self):
        page, found = (self.out / 'greatest.html').read_text(encoding='utf-8'), gg.load(ROOT, wr.load(ROOT))
        self.assertEqual(re.findall(r'<span class="name"><a href="generals/([^"]+)\.html">', page), [x.general.slug for x in found])
        for x in found:
            own = (self.out / f'generals/{x.general.slug}.html').read_text(encoding='utf-8')
            self.assertIn(html.escape(x.reason), own)
            self.assertIn('in our ranking of the greatest generals', own)
        self.assertEqual((self.out / 'downloads/greatest-generals.csv').read_bytes(), (ROOT / gg.TABLE).read_bytes())

    def test_the_sliders_have_what_they_need_and_start_with_our_weights(self):
        page, found = (self.out / 'greatest.html').read_text(encoding='utf-8'), gg.load(ROOT, wr.load(ROOT))
        rows = re.findall(r'<li data-p=(\d+) data-r=(\d+) data-a=[\w-]+ data-v="([^"]+)"', page)
        values = [dict(zip(gg.WEIGHTS, map(float, v.split()), strict=True)) for *_, v in rows]
        order = sorted(range(len(rows)), key=lambda i: (-round(gg.total(values)[i], 2), int(rows[i][1])))  # as in greatest.js
        self.assertEqual([int(rows[i][0]) for i in order], [x.place for x in found])
        for part, weight in gg.WEIGHTS.items():
            self.assertIn(f'<input id="w-{part}" type="range" min="0" max="100" step="5" value="{round(100 * weight)}">', page)
        script = (self.out / 'greatest.js').read_text(encoding='utf-8')
        self.assertIn(f'OURS = {[round(100 * w) for w in gg.WEIGHTS.values()]}', script)
        for name in set(re.findall(r"\$\('([\w-]+)'\)", script)):
            self.assertIn(f'id="{name}"', page)

    def test_somebody_is_found_under_every_name_and_country(self):
        for page, words in (('greatest.html', {'napoleon': 'Bonaparte', 'dwight-d-eisenhower': 'United States', 'saladin': 'Salahuddin'}), ('ranking.html', {'napoleon': 'Bonaparte'})):
            text = (self.out / page).read_text(encoding='utf-8')
            for person, word in words.items():
                row = next(r for r in text.split('<li ') if f'href="generals/{person}.html"' in r)
                self.assertIn(word, row)

    def test_famous_names_further_down_have_a_page_that_says_why(self):
        page, world = (self.out / 'where-is-hannibal.html').read_text(encoding='utf-8'), wr.load(ROOT)
        places = {x.key: x.place for x in gg.load(ROOT, world)}
        by_key = {g.key: g for g in world.generals}
        further = [key for key in world.surprises if places[key] > 100]
        self.assertGreater(len(further), 20)
        self.assertEqual(re.findall(r'<h2><a href="generals/([^"]+)\.html">', page), [by_key[k].slug for k in further])
        for key in further:
            self.assertIn('not higher because', by_key[key].long[-1])
            self.assertIn(f'<p>{html.escape(by_key[key].long[-1])}</p>', page)
        for name in ('index.html', 'greatest.html'):
            self.assertIn('href="where-is-hannibal.html"', (self.out / name).read_text(encoding='utf-8'))

    def test_the_rivals_are_those_who_met_and_the_counts_are_right(self):
        page, world = (self.out / 'rivals.html').read_text(encoding='utf-8'), wr.load(ROOT)
        greatest = gg.load(ROOT, world)
        pairs, duels, places = rv.often(greatest), rv.told(ROOT, world), {x.key: x.place for x in greatest}
        with (ROOT / wr.BATTLES).open(encoding='utf-8', newline='') as f:
            rows = [(r['commander_a'].split(' | '), r['commander_b'].split(' | '), r['result']) for r in csv.DictReader(f)]
        met = Counter(tuple(sorted((a, b))) for one, other, _ in rows for a in one for b in other if a in places and b in places)
        alone = {tuple(sorted((one[0], other[0]))) for one, other, _ in rows if len(one) == len(other) == 1}
        self.assertEqual({tuple(sorted((p.first.key, p.second.key))): len(p.fights) for p in pairs}, {k: n for k, n in met.items() if n >= 3 and k in alone})
        for p in pairs + duels:
            a, b = p.first.key, p.second.key
            won = sum((a in one and b in other and result == 'a') or (b in one and a in other and result == 'b') for one, other, result in rows)
            drawn = sum(((a in one and b in other) or (b in one and a in other)) and result == 'draw' for one, other, result in rows)
            self.assertEqual((p.won, p.drawn, p.won + p.lost + p.drawn), (won, drawn, len(p.fights)))
            self.assertGreaterEqual(p.won, p.lost)
            self.assertIn(p.first.name, html.unescape(page))
        self.assertEqual(page.count('<section class="why duel"'), len(duels))
        self.assertEqual([p.fights[0].year for p in duels], sorted(p.fights[0].year for p in duels))
        self.assertEqual(page[page.index('<ol class="list pairs">'):].count('<details>'), len(pairs))
        for p in duels:
            self.assertEqual([p.first.key, p.second.key], next(s['generals'] for s in read_json(ROOT / rv.STORIES)['stories'] if {*s['generals']} == {p.first.key, p.second.key}))
            for text in p.text:
                self.assertIn(f'<p>{html.escape(text)}</p>', page)
            for g in (p.first, p.second):
                link = re.findall(r'rivals\.html#([^"]+)"', (self.out / f'generals/{g.slug}.html').read_text(encoding='utf-8'))
                self.assertTrue(link and all(f'id="{x}"' in page for x in link), g.name)

    def test_any_two_generals_can_be_compared(self):
        page, script, world = (self.out / 'compare.html').read_text(encoding='utf-8'), (self.out / 'compare.js').read_text(encoding='utf-8'), wr.load(ROOT)
        found = json.loads((self.out / 'compare-data.js').read_text(encoding='utf-8').removeprefix('const GENERALS = ').rstrip().removesuffix(';'))
        greatest, by_slug = gg.load(ROOT, world), {g.slug: g for g in world.generals}
        rows = found['g']
        self.assertEqual({r['s'] for r in rows}, {*by_slug})
        self.assertEqual([r['n'] for r in rows[:len(greatest)]], [x.general.name for x in greatest])  # the script says who is ahead by this order
        self.assertFalse(any(r['g'] for r in rows[len(greatest):]))
        for x, r in zip(greatest, rows):
            self.assertEqual(r['g'][1:], [f'{x.total:.0f}', gg.points(x.battles), gg.points(x.wars), gg.points(x.change)])
        for r in rows:
            g = by_slug[r['s']]
            self.assertEqual((r['p'], r['v'], [r['f'].count(c) for c in 'wld'], sum(r['k'])), (g.place, wr.signed(g.score), [g.won, g.lost, g.drawn], g.battles), g.name)
        number = {r['s']: i for i, r in enumerate(rows)}
        for p in rv.often(greatest):  # the page of the rivals counts them in another way
            i, j = number[p.first.slug], number[p.second.slug]
            results = [x[2] for x in found['met'][f'{min(i, j)}-{max(i, j)}']]
            self.assertEqual([results.count(c) for c in ('wld' if i < j else 'lwd')], [p.won, p.lost, p.drawn], (p.first.name, p.second.name))
        i, j = sorted((number['duke-of-wellington'], number['gebhard-leberecht-von-blucher']))
        self.assertIn(['Battle of Waterloo', '1815', 'w'], found['side'][f'{i}-{j}'])
        for a, b in (*cp.IDEAS, cp.FIRST):
            self.assertTrue({a, b} <= {*by_slug})
        for name in set(re.findall(r"\$\('([\w-]+)'\)", script)):
            self.assertIn(f'id="{name}"', page)
        self.assertIn('<script src="compare-data.js" defer></script><script src="compare.js" defer></script>', page)
        for path in ('index.html', 'greatest.html'):
            self.assertIn('href="compare.html"', (self.out / path).read_text(encoding='utf-8'))
        self.assertIn('href="../compare.html?a=hannibal"', (self.out / 'generals/hannibal.html').read_text(encoding='utf-8'))

    def test_every_general_has_a_place_a_description_and_a_page(self):
        page, world = (self.out / 'ranking.html').read_text(encoding='utf-8'), wr.load(ROOT)
        self.assertEqual(re.findall(r'<span class="name"><a href="generals/([^"]+)\.html">', page), [g.slug for g in world.generals])
        self.assertEqual([g.name for g in world.generals if not g.who], [])
        for g in world.generals:
            own = (self.out / f'generals/{g.slug}.html').read_text(encoding='utf-8')
            self.assertIn(f'<h1>{html.escape(g.name)}</h1><p class="role">{html.escape(g.who)}', own)
            self.assertTrue(all(f'<p>{html.escape(p)}</p>' in own for p in g.long) if g.long else html.escape(g.story) in own, g.name)
            self.assertEqual(own[own.index('<h2>All battles</h2>'):].count('<tr><td class="n">'), g.battles, g.name)
        self.assertEqual((self.out / 'downloads/ranking.csv').read_bytes(), (ROOT / wr.TABLE).read_bytes())

    def test_readers_can_look_at_field_battles_sieges_and_the_sea_alone(self):
        page, home, world = (self.out / 'ranking.html').read_text(encoding='utf-8'), (self.out / 'index.html').read_text(encoding='utf-8'), wr.load(ROOT)
        self.assertEqual(re.findall(r'<option value="([^"]*)">', page[page.index('<select id="kind">'):page.index('<label for="order">')]), ['', 'land', 'siege', 'sea'])
        rows = re.findall(r'<li data-p=(\d+) data-n=\d+ data-y=-?\d+ data-a=[\w-]+ data-k=([fsw]+) data-v="([^"]*)"', page)
        self.assertEqual(len(rows), len(world.generals))
        for g, (place, letters, values) in zip(world.generals, rows):
            kinds = ''.join({'land': 'f', 'siege': 's', 'sea': 'w'}[f.kind] for f in g.fights)
            self.assertEqual((int(place), letters), (g.place, kinds if len(set(kinds)) > 1 else kinds[0]), g.name)
            self.assertEqual(values, ' '.join(f'{k}:{own.place}:{wr.signed(own.score)}' for k, own in g.kinds.items()), g.name)
        for kind, ranked in world.ranked.items():
            part = home[home.index(f'ranking.html?kind={kind}'):]
            self.assertEqual(re.findall(r'<li><a href="generals/([^"]+)\.html">', part[:part.index('</ol>')]), [g.slug for g in ranked[:5]])
        self.assertTrue('split(/\\s+/)' in (self.out / 'generals.js').read_text(encoding='utf-8'))

    def test_the_fonts_are_our_own_copies_with_their_licences(self):
        css = (self.out / 'generals.css').read_text(encoding='utf-8')
        files = re.findall(r'url\("([^"]+)"\)', css)
        self.assertEqual(len(files), 3)
        for name in files:
            self.assertEqual((self.out / name).read_bytes()[:4], b'wOF2')
        for name in ('alegreya', 'alegreya-sans'):
            self.assertIn('SIL Open Font License', (self.out / f'fonts/{name}-license.txt').read_text(encoding='utf-8'))
        for page in ('index.html', 'generals/napoleon.html'):
            self.assertNotIn('fonts.googleapis.com', (self.out / page).read_text(encoding='utf-8') + css)

    def test_pages_for_everyone_use_plain_words(self):
        research = re.compile(r'\bv[1-9]\b|posterior|Bayes|percentile|95%|\bnetworks?\b|\bdraws\b|cohort|dossier|\bpriors\b|\bodds\b', re.I)
        for path in (self.out / 'index.html', self.out / 'greatest.html', self.out / 'where-is-hannibal.html', self.out / 'rivals.html', self.out / 'compare.html', self.out / 'ranking.html', self.out / 'others.html', self.out / 'how-it-works.html', self.out / 'generals/napoleon.html', self.out / 'generals/hannibal.html'):
            text = html.unescape(re.sub(r'<[^>]+>', ' ', path.read_text(encoding='utf-8')))
            self.assertEqual(research.findall(text), [], path.name)

    def test_short_records_and_the_wish_list_are_explained(self):
        world, how = wr.load(ROOT), (self.out / 'how-it-works.html').read_text(encoding='utf-8')
        page = (self.out / 'others.html').read_text(encoding='utf-8')
        self.assertEqual(page[page.index('<ul class="few" data-find>'):].count('<li>'), len(world.others))
        self.assertIn(f'His data name {world.summary["asked"]:,} people with at least three battles. {world.summary["asked_ranked"]:,} of them are in our ranking', how)
        self.assertIn('Missing is only Mike Inveso, because none of our battles names this person.', how)
        self.assertIn('So are Adolf Hitler, Joseph Stalin, Muammar Gaddafi, Ronald Reagan and Saddam Hussein, who gave orders from afar', how)
        self.assertEqual(page.count('gave orders from afar, led no battle in person'), 5)

    def test_a_general_with_a_single_battle_gets_a_sentence_that_fits(self):
        world = wr.load(ROOT)
        once = next(g for g in world.generals if g.battles == 1)
        page = (self.out / f'generals/{once.slug}.html').read_text(encoding='utf-8')
        self.assertIn('would have won this battle', page)
        self.assertNotIn('1 battle.', page)

    def test_research_notes_keep_the_details_and_the_old_address_still_works(self):
        notes = (self.out / 'research.html').read_text(encoding='utf-8')
        self.assertIn('Napoleonic research', notes)
        menu = re.search(r'<nav>.*?</nav>', (self.out / 'results/index.html').read_text(encoding='utf-8')).group()
        self.assertEqual(re.findall(r'>([^<]+)</a>', menu)[:2], ['Generalship', 'Research notes'])
        self.assertIn('url=../ranking.html', (self.out / 'bodart/explorer.html').read_text(encoding='utf-8'))

    def test_commander_comparison_preserves_negative_result_and_evidence_links(self):
        page = (self.out / 'results/artifacts-commander-comparison-v1.html').read_text()
        self.assertIn('a better ranking is not demonstrated', page)
        self.assertIn('301 scored battles', page)
        self.assertIn('91/313 saved commanders', page)
        self.assertIn('0.656313', page)
        self.assertIn('0.650044', page)
        self.assertEqual(page.count('https://masonpetrosky.github.io/generalship/commanders/'), 91)
        self.assertEqual(page.count(' †</a>'), 19)
        self.assertIn('not_connected', page)

    def test_bodart_report_has_exact_downloads_and_provisional_reading_limits(self):
        page = (self.out / 'results/artifacts-bodart-bulk-v1.html').read_text()
        self.assertIn('1,682 candidate entries', page)
        self.assertIn('No model was fitted', page)
        self.assertIn('90,000 / 84,000', page)
        for source, name in [('artifacts/bodart-bulk-v1.csv', 'bodart-bulk-v1.csv'),
                             ('artifacts/bodart-bulk-v1.json', 'bodart-bulk-v1.json'),
                             ('data/bodart/image-checks-v1.json', 'bodart-image-checks-v1.json')]:
            self.assertIn('../downloads/' + name, page)
            self.assertEqual((self.out / 'downloads' / name).read_bytes(), (ROOT / source).read_bytes())
        self.assertIn('artifacts-bodart-bulk-v1.html', (self.out / 'results/index.html').read_text())

    def test_bodart_rating_page_keeps_coverage_intervals_and_exact_downloads(self):
        page = (self.out / 'results/artifacts-bodart-ratings-v1.html').read_text()
        self.assertIn('542 field engagements', page)
        self.assertIn('72 ordered labels', page)
        self.assertIn('95% interval', page)
        self.assertIn('204 disconnected opponent components', page)
        self.assertIn('0.701488', page)
        self.assertIn('printed labels are not resolved historical identities', page)
        for source, name in [('artifacts/bodart-ratings-v1.csv', 'bodart-ratings-v1.csv'),
                             ('artifacts/bodart-ratings-v1.json', 'bodart-ratings-v1.json'),
                             ('data/bodart/ratings-v1/cohort.json', 'bodart-ratings-v1-cohort.json')]:
            self.assertIn('../downloads/' + name, page)
            self.assertEqual((self.out / 'downloads' / name).read_bytes(), (ROOT / source).read_bytes())
        self.assertIn('artifacts-bodart-ratings-v1.html', (self.out / 'research.html').read_text())

    def test_alias_rerun_shows_comparison_and_retains_scoped_evidence(self):
        page = (self.out / 'results/artifacts-bodart-ratings-v2.html').read_text()
        for text in ('542 unchanged engagements', '655 estimated labels', '68 provisional orders',
                     '0.618308', '0.696562', '0.638346', 'Marquis-Wellesley', 'B355c', 'B312c'):
            self.assertIn(text, page)
        for source, name in [('artifacts/bodart-ratings-v2.csv', 'bodart-ratings-v2.csv'),
                             ('artifacts/bodart-ratings-v2.json', 'bodart-ratings-v2.json'),
                             ('data/bodart/aliases-v1/aliases.json', 'bodart-aliases-v1.json'),
                             ('data/bodart/ratings-v2/cohort.json', 'bodart-ratings-v2-cohort.json')]:
            self.assertIn('../downloads/' + name, page)
            self.assertEqual((self.out / 'downloads' / name).read_bytes(), (ROOT / source).read_bytes())
        sources = (self.out / 'sources.html').read_text()
        self.assertIn('data/bodart/aliases-v1/sources.json', sources)
        for source in read_json(ROOT / 'data/bodart/aliases-v1/sources.json')['sources']:
            self.assertIn('id="' + source['id'] + '"', sources)
        self.assertIn('artifacts-bodart-ratings-v2.html', (self.out / 'research.html').read_text())

    def test_syw_comparison_shows_results_and_retains_checked_sources(self):
        page = (self.out / 'results/artifacts-bodart-syw-v1.html').read_text()
        for text in ('40', '32 primary image-checked', '0.513290', '0.567333',
                     'Friedrich II.', 'Rossbach', 'Kunersdorf', 'Vellinghausen'):
            self.assertIn(text, page)
        for source, name in [('artifacts/bodart-syw-v1.csv', 'bodart-syw-v1.csv'),
                             ('data/bodart/syw-v1/image-checks.json', 'bodart-syw-v1-image-checks.json'),
                             ('data/bodart/syw-v1/aliases.json', 'bodart-syw-v1-aliases.json'),
                             ('data/bodart/syw-v1/cohort.json', 'bodart-syw-v1-cohort.json')]:
            self.assertIn('../downloads/' + name, page)
            self.assertEqual((self.out / 'downloads' / name).read_bytes(), (ROOT / source).read_bytes())
        sources = (self.out / 'sources.html').read_text()
        self.assertIn('data/bodart/syw-v1/sources.json', sources)
        for source in read_json(ROOT / 'data/bodart/syw-v1/sources.json')['sources']:
            self.assertIn('id="' + source['id'] + '"', sources)
        self.assertIn('artifacts-bodart-syw-v1.html', (self.out / 'research.html').read_text())

    def test_v3_rerun_shows_paired_comparison_and_retains_checked_sources(self):
        page = (self.out / 'results/artifacts-bodart-ratings-v3.html').read_text()
        for text in ('0.614992', '0.688337', '0.618308', '0.696562', 'BL165-017', 'BL521-009',
                     'BL122-017', 'BL194-032', 'BL506-002'):
            self.assertIn(text, page)
        for source, name in [('artifacts/bodart-ratings-v3.csv', 'bodart-ratings-v3.csv'),
                             ('artifacts/bodart-ratings-v3.json', 'bodart-ratings-v3.json'),
                             ('data/bodart/ratings-v3/force-checks.json', 'bodart-ratings-v3-force-checks.json'),
                             ('data/bodart/ratings-v3/aliases.json', 'bodart-ratings-v3-aliases.json'),
                             ('data/bodart/ratings-v3/cohort.json', 'bodart-ratings-v3-cohort.json')]:
            self.assertIn('../downloads/' + name, page)
            self.assertEqual((self.out / 'downloads' / name).read_bytes(), (ROOT / source).read_bytes())
        sources = (self.out / 'sources.html').read_text()
        self.assertIn('data/bodart/ratings-v3/sources.json', sources)
        for source in read_json(ROOT / 'data/bodart/ratings-v3/sources.json')['sources']:
            self.assertIn('id="' + source['id'] + '"', sources)
        self.assertIn('artifacts-bodart-ratings-v3.html', (self.out / 'research.html').read_text())

    def test_1701_1714_comparison_shows_results_and_retains_checked_sources(self):
        page = (self.out / 'results/artifacts-bodart-1701-1714-v1.html').read_text()
        for text in ('42', '38 primary image-checked', '0.688222', '0.714240',
                     'Vendôme', 'Oudenarde', 'Luzzara'):
            self.assertIn(text, page)
        for source, name in [('artifacts/bodart-1701-1714-v1.csv', 'bodart-1701-1714-v1.csv'),
                             ('data/bodart/1701-1714-v1/image-checks.json', 'bodart-1701-1714-v1-image-checks.json'),
                             ('data/bodart/1701-1714-v1/aliases.json', 'bodart-1701-1714-v1-aliases.json'),
                             ('data/bodart/1701-1714-v1/cohort.json', 'bodart-1701-1714-v1-cohort.json')]:
            self.assertIn('../downloads/' + name, page)
            self.assertEqual((self.out / 'downloads' / name).read_bytes(), (ROOT / source).read_bytes())
        sources = (self.out / 'sources.html').read_text()
        self.assertIn('data/bodart/1701-1714-v1/sources.json', sources)
        for source in read_json(ROOT / 'data/bodart/1701-1714-v1/sources.json')['sources']:
            self.assertIn('id="' + source['id'] + '"', sources)
        self.assertIn('artifacts-bodart-1701-1714-v1.html', (self.out / 'research.html').read_text())

    def test_graded_pilot_shows_comparison_and_downloads(self):
        page = (self.out / 'results/artifacts-bodart-graded-v1.html').read_text()
        for text in ('31/32', '0.5726', '0.6277', '0.1918', '0.1850', 'Lobositz', 'Landeshut', 'BL246-013'):
            self.assertIn(text, page)
        for source, name in [('artifacts/bodart-graded-v1.csv', 'bodart-graded-v1.csv'),
                             ('data/bodart/graded-v1/losses.json', 'bodart-graded-v1-losses.json'),
                             ('data/bodart/graded-v1/cohort.json', 'bodart-graded-v1-cohort.json')]:
            self.assertIn('../downloads/' + name, page)
            self.assertEqual((self.out / 'downloads' / name).read_bytes(), (ROOT / source).read_bytes())
        self.assertIn('artifacts-bodart-graded-v1.html', (self.out / 'research.html').read_text())

    def test_graded_1701_replication_shows_comparison_and_downloads(self):
        page = (self.out / 'results/artifacts-bodart-graded-1701-v1.html').read_text()
        for text in ('38/38', '0.3006', '0.3081', '0.8120', '0.8256', 'Golowtschin', 'Almansa', 'Peter I.'):
            self.assertIn(text, page)
        for source, name in [('artifacts/bodart-graded-1701-v1.csv', 'bodart-graded-1701-v1.csv'),
                             ('data/bodart/graded-1701-v1/losses.json', 'bodart-graded-1701-v1-losses.json'),
                             ('data/bodart/graded-1701-v1/cohort.json', 'bodart-graded-1701-v1-cohort.json')]:
            self.assertIn('../downloads/' + name, page)
            self.assertEqual((self.out / 'downloads' / name).read_bytes(), (ROOT / source).read_bytes())
        self.assertIn('artifacts-bodart-graded-1701-v1.html', (self.out / 'research.html').read_text())

    def test_graded_multi_shows_comparison_and_downloads(self):
        page = (self.out / 'results/artifacts-bodart-graded-multi-v1.html').read_text()
        for text in ('364', '0.6905', '0.7235', '0.6703', '0.7221', 'Suworow', 'Gen. Bonaparte', 'Beresina'):
            self.assertIn(text, page)
        for source, name in [('artifacts/bodart-graded-multi-v1.csv', 'bodart-graded-multi-v1.csv'),
                             ('data/bodart/graded-multi-v1/cohort.json', 'bodart-graded-multi-v1-cohort.json')]:
            self.assertIn('../downloads/' + name, page)
            self.assertEqual((self.out / 'downloads' / name).read_bytes(), (ROOT / source).read_bytes())
        self.assertIn('artifacts-bodart-graded-multi-v1.html', (self.out / 'research.html').read_text())

    def test_tyw_comparison_shows_results_and_retains_checked_sources(self):
        page = (self.out / 'results/artifacts-bodart-tyw-v1.html').read_text()
        for text in ('54', '49 primary image-checked', '0.668575', '0.691812', '0.8221',
                     'Condé', 'Gustav II. Adolf', 'Torstenson', 'Wallenstein'):
            self.assertIn(text, page)
        for source, name in [('artifacts/bodart-tyw-v1.csv', 'bodart-tyw-v1.csv'),
                             ('data/bodart/tyw-v1/image-checks.json', 'bodart-tyw-v1-image-checks.json'),
                             ('data/bodart/tyw-v1/aliases.json', 'bodart-tyw-v1-aliases.json'),
                             ('data/bodart/tyw-v1/cohort.json', 'bodart-tyw-v1-cohort.json')]:
            self.assertIn('../downloads/' + name, page)
            self.assertEqual((self.out / 'downloads' / name).read_bytes(), (ROOT / source).read_bytes())
        sources = (self.out / 'sources.html').read_text()
        self.assertIn('data/bodart/tyw-v1/sources.json', sources)
        for source in read_json(ROOT / 'data/bodart/tyw-v1/sources.json')['sources']:
            self.assertIn('id="' + source['id'] + '"', sources)
        self.assertIn('artifacts-bodart-tyw-v1.html', (self.out / 'research.html').read_text())

    def test_louis_xiv_comparison_shows_results_and_retains_checked_sources(self):
        page = (self.out / 'results/artifacts-bodart-louis-xiv-v1.html').read_text()
        for text in ('63', '72 of 72 entries', '0.586583', '0.701953', '0.584952', '0.6973', 'Turenne', 'Luxemburg',
                     'Sobieski', 'Kačanik', 'Commanders in more than one calendar decade'):
            self.assertIn(text, page)
        for source, name in [('artifacts/bodart-louis-xiv-v1.csv', 'bodart-louis-xiv-v1.csv'),
                             ('data/bodart/louis-xiv-v1/image-checks.json', 'bodart-louis-xiv-v1-image-checks.json'),
                             ('data/bodart/louis-xiv-v1/aliases.json', 'bodart-louis-xiv-v1-aliases.json'),
                             ('data/bodart/louis-xiv-v1/cohort.json', 'bodart-louis-xiv-v1-cohort.json')]:
            self.assertIn('../downloads/' + name, page)
            self.assertEqual((self.out / 'downloads' / name).read_bytes(), (ROOT / source).read_bytes())
        sources = (self.out / 'sources.html').read_text()
        self.assertIn('data/bodart/louis-xiv-v1/sources.json', sources)
        for source in read_json(ROOT / 'data/bodart/louis-xiv-v1/sources.json')['sources']:
            self.assertIn('id="' + source['id'] + '"', sources)
        self.assertIn('artifacts-bodart-louis-xiv-v1.html', (self.out / 'research.html').read_text())

    def test_page_readings_show_counts_and_retain_their_scans(self):
        page = (self.out / 'results/artifacts-bodart-page-readings-v1.html').read_text()
        for text in ('All 293 land battles', '129 battles', '21 battles already in v6', 'Francavilla', 'Komorn', 'Melegnano',
                     'Two commanders on one side'):
            self.assertIn(text, page)
        for source, name in [('artifacts/bodart-page-readings-v1.csv', 'bodart-page-readings-v1.csv'),
                             ('artifacts/bodart-page-readings-v1-corrections.csv', 'bodart-page-readings-v1-corrections.csv'),
                             ('artifacts/bodart-page-readings-v1-v6-changes.csv', 'bodart-page-readings-v1-v6-changes.csv'),
                             ('data/bodart/page-readings-v1/image-checks.json', 'bodart-page-readings-v1-image-checks.json')]:
            self.assertIn('../downloads/' + name, page)
            self.assertEqual((self.out / 'downloads' / name).read_bytes(), (ROOT / source).read_bytes())
        sources = (self.out / 'sources.html').read_text()
        self.assertIn('data/bodart/page-readings-v1/sources.json', sources)
        for source in read_json(ROOT / 'data/bodart/page-readings-v1/sources.json')['sources']:
            self.assertIn('id="' + source['id'] + '"', sources)
        self.assertIn('artifacts-bodart-page-readings-v1.html', (self.out / 'research.html').read_text())

    def test_era_slope_experiment_shows_results_and_downloads(self):
        page = (self.out / 'results/artifacts-bodart-era-slope-v1.html').read_text()
        for text in ('624', '0.676997', '0.685216', '0.622718', '0.621892', '17th_c_1619_1699', 'napoleonic_1791_1815'):
            self.assertIn(text, page)
        for source, name in [('artifacts/bodart-era-slope-v1.csv', 'bodart-era-slope-v1.csv'),
                             ('data/bodart/era-slope-v1/cohort.json', 'bodart-era-slope-v1-cohort.json')]:
            self.assertIn('../downloads/' + name, page)
            self.assertEqual((self.out / 'downloads' / name).read_bytes(), (ROOT / source).read_bytes())
        self.assertIn('artifacts-bodart-era-slope-v1.html', (self.out / 'research.html').read_text())

    def test_graded_vs_binary_shows_head_to_head_and_downloads(self):
        page = (self.out / 'results/artifacts-bodart-graded-vs-binary-v1.html').read_text()
        for text in ('409', '0.592355', '0.602918', '0.7498', '0.7358', '0.659032', 'g_comp_nested'):
            self.assertIn(text, page)
        for source, name in [('artifacts/bodart-graded-vs-binary-v1.csv', 'bodart-graded-vs-binary-v1.csv'),
                             ('data/bodart/graded-vs-binary-v1/cohort.json', 'bodart-graded-vs-binary-v1-cohort.json')]:
            self.assertIn('../downloads/' + name, page)
            self.assertEqual((self.out / 'downloads' / name).read_bytes(), (ROOT / source).read_bytes())
        self.assertIn('artifacts-bodart-graded-vs-binary-v1.html', (self.out / 'research.html').read_text())

    def test_bodart_wins_above_average_report_and_downloads(self):
        page = (self.out / 'results/artifacts-bodart-wins-above-average-v1.html').read_text()
        for text in ('Wins above average', 'Average commander', 'Napoleon', 'Do the wins hold up in other years', 'Without nations', 'not wins above replacement'):
            self.assertIn(text, page)
        for source, name in (('artifacts/bodart-wins-above-average-v1.csv', 'bodart-wins-above-average-v1.csv'),
                             ('artifacts/bodart-wins-above-average-v1.json', 'bodart-wins-above-average-v1.json'),
                             ('data/bodart/wins-above-average-v1/simulation.json', 'bodart-wins-above-average-v1-simulation.json')):
            self.assertIn('../downloads/' + name, page)
            self.assertEqual((self.out / 'downloads' / name).read_bytes(), (ROOT / source).read_bytes())
        self.assertIn('artifacts-bodart-wins-above-average-v1.html', (self.out / 'research.html').read_text())

    def test_bodart_forward_test_report_and_downloads(self):
        page = (self.out / 'results/artifacts-bodart-forward-test-v1.html').read_text()
        for text in ('Do commander names help when only earlier years are known?', 'Gain from names', 'shuffled lists', 'Do ratings from earlier years hold?', 'Napoleon', 'What the test could show'):
            self.assertIn(text, page)
        for source, name in (('artifacts/bodart-forward-test-v1.csv', 'bodart-forward-test-v1.csv'), ('artifacts/bodart-forward-test-v1.json', 'bodart-forward-test-v1.json'),
                             ('data/bodart/forward-test-v1/simulation.json', 'bodart-forward-test-v1-simulation.json')):
            self.assertIn('../downloads/' + name, page)
            self.assertEqual((self.out / 'downloads' / name).read_bytes(), (ROOT / source).read_bytes())
        self.assertIn('artifacts-bodart-forward-test-v1.html', (self.out / 'research.html').read_text())
        self.assertIn('id="a-closer-look"', page)

    def test_bodart_army_sizes_report_and_downloads(self):
        page = (self.out / 'results/artifacts-bodart-army-sizes-v1.html').read_text()
        for text in ('How much do the ratings depend on exact army sizes?', 'the whole difference', 'Who depends most on exact sizes', 'The real sizes of other books', 'Napoleon', 'What the test could show'):
            self.assertIn(text, page)
        for source, name in (('artifacts/bodart-army-sizes-v1.csv', 'bodart-army-sizes-v1.csv'), ('artifacts/bodart-army-sizes-v1.json', 'bodart-army-sizes-v1.json'),
                             ('data/bodart/army-sizes-v1/simulation.json', 'bodart-army-sizes-v1-simulation.json')):
            self.assertIn('../downloads/' + name, page)
            self.assertEqual((self.out / 'downloads' / name).read_bytes(), (ROOT / source).read_bytes())
        self.assertIn('artifacts-bodart-army-sizes-v1.html', (self.out / 'research.html').read_text())
        self.assertIn('id="the-real-sizes-of-other-books"', page)

    def test_harbottle_check_report_downloads_and_source(self):
        page = (self.out / 'results/artifacts-harbottle-check-v1.html').read_text()
        for text in ('enough to judge commanders before 1789?', 'New and usable', 'Battles that would count', 'How far the two books agree', 'Werben', 'Primary-verified'):
            self.assertIn(text, page)
        self.assertIn('../downloads/harbottle-check-v1.csv', page)
        for source, name in (('artifacts/harbottle-check-v1.csv', 'harbottle-check-v1.csv'), ('data/harbottle/v1/battles.json', 'harbottle-check-v1-battles.json')):
            self.assertEqual((self.out / 'downloads' / name).read_bytes(), (ROOT / source).read_bytes())
        sources = (self.out / 'sources.html').read_text()
        for source in read_json(ROOT / 'data/harbottle/v1/sources.json')['sources']:
            self.assertIn('id="' + source['id'] + '"', sources)
            self.assertIn(source['sha256'], sources)
        self.assertIn('artifacts-harbottle-check-v1.html', (self.out / 'research.html').read_text())

    def test_bodart_v8_report_downloads_and_scans(self):
        page = (self.out / 'results/artifacts-bodart-ratings-v8.html').read_text()
        for text in ('Commander names help to predict battles the model had never seen', '95% range of ranks', 'Napoleon', 'Marlborough', '995', '1,042', 'other decades', 'Commanders v7 did not rank'):
            self.assertIn(text, page)
        for source in ('artifacts/bodart-ratings-v8.csv', 'artifacts/bodart-ratings-v8.json'):
            name = Path(source).name
            self.assertIn('../downloads/' + name, page)
            self.assertEqual((self.out / 'downloads' / name).read_bytes(), (ROOT / source).read_bytes())
        for name in ('cohort', 'names', 'page-readings', 'page-battles', 'joint-readings', 'joint-commands'):
            self.assertEqual((self.out / f'downloads/bodart-ratings-v8-{name}.json').read_bytes(), (ROOT / f'data/bodart/ratings-v8/{name}.json').read_bytes())
        sources = (self.out / 'sources.html').read_text()
        for source in read_json(ROOT / 'data/bodart/ratings-v8/sources.json')['sources']:
            self.assertIn('id="' + source['id'] + '"', sources)
        self.assertIn('artifacts-bodart-ratings-v8.html', (self.out / 'research.html').read_text())

    def test_bodart_v7_report_downloads_and_scans(self):
        page = (self.out / 'results/artifacts-bodart-ratings-v7.html').read_text()
        for text in ('Napoleon', 'Rank without nation', 'Shuffles beaten', '888', '1,041', 'battles it had never seen', 'other decades'):
            self.assertIn(text, page)
        for source in ('artifacts/bodart-ratings-v7.csv', 'artifacts/bodart-ratings-v7.json'):
            name = Path(source).name
            self.assertIn('../downloads/' + name, page)
            self.assertEqual((self.out / 'downloads' / name).read_bytes(), (ROOT / source).read_bytes())
        for name in ('cohort', 'index', 'readings', 'losses', 'identities', 'nations'):
            self.assertIn(f'../downloads/bodart-ratings-v7-{name}.json', page)
            self.assertEqual((self.out / f'downloads/bodart-ratings-v7-{name}.json').read_bytes(),
                             (ROOT / f'data/bodart/ratings-v7/{name}.json').read_bytes())
        sources = (self.out / 'sources.html').read_text()
        for source in read_json(ROOT / 'data/bodart/ratings-v7/sources.json')['sources']:
            self.assertIn('id="' + source['id'] + '"', sources)
        self.assertIn('artifacts-bodart-ratings-v7.html', (self.out / 'research.html').read_text())

    def test_bodart_nation_drift_report_and_downloads(self):
        page = (self.out / 'results/artifacts-bodart-nation-drift-v1.html').read_text()
        for text in ('Worlds beaten', 'Highest with drift', 'Rank with drift', 'Shuffles beaten', 'Without the war', 'Ottomans', 'Napoleon'):
            self.assertIn(text, page)
        for source, name in (('artifacts/bodart-nation-drift-v1.csv', 'bodart-nation-drift-v1.csv'),
                             ('artifacts/bodart-nation-drift-v1.json', 'bodart-nation-drift-v1.json'),
                             ('data/bodart/nation-drift-v1/simulation.json', 'bodart-nation-drift-v1-simulation.json')):
            self.assertIn('../downloads/' + name, page)
            self.assertEqual((self.out / 'downloads' / name).read_bytes(), (ROOT / source).read_bytes())
        self.assertIn('artifacts-bodart-nation-drift-v1.html', (self.out / 'research.html').read_text())

    def test_bodart_spreads_report_and_downloads(self):
        page = (self.out / 'results/artifacts-bodart-spreads-v1.html').read_text()
        for text in ('Commanders, lasting', 'One step is worth, in troops', 'Napoleon', 'New rank', '95% range held the truth', 'other decades'):
            self.assertIn(text, page)
        for source, name in (('artifacts/bodart-spreads-v1.csv', 'bodart-spreads-v1.csv'),
                             ('artifacts/bodart-spreads-v1.json', 'bodart-spreads-v1.json'),
                             ('data/bodart/spreads-v1/simulation.json', 'bodart-spreads-v1-simulation.json')):
            self.assertIn('../downloads/' + name, page)
            self.assertEqual((self.out / 'downloads' / name).read_bytes(), (ROOT / source).read_bytes())
        self.assertIn('artifacts-bodart-spreads-v1.html', (self.out / 'research.html').read_text())

    def test_bodart_final_test_report_and_downloads(self):
        page = (self.out / 'results/artifacts-bodart-final-test-v1.html').read_text()
        for text in ('Commander names help to predict battles the model had never seen', 'Is the new model better than v7', 'Waterloo', 'probably luck', 'shuffled names'):
            self.assertIn(text, page)
        for source, name in (('artifacts/bodart-final-test-v1.csv', 'bodart-final-test-v1.csv'),
                             ('artifacts/bodart-final-test-v1.json', 'bodart-final-test-v1.json'),
                             *((f'data/bodart/final-test-v1/{part}.json', f'bodart-final-test-v1-{part}.json') for part in ('battles', 'predictions', 'readings', 'decisions'))):
            self.assertIn('../downloads/' + name, page)
            self.assertEqual((self.out / 'downloads' / name).read_bytes(), (ROOT / source).read_bytes())
        self.assertIn('artifacts-bodart-final-test-v1.html', (self.out / 'research.html').read_text())

    def test_bodart_v6_report_and_downloads(self):
        page = (self.out / 'results/artifacts-bodart-ratings-v6.html').read_text()
        for text in ('Napoleon', 'Rank without nation', 'Shuffles beaten', '674', 'other decades'):
            self.assertIn(text, page)
        for source in ('artifacts/bodart-ratings-v6.csv', 'artifacts/bodart-ratings-v6.json'):
            name = Path(source).name
            self.assertIn('../downloads/' + name, page)
            self.assertEqual((self.out / 'downloads' / name).read_bytes(), (ROOT / source).read_bytes())
        for name in ('cohort', 'identities', 'corrections', 'nations', 'left-out'):
            self.assertEqual((self.out / f'downloads/bodart-ratings-v6-{name}.json').read_bytes(),
                             (ROOT / f'data/bodart/ratings-v6/{name}.json').read_bytes())

    def test_bodart_v5_report_stays_available(self):
        v5_page = (self.out / 'results/artifacts-bodart-ratings-v5.html').read_text()
        for text in ('624', '0.621892', '0.685216', '0.7046', '409'):
            self.assertIn(text, v5_page)

    def test_surprise_explorer_links_only_scored_engagements_and_works_as_static_html(self):
        from generalship.napoleonic_surprises import RUN
        ids = {p['battle_id'] for p in read_json(ROOT / RUN)['populations']['primary']['leave_campaign_out']['predictions']}
        page = (self.out / 'napoleonic/surprises.html').read_text()
        self.assertEqual(set(re.findall('id="battle-([^"]+)"', page)), ids)
        self.assertEqual(page.count('class="sx-battle"'), 194)
        self.assertIn('194/273 development engagements', page)
        self.assertIn('79 lack an eligible pair', page)
        self.assertIn('not validated historical win probabilities', page)
        self.assertIn('<noscript>', page)
        for bid in read_json(ROOT / 'data/napoleonic/cohort-v1.json')['battle_ids']:
            dossier = (self.out / f'napoleonic/engagements/{bid}.html').read_text()
            self.assertEqual(f'../surprises.html?q={bid}#battle-{bid}' in dossier, bid in ids)
        self.assertIn('surprises.html', (self.out / 'napoleonic/index.html').read_text())

    def test_surprise_cards_keep_winner_orientation_and_original_strength_labels(self):
        from generalship.napoleonic_surprises import DATA
        page = (self.out / 'napoleonic/surprises.html').read_text()
        for e in read_json(ROOT / DATA)['entries']:
            if not e['eligible']:
                continue
            card = re.search('<article class="sx-battle" id="battle-' + e['battle_id'] + '"(.*?)</article>', page, re.S).group(1)
            for side in ('A', 'B'):
                self.assertIn(html.escape(e['sides'][side]['printed']), card)
            self.assertIn(f'engagements/{e["battle_id"]}.html#dimension-strength', card)
            self.assertIn(f'engagements/{e["battle_id"]}.html#dimension-outcome', card)
            self.assertIn('/blob/abc123/' + DATA, card)
        self.assertTrue((self.out / 'napoleonic/surprises.css').is_file())
        self.assertTrue((self.out / 'napoleonic/surprises.js').is_file())

    def test_a_claim_shows_its_passage_source_and_hash(self):
        page = (self.out / 'engagements/VA111.html').read_text(encoding='utf-8')
        sha = read_json(ROOT / 'data/sources.json')['sources']
        source = next(s for s in sha if s['id'] == 'arnold-cwsac-forces')
        self.assertIn('<blockquote>8,500</blockquote>', page)
        self.assertIn(source['sha256'][:12], page)
        self.assertIn('https://github.com/masonpetrosky/generalship/blob/abc123/' + source['path'], page)

    def test_napoleonic_cohort_and_complete_groups_are_browsable(self):
        cohort = read_json(ROOT / 'data/napoleonic/cohort-v1.json')
        entries = {e['id']: e for e in read_json(ROOT / 'data/napoleonic/frame-v1.json')['entries']}
        pages = self.out / 'napoleonic'
        self.assertEqual({p.stem for p in (pages / 'engagements').glob('*.html')}, set(cohort['battle_ids']))
        self.assertEqual({p.stem for p in (pages / 'campaigns').glob('*.html')},
                         {slug(group) for group in cohort['campaign_groups']})
        index = (pages / 'engagements.html').read_text()
        for b in cohort['battle_ids']:
            group = entries[b]['campaign_group']
            self.assertIn(f'engagements/{b}.html', index)
            self.assertIn(f'engagements/{b}.html', (pages / 'campaigns' / f'{slug(group)}.html').read_text())
        overview = (pages / 'index.html').read_text()
        self.assertIn('325/325 draft dossiers', overview)
        self.assertIn('16 campaign groups', overview)

    def test_every_napoleonic_claim_preserves_value_rationale_and_passages(self):
        ids = read_json(ROOT / 'data/napoleonic/cohort-v1.json')['battle_ids']
        sources = {s['id']: s for s in read_json(ROOT / 'data/sources.json')['sources']}
        statuses = Counter()
        for b in ids:
            d = read_json(ROOT / f'data/napoleonic/evidence/{b}.json')
            path = self.out / f'napoleonic/engagements/{b}.html'
            rendered = path.read_text()
            self.assertIn('Draft claims are not admitted predictors', rendered)
            self.assertNotIn('Latest Civil War rating run', rendered)
            self.assertIn('Unestablished', rendered)
            for c in d['claims']:
                with self.subTest(battle=b, claim=c['id']):
                    self.assertIn(f'claim-{c["id"]}', self.pages[path].ids)
                    self.assertIn(html.escape(c['rationale']), rendered)
                    if c['value'] is None:
                        self.assertIn('Unknown — not established by the inspected evidence.', rendered)
                    else:
                        self.assertIn(html.escape(c['value']), rendered)
                    for cite in c['citations']:
                        src = sources[cite['source_id']]
                        self.assertIn(html.escape(cite['quote']), rendered)
                        self.assertIn(f'../../sources.html#{cite["source_id"]}', rendered)
                        self.assertIn(src['sha256'], rendered)
                        self.assertIn('/blob/abc123/' + src['path'], rendered)
                statuses[c['status']] += 1
        self.assertEqual(statuses, {'supported': 3621, 'disputed': 140, 'unknown': 1085})

    def test_napoleonic_force_labels_preserve_both_compiler_orientations(self):
        ids = set(read_json(ROOT / 'data/napoleonic/cohort-v1.json')['battle_ids'])
        entries = [e for e in read_json(ROOT / 'data/napoleonic/frame-v1.json')['entries'] if e['id'] in ids]
        for orientation in ['winner', 'loser']:
            e = next(e for e in entries if e['french_side'] == orientation)
            page = (self.out / f'napoleonic/engagements/{e["id"]}.html').read_text()
            self.assertIn('<td>A</td><td>' + html.escape(e[f'{orientation}_text']), page)
            self.assertIn('not resolved identities, selected opening strengths or automatic command credit', page)

    def test_measurement_comparisons_cover_exactly_the_two_complete_pilots(self):
        ids = {'B370c', 'B370d', 'B371a', 'B379c', 'B430a', 'B430b', 'B430c', 'B431a',
               'B431b', 'B432a', 'B432b', 'B441a'}
        pages = self.out / 'napoleonic/comparisons'
        self.assertEqual({p.stem for p in pages.glob('*.html')}, ids | {'index'})
        index = (pages / 'index.html').read_text()
        self.assertIn('12 engagements · 24 sides', index)
        self.assertIn('do not estimate corpus-wide feasibility', index)
        for b in read_json(ROOT / 'data/napoleonic/cohort-v1.json')['battle_ids']:
            dossier = (self.out / f'napoleonic/engagements/{b}.html').read_text()
            self.assertEqual(f'../comparisons/{b}.html' in dossier, b in ids)
            if b in ids:
                self.assertIn(f'{b}.html', index)
                page = (pages / f'{b}.html').read_text()
                self.assertIn('both opening mappings unresolved', page)
                self.assertIn('select no model input or commander credit', page)
                self.assertIn('mapping-A', self.pages[pages / f'{b}.html'].ids)
                self.assertIn('mapping-B', self.pages[pages / f'{b}.html'].ids)
                self.assertNotIn('>None<', page)
        self.assertIn('comparisons/index.html', (self.out / 'napoleonic/index.html').read_text())

    def comparison_card(self, battle, observation):
        page = (self.out / f'napoleonic/comparisons/{battle}.html').read_text()
        match = re.search(r'<article class="observation" id="observation-' + re.escape(observation) + r'">(.*?)</article>',
                          page, re.S)
        self.assertIsNotNone(match, (battle, observation))
        return match.group(1), page

    def test_comparisons_keep_every_strength_population_time_and_explicit_gap(self):
        ledger = read_json(ROOT / 'data/napoleonic/ledger-design-v1/examples.json')
        peninsula = read_json(ROOT / 'data/napoleonic/peninsula-1812-measurement-v1/records.json')
        observations = ledger['strength_records'] + [r for r in peninsula['observations'] if r['kind'] == 'strength']
        unknowns = 0
        for r in observations:
            card, page = self.comparison_card(r['battle_id'], r['id'])
            for key in ('population', 'basis', 'state_description', 'boundary_relation', 'derivation',
                        'population_or_scope', 'reported_time', 'source_role', 'note'):
                if r.get(key):
                    self.assertIn(html.escape(r[key]), card, (r['id'], key))
            missing = r['amount']['kind'] == 'unknown' if 'amount' in r else r['value'] is None
            if missing:
                unknowns += 1
                self.assertIn('<h4>Unknown people</h4>', card)
                self.assertNotIn('<h4>0 people</h4>', card)
            for ref in re.findall(r'href="#(passage-\d+)"', card):
                self.assertIn(ref, self.pages[self.out / f'napoleonic/comparisons/{r["battle_id"]}.html'].ids)
        self.assertEqual(len(observations), 82)
        self.assertEqual(unknowns, 9)
        # Source precision, equipment and inhabitants must survive the shared display path.
        for b, rid, label in [('B370d', 'B370d-A-bunbury-more-than', '&gt; 6,000 people'),
                              ('B371a', 'B371a-A-koch-lacour-bound', '≤ 2,400 people'),
                              ('B371a', 'B371a-B-koch-garrison-bound', '&lt; 6,000 people'),
                              ('B379c', 'B379c-B-koch-guns', '4–5 guns'),
                              ('B432b', 'B432b-A-s02', 'About 48,500 people')]:
            card, _ = self.comparison_card(b, rid)
            self.assertIn(f'<h4>{label}</h4>', card)
        inhabitants, _ = self.comparison_card('B379c', 'B379c-B-colletta-inhabitants')
        self.assertIn('town_population', inhabitants)
        self.assertIn('not established as defenders', inhabitants)

    def test_comparisons_keep_every_authority_scope_and_unresolved_identity(self):
        authority = read_json(ROOT / 'data/napoleonic/authority-v1/mappings.json')
        peninsula = read_json(ROOT / 'data/napoleonic/peninsula-1812-measurement-v1/records.json')
        roles = authority['roles'] + [r for r in peninsula['observations'] if r['kind'] == 'authority']
        self.assertEqual(len(roles), 73)
        for r in roles:
            card, _ = self.comparison_card(r['battle_id'], r['id'])
            for key in ('actor_label', 'authority_type', 'force_scope', 'population_or_scope', 'reported_time', 'note'):
                if key in r:
                    self.assertIn(html.escape(r[key]), card, (r['id'], key))
            self.assertIn('<dt>Resolved person identity</dt><dd><span class="muted">Unestablished</span>', card)
        franceschi, _ = self.comparison_card('B371a', 'B371a-A-capitulation-franceschi')
        self.assertIn('delegated_negotiation', franceschi)
        self.assertIn('do not establish exclusive siege command', franceschi)

    def test_comparison_observations_link_to_their_own_exact_passages_and_hashes(self):
        sources = {s['id']: s for s in read_json(ROOT / 'data/sources.json')['sources']}
        ledger = read_json(ROOT / 'data/napoleonic/ledger-design-v1/examples.json')
        authority = read_json(ROOT / 'data/napoleonic/authority-v1/mappings.json')
        peninsula = read_json(ROOT / 'data/napoleonic/peninsula-1812-measurement-v1/records.json')
        groups = [(ledger['strength_records'], None), (authority['roles'], authority['passages']),
                  (peninsula['observations'], peninsula['passages'])]
        for records, passages in groups:
            indexed = {p['id']: p for p in passages} if passages else None
            for r in records:
                card, page = self.comparison_card(r['battle_id'], r['id'])
                linked = [re.search(r'<article class="passage" id="' + pid + r'">(.*?)</article>', page, re.S).group(1)
                          for pid in re.findall(r'href="#(passage-\d+)"', card)]
                for evidence in r['evidence']:
                    passage = indexed[evidence] if indexed else evidence
                    cite = passage['citation']
                    src = sources[cite['source_id']]
                    matches = [p for p in linked if '<blockquote>' + html.escape(cite['quote']) + '</blockquote>' in p
                               and html.escape(cite['source_id']) in p and html.escape(cite['locator']) in p]
                    self.assertTrue(matches, r['id'])
                    block = matches[0]
                    self.assertIn(src['sha256'], block)
                    self.assertIn('/blob/abc123/' + src['path'], block)
                    image_id = passage.get('facsimile_source_id') or passage.get('image_source_id')
                    if image_id:
                        image = sources[image_id]
                        self.assertIn(image['sha256'], block)
                        self.assertIn('/blob/abc123/' + image['path'], block)
                if not r['evidence']:
                    self.assertIn('Explicit evidence gap; no supporting passage indexed.', card)

    def test_comparison_findings_preserve_disagreements_and_non_admitted_arithmetic(self):
        ledger = read_json(ROOT / 'data/napoleonic/ledger-design-v1/examples.json')
        authority = read_json(ROOT / 'data/napoleonic/authority-v1/mappings.json')
        boundaries = read_json(ROOT / 'data/napoleonic/boundaries-v1/records.json')
        peninsula = read_json(ROOT / 'data/napoleonic/peninsula-1812-measurement-v1/records.json')
        for records in (ledger['discrepancies'], ledger['sum_proposals'], authority['reconciliations'],
                        boundaries['scenarios'], boundaries['membership_cases'], peninsula['co_reports'], peninsula['arithmetic_checks']):
            for r in records:
                path = self.out / f'napoleonic/comparisons/{r["battle_id"]}.html'
                self.assertIn('record-' + r['id'], self.pages[path].ids)
                if r.get('note'):
                    self.assertIn(html.escape(r['note']), path.read_text())
        rodrigo = (self.out / 'napoleonic/comparisons/B430a.html').read_text()
        self.assertIn('Not a candidate strength.', rodrigo)
        self.assertIn('No local strength-role association indexed for this entry.', rodrigo)
        gaeta = (self.out / 'napoleonic/comparisons/B371a.html').read_text()
        self.assertIn('same-side status', gaeta.lower())
        self.assertIn('Source labels', gaeta)

    def outcome_card(self, battle, record, kind):
        page = (self.out / f'napoleonic/outcomes/{battle}.html').read_text()
        match = re.search(r'<article class="observation" id="' + kind + '-' + re.escape(record)
                          + r'">(.*?)</article>', page, re.S)
        self.assertIsNotNone(match, (battle, record))
        return match.group(1), page

    def test_outcome_views_keep_separate_complete_pilots_and_navigation(self):
        loss = read_json(ROOT / 'data/napoleonic/loss-pilot-v1/observations.json')
        objective = read_json(ROOT / 'data/napoleonic/objective-pilot-v1/observations.json')
        loss_ids = {e['battle_id'] for e in loss['entries']}
        objective_ids = set(objective['entry_ids'])
        self.assertFalse(loss_ids & objective_ids)
        pages = self.out / 'napoleonic/outcomes'
        self.assertEqual({p.stem for p in pages.glob('*.html')}, loss_ids | objective_ids | {'index', 'losses', 'objectives'})
        index = (pages / 'index.html').read_text()
        self.assertIn('26 of 325 cohort entries', index)
        self.assertIn('do not estimate corpus-wide feasibility', index)
        self.assertIn('proposition counts are not success counts', index)
        self.assertIn('outcomes/index.html', (self.out / 'napoleonic/index.html').read_text())
        for b in read_json(ROOT / 'data/napoleonic/cohort-v1.json')['battle_ids']:
            dossier = (self.out / f'napoleonic/engagements/{b}.html').read_text()
            self.assertEqual(f'../outcomes/{b}.html' in dossier, b in loss_ids | objective_ids)
            if b in loss_ids | objective_ids:
                page = (pages / f'{b}.html').read_text()
                self.assertIn(f'../engagements/{b}.html', page)
                self.assertIn('side-A', self.pages[pages / f'{b}.html'].ids)
                self.assertIn('side-B', self.pages[pages / f'{b}.html'].ids)
                self.assertNotIn('>None<', page)
                self.assertIn('no common grade or commander credit', page)
        for year, path in [(1805, 'losses'), (1806, 'objectives')]:
            campaign = (self.out / f'napoleonic/campaigns/third-coalition-{year}.html').read_text()
            self.assertIn(f'../outcomes/{path}.html', campaign)

    def test_loss_view_preserves_all_quantities_scopes_unknowns_and_conditions(self):
        data = read_json(ROOT / 'data/napoleonic/loss-pilot-v1/observations.json')
        count = 0
        for e in data['entries']:
            page = (self.out / f'napoleonic/outcomes/{e["battle_id"]}.html').read_text()
            for _side, r in e['sides'].items():
                for field in ('time_scope', 'population_scope'):
                    self.assertIn(html.escape(r[field].replace('_', ' ')), page)
                for note in r['notes']:
                    self.assertIn(html.escape(note), page)
                for q in r['quantities']:
                    count += 1
                    card, _ = self.outcome_card(e['battle_id'], q['id'], 'quantity')
                    for field in ('literal', 'population', 'qualifier', 'basis'):
                        value = q[field] if field == 'literal' else q[field].replace('_', ' ')
                        self.assertIn(html.escape(value), card, (q['id'], field))
                    self.assertIn(f'{q["value"]:,} {q["unit"].replace("_", " ")}', card)
                    if q.get('note'):
                        self.assertIn(html.escape(q['note']), card)
                    for field in ('explicit_subset_denominator', 'direct_source_denominator'):
                        if field in q:
                            self.assertIn(html.escape(q[field]['literal']), card)
                            self.assertIn(html.escape(q[field]['population'].replace('_', ' ')), card)
                    for pid in q['evidence']:
                        self.assertIn(f'href="#passage-{pid}"', card)
                condition = r['surrender_condition']
                if condition:
                    self.assertIn(html.escape(condition['kind'].replace('_', ' ')), page)
                    if condition.get('note'):
                        self.assertIn(html.escape(condition['note']), page)
        self.assertEqual(count, 140)
        unknown = (self.out / 'napoleonic/outcomes/B368d.html').read_text()
        self.assertEqual(unknown.count('Unknown numerical loss.'), 2)
        self.assertNotIn('4,000 people</h4>', unknown)
        self.assertIn('conditional free withdrawal no capture count', unknown)
        wertingen = (self.out / 'napoleonic/outcomes/B363a.html').read_text()
        self.assertIn('About 500 people', wertingen)
        self.assertIn('Officer subset: 52 people', wertingen)
        self.assertIn('Guns: 6 guns', wertingen)

    def test_loss_view_preserves_category_denominators_arithmetic_and_dossier_disputes(self):
        index = (self.out / 'napoleonic/outcomes/losses.html').read_text()
        self.assertIn('35/44 sides', index)
        self.assertIn('14/22 pairs', index)
        self.assertIn('<td>Killed and wounded</td><td>16/44</td><td>6/22</td>', index)
        self.assertIn('<td>Prisoners / captured</td><td>15/44</td><td>1/22</td>', index)
        self.assertIn('<td>Killed</td><td>0/44</td><td>0/22</td>', index)
        data = read_json(ROOT / 'artifacts/napoleonic-1805-loss-pilot-v1.json')
        for r in data['profile']['percent_checks']:
            page = (self.out / f'napoleonic/outcomes/{r["battle_id"]}.html').read_text()
            self.assertIn(html.escape(r['interpretation']), page)
            self.assertIn(f'<dt>Printed minus implied (percentage points)</dt><dd>{r["printed_minus_implied_pp"]}</dd>', page)
        for e in data['observations']['entries']:
            page = (self.out / f'napoleonic/outcomes/{e["battle_id"]}.html').read_text()
            for side in e['sides'].values():
                for rule in side['source_arithmetic']:
                    self.assertIn(html.escape(rule['interpretation']), page)
                    for qid in rule['parts'] + [rule['total']]:
                        self.assertIn(f'href="#quantity-{qid}"', page)
            for claim in e['existing_dossier']['outcome_claims']:
                self.assertIn(f'../engagements/{e["battle_id"]}.html#claim-{claim["claim_id"]}', page)
                self.assertIn(f' · {claim["status"]}</li>', page)
        self.assertEqual(len(data['profile']['existing_disputed_outcome_pointers']), 3)

    def test_objective_view_keeps_all_propositions_criteria_windows_and_evidence_roles(self):
        data = read_json(ROOT / 'data/napoleonic/objective-pilot-v1/observations.json')
        missing = 0
        for r in data['components']:
            card, page = self.outcome_card(r['battle_id'], r['id'], 'component')
            for field in ('objective', 'precedence_note', 'criterion_note', 'observed_result', 'result_window'):
                self.assertIn(html.escape(r[field]), card, (r['id'], field))
            for field in ('statement_kind', 'scope_level', 'reported_precedence', 'recording_provenance'):
                self.assertIn(html.escape(r[field].replace('_', ' ')), card, (r['id'], field))
            for limit in r['limits']:
                self.assertIn(html.escape(limit), card)
            if r['success_criterion'] is None:
                missing += 1
                self.assertIn('<dt>Success criterion</dt><dd><span class="muted">Unestablished</span>', card)
            else:
                self.assertIn(html.escape(r['success_criterion']), card)
            for field, heading in [('objective_evidence', 'Intention evidence'), ('result_evidence', None),
                                   ('context_evidence', 'Context evidence')]:
                for pid in r[field]:
                    self.assertIn(f'href="#passage-{pid}"', card)
                if heading and r[field]:
                    self.assertIn(heading, card)
            for battle in r['related_entries']:
                self.assertIn(f'href="{battle}.html"', card)
            self.assertIn('Unknown criteria or achievement are not failures', page)
        self.assertEqual(len(data['components']), 19)
        self.assertEqual(missing, 8)
        index = (self.out / 'napoleonic/outcomes/objectives.html').read_text()
        for text in ('7/8 sides', '1/8 has only inferred disposition', '0/8 has an adopted objective',
                     '8/19 success criteria', '6/39 adopted passages are OCR-only', '33/39 were checked',
                     'December 1806–February 1807'):
            self.assertIn(text, index)
        gaeta = (self.out / 'napoleonic/outcomes/B371a.html').read_text()
        self.assertIn('component-gaeta-early-defence', gaeta)
        self.assertIn('component-gaeta-hold', gaeta)
        self.assertIn('dix4iait jours*', gaeta)

    def test_outcome_passages_retain_exact_quotes_source_locators_renderings_and_hashes(self):
        sources = {s['id']: s for s in read_json(ROOT / 'data/sources.json')['sources']}
        loss = read_json(ROOT / 'data/napoleonic/loss-pilot-v1/observations.json')
        objective = read_json(ROOT / 'data/napoleonic/objective-pilot-v1/observations.json')
        pages = self.out / 'napoleonic/outcomes'
        cases = [('losses', c['id'], c) for c in loss['conventions']]
        cases += [(e['battle_id'], pid, loss['passages'][pid]) for e in loss['entries'] for pid in e['source_passages']]
        seen = set()
        for b in objective['entry_ids']:
            page = (pages / f'{b}.html').read_text()
            for pid in re.findall(r'<article class="passage" id="passage-([^"]+)"', page):
                cases.append((b, pid, objective['passages'][pid]))
                seen.add(pid)
        self.assertEqual(len(seen), 39)
        self.assertEqual(len(loss['passages']), 72)
        self.assertEqual(len(loss['conventions']), 7)
        for name, pid, r in cases:
            page = (pages / f'{name}.html').read_text()
            block = re.search(r'<article class="passage" id="passage-' + re.escape(pid) + r'">(.*?)</article>', page, re.S).group(1)
            c = r.get('citation', r)
            for field in ('quote', 'source_id', 'section', 'locator'):
                self.assertIn(html.escape(c[field]), block, (name, pid, field))
            self.assertIn('<blockquote>' + html.escape(c['quote']) + '</blockquote>', block)
            self.assertIn(r['raw_sha256'], block)
            if r.get('metadata_sha256'):
                self.assertIn(r['metadata_sha256'], block)
            self.assertIn('/blob/abc123/' + sources[c['source_id']]['path'], block)
            if r.get('english_rendering') or r.get('interpretation_en'):
                self.assertIn(html.escape(r.get('english_rendering') or r['interpretation_en']), block)
            images = r.get('images', [])
            if r.get('image_source_id'):
                images = [{'source_id': r['image_source_id'], 'sha256': r['image_sha256']}]
            self.assertEqual('OCR-only passage.' in block, not images)
            for image in images:
                self.assertIn(image['sha256'], block)
                self.assertIn('/blob/abc123/' + sources[image['source_id']]['path'], block)

    def test_prior_objective_citation_statuses_are_not_promoted_to_new_verification(self):
        data = read_json(ROOT / 'data/napoleonic/objective-pilot-v1/observations.json')
        count = 0
        for r in data['prior_objective_claims']:
            page = (self.out / f'napoleonic/outcomes/{r["battle_id"]}.html').read_text()
            self.assertIn(f'../engagements/{r["battle_id"]}.html#claim-{r["claim_id"]}', page)
            for c in r['citations']:
                count += 1
                self.assertIn(f'Citation {c["citation_index"]}: {c["source_id"]}', page)
                self.assertIn(html.escape(c['note']), page)
                self.assertIn(c['disposition'].replace('_', ' '), page)
        self.assertEqual(count, 49)

    def test_source_counts_include_both_research_cohorts(self):
        class SourceRows(HTMLParser):
            def __init__(self):
                super().__init__()
                self.rows, self.row, self.cell = [], None, None

            def handle_starttag(self, tag, attrs):
                if tag == 'tr':
                    self.row = []
                elif tag == 'td':
                    self.cell = []

            def handle_data(self, data):
                if self.cell is not None:
                    self.cell.append(data)

            def handle_endtag(self, tag):
                if tag == 'td':
                    self.row.append(''.join(self.cell))
                    self.cell = None
                elif tag == 'tr' and self.row:
                    self.rows.append(self.row)

        expected = Counter()
        for cohort_path, directory in [('data/pilot/cohort-v2.json', 'data/evidence'),
                                       ('data/napoleonic/cohort-v1.json', 'data/napoleonic/evidence')]:
            for b in read_json(ROOT / cohort_path)['battle_ids']:
                d = read_json(ROOT / directory / f'{b}.json')
                expected.update(c['source_id'] for claim in d['claims'] for c in claim['citations'])
        parsed = SourceRows()
        parsed.feed((self.out / 'sources.html').read_text())
        counts = {row[0]: int(row[4]) for row in parsed.rows}
        for sid, count in expected.items():
            self.assertEqual(counts[sid], count, sid)
        self.assertEqual(sum(counts.values()), sum(expected.values()))

    def test_nation_confounding_shows_results_and_downloads(self):
        page = (self.out / 'results/artifacts-bodart-nation-confounding-v1.html').read_text()
        for text in ('611 / 624', '0.577792', '0.569362', '0.597146', '0.620371', '86.9%', 'napoleon i'):
            self.assertIn(text, page)
        for source, name in [
            ('artifacts/bodart-nation-confounding-v1.csv', 'bodart-nation-confounding-v1.csv'),
            ('artifacts/bodart-nation-confounding-v1.json', 'bodart-nation-confounding-v1.json'),
            ('data/bodart/nation-confounding-v1/cohort.json', 'bodart-nation-confounding-v1-cohort.json'),
        ]:
            self.assertIn('../downloads/' + name, page)
            self.assertEqual((self.out / 'downloads' / name).read_bytes(), (ROOT / source).read_bytes())

    def test_nation_era_shows_results_and_downloads(self):
        page = (self.out / 'results/artifacts-bodart-nation-era-v1.html').read_text()
        for text in ('611 / 624', '0.577792', '0.586807', '0.565779', '86.2%', 'friedrich ii'):
            self.assertIn(text, page)
        for source, name in [
            ('artifacts/bodart-nation-era-v1.csv', 'bodart-nation-era-v1.csv'),
            ('artifacts/bodart-nation-era-v1.json', 'bodart-nation-era-v1.json'),
            ('data/bodart/nation-era-v1/cohort.json', 'bodart-nation-era-v1-cohort.json'),
        ]:
            self.assertIn('../downloads/' + name, page)
            self.assertEqual((self.out / 'downloads' / name).read_bytes(), (ROOT / source).read_bytes())

    def test_commander_robustness_shows_results_and_downloads(self):
        page = (self.out / 'results/artifacts-bodart-commander-robustness-v1.html').read_text()
        for text in ('Without Napoleon', 'Without the Ottomans', 'Shuffles beaten', '573', '572', 'Gouvion Saint-Cyr'):
            self.assertIn(text, page)
        for source, name in [
            ('artifacts/bodart-commander-robustness-v1.csv', 'bodart-commander-robustness-v1.csv'),
            ('artifacts/bodart-commander-robustness-v1.json', 'bodart-commander-robustness-v1.json'),
            ('data/bodart/commander-robustness-v1/scenarios.json', 'bodart-commander-robustness-v1-scenarios.json'),
            ('data/bodart/commander-robustness-v1/simulation.json', 'bodart-commander-robustness-v1-simulation.json'),
        ]:
            self.assertIn('../downloads/' + name, page)
            self.assertEqual((self.out / 'downloads' / name).read_bytes(), (ROOT / source).read_bytes())


class MarkdownTests(unittest.TestCase):
    def test_tables_lists_and_links(self):
        out = markdown('# T\n\n| A | B |\n| --- | ---: |\n| x | 1 |\n\n- one\n  - two\n- three [l](docs/x.md)\n', lambda t: 'L:' + t)
        self.assertIn('<h1 id="t">T</h1>', out)
        self.assertIn('<td class=n>1</td>', out)
        self.assertIn('<ul><li>one<ul><li>two</li></ul></li><li>three <a href="L:docs/x.md">l</a></li></ul>', out)

    def test_text_is_escaped(self):
        self.assertIn('&lt;script&gt;', markdown('a <script> b', lambda t: t))


if __name__ == '__main__':
    unittest.main()
