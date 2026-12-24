"""Which of the greatest generals fought each other most often, and how that ended.

A meeting is a battle in which one of the two was in charge on one side and the other one on the other side. Two of the
greatest generals count as rivals from three meetings on, if in at least one of them each was in charge alone: otherwise
every pair out of two committees of commanders would be a rivalry. Famous duels that were settled in one or two battles
have a story in data/world/rivals-v1.json, which is a choice of ours.
"""

import math
from types import SimpleNamespace

from .sources import read_json

STORIES = 'data/world/rivals-v1.json'
OFTEN = 3  # meetings that make a rivalry


def meetings(first, second):
    """The battles between two generals as the first one saw them, oldest first."""
    return [f for f in first.fights if any(key == second.key for key, _ in f.foes)]


def pair(first, second):
    fights = meetings(first, second)
    if sum(f.result == 'won' for f in fights) < sum(f.result == 'lost' for f in fights):
        first, second = second, first
        fights = meetings(first, second)
    own = {(f.name, f.year) for f in fights if len(f.foes) == 1}
    alone = sum((f.name, f.year) in own and len(f.foes) == 1 for f in meetings(second, first))
    return SimpleNamespace(first=first, second=second, fights=fights, alone=alone, won=sum(f.result == 'won' for f in fights), lost=sum(f.result == 'lost' for f in fights),
                           drawn=sum(f.result == 'undecided' for f in fights), expected=math.fsum(f.chance for f in fights))


def often(greatest):
    """Everybody who met at least three times, most meetings first, then the higher places."""
    by_key, places = {x.key: x.general for x in greatest}, {x.key: x.place for x in greatest}
    met = {tuple(sorted((x.key, key), key=places.__getitem__)) for x in greatest for f in x.general.fights for key, _ in f.foes if key in by_key and key != x.key}
    found = [p for a, b in met if len((p := pair(by_key[a], by_key[b])).fights) >= OFTEN and p.alone]
    return sorted(found, key=lambda p: (-len(p.fights), sorted((places[p.first.key], places[p.second.key]))))


def told(root, world):
    """The rivalries with a story, in the order of the file, which goes by time."""
    by_key = {g.key: g for g in world.generals}
    found = []
    for story in read_json(root / STORIES)['stories']:
        p = pair(*(by_key[key] for key in story['generals']))
        p.text = [paragraph['text'] for paragraph in story['story']]
        p.note = story.get('note', '')
        found.append(p)
    return found
