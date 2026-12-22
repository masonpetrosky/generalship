"""The land battles on the last 30 battle pages of Bodart that had no scan, ready for bodart-ratings-v8. No fitting.

v7 lacks 42 of these 55 battles and holds the other 13 from unchecked machine text, without losses.
"""

from functools import partial
from pathlib import Path

from . import bodart_common as bc
from . import bodart_joint_commands as jc
from . import bodart_page_readings as pr
from . import bodart_ratings_v7 as v7
from .sources import read_json

SOURCES = 'data/bodart/ratings-v8/sources.json'
READINGS = 'data/bodart/ratings-v8/page-readings.json'
DECISIONS = 'data/bodart/ratings-v8/page-battles.json'
MISSED = 'BL160-015'  # Malplaquet: the machine table has no entry for it. Numbered by the line of its heading, as the others are.
LOSS_TYPES = pr.LOSS_TYPES | {'gefg_only'}
PRINTED_SUM_ERRORS = {('BL057-033', 'loser_loss')}  # Wangen: 300 + 400 is printed as 1.000.
PERCENT_TOLERANCE = 2  # Bodart's percentages are up to 1.6 points off his own numbers.

require = partial(bc.require, prefix='Bodart last pages')


def source_registry(root):
    return v7.add_sources(v7.source_registry_with_v7(root), root, SOURCES)


def check_reading(c, registry):
    """One reading against its scan, its own fields, and Bodart's own sums and percentages."""
    v7.check_reading(c, registry, LOSS_TYPES)
    for side in v7.RESULTS:
        for field in (side + '_personnel', side + '_loss'):
            parts = c[field + '_parts']
            require(parts is None or sum(parts) == c[field] or (c['id'], field) in PRINTED_SUM_ERRORS, 'sum: ' + c['id'])
        percent = c[side + '_loss_percent']
        require(percent is None or abs(100 * c[side + '_loss'] / c[side + '_personnel'] - percent) < PERCENT_TOLERANCE, 'percentage: ' + c['id'])


def rows(root):
    """(the usable battles v7 lacks, the battles it holds unchecked), both in the form of v7's list."""
    root = Path(root)
    readings = {c['id']: c for c in read_json(root / READINGS)['entries']}
    built = jc.build(root, readings, read_json(root / DECISIONS), 'bodart-last-pages-v8')
    held = {r['id'] for r in read_json(root / v7.COHORT)['rows']}
    return [r for r in built if r['id'] not in held], [r for r in built if r['id'] in held]
