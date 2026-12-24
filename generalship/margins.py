"""How clear every victory was, from what both sides lost, and how much every fleet was worth.

The rule was written down in docs/world-ranking-v1.md ("How clear a victory was") before anybody's place under it was known.
Losses come from the tables of the articles and from Bodart's lexicon. Where they say nothing, data/world/margins-v1.json
holds what the introductions of the articles say about the battles of people with a grade in the list of the greatest.
"""

import bisect
import math
import re
from collections import defaultdict
from pathlib import Path

from . import wikitext as wt
from .sources import read_json

HAND = 'data/world/margins-v1.json'
NARROWEST, WIDEST = 0.5, 1.5  # what the least and the most clear victory count
SAID = {'crushing': 1.4, 'clear': 1.0, 'narrow': 0.6}  # what an introduction can say
TIMES = (500, 1500, 1650, 1789, 1816, 1870, 1914, 1939, 1946)  # the same periods as for the size of a battle
LOST = re.compile(r'killed|dead|casualt|wounded|captured|prisoner|losses|missing')
# Words for a share of the army, the worst first. The first that fits counts.
WORDS = ((0.9, re.compile(r'\b(?:all|entire|whole|annihilat\w*|wiped out|total(?:ly)? (?:loss|destr\w+)|destroyed|almost all|nearly all|complete(?:ly)?)\b', re.I)),
         (0.35, re.compile(r'\b(?:heavy|heavier|very high|high|severe|enormous|massive|great|huge|most|many|significant|substantial|considerable|large)\b', re.I)),
         (0.15, re.compile(r'\b(?:moderate|medium|some|several)\b', re.I)),
         (0.03, re.compile(r'\b(?:light|low|lower|minimal|minimum|few|minor|negligible|small|slight|none|insignificant|very little)\b', re.I)))
NOT_THE_ARMY = re.compile(r'civilian|inhabitants|townspeople|villagers|population|non-combatant', re.I)
UNHURT = re.compile(r'damaged|crippled|disabled', re.I)
GONE = re.compile(r'sunk|captured|destroyed|lost|burn|wrecked|scuttled|taken|foundered|aground|blown|surrender', re.I)
LEAST, LEAST_SHIPS = 0.002, 0.25  # a winner who lost nothing is taken to have lost this share of the army or this many ships
# What a ship counts for beside a ship of the line, the first that fits. Everything else counts as one.
SHIPS = ((0.5, re.compile(r'armed boats')),  # armed merchantmen, see wikitext.numbers
         (0.2, re.compile(r'destroyers?|sloops?|brigs?\b|brigantines?|corvettes?|submarines?|u boats?|steamers?|steamboats?|steamships?|xebecs?|avisos?|minelayers?|monitors?')),
         (0.1, re.compile(r'boats?\b|gunboats?|luggers?|bomb|cutters?|launches|barges?|pinnaces?|galiots?|galliots?|trawlers?|minesweepers?|craft|prams?|gigs?|yachts?|schooners?|fire ?ships?|flyboats?')),
         (0.5, re.compile(r'frigates?|cruisers?')))


def ship(words):
    return next((value for value, kind in SHIPS if kind.search(words)), 1.0)


def named_ships(text, year):
    """Every number of ships in a text: (its line, how many, what one of them counts, whether the text says what they were)."""
    out = []
    for line in wt.lines(text):
        for n in wt.numbers(re.sub(r"'''?", '', wt.LINK.sub(r'\1', line)), year):
            if n['kind'] == 'ship':
                out.append((line, n['value'], ship(n['words']), not wt.WHOLE_FLEET.fullmatch(n['words'])))
    return out


def fleet(text, year, size):
    """What the fleet of one side counts for, in ships of the line. 'size' is the number of ships in the table."""
    ships = named_ships(text, year)
    known = [(n, value) for _, n, value, clear in ships if clear]
    if re.search('of the line', ships[0][0] if ships else ''):  # whatever is listed after them without a name of its own was small
        known = known[:1] + [(n, min(value, 0.1) if value == 1 else value) for n, value in known[1:]]
    if not known:
        return size
    rest = size - math.fsum(n for n, _ in known)
    return round(math.fsum(n * value for n, value in known) + (rest if rest > size / 2 else 0), 2)


