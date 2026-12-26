import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { mkdtempSync, readFileSync, mkdirSync, cpSync, rmSync, writeFileSync, existsSync } from 'node:fs';
import { stripTypeScriptTypes } from 'node:module';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { runInNewContext } from 'node:vm';
import { after, test } from 'node:test';

const project = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const web = process.env.VW_WEB_VAULT_DIR;
assert.ok(web, 'Set VW_WEB_VAULT_DIR to the unmodified image web vault directory');
const originalName = 'main.2a13e85efa84d840f2ca.js';
const bundle = readFileSync(join(web, 'app', originalName), 'utf8');
const sourceMap = JSON.parse(readFileSync(join(web, 'app', originalName + '.map'), 'utf8'));
const sourcePath = 'libs/common/src/platform/server-notifications/internal/signalr-connection.service.ts';
const sourceIndexes = sourceMap.sources.flatMap((name, index) => name.endsWith('/' + sourcePath) ? [index] : []);
assert.equal(sourceIndexes.length, 1);
const source = sourceMap.sourcesContent[sourceIndexes[0]];
assert.equal(createHash('sha256').update(source).digest('hex'), 'c93f9946e07bda156410490e425f5f9691458d35b3220bc6627e563687ed9886');
const temporary = mkdtempSync(join(tmpdir(), 'vw-client-retry-'));
after(() => rmSync(temporary, { recursive: true, force: true }));
mkdirSync(dirname(join(temporary, sourcePath)), { recursive: true });
writeFileSync(join(temporary, sourcePath), source);
const sourcePatch = spawnSync('patch', ['-p1', '--input', join(project, 'patches/web-vault-signalr-retry.patch')], { cwd: temporary, encoding: 'utf8' });
assert.equal(sourcePatch.status, 0, sourcePatch.stderr + sourcePatch.stdout);
const fixedSource = readFileSync(join(temporary, sourcePath), 'utf8');
const patchedWeb = join(temporary, 'web');
mkdirSync(join(patchedWeb, 'app'), { recursive: true });
for (const file of ['index.html', 'app/' + originalName, 'app/' + originalName + '.map']) cpSync(join(web, file), join(patchedWeb, file));
const artifactPatch = spawnSync('sh', [join(project, 'container/patch-web-vault-retry.sh'), patchedWeb], { encoding: 'utf8' });
assert.equal(artifactPatch.status, 0, artifactPatch.stderr);
const manifest = JSON.parse(readFileSync(join(patchedWeb, 'vw-client-001.json'), 'utf8'));
const fixedBundle = readFileSync(join(patchedWeb, manifest.script), 'utf8');

class Subscription {
  closed = false;
  constructor(teardown) { this.teardown = teardown; }
  unsubscribe() { if (!this.closed) { this.closed = true; this.teardown?.(); } }
}
class Observable {
  constructor(setup) { this.setup = setup; }
  subscribe(next) {
    const subscriber = { closed: false, next: value => { if (!subscriber.closed) next(value); } };
    const teardown = this.setup(subscriber);
    return new Subscription(() => { subscriber.closed = true; teardown(); });
  }
}
const states = { Disconnected: 'Disconnected', Connecting: 'Connecting', Connected: 'Connected' };
function sourceConnector(text) {
  const withoutImports = text.replace(/^import[\s\S]*?from\s+"[^"]+";\n/gm, '');
  const javascript = stripTypeScriptTypes(withoutImports, { mode: 'transform' }).replace(/^export /gm, '');
  const Service = runInNewContext(javascript + '\nSignalRConnectionService;', {
    Observable, Subscription, HubConnectionState: states, HttpTransportType: { WebSockets: 1 },
    MessagePackHubProtocol: class {}, NotificationResponse: class {}, InsecureUrlNotAllowedError: Error,
  });
  return (connection, timers, next) => {
    const builder = { withUrl() { return this; }, withHubProtocol() { return this; }, configureLogging() { return this; }, build() { return connection; } };
    return new Service({}, {}, { isDev: () => false }, () => builder, timers).connect$('synthetic-user', 'https://test.invalid/notifications').subscribe(next);
  };
}
function bundleConnector(text) {
  const start = text.indexOf('let s=null;const r=()=>{');
  assert.equal(start, text.lastIndexOf('let s=null;const r=()=>{'));
  const end = text.indexOf(')}randomReconnectTime()', start);
  assert.ok(start >= 0 && end > start);
  const body = text.slice(start, end - 1);
  const connect = runInNewContext('(function(n,i,Zl,Jl){' + body + '})');
  return (connection, timers, next) => {
    const subscriber = { closed: false, next: value => { if (!subscriber.closed) next(value); } };
    const teardown = connect.call({ timeoutManager: timers, randomReconnectTime: () => 120000, logService: {} }, connection, subscriber, { j: states }, { yU: Subscription });
    return new Subscription(() => { subscriber.closed = true; teardown(); });
  };
}
function harness(connect) {
  let id = 0;
  const scheduled = new Map();
  const attempts = [];
  const received = [];
  const timers = { setTimeout(fn, delay) { assert.ok(delay >= 120000 && delay <= 300000); scheduled.set(++id, fn); return id; }, clearTimeout(id) { scheduled.delete(id); } };
  const connection = {
    state: states.Disconnected, on() {}, onclose(fn) { this.closed = fn; },
    start() {
      this.state = states.Connecting;
      return new Promise((resolve, reject) => attempts.push({
        succeed: () => { this.state = states.Connected; resolve(); },
        fail: () => { this.state = states.Disconnected; reject(new Error('synthetic disconnect')); },
      }));
    },
    stop() { this.state = states.Disconnected; this.closed(); return Promise.resolve(); },
  };
  const subscription = connect(connection, timers, value => received.push(value.type));
  return { connection, scheduled, attempts, received, subscription,
    fire() { assert.equal(scheduled.size, 1); const [key, callback] = scheduled.entries().next().value; scheduled.delete(key); callback(); },
    disconnect() { connection.state = states.Disconnected; connection.closed(); },
  };
}
const flush = () => new Promise(resolve => setImmediate(resolve));

