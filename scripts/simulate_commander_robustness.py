"""How often would the two fixed rules pass? Invented outcomes on the real schedule of battles.

No recorded outcome is read. Each draw keeps the real battles, force ratios, nations and commanders and
invents who won, from the published force slope and nation effects plus planted differences. It then
applies the rules in docs/bodart-commander-robustness-v1.md, and the interval rule they replaced.
Run explicitly (about 10 minutes on 10 processes): python3 scripts/simulate_commander_robustness.py
"""

import argparse
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from generalship import bodart_commander_robustness as cr
from generalship import bodart_common as bc
from generalship.parallel import pmap
from generalship.sources import digest, read_json, write_json

TOL = 1e-4  # looser than the real run, for speed
SHUFFLES = 20
T_95 = 1.729  # one-sided 95% point of t with SHUFFLES - 1 degrees of freedom
SHUFFLES_ONE_MORE = 20


def world(rule, name, commander_sd=0.0, army_sd=0.0, form_sd=0.0, nation_share=1.0):
    """Planted differences, on the log-odds scale.

    commander_sd: spread of lasting commander skill; army_sd: spread of each nation's strength in
    three-year blocks; form_sd: spread of a commander's form within one year, which makes the battles
    of a campaign go the same way; nation_share: lasting nation effects as a share of the published ones.
    """
    return {'rule': rule, 'world': name, 'commander_sd': commander_sd, 'army_sd': army_sd, 'form_sd': form_sd,
            'nation_share': nation_share}


WORLDS = (
    world('commanders', 'commanders do not differ'),
    world('commanders', 'commanders do not differ, but armies drift', army_sd=0.7),
    world('commanders', 'commanders do not differ, but campaigns run hot and cold', form_sd=0.7),
    world('commanders', 'commanders differ, SD 0.5', commander_sd=0.5),
    world('commanders', 'commanders differ, SD 0.75', commander_sd=0.75),
    world('commanders', 'commanders differ, SD 1.0', commander_sd=1.0),
    world('nation', 'nations do not differ', commander_sd=0.5, nation_share=0.0),
    world('nation', 'nations do not differ, but armies drift', commander_sd=0.5, army_sd=0.7, nation_share=0.0),
    world('nation', 'nations differ half as much as published', commander_sd=0.5, nation_share=0.5),
    world('nation', 'nations differ as published', commander_sd=0.5),
)
TESTS = {'commanders': cr.COMMANDER_TEST, 'nation': cr.NATION_TEST}


def shuffle_test(rows, test, seed, shuffles):
    """Change from adding the tested names, the mean and SD of that change over shuffles, and the real fits."""
    _, scheme, kind = test
    model, without = cr.COMPARED[kind]
    ref, new = (cr.held_out(rows, scheme, m, TOL) for m in (without, model))
    base, drawn = cr.loss(rows, ref), []
    for i in range(shuffles):
        mixed = cr.swap_nations(rows, f'{seed}/{i}') if kind == 'sides' else cr.shuffle_names(rows, kind, f'{seed}/{i}')
        drawn.append(cr.loss(mixed, cr.held_out(mixed, scheme, model, TOL)) - base)
    mean = math.fsum(drawn) / shuffles
    sd = math.sqrt(math.fsum((d - mean) ** 2 for d in drawn) / (shuffles - 1))
    return cr.loss(rows, new) - base, mean, sd, new, ref


