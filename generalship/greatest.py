"""The greatest generals: battles, wars and what changed, put together.

The battle part is the score of the ranking by battles (world_ranking.py). The other two are judgements, given with a fixed scale
(docs/greatest-generals-v1.md) and kept in data/world/grades-v1.json. This module only adds them up; it judges nobody.
"""

import argparse
import csv
import io
import math
from pathlib import Path
from types import SimpleNamespace

from . import bodart_common as bc
from . import world_ranking as wr
from .sources import read_json

GRADES = 'data/world/grades-v1.json'
REPORT = 'artifacts/greatest-generals.md'
TABLE = 'artifacts/greatest-generals.csv'
WEIGHTS = {'battles': 0.40, 'wars': 0.35, 'change': 0.25}
HALF = 3  # a battle score of 3 gives half of the 10 points
APART = 3  # two grades this far apart are looked at again
MIDDLE, SPREAD = 50, 15  # the scale of the total


def battle_points(score):
    return 10 * score / (abs(score) + HALF)


def grade(entry):
    """The two judgements that count: settled by a second look, or the average of both graders."""
    if 'settled' in entry:
        return tuple(map(float, entry['settled']))
    first, second = entry['first'], entry['second']
    bc.require(all(abs(a - b) < APART for a, b in zip(first, second)), f'grades too far apart: {entry}')
    return tuple((a + b) / 2 for a, b in zip(first, second))


def standard(values):
    mean = math.fsum(values) / len(values)
    spread = math.sqrt(math.fsum((v - mean) ** 2 for v in values) / len(values))
    return [(v - mean) / spread for v in values]


def total(parts):
    """The weighted sum for each person, after every part got the same average and spread."""
    alike = {k: standard([p[k] for p in parts]) for k in WEIGHTS}
    return [MIDDLE + SPREAD * math.fsum(w * alike[k][n] for k, w in WEIGHTS.items()) for n in range(len(parts))]


def load(root, world):
    """The graded generals, best first. Each keeps everything the ranking by battles knows."""
    grades, by_key = read_json(Path(root) / GRADES)['grades'], {g.key: g for g in world.generals}
    keys = sorted(grades)
    parts = []
    for key in keys:
        wars, change = grade(grades[key])
        parts.append({'battles': battle_points(by_key[key].score), 'wars': wars, 'change': change})
    found = [SimpleNamespace(general=by_key[k], key=k, reason=grades[k]['reason'], total=round(t, 2), place=0, **p) for k, p, t in zip(keys, parts, total(parts))]
    found.sort(key=lambda x: (-x.total, x.general.place))
    for place, x in enumerate(found, 1):
        x.place = place
    return found


def points(x):
    """A part from -10 to 10 as a whole number, with a real minus sign."""
    return f'{math.floor(x + .5):d}'.replace('-', '−')


def render_report(found, world):
    lines = [f'| {x.place} | {x.general.name} | {x.reason} | {x.total:.0f} | {points(x.battles)} | {points(x.wars)} | {points(x.change)} |' for x in found]
    return (f'# The {len(found)} greatest generals\n\n'
            f'[On the website]({wr.WEBSITE}greatest.html) every general has a page with all battles.\n\n'
            'Three things count: how much better they did in battle than expected (40%), whether they won their wars (35%), and what their wars changed (25%). The first comes from '
            f'[the ranking by battles](ranking.md), which holds {len(world.generals):,} generals. The other two are our own judgement on a fixed scale from −10 to 10. '
            '[How we graded](../docs/greatest-generals-v1.md)\n\n'
            '| Place | General | Why | Total | Battles | Wars | What changed |\n|---:|---|---|---:|---:|---:|---:|\n' + '\n'.join(lines) + '\n')


def render_table(found):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow('place general who total battles wars what_changed place_by_battles reason'.split())
    for x in found:
        writer.writerow([x.place, x.general.name, x.general.who, f'{x.total:.1f}', f'{x.battles:.1f}', f'{x.wars:g}', f'{x.change:g}', x.general.place, x.reason])
    return out.getvalue()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args(argv)
    world = wr.load(args.root)
    found = load(args.root, world)
    for path, text in ((REPORT, render_report(found, world)), (TABLE, render_table(found))):
        if args.write:
            (args.root / path).write_text(text, encoding='utf-8')
        bc.require((args.root / path).read_text(encoding='utf-8') == text, 'out of date: ' + path)
    print(f'Greatest generals: {len(found)} graded, led by ' + ', '.join(x.general.name for x in found[:5]))


if __name__ == '__main__':
    main()
