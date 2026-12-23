"""Run offline unit tests and CLI checks in parallel using only the Python standard library."""

import argparse
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

CLI_CHECKS = [
    ('cli:generalship-check', ['generalship', 'check']),
    ('cli:commander-comparison', ['generalship.commander_comparison']),
    ('cli:bodart-bulk', ['generalship.bodart_bulk']),
    ('cli:bodart-ratings', ['generalship.bodart_ratings']),
    ('cli:bodart-ratings-v2', ['generalship.bodart_ratings_v2']),
    ('cli:bodart-syw', ['generalship.bodart_syw']),
    ('cli:bodart-ratings-v3', ['generalship.bodart_ratings_v3']),
    ('cli:bodart-1701-1714', ['generalship.bodart_1701_1714']),
    ('cli:bodart-graded', ['generalship.bodart_graded']),
    ('cli:bodart-ratings-v4', ['generalship.bodart_ratings_v4']),
    ('cli:bodart-graded-1701', ['generalship.bodart_graded_1701']),
    ('cli:bodart-graded-multi', ['generalship.bodart_graded_multi']),
    ('cli:bodart-tyw', ['generalship.bodart_tyw']),
    ('cli:bodart-louis-xiv', ['generalship.bodart_louis_xiv']),
    ('cli:bodart-ratings-v5', ['generalship.bodart_ratings_v5']),
    ('cli:bodart-graded-vs-binary', ['generalship.bodart_graded_vs_binary']),
    ('cli:bodart-era-slope', ['generalship.bodart_era_slope']),
    ('cli:bodart-nation-confounding', ['generalship.bodart_nation_confounding']),
    ('cli:bodart-nation-era', ['generalship.bodart_nation_era']),
    ('cli:bodart-commander-robustness', ['generalship.bodart_commander_robustness']),
    ('cli:bodart-ratings-v6', ['generalship.bodart_ratings_v6']),
    ('cli:bodart-page-readings', ['generalship.bodart_page_readings']),
    ('cli:bodart-ratings-v7', ['generalship.bodart_ratings_v7']),
    ('cli:bodart-nation-drift', ['generalship.bodart_nation_drift']),
    ('cli:bodart-spreads', ['generalship.bodart_spreads']),
    ('cli:bodart-final-test', ['generalship.bodart_final_test']),
    ('cli:bodart-ratings-v8', ['generalship.bodart_ratings_v8']),
    ('cli:bodart-wins-above-average', ['generalship.bodart_wins_above_average']),
    ('cli:bodart-forward-test', ['generalship.bodart_forward_test']),
    ('cli:harbottle-check', ['generalship.harbottle_check']),
    ('cli:bodart-army-sizes', ['generalship.bodart_army_sizes']),
    ('cli:world-battles', ['generalship.world_battles']),
    ('cli:world-ranking', ['generalship.world_ranking']),
    ('cli:greatest', ['generalship.greatest']),
    ('cli:napoleonic-boundaries', ['generalship.napoleonic_boundaries']),
    ('cli:napoleonic-authority', ['generalship.napoleonic_authority']),
    ('cli:napoleonic-inventory', ['generalship.napoleonic_inventory']),
    ('cli:napoleonic-measurement', ['generalship.napoleonic_measurement']),
    ('cli:napoleonic-benchmark', ['generalship.napoleonic_benchmark']),
    ('cli:napoleonic-benchmark-report', ['generalship.napoleonic_benchmark_report']),
    ('cli:napoleonic-forward-diagnostic', ['generalship.napoleonic_forward_diagnostic']),
    ('cli:napoleonic-temporal-calibration', ['generalship.napoleonic_temporal_calibration']),
    ('cli:napoleonic-temporal-calibration-report', ['generalship.napoleonic_temporal_calibration_report']),
    ('cli:napoleonic-losses', ['generalship.napoleonic_losses']),
    ('cli:napoleonic-objectives', ['generalship.napoleonic_objectives']),
    ('cli:napoleonic-context-admission', ['generalship.napoleonic_context_admission']),
]

# Start the heaviest modules first (LPT scheduling) to minimize wall-clock tail latency.
SPLIT_TEST_MODULES = {
    'tests/test_workflow.py': [
        'tests.test_workflow.WorkflowTests.test_offline_build_is_reproducible_and_receipt_matches',
        'tests.test_workflow.WorkflowTests.test_draft_quantities_do_not_change_baseline',
        'tests.test_workflow.WorkflowTests.test_cli_bad_root_exits_nonzero_without_traceback',
    ],
}

PRIORITY_ORDER = [
    'cli:generalship-check',
    'tests.test_workflow.WorkflowTests.test_offline_build_is_reproducible_and_receipt_matches',
    'tests.test_workflow.WorkflowTests.test_draft_quantities_do_not_change_baseline',
    'tests/test_command.py',
    'tests/test_replay.py',
    'tests/test_ledgers_v3.py',
    'tests/test_estimates.py',
    'tests/test_ledgers_v2.py',
    'tests/test_evidence.py',
    'tests/test_review_corrections.py',
    'tests/test_site.py',
]


def _run_task(python, label, args, env):
    t0 = time.perf_counter()
    proc = subprocess.run([python, '-m', *args], cwd=ROOT, env=env, capture_output=True, text=True)
    return label, proc.returncode, time.perf_counter() - t0, proc.stdout, proc.stderr


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers', type=int, default=int(os.environ.get('CHECK_WORKERS', '0')))
    parser.add_argument('--tests-only', action='store_true')
    parser.add_argument('--cli-only', action='store_true')
    args = parser.parse_args()

    tasks = []
    if not args.cli_only:
        for path in sorted((ROOT / 'tests').glob('test_*.py')):
            rel = path.relative_to(ROOT).as_posix()
            if rel in SPLIT_TEST_MODULES:
                for target in SPLIT_TEST_MODULES[rel]:
                    tasks.append((target, ['unittest', target]))
            else:
                tasks.append((rel, ['unittest', rel]))
    if not args.tests_only:
        tasks.extend(CLI_CHECKS)

    rank = {name: i for i, name in enumerate(PRIORITY_ORDER)}
    tasks.sort(key=lambda item: (rank.get(item[0], len(PRIORITY_ORDER)), item[0]))

    env = dict(os.environ)
    extra_py = os.pathsep.join([str(ROOT / 'tests'), str(ROOT)])
    env['PYTHONPATH'] = extra_py + (os.pathsep + env['PYTHONPATH'] if env.get('PYTHONPATH') else '')

    workers = args.workers or min(8, os.cpu_count() or 4)
    workers = max(1, min(workers, len(tasks)))
    t_start = time.perf_counter()
    failures = []
    timings = []

    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(_run_task, sys.executable, label, cmd, env) for label, cmd in tasks]
        for fut in as_completed(futures):
            label, rc, dt, out, err = fut.result()
            timings.append((dt, label, rc))
            status = 'OK' if rc == 0 else f'FAIL (rc={rc})'
            print(f'[{status}] {dt:5.2f}s  {label}', flush=True)
            if rc != 0:
                failures.append((label, rc, out, err))

    wall = time.perf_counter() - t_start
    cpu_sum = sum(dt for dt, _, _ in timings)
    print(f'\nCompleted {len(tasks)} checks in {wall:.2f}s wall ({cpu_sum:.1f}s cumulative, {workers} workers).')
    if failures:
        for label, rc, out, err in failures:
            print(f'\n=== FAILURE: {label} (rc={rc}) ===', file=sys.stderr)
            if out.strip():
                print(out, file=sys.stderr)
            if err.strip():
                print(err, file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