def toll(text, year):
    """What one side lost according to the table: men and ships, or a word for a share of the army. None where nothing is said."""
    lines = [line for line in wt.lines(text) if not NOT_THE_ARMY.search(line)]
    men = max((n['value'] for line in lines for n in wt.numbers(line, year) if n['kind'] in ('men', 'bare') or LOST.match(n['words'] or '')), default=None)
    ships = [n * value for line, n, value, _ in named_ships(text, year) if GONE.search(line) or not UNHURT.search(line)]
    said = ' '.join(lines)
    return {'men': men, 'ships': math.fsum(ships) if ships else None, 'share': next((share for share, word in WORDS if word.search(said)), None)}


def shares(row, side):
    """The share of its army that one side lost, or None."""
    lost, size = row[f'toll_{side}'], row[f'line_{side}'] or row[f'size_{side}']
    if row['kind'] == 'sea' and row['unit'] == 'ships' and lost['ships'] is not None:
        return min(1.0, lost['ships'] / size)
    if lost['men'] is not None and row['unit'] == 'men':
        return min(1.0, lost['men'] / size)
    return lost['share']


def compare(row):
    """(share of the army the loser lost, how many times the winner's losses) as logarithms; the second is None if unknown. None if nothing is known."""
    if row['result'] == 'draw':
        return None
    won, beaten = ('a', 'b') if row['result'] == 'a' else ('b', 'a')
    w, l = row['toll_' + won], row['toll_' + beaten]
    share, other = shares(row, beaten), shares(row, won)
    at_sea = row['kind'] == 'sea' and row['unit'] == 'ships'
    if at_sea and (w['ships'] is not None or l['ships'] is not None):
        size = row['line_' + beaten] or row['size_' + beaten]
        share = min(1.0, max(l['ships'] or 0, LEAST_SHIPS) / size)
        times = max(l['ships'] or 0, LEAST_SHIPS) / max(w['ships'] or 0, LEAST_SHIPS)
    elif w['men'] is not None and l['men'] is not None:
        least = 1 if at_sea else max(1, LEAST * row['size_' + won])
        times = max(l['men'], 1) / max(w['men'], least)
    elif share is not None and other is not None:
        times = max(share, LEAST) * row['size_' + beaten] / (max(other, LEAST) * row['size_' + won])
    else:
        times = None
    if share is None and times is None:
        return None
    return math.log(max(share, LEAST)) if share is not None else None, math.log(times) if times else None


def ranks(values):
    """Where each value stands among all of them, from 0 to 1. Unknown ones stay unknown."""
    known = sorted(v for v in values if v is not None)
    return [None if v is None else (bisect.bisect_left(known, v) + bisect.bisect_right(known, v)) / 2 / len(known) for v in values]


def by_hand(root):
    path = Path(root) / HAND
    return read_json(path)['margins'] if path.exists() else {}


def fill(rows, hand):
    """Give every row a margin and say where it comes from. A row needs its sizes, its result and both tolls."""
    groups = defaultdict(list)
    for r in rows:
        r['margin'], r['margin_from'] = 1.0, ''
        if found := compare(r):
            groups[bisect.bisect(TIMES, r['year']), r['kind']].append((r, *found))
    for members in groups.values():
        share, times = (ranks([m[k] for m in members]) for k in (1, 2))
        both = [None if t is None else t if s is None else (s + t) / 2 for s, t in zip(share, times)]
        for (r, *_), s, place in zip(members, share, ranks(both)):
            if place is not None:
                r['margin'], r['margin_from'] = NARROWEST + (WIDEST - NARROWEST) * place, 'losses'
            else:
                r['margin'], r['margin_from'] = 1 + (s - 0.5) * (WIDEST - NARROWEST) / 2, 'one side'
    for r in rows:
        if r['margin_from'] != 'losses' and r['result'] != 'draw' and r['page'] in hand:
            r['margin'], r['margin_from'] = SAID[hand[r['page']]], 'introduction'
        r['margin'] = round(r['margin'], 2)
