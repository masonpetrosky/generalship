import importlib.util
import os
import stat
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('check_push', ROOT / 'scripts/check_push.py')
assert spec and spec.loader
check_push = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_push)


class CheckPush(unittest.TestCase):
    def test_every_pushed_commit_is_checked_once_and_deletions_are_not(self):
        a, b, none = 'a' * 40, 'b' * 40, '0' * 40
        lines = [f'refs/heads/main {a} refs/heads/main {b}\n', f'refs/tags/x {a} refs/tags/x {none}\n', f'(delete) {none} refs/heads/old {b}\n', '\n']
        self.assertEqual(check_push.pushed(lines), [a])

    def test_variables_of_the_hook_do_not_reach_the_clean_copy(self):
        with mock.patch.dict(os.environ, {'GIT_DIR': '/somewhere/.git', 'OTHER': 'kept'}):
            env = check_push.clean_env()
        self.assertNotIn('GIT_DIR', env)
        self.assertEqual(env['OTHER'], 'kept')

    def test_a_missing_python_stops_the_push(self):
        with mock.patch.object(check_push.shutil, 'which', return_value=None), self.assertRaises(SystemExit) as stop:
            check_push.interpreter('3.11')
        self.assertIn('uv python install 3.11', str(stop.exception))

    def test_a_failed_check_stops_the_push(self):
        line = [f'refs/heads/main {"a" * 40} refs/heads/main {"b" * 40}\n']
        for good in (True, False):
            with (mock.patch.object(check_push.sys, 'argv', ['check_push.py', '--hook']), mock.patch.object(check_push.sys, 'stdin', line),
                  mock.patch.object(check_push, 'interpreter', return_value='python'), mock.patch.object(check_push, 'check', return_value=good)):
                if good:
                    check_push.main()
                else:
                    with self.assertRaises(SystemExit) as stop:
                        check_push.main()
                    self.assertTrue(stop.exception.code)

    def test_the_hook_can_be_run(self):
        self.assertTrue((ROOT / '.githooks/pre-push').stat().st_mode & stat.S_IXUSR)


if __name__ == '__main__':
    unittest.main()
