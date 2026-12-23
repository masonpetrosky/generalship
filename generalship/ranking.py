"""The full ranking: every rated commander in one list. It fits nothing; it only puts saved results in order.

The reports on ratings v8 and on wins above average keep commanders apart whom no chain of battles links.
This list puts them together all the same, on the assumption that an average commander was equally good everywhere.
"""

import argparse
import csv
import io
from pathlib import Path
from typing import NamedTuple
from urllib.parse import quote

from . import bodart_common as bc
from .bodart_explorer import anchor
from .sources import read_csv

WINS = 'artifacts/bodart-wins-above-average-v1.csv'
REPORT = 'artifacts/ranking.md'
TABLE = 'artifacts/ranking.csv'
WEBSITE = 'https://masonpetrosky.github.io/generalship/'
EXPLORER = WEBSITE + 'bodart/explorer.html'
UNNAMED = 'Allies (nations not named)'
IN_README = 20
MIDDLE = 50, 120
FOR_GITHUB = f'[On the website]({WEBSITE}ranking.html) you can sort the list by any column.'
FOR_WEBSITE = 'Click a column heading to sort the list.'


class Commander(NamedTuple):
    place: int
    name: str
    nations: str
    first_year: int
    last_year: int
    battles: int
    wins: int
    above: float
    low: float
    high: float
    rating: float
    group: int
    label: str


def nations(text):
    """Without "nations not named" where a nation is named."""
    found = text.split('; ')
    return ', '.join([n for n in found if n != UNNAMED] or found)


def load(root):
    saved = sorted(read_csv(Path(root) / WINS), key=lambda r: (-float(r['wins_above_average']), -float(r['rating']), r['commander']))
    out = [Commander(place, r['commander'], nations(r['nations']), int(r['first_year']), int(r['last_year']), int(r['battles']), int(r['wins']),
                     float(r['wins_above_average']), float(r['low_95']), float(r['high_95']), float(r['rating']), int(r['network']), r['bodart_label'])
           for place, r in enumerate(saved, 1)]
    bc.require(len({c.label for c in out}) == len({c.name for c in out}) == len(out), 'a commander stands in the ranking twice')
    bc.require(max(c.high for c in out[1:]) < out[0].low, "the first place is no longer certain: the report's text must change")
    bc.require(max(c.low for c in out[1:]) <= min(c.high for c in out[1:]), "another place has become certain: the report's text must change")
    return out


def signed(x, digits):
    text = f'{x:+.{digits}f}'
    return text[1:] if float(text) == 0 else text


def _years(c):
    return str(c.first_year) if c.first_year == c.last_year else f'{c.first_year}–{c.last_year}'


def readme_table(ranking):
    return '\n'.join(['| Place | Commander | Wins above average | Rating | Won–lost | Nation | Years |', '|---:|---|---:|---:|:---:|---|---|',
                      *(f'| {c.place} | {c.name} | {signed(c.above, 1)} | {signed(c.rating, 2)} | {c.wins}–{c.battles - c.wins} | {c.nations} | {_years(c)} |'
                        for c in ranking[:IN_README])])


def render_report(ranking):
    first, near = ranking[0], sum(abs(c.above) < 1 for c in ranking)
    years = min(c.first_year for c in ranking), max(c.last_year for c in ranking)
    lines = [
        '# The full ranking',
        '',
        f"**All {len(ranking)} commanders we can rate, in one list.** Only {first.name}'s place is certain, and places in the middle mean little ([why](#how-far-to-trust-it)). "
        f'The battles are from {years[0]} to {years[1]}, so there is no Caesar and no Rommel ([who is missing](#who-is-missing)). {FOR_GITHUB} Each name leads to his battles.',
        '',
        '- **Wins above average** decides the place: how many more wins the model credits to him than to an average commander in his place. '
        'It grows with the number of battles, so it measures a career.',
        f'- **Rating** is how good he looks per battle. +1 turns an even battle into a {bc.sigmoid(1):.0%} chance of winning, +2 into {bc.sigmoid(2):.0%}.',
        '- **Group:** the same number means linked by battles, so the order rests on battles. Between groups it rests on a guess: that an average commander was equally good in every war.',
        '',
        '| Place | Commander | Wins above average | Rating | Won–lost | Nation | Years | 95% range of wins above average | Group |',
        '|---:|---|---:|---:|:---:|---|---|---|---:|',
        *(f'| {c.place} | [{c.name}]({EXPLORER}#{quote(anchor(c.label))}) | **{signed(c.above, 1)}** | {signed(c.rating, 2)} | {c.wins}–{c.battles - c.wins} | '
          f'{c.nations} | {_years(c)} | {signed(c.low, 1)} to {signed(c.high, 1)} | {c.group} |' for c in ranking),
        '',
        'Where several nations are shown, he led allied armies, which take the nation Bodart names first, or served more than one state.',
        '',
        '## How far to trust it',
        '',
        f"- **The top:** {first.name}'s 95% range lies above everyone else's, so his first place is certain. The ranges of all others overlap.",
        f'- **The middle:** {near} of the {len(ranking)} are within one win of average. From place {MIDDLE[0]} to place {MIDDLE[1]} the number falls by only '
        f'{ranking[MIDDLE[0] - 1].above - ranking[MIDDLE[1] - 1].above:.1f} wins.',
        '- **The lower end** says least. In years hidden from the model, commanders above average kept their promise, but those below did better than promised.',
        '- **An average commander** in his place has the same troops, nation, opponents and fellow commanders. If one war had better commanders than another, the list does not know it.',
        '',
        '## Who is missing',
        '',
        "The list knows only land battles from one book, Gaston Bodart's lexicon of 1908, and only those for which it gives the winner, both commanders and both army sizes. "
        'A commander needs at least three of them. So nobody from before 1618 or after 1905 is in it, and no admirals.',
        '',
        '## Where the numbers come from',
        '',
        'They come from [wins above average](bodart-wins-above-average-v1.md) and [ratings v8](bodart-ratings-v8.md), which explain the method and keep the groups apart. '
        "Nothing was fitted for this list. It is one model's reckoning from one source, not a causal effect and not wins above replacement. "
        f'The list is also a [CSV file](../{TABLE}).',
        '',
    ]
    return '\n'.join(lines)


def render_table(ranking):
    out = io.StringIO()
    table = csv.writer(out, lineterminator='\n')
    table.writerow(['place', 'commander', 'nations', 'first_year', 'last_year', 'battles', 'wins', 'wins_above_average', 'low_95', 'high_95', 'rating', 'group', 'bodart_label'])
    for c in ranking:
        table.writerow([c.place, c.name, c.nations, c.first_year, c.last_year, c.battles, c.wins, f'{c.above:.3f}', f'{c.low:.3f}', f'{c.high:.3f}', f'{c.rating:.4f}', c.group, c.label])
    return out.getvalue()


OUTPUTS = {REPORT: render_report, TABLE: render_table}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', default='.')
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args(argv)
    ranking = load(args.root)
    for path, render in OUTPUTS.items():
        if args.write:
            (Path(args.root) / path).write_text(render(ranking), encoding='utf-8')
        bc.require((Path(args.root) / path).read_text(encoding='utf-8') == render(ranking), 'out of date: ' + path)
    print(f'Full ranking verified: {len(ranking)} commanders')


if __name__ == '__main__':
    main()