for (const [name, connector, original] of [['source', sourceConnector(fixedSource), sourceConnector(source)], ['bundle', bundleConnector(fixedBundle), bundleConnector(bundle)]]) {
  test(name + ': unmodified artifact reproduces stopped retries', async () => {
    const h = harness(original); h.attempts[0].succeed(); await flush(); h.disconnect(); h.fire(); h.attempts[1].fail(); await flush();
    assert.equal(h.scheduled.size, 0); assert.equal(h.attempts.length, 2); h.subscription.unsubscribe();
  });
  test(name + ': repeated scheduled failures eventually reconnect', async () => {
    const h = harness(connector); h.attempts[0].succeed(); await flush(); h.disconnect();
    for (let i = 1; i <= 4; i++) { h.fire(); h.attempts[i].fail(); await flush(); assert.equal(h.scheduled.size, 1); }
    h.fire(); h.attempts[5].succeed(); await flush(); assert.deepEqual(h.received, ['Connected', 'Connected']); assert.equal(h.scheduled.size, 0); h.subscription.unsubscribe();
  });
  test(name + ': initial connection failure also keeps retrying', async () => {
    const h = harness(connector); h.attempts[0].fail(); await flush(); h.fire(); h.attempts[1].fail(); await flush(); h.fire(); h.attempts[2].succeed(); await flush();
    assert.deepEqual(h.received, ['Connected']); h.subscription.unsubscribe();
  });
  test(name + ': duplicate close notifications schedule one retry', async () => {
    const h = harness(connector); h.attempts[0].succeed(); await flush(); h.disconnect(); h.disconnect(); assert.equal(h.scheduled.size, 1);
    h.fire(); h.connection.closed(); assert.equal(h.scheduled.size, 0); h.attempts[1].succeed(); await flush(); h.subscription.unsubscribe();
  });
  test(name + ': unsubscribe cancels a pending retry', async () => {
    const h = harness(connector); h.attempts[0].succeed(); await flush(); h.disconnect(); h.subscription.unsubscribe(); assert.equal(h.scheduled.size, 0); assert.equal(h.attempts.length, 1);
  });
  test(name + ': unsubscribe during a failed attempt does not reschedule', async () => {
    const h = harness(connector); h.attempts[0].succeed(); await flush(); h.disconnect(); h.fire(); h.subscription.unsubscribe(); h.attempts[1].fail(); await flush(); assert.equal(h.scheduled.size, 0);
  });
}
test('artifact changes its URL and rejects an unsupported input without modifying it', () => {
  assert.ok(readFileSync(join(patchedWeb, 'index.html'), 'utf8').includes(manifest.script));
  assert.ok(!existsSync(join(patchedWeb, 'app', originalName)));
  assert.equal(createHash('sha256').update(fixedBundle).digest('hex'), manifest.patched_sha256);
  assert.ok(!fixedBundle.includes('sourceMappingURL='));
  const invalid = join(temporary, 'invalid'); mkdirSync(join(invalid, 'app'), { recursive: true });
  writeFileSync(join(invalid, 'app', originalName), bundle + '\n'); writeFileSync(join(invalid, 'index.html'), 'unchanged');
  const result = spawnSync('sh', [join(project, 'container/patch-web-vault-retry.sh'), invalid]);
  assert.notEqual(result.status, 0); assert.equal(readFileSync(join(invalid, 'index.html'), 'utf8'), 'unchanged');
});
