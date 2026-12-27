#!/usr/bin/env python3
import argparse
import fcntl
import http.cookiejar
import json
import os
from pathlib import Path
import re
import secrets
import signal
import socket
import ssl
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

from smoke import docker_command


class SetupError(Exception):
    pass


def emit(event, **fields):
    print(json.dumps({'event': event, **fields}), flush=True)


def write_state(workspace, state):
    with tempfile.NamedTemporaryFile(mode='w', dir=workspace, prefix='.state-', delete=False) as target:
        pending = Path(target.name)
        try:
            json.dump(state, target, indent=2)
            target.write('\n')
            target.flush()
            os.fsync(target.fileno())
            pending.replace(workspace / 'state.json')
        finally:
            pending.unlink(missing_ok=True)


def check_email(value):
    if not re.fullmatch(r'[A-Za-z0-9.!#$%&\x27*+/=?^_`{|}~-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+', value):
        raise argparse.ArgumentTypeError('Provide a single email address without whitespace')
    return value.lower()


def open_workspace(path):
    path = path.absolute()
    if path.resolve() != path:
        raise SetupError('Workspace must not use symlinks')
    path.mkdir(mode=0o700, parents=True, exist_ok=True)
    if path.stat().st_uid != os.getuid() or path.stat().st_mode & 0o077:
        raise SetupError('Workspace must be owned by this user and mode 0700')
    for name in ('setup.lock', 'state.json', 'state.json.new', 'data', 'tls', 'admin.env', 'docker-error.log'):
        if (path / name).is_symlink():
            raise SetupError('Workspace entries must not be symlinks')
    if not (path / 'state.json').exists() and any(path.iterdir()):
        raise SetupError('Refusing an existing directory without initialization state; use a new empty workspace')
    lock = (path / 'setup.lock').open('a')
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        lock.close()
        raise SetupError('Another initializer owns this workspace') from None
    return path, lock


def get_state(workspace, email, image_id):
    path = workspace / 'state.json'
    if path.exists():
        state = json.loads(path.read_text())
        if (state.get('schema') != 1 or state.get('email') != email or state.get('image_id') != image_id
                or state.get('phase') not in ('pending', 'complete')
                or not re.fullmatch(r'vw-first-account-[0-9a-f]{16}', state.get('container', ''))):
            raise SetupError('Workspace identity/version differs; do not reinitialize or change the account')
        return state
    state = {'schema': 1, 'email': email, 'image_id': image_id, 'phase': 'pending',
             'container': 'vw-first-account-' + secrets.token_hex(8)}
    write_state(workspace, state)
    return state


def only_user(users, email):
    if not isinstance(users, list):
        raise SetupError('Unexpected upstream users response')
    if not users:
        return None
    if len(users) != 1 or users[0].get('email', '').lower() != email:
        raise SetupError('Existing accounts do not match this first-account initialization')
    user = users[0]
    if user.get('_status') not in (0, 1) or not user.get('userEnabled'):
        raise SetupError('Unexpected or disabled upstream account; manual review required')
    return user


class LocalAPI:
    def __init__(self, port, certificate):
        self.base = f'https://127.0.0.1:{port}'
        self.cookies = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(
            urllib.request.ProxyHandler({}),
            urllib.request.HTTPSHandler(context=ssl.create_default_context(cafile=certificate)),
            urllib.request.HTTPCookieProcessor(self.cookies))

    def request(self, path, payload=None, form=False):
        headers = {'Accept': 'application/json'}
        body = None
        if payload is not None:
            body = (urllib.parse.urlencode(payload) if form else json.dumps(payload)).encode()
            headers['Content-Type'] = 'application/x-www-form-urlencoded' if form else 'application/json'
        request = urllib.request.Request(self.base + path, data=body, headers=headers)
        try:
            with self.opener.open(request, timeout=5) as response:
                content = response.read()
                return json.loads(content) if 'json' in response.headers.get('Content-Type', '') else content
        except urllib.error.HTTPError as error:
            raise SetupError(f'Upstream {path} returned HTTP {error.code}; credentials/responses omitted') from None

    def login(self, token):
        self.request('/admin', {'token': token}, form=True)
        if not any(cookie.name == 'VW_ADMIN' for cookie in self.cookies):
            raise SetupError('Upstream did not establish an admin session')


