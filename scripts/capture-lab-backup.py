#!/usr/bin/env python3
import argparse
from contextlib import closing
import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import sqlite3


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def content_state(connection):
    return {
        table: connection.execute(f'SELECT * FROM {table} ORDER BY 1').fetchall()
        for table in ('users', 'ciphers', 'attachments', 'sends')
    }


def main():
    parser = argparse.ArgumentParser(description='Capture the dedicated synthetic lab account; not a general production backup tool.')
    parser.add_argument('--data-dir', required=True, type=Path)
    parser.add_argument('--output-dir', required=True, type=Path)
    parser.add_argument('--expected-email', default='lab-20261226@vaultwarden-test.invalid')
    parser.add_argument('--include-config', action='store_true')
    args = parser.parse_args()
    if '@' not in args.expected_email or not args.expected_email.endswith('.invalid'):
        parser.error('--expected-email must be a synthetic .invalid account')
    os.umask(0o077)
    source = args.data_dir.resolve(strict=True)
    output = args.output_dir.absolute()
    output.mkdir(mode=0o700)
    data = output / 'data'
    data.mkdir(mode=0o700)
    report = {'started_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
              'scope': 'synthetic-lab-online-backup', 'complete': False}
    try:
        with closing(sqlite3.connect((source / 'db.sqlite3').as_uri() + '?mode=ro', uri=True, timeout=5)) as live:
            with closing(sqlite3.connect(data / 'db.sqlite3')) as snapshot:
                live.backup(snapshot)
                if snapshot.execute('PRAGMA integrity_check').fetchall() != [('ok',)]:
                    raise RuntimeError('Snapshot integrity check failed')
                emails = snapshot.execute('SELECT email FROM users').fetchall()
                if emails != [(args.expected_email,)]:
                    raise RuntimeError('Only the dedicated synthetic lab account is allowed')
                state = content_state(snapshot)
                if len(state['sends']) or len(state['ciphers']) != 1 or len(state['attachments']) != 1:
                    raise RuntimeError('Unexpected lab content; inspect before retrying')
                files = []
                for attachment_id, cipher_id, size in snapshot.execute('SELECT id, cipher_uuid, file_size FROM attachments'):
                    if any(Path(part).name != part or part in ('', '.', '..') for part in (attachment_id, cipher_id)):
                        raise RuntimeError('Unexpected attachment path')
                    relative = Path('attachments') / cipher_id / attachment_id
                    original = source / relative
                    if original.is_symlink() or original.resolve() != original or not original.is_file():
                        raise RuntimeError('Unexpected attachment file')
                    if original.stat().st_size != int(size):
                        raise RuntimeError('Attachment size does not match the snapshot')
                    files.append(relative)
                config_present = (source / 'config.json').exists()
                if config_present:
                    if not args.include_config:
                        raise RuntimeError('Unexpected lab configuration; inspect before backup')
                    files.append(Path('config.json'))
                files.extend(p.relative_to(source) for p in source.glob('rsa_key*'))
                for relative in files:
                    original, target = source / relative, data / relative
                    if original.is_symlink() or not original.is_file():
                        raise RuntimeError('Unexpected non-regular app data file')
                    target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
                    before = digest(original)
                    shutil.copy2(original, target)
                    if before != digest(target) or before != digest(original):
                        raise RuntimeError('App data changed during copy; use a fresh snapshot')
                if content_state(live) != state:
                    raise RuntimeError('Vault content changed during capture; use a fresh snapshot')
                report['counts'] = {table: len(rows) for table, rows in state.items()}
        report.update({'complete': True, 'integrity_check': 'ok', 'method': 'SQLite Online Backup API plus referenced attachment and app signing key files',
                       'content_unchanged_during_capture': True, 'config_json_present': config_present,
                       'excluded': ['icon_cache', 'tmp', 'db.sqlite3-wal', 'db.sqlite3-shm'],
                       'files': {str(p.relative_to(data)): {'bytes': p.stat().st_size, 'sha256': digest(p)}
                                 for p in sorted(data.rglob('*')) if p.is_file()}})
    finally:
        report['completed_at_utc'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
        (output / 'manifest.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({k: report[k] for k in ('scope', 'complete', 'integrity_check', 'counts', 'content_unchanged_during_capture')}))


if __name__ == '__main__':
    main()
