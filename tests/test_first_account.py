import importlib.util
import json
import os
from pathlib import Path
import select
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
spec = importlib.util.spec_from_file_location('first_account', ROOT / 'scripts/initialize-first-account.py')
setup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(setup)


class WorkspaceBoundaries(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def test_foreign_data_is_refused_unchanged(self):
        marker = self.root / 'db.sqlite3'
        marker.write_bytes(b'foreign data must survive')
        with self.assertRaises(setup.SetupError):
            setup.open_workspace(self.root)
        self.assertEqual(marker.read_bytes(), b'foreign data must survive')
        self.assertEqual(list(self.root.iterdir()), [marker])

    def test_symlink_workspace_is_refused(self):
        alias = self.root / 'alias'
        target = self.root / 'target'
        target.mkdir()
        alias.symlink_to(target)
        with self.assertRaises(setup.SetupError):
            setup.open_workspace(alias)
        self.assertEqual(list(target.iterdir()), [])

    def test_group_readable_directory_is_refused(self):
        self.root.chmod(0o750)
        with self.assertRaises(setup.SetupError):
            setup.open_workspace(self.root)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_concurrent_initializer_cannot_take_lock(self):
        workspace, lock = setup.open_workspace(self.root)
        self.addCleanup(lock.close)
        setup.get_state(workspace, 'test@example.invalid', 'sha256:abc')
        with self.assertRaisesRegex(setup.SetupError, 'Another initializer'):
            setup.open_workspace(self.root)

    def test_resume_preserves_identity_and_rejects_changes(self):
        workspace, lock = setup.open_workspace(self.root)
        self.addCleanup(lock.close)
        state = setup.get_state(workspace, 'test@example.invalid', 'sha256:abc')
        before = (workspace / 'state.json').read_bytes()
        self.assertEqual(setup.get_state(workspace, 'test@example.invalid', 'sha256:abc'), state)
        for email, image in [('other@example.invalid', 'sha256:abc'), ('test@example.invalid', 'sha256:other')]:
            with self.assertRaises(setup.SetupError):
                setup.get_state(workspace, email, image)
        self.assertEqual((workspace / 'state.json').read_bytes(), before)

    def test_existing_or_disabled_accounts_are_refused(self):
        intended = {'email': 'test@example.invalid', '_status': 1, 'userEnabled': True}
        for users in [[intended, intended], [{**intended, 'email': 'other@example.invalid'}],
                      [{**intended, 'userEnabled': False}], [{**intended, '_status': 9}]]:
            with self.assertRaises(setup.SetupError):
                setup.only_user(users, 'test@example.invalid')


@unittest.skipUnless(os.environ.get('VW_BOOTSTRAP_IMAGE'), 'set VW_BOOTSTRAP_IMAGE for isolated Docker integration')
class ContainerCleanup(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='vw-first-account-', dir=ROOT / 'runtime')
        self.addCleanup(self.temp.cleanup)
        self.workspace = Path(self.temp.name) / 'workspace'
        self.docker = setup.docker_command()

    def command(self, timeout):
        return [sys.executable, str(ROOT / 'scripts/initialize-first-account.py'),
                '--workspace', str(self.workspace), '--email', 'cleanup@example.invalid',
                '--image', os.environ['VW_BOOTSTRAP_IMAGE'], '--timeout', str(timeout)]

    def assert_clean_pending(self):
        state = json.loads((self.workspace / 'state.json').read_text())
        self.assertEqual(state['phase'], 'pending')
        self.assertFalse((self.workspace / 'admin.env').exists())
        result = subprocess.run([*self.docker, 'container', 'inspect', state['container']], capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        with sqlite3.connect((self.workspace / 'data/db.sqlite3').as_uri() + '?mode=ro', uri=True) as db:
            self.assertEqual(db.execute('PRAGMA quick_check').fetchone()[0], 'ok')
            self.assertEqual(db.execute('SELECT count(*) FROM users').fetchone()[0], 1)
            self.assertEqual(db.execute('SELECT count(*) FROM invitations').fetchone()[0], 1)

    def test_timeout_resume_and_no_duplicate_invitation(self):
        for _ in range(2):
            result = subprocess.run(self.command(2), capture_output=True, text=True, timeout=65)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn('Initialization timed out', result.stdout)
            self.assertNotIn('ADMIN_TOKEN', result.stdout + result.stderr)
            self.assert_clean_pending()

    def test_killed_initializer_has_independent_server_deadline(self):
        process = subprocess.Popen(self.command(2), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            ready, _, _ = select.select([process.stdout], [], [], 50)
            self.assertTrue(ready, 'initializer did not report readiness')
            self.assertEqual(json.loads(process.stdout.readline())['event'], 'awaiting_registration_and_login')
            state = json.loads((self.workspace / 'state.json').read_text())
            process.kill()
            process.communicate(timeout=10)
            deadline = time.monotonic() + 80
            while subprocess.run([*self.docker, 'container', 'inspect', state['container']], capture_output=True).returncode == 0:
                self.assertLess(time.monotonic(), deadline, 'container survived its independent deadline')
                time.sleep(1)
            self.assert_clean_pending()
        finally:
            if process.poll() is None:
                process.terminate()
                process.communicate(timeout=30)
            if (self.workspace / 'state.json').exists():
                name = json.loads((self.workspace / 'state.json').read_text())['container']
                subprocess.run([*self.docker, 'rm', '--force', '--volumes', name], capture_output=True)

    def test_interrupt_cleans_container_without_deleting_data(self):
        process = subprocess.Popen(self.command(120), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            ready, _, _ = select.select([process.stdout], [], [], 50)
            self.assertTrue(ready, 'initializer did not report readiness')
            self.assertEqual(json.loads(process.stdout.readline())['event'], 'awaiting_registration_and_login')
            process.terminate()
            output, error = process.communicate(timeout=30)
            self.assertEqual(process.returncode, 130, output + error)
            self.assert_clean_pending()
        finally:
            if process.poll() is None:
                process.terminate()
                process.communicate(timeout=30)


if __name__ == '__main__':
    unittest.main()