def draw(task, shared):
    number, index = task
    w = WORLDS[number]
    test, seed = TESTS[w['rule']], f'{cr.SEED}/simulation/{number}/{index}'
    battles, rng = shared['versions'][test[0]], random.Random(seed)
    skill = {c: rng.gauss(0.0, w['commander_sd']) for c in shared['commanders']}
    army = {k: rng.gauss(0.0, w['army_sd']) for k in shared['armies']}
    form = {k: rng.gauss(0.0, w['form_sd']) for k in shared['forms']}
    skill[cr.NAPOLEON] = shared['napoleon']  # his battles are absent from the commander test

    def strength(r, side):
        nation = r[f'nation_{side}']
        return (w['nation_share'] * shared['nation'][nation] + skill[r[side]] + army[nation, r['year'] // 3]
                + form[r[side], r['year']])

    rows = [{**r, 'y': int(rng.random() < bc.sigmoid(shared['slope'] * r['x'] + strength(r, 'a') - strength(r, 'b')))}
            for r in battles]
    real, mean, sd, new, ref = shuffle_test(rows, test, seed, SHUFFLES)
    if w['rule'] == 'nation':
        interval = cr.contrast(rows, new, ref)
        interval_rule = all(interval[x]['high'] < 0 for x in cr.WEIGHTINGS)
    else:
        interval_rule = cr.contrast(rows, cr.held_out(rows, test[1], 'joint', TOL), ref)['battle']['high'] < 0
    # With few shuffles, the place of the real names is read off a t distribution.
    passes = real < 0 and (mean - real) >= T_95 * sd * math.sqrt(1 + 1 / SHUFFLES)
    out = {'world': number, 'change': real, 'shuffled': mean, 'passes': passes, 'interval_rule': interval_rule, 'kept': None}
    if w['rule'] == 'commanders' and passes and index < shared['one_more_draws']:
        shares = []
        for c in shared['others']:
            left = [r for r in rows if c not in (r['a'], r['b'])]
            one, shuffled, *_ = shuffle_test(left, test, f'{seed}/{c}', SHUFFLES_ONE_MORE)
            shares.append((shuffled - one) / (mean - real))
        out['kept'] = min(shares)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--draws', type=int, default=60)
    parser.add_argument('--one-more-draws', type=int, default=20, help='draws per world that also remove a second commander')
    parser.add_argument('--workers', type=int, default=10)
    parser.add_argument('--out', default=str(ROOT / cr.SIMULATION))
    args = parser.parse_args()
    published, scenarios = read_json(ROOT / cr.PUBLISHED), read_json(ROOT / cr.SCENARIOS)
    parent = [{k: v for k, v in r.items() if k != 'y'} for r in read_json(ROOT / cr.PARENT)['rows']]
    versions = cr.version_rows(parent, scenarios)
    sides = [(r, side) for r in versions['all'] for side in cr.SIDES]
    shared = {
        'versions': {test[0]: versions[test[0]] for test in TESTS.values()},
        'commanders': sorted({r[side] for r, side in sides}),
        'armies': sorted({(r[f'nation_{side}'], r['year'] // 3) for r, side in sides}),
        'forms': sorted({(r[side], r['year']) for r, side in sides}),
        'slope': published['full_sample_betas']['force_plus_nation_plus_command'],
        'nation': {n['nation']: n['gamma_joint'] for n in published['nation_table']},
        'napoleon': next(c['theta_joint'] for c in published['commander_table'] if c['commander'] == cr.NAPOLEON),
        'others': [m['commander'] for m in scenarios['major_commanders'] if m['commander'] != cr.NAPOLEON],
        'one_more_draws': args.one_more_draws,
    }
    draws = pmap(draw, [(w, i) for i in range(args.draws) for w in range(len(WORLDS))], shared, args.workers)
    worlds = []
    for number, w in enumerate(WORLDS):
        own = [d for d in draws if d['world'] == number]
        kept = [d['kept'] for d in own if d['kept'] is not None]
        checked = {} if w['rule'] == 'nation' else {
            'second_commander_checked': len(kept),
            'second_commander_kept_half': sum(k >= cr.KEEP_SHARE for k in kept),
            'least_share_kept': sorted(round(k, 3) for k in kept),
        }
        worlds.append({
            **w, 'draws': len(own),
            'mean_change': math.fsum(d['change'] for d in own) / len(own),
            'mean_change_shuffled': math.fsum(d['shuffled'] for d in own) / len(own),
            'passes_shuffles_and_lowers_loss': sum(d['passes'] for d in own),
            'interval_rule_passes': sum(d['interval_rule'] for d in own),
            **checked,
        })
    write_json(Path(args.out), {
        'kind': 'bodart-commander-robustness-simulation', 'version': 1, 'seed': cr.SEED,
        'reads_recorded_outcomes': False, 'draws_per_world': args.draws, 'shuffles_per_draw': SHUFFLES,
        'input_sha256': {p: digest(ROOT / p) for p in (cr.PARENT, cr.SCENARIOS, cr.PUBLISHED)},
        'worlds': worlds,
    })
    for w in worlds:
        print(f"{w['rule']}: {w['world']}: passes {w['passes_shuffles_and_lowers_loss']} of {w['draws']}, interval rule "
              f"{w['interval_rule_passes']}, change {w['mean_change']:+.4f}, shuffled {w['mean_change_shuffled']:+.4f}",
              f"half kept {w['second_commander_kept_half']} of {w['second_commander_checked']}" if 'least_share_kept' in w else '')


if __name__ == '__main__':
    main()
