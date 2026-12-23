"""Run every check on a clean copy of a commit, on the oldest and the newest supported Python.

`make check-push` tests HEAD. The hook `.githooks/pre-push` tests whatever is about to be pushed and stops the push if a check
fails; `make hooks` switches it on in a clone. The clean copy holds only what was committed, so a forgotten file is noticed.
Contents that passed are remembered inside `.git`, so the push after a passed `make check-push` does not test them again.
"""

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PYTHONS = ('3.11', '3.15')
WORKERS = '12'
PASSED = 'generalship-checks-passed'


def clean_env():
    """The environment without git's own variables: inside a hook they would point every git command at the real repository."""
    return {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}


def git(*args, cwd=ROOT):
    return subprocess.run(['git', *args], cwd=cwd, env=clean_env(), check=True, capture_output=True, text=True).stdout.strip()


def pushed(lines):
    """The commits a push would send, from the lines git gives the hook. Deleting a branch sends none."""
    commits = []
    for line in lines:
        if line.strip():
            commit = line.split()[1]
            if set(commit) != {'0'} and commit not in commits:
                commits.append(commit)
    return commits


def interpreter(version):
    found = shutil.which(f'python{version}')
    if not found:
        sys.exit(f'Python {version} is missing. Install it with: uv python install {version}')
    return found


def memory():
    return Path(git('rev-parse', '--path-format=absolute', '--git-common-dir')) / PASSED


def check(commit, pythons):
    """True if every check passes on a clean copy of the commit."""
    tree = git('rev-parse', f'{commit}^{{tree}}')
    key = f'{tree} {" ".join(version for version, _ in pythons)}'
    passed = memory()
    if passed.exists() and key in passed.read_text(encoding='utf-8').splitlines():
        print(f'{commit[:7]}: these contents have already passed.', flush=True)
        return True
    env = {**clean_env(), 'PYTHONDONTWRITEBYTECODE': '1'}
    env.pop('PYTHONPATH', None)
    env.setdefault('CHECK_WORKERS', WORKERS)
    good = True
    with tempfile.TemporaryDirectory(prefix='generalship-check-') as tmp:
        copy = Path(tmp).resolve() / 'generalship'
        git('clone', '--quiet', '--shared', '--no-checkout', str(ROOT), str(copy))
        git('checkout', '--quiet', '--detach', commit, cwd=copy)
        for version, python in pythons:
            print(f'{commit[:7]}: checking on Python {version} ...', flush=True)
            run = subprocess.run([python, 'scripts/run_checks.py'], cwd=copy, env=env, capture_output=True, text=True)
            if run.returncode:
                good = False
                print(run.stdout + run.stderr, file=sys.stderr, flush=True)
                print(f'{commit[:7]}: FAILED on Python {version}.', file=sys.stderr, flush=True)
            else:
                print(run.stdout.strip().splitlines()[-1], flush=True)
    if good:
        with passed.open('a', encoding='utf-8') as f:
            f.write(key + '\n')
    return good


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('commit', nargs='?', default='HEAD')
    parser.add_argument('--hook', action='store_true', help='read the commits from standard input, as git gives them to a pre-push hook')
    args = parser.parse_args()
    commits = pushed(sys.stdin) if args.hook else [git('rev-parse', f'{args.commit}^{{commit}}')]
    if not commits:
        return
    pythons = [(version, interpreter(version)) for version in PYTHONS]
    if not all([check(commit, pythons) for commit in commits]):
        sys.exit('Nothing was pushed: fix the failed checks first.' if args.hook else 1)


if __name__ == '__main__':
    main()
