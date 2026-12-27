import hashlib
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest


class CaptureLabBackupTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.source = self.root / 'source'
        self.source.mkdir()
        self.output = self.root / 'backup'
        with sqlite3.connect(self.source / 'db.sqlite3') as db:
            db.executescript('''
                CREATE TABLE users(email TEXT);
                CREATE TABLE ciphers(uuid TEXT, payload TEXT);
                CREATE TABLE attachments(id TEXT, cipher_uuid TEXT, file_size INTEGER);
                CREATE TABLE sends(uuid TEXT);
                INSERT INTO users VALUES ('lab-20261226@vaultwarden-test.invalid');
                INSERT INTO ciphers VALUES ('item', 'synthetic payload');
                INSERT INTO attachments VALUES ('file', 'item', 7);
            ''')
        attachment = self.source / 'attachments/item/file'
        attachment.parent.mkdir(parents=True)
        attachment.write_bytes(b'fixture')
        (self.source / 'rsa_key.pem').write_text('synthetic key fixture')

    def run_capture(self, *options):
        return subprocess.run([
            sys.executable, str(Path(__file__).with_name('capture-lab-backup.py')),
            '--data-dir', str(self.source), '--output-dir', str(self.output), *options,
        ], capture_output=True, text=True)

    def assert_complete(self, has_config):
        manifest = json.loads((self.output / 'manifest.json').read_text())
        self.assertTrue(manifest['complete'])
        self.assertEqual(manifest['config_json_present'], has_config)
        self.assertEqual(manifest['counts'], {'users': 1, 'ciphers': 1, 'attachments': 1, 'sends': 0})
        for name, metadata in manifest['files'].items():
            content = (self.output / 'data' / name).read_bytes()
            self.assertEqual(hashlib.sha256(content).hexdigest(), metadata['sha256'])
        self.assertEqual((self.output / 'data/attachments/item/file').read_bytes(), b'fixture')
        with sqlite3.connect(self.output / 'data/db.sqlite3') as db:
            self.assertEqual(db.execute('select payload from ciphers').fetchone()[0], 'synthetic payload')

    def test_existing_container_defaults_still_capture(self):
        result = self.run_capture()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assert_complete(False)

    def test_native_account_and_config_are_explicit(self):
        email = 'native-client@example.invalid'
        with sqlite3.connect(self.source / 'db.sqlite3') as db:
            db.execute('update users set email=?', (email,))
        config = b'{"domain":"https://native.test","signups_allowed":false}'
        (self.source / 'config.json').write_bytes(config)
        result = self.run_capture('--expected-email', email, '--include-config')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assert_complete(True)
        self.assertEqual((self.output / 'data/config.json').read_bytes(), config)

    def test_unexpected_config_is_still_rejected(self):
        (self.source / 'config.json').write_text('{}')
        self.assertNotEqual(self.run_capture().returncode, 0)
        self.assertFalse(json.loads((self.output / 'manifest.json').read_text())['complete'])

    def test_account_mismatch_is_rejected(self):
        self.assertNotEqual(self.run_capture('--expected-email', 'other@example.invalid').returncode, 0)
        self.assertFalse(json.loads((self.output / 'manifest.json').read_text())['complete'])

    def test_non_synthetic_email_is_rejected_before_capture(self):
        self.assertNotEqual(self.run_capture('--expected-email', 'user@example.com').returncode, 0)
        self.assertFalse(self.output.exists())

    def test_config_symlink_is_rejected(self):
        outside = self.root / 'outside.json'
        outside.write_text('{}')
        (self.source / 'config.json').symlink_to(outside)
        self.assertNotEqual(self.run_capture('--include-config').returncode, 0)
        self.assertFalse(json.loads((self.output / 'manifest.json').read_text())['complete'])
        self.assertFalse((self.output / 'data/config.json').exists())


if __name__ == '__main__':
    unittest.main()
