"""The battles Bodart gives to two or more commanders together, ready for bodart-ratings-v8. No fitting.

v1 to v7 leave these battles out, because each side had to have one commander. bodart_spreads can count such a side as the
average of its men (see `team` there), so what is missing is who they were. Each man is matched to the printed index by v7's
rule; the ones it does not settle are decided by hand in joint-commands.json.
"""

import re
from functools import partial
from pathlib import Path

from . import bodart_common as bc
from . import bodart_nation_confounding as nc
from . import bodart_page_readings as pr
from . import bodart_ratings_v6 as v6
from . import bodart_ratings_v7 as v7
from .sources import read_json

READINGS = 'data/bodart/ratings-v8/joint-readings.json'
DECISIONS = 'data/bodart/ratings-v8/joint-commands.json'
RESULTS = v7.RESULTS

require = partial(bc.require, prefix='Bodart joint commands')


def readings(root):
    """{battle id: its reading} for every battle under joint command whose page has been read, from the three lists that
    also give the nations."""
    out = {}
    for path in (pr.CHECKS, v7.READINGS, READINGS):
        for c in read_json(Path(root) / path)['entries']:
            if c['joint_command']:
                require(c['id'] not in out, 'read twice: ' + c['id'])
                out[c['id']] = c
    return out


def men(reading, side):
    """The commanders printed for one side. Only a joint command is taken apart."""
    text = reading[side + '_commander'].replace(' †', '')
    return re.split(r' und (?:dem )?| & |; |, ', text) if reading['joint_command_side'] in (side, 'both') else [text]


def commander(people, entries, battle, side, name, decision):
    """The index entry of one man, or the decision by hand, which must be needed and of the kind it says."""
    fits, where = v7.entries_that_fit(people, entries, {**battle, side: {'raw': name}}, side), f'{name} ({battle["id"]})'
    if decision is None:
        require(len(fits) == 1, f'{len(fits)} index entries fit {where}')
        return fits.pop()
    chosen, why = decision['commander'], decision['why']
    allowed = {'no_entry': not fits and chosen not in entries,
               'page_missing_from_entry': not fits and chosen in entries and not set(battle['pages']) & set(entries[chosen]),
               'two_entries_fit': len(fits) > 1 and chosen in fits}
    require(allowed[why], f'not {why}: {where}')
    return chosen


def build(root, readings, record, origin):
    """The usable battles in the form of v7's list, with the men and nations the rule or the record gives. A shared side
    names its commanders in `joint_a` or `joint_b`."""
    people, entries = read_json(root / v7.IDENTITIES), v7.index_entries(read_json(root / v7.INDEX))
    people = {**people, 'spellings': {**people['spellings'], **record['spellings']}}
    by_hand = {(d['id'], d['side'], d['printed']): d for d in record['by_hand']}
    nations = {(d['id'], d['side']): d for d in record['nations']}
    out = {d['id'] for d in record['left_out']}
    result = []
    for i, c in sorted(readings.items()):
        if i in out:
            continue
        battle, teams, pair = v7.from_reading(c, origin, None), {}, []
        for side in RESULTS:
            team = [commander(people, entries, battle, side, name, by_hand.pop((i, side, name), None)) for name in men(c, side)]
            label, printed, fixed = ' & '.join(team), battle[side]['printed'], nations.pop((i, side), None)
            nation = nc.parse_bulk_nation(printed)
            require((nation is None) == (fixed is not None) and (fixed is None or fixed['printed'] == printed), f'nation of the {side}: {i}')
            teams[label] = team
            pair.append({**{k: battle[side][k] for k in ('raw', 'personnel', 'loss', 'loss_type')}, 'unit': label, 'nation': nation or fixed['nation']})
        named = [u for team in teams.values() for u in team]
        require(len(set(named)) == len(named), 'one commander twice: ' + i)
        row = v6.build_row(i, *pair, **{k: battle[k] for k in (
            'year', 'place', 'kind', 'origin', 'personnel_checked', 'source_id', 'source_sha256', 'locator', 'scan_url')})
        result.append(row | {'joint_' + s: teams[row[s]] for s in v7.SIDES if len(teams[row[s]]) > 1})
    require(not by_hand and not nations, 'a decision by hand is not used')
    return result


def rows(root):
    root = Path(root)
    return build(root, readings(root), read_json(root / DECISIONS), 'bodart-joint-commands-v8')