def initialize(args):
    os.umask(0o077)
    workspace, lock = open_workspace(args.workspace)
    docker = docker_command()

    def run(*parts, check=True):
        result = subprocess.run([*docker, *parts], capture_output=True, text=True, timeout=40)
        if check and result.returncode:
            (workspace / 'docker-error.log').write_text(result.stderr)
            raise SetupError(f'Docker {parts[0]} failed; inspect the private docker-error.log')
        return result

    image = json.loads(run('image', 'inspect', args.image).stdout)[0]
    if image['Os'] != 'linux' or image['Architecture'] != 'amd64':
        raise SetupError('This local prototype requires a Linux amd64 image')
    image_env = dict(item.split('=', 1) for item in image['Config']['Env'] if '=' in item)
    if any(key in image_env for key in ('SMTP_HOST', 'SMTP_FROM', 'SMTP_USERNAME', 'USE_SENDMAIL')):
        raise SetupError('Local initialization requires an image without mail configuration')
    state = get_state(workspace, args.email, image['Id'])
    if state['phase'] == 'complete':
        if not (workspace / 'data/db.sqlite3').is_file():
            raise SetupError('Completed workspace database is missing; restore it instead of reinitializing')
        emit('already_complete', data_directory=str(workspace / 'data'))
        return
    name = state['container']
    if run('container', 'inspect', name, check=False).returncode == 0:
        raise SetupError('Initialization container still exists; wait for its deadline and inspect before resuming')
    data, tls = workspace / 'data', workspace / 'tls'
    data.mkdir(mode=0o700, exist_ok=True)
    tls.mkdir(mode=0o700, exist_ok=True)
    certificate, key = tls / 'localhost.crt', tls / 'localhost.key'
    for path in (certificate, key):
        if path.is_symlink():
            raise SetupError('TLS files must not be symlinks')
    result = subprocess.run(['openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes',
                             '-keyout', str(key), '-out', str(certificate), '-days', '1',
                             '-subj', '/CN=localhost', '-addext', 'subjectAltName=IP:127.0.0.1,DNS:localhost'],
                            capture_output=True, timeout=30)
    if result.returncode:
        raise SetupError('Could not generate the temporary loopback TLS certificate')
    with socket.socket() as reservation:
        reservation.bind(('127.0.0.1', 0))
        port = reservation.getsockname()[1]
    token = secrets.token_urlsafe(48)
    env_path = workspace / 'admin.env'
    env_path.write_text('\n'.join([
        'BUCKYOS_DATA_DIR=/data', f'DOMAIN=https://127.0.0.1:{port}',
        'ROCKET_ADDRESS=127.0.0.1', f'ROCKET_PORT={port}',
        'ROCKET_TLS={certs="/setup/localhost.crt",key="/setup/localhost.key"}',
        'CONFIG_FILE=/tmp/unused-setup-config.json', 'SIGNUPS_ALLOWED=false',
        'SIGNUPS_DOMAINS_WHITELIST=', 'SIGNUPS_VERIFY=false', 'INVITATIONS_ALLOWED=false',
        'PUSH_ENABLED=false', 'DISABLE_ICON_DOWNLOAD=true',
        'DISABLE_ADMIN_TOKEN=false', f'ADMIN_TOKEN={token}', 'ADMIN_SESSION_LIFETIME=30',
        'LOG_LEVEL=warn', 'ENABLE_DB_WAL=true', 'UMASK=077', '']))
    owned = False
    try:
        run('create', '--name', name, '--label', 'io.buckyos.vaultwarden.first-account=local-only',
            '--pull', 'never', '--rm', '--restart', 'no', '--network', 'host',
            '--user', f'{os.getuid()}:{os.getgid()}', '--read-only', '--cap-drop', 'ALL',
            '--security-opt', 'no-new-privileges', '--tmpfs', '/tmp:rw,noexec,nosuid,size=16m',
            '--mount', f'type=bind,source={data},target=/data',
            '--mount', f'type=bind,source={tls},target=/setup,readonly',
            '--env-file', str(env_path), '--entrypoint', '/bin/sh', image['Id'],
            '-c', 'umask 077; exec /usr/bin/timeout --signal=TERM --kill-after=10 "$1" /buckyos-entrypoint.sh > /data/first-account-init.log 2>&1',
            'setup', str(args.timeout + 60))
        owned = True
        env_path.unlink()
        run('start', name)
        api = LocalAPI(port, str(certificate))
        ready_deadline = time.monotonic() + 45
        while True:
            try:
                api.request('/alive')
                break
            except (OSError, urllib.error.URLError):
                if run('container', 'inspect', name, check=False).returncode != 0:
                    raise SetupError('Local server exited; inspect the private data/first-account-init.log') from None
                if time.monotonic() >= ready_deadline:
                    raise SetupError('Local server not ready after 45 seconds') from None
                time.sleep(0.5)
        api.login(token)
        user = only_user(api.request('/admin/users'), args.email)
        if user is None:
            api.request('/admin/invite', {'email': args.email})
            user = only_user(api.request('/admin/users'), args.email)
            if user is None:
                raise SetupError('Invitation was not visible on readback')
        emit('awaiting_registration_and_login', url=api.base + '/#/signup',
             certificate=str(certificate), timeout_seconds=args.timeout,
             note='Local-only. Register the invited email, then log in. Do not expose this endpoint.')
        deadline = time.monotonic() + args.timeout
        while True:
            user = only_user(api.request('/admin/users'), args.email)
            if user and user['_status'] == 0 and user.get('lastActive'):
                break
            if time.monotonic() >= deadline:
                raise SetupError('Initialization timed out; data retained. Resume with the same workspace and email')
            time.sleep(1)
        run('stop', '--time', '10', name)
        if run('container', 'inspect', name, check=False).returncode == 0:
            run('rm', '--volumes', name)
        owned = False
        state['phase'] = 'complete'
        write_state(workspace, state)
        emit('complete', data_directory=str(data), temporary_admin_removed=True,
             note='Local initialization only; no PIKG installation or public gateway configured.')
    finally:
        env_path.unlink(missing_ok=True)
        if owned:
            cleanup = run('rm', '--force', '--volumes', name, check=False)
            if cleanup.returncode and run('container', 'inspect', name, check=False).returncode == 0:
                raise SetupError('Temporary container cleanup failed; inspect this workspace container before resuming')
        lock.close()


def main():
    parser = argparse.ArgumentParser(description='Local-only first-account initialization; never target an installed OOD instance')
    parser.add_argument('--workspace', required=True, type=Path, help='new private directory, or this tool\'s interrupted workspace')
    parser.add_argument('--email', required=True, type=check_email)
    parser.add_argument('--image', required=True, help='locally verified Vaultwarden adapter image; never pulled automatically')
    parser.add_argument('--timeout', default=900, type=int, help='registration/login deadline, 2..1800 seconds')
    args = parser.parse_args()
    if not 2 <= args.timeout <= 1800:
        parser.error('--timeout must be between 2 and 1800 seconds')
    def interrupted(signum, frame):
        raise KeyboardInterrupt
    signal.signal(signal.SIGTERM, interrupted)
    try:
        initialize(args)
    except KeyboardInterrupt:
        emit('interrupted', data_retained=True)
        return 130
    except (SetupError, OSError, ValueError, subprocess.SubprocessError, urllib.error.URLError) as error:
        message = str(error) if isinstance(error, SetupError) else type(error).__name__ + '; inspect local prerequisites and retained workspace'
        emit('failed', reason=message, data_retained=True)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
