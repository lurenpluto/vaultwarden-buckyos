# VW-CLIENT-001 upstream report

Submitted to [dani-garcia/vaultwarden#8154](https://github.com/dani-garcia/vaultwarden/issues/8154) on 2026-12-26. The maintainer converted it to [Discussion #8155](https://github.com/dani-garcia/vaultwarden/discussions/8155) and classified it as a client issue outside the Vaultwarden server project. The patch has not been accepted upstream. [Our follow-up](https://github.com/dani-garcia/vaultwarden/discussions/8155#discussioncomment-20772710) provides immutable links to the published patch, tests and evidence.

The technical report originally submitted follows.

### Summary

Web Vault stops retrying its notification WebSocket after a scheduled reconnect attempt fails. When connectivity returns, the already-open, unlocked page does not reconnect or fetch changes made from another client. Reloading the page restores synchronization.

The failure reproduces in the unmodified Web Vault shipped with Vaultwarden 1.38.0 / Web Vault 2026.11.5. A two-line change in `SignalRConnectionService` fixes it in both a deterministic regression test and a six-minute browser outage test. Reporting here as requested by the Vaultwarden/Web Vault READMEs; this report does not claim a Vaultwarden server defect or that every Bitwarden client is affected.

### Prerequisites

- [x] Searched open/closed issues and public discussions for reconnect, WebSocket retry, and `reconnectSubscription`; no matching report was found.
- [x] Read the WebSocket notifications documentation and confirmed working authenticated WebSocket 101 and two-client updates before fault injection.
- [x] Checked the latest published releases: Vaultwarden 1.38.0 and Web Vault v2026.11.5 at the time of reporting.

### Vaultwarden Support String / environment

The admin interface is disabled on this test instance, so there is no generated support string. The following is a manually verified, sanitized environment summary, not an admin diagnostics export:

- Vaultwarden build: **1.38.0**; SQLite; Linux/x86_64; Docker Engine **29.1.3** on the server.
- Base image: `ghcr.io/dani-garcia/vaultwarden:1.38.0@sha256:56a42f2a8c00a9cdc4ba9e4bcbbe752799d2fa602544b380aa487ca1013ff950`.
- Deployment: a derived image adds a BuckyOS data-directory entrypoint. The failing baseline uses the original server and original Web Vault files; the candidate changes only the Web Vault reconnect callback.
- Reverse proxy: BuckyOS `cyfs-gateway 0.7.1+build261221.main.d8b7684fc705`, with normal HTTPS certificate validation and WebSocket forwarding.
- Client: **Web Vault 2026.11.5**, Chromium **147.0.7727.15** on Linux. No browser extensions, mobile clients, or SSO were involved.
- Only one synthetic account, one dummy item and one test attachment were used. Registration remained disabled.

### Steps To Reproduce

1. Open the same synthetic vault in two independent browser profiles, A and B. Confirm `/notifications/hub` returns 101 and an edit from A automatically appears in B.
2. Interrupt **only B's network path**, closing its existing WebSocket/TCP connection and preventing new connections. Keep B visible and unlocked.
3. Save a distinguishable dummy item edit from A while B is disconnected.
4. Keep B's path unavailable until its first scheduled reconnect has actually failed. The current randomized wait is 2–5 minutes; in our six-minute outage the attempt ended with `WebSocket opening handshake timed out`.
5. Restore B's path. Independently verify that HTTPS is reachable again. Do not reload B, lock/unlock it, or invoke manual sync. Observe for longer than the maximum reconnect interval.

The key trigger is **a failed scheduled retry**, not simply a brief disconnection. We closed the TCP flows in an isolated relay/OOD fixture; Chromium's CDP offline flag alone did not reliably close an already-established WebSocket in our setup. The shared production relay was never interrupted.

### Expected Result

After the failed attempt, the client schedules another reconnect. Once connectivity is available, the notification connection and catch-up sync recover without user interaction.

### Actual Result and observed evidence

With the original client:

| Event (UTC, 2026-12-26) | Time |
| --- | --- |
| B's path disconnected / original WebSocket closed | 13:20:51.814 / 13:20:51.817 |
| A confirmed saving the offline edit | 13:21:04.042 |
| First automatic reconnect started | 13:22:59.244 |
| Handshake timed out | 13:23:29.271 |
| HTTPS independently confirmed available again | 13:27:14.026 |
| Passive observation ended | 13:33:05.557 |

For **351.531 seconds after HTTPS recovery**, B made no new WebSocket attempt or `/api/sync` request and did not show the edit. Only after ending that observation did we reload B; the missing edit then appeared and subsequent bidirectional updates worked. This separates transport recovery from the client's stopped retries. No item or attachment loss was observed.

### Root cause and minimal source patch

File: `libs/common/src/platform/server-notifications/internal/signalr-connection.service.ts` in the Bitwarden client sources used by Web Vault.

The timeout callback leaves `reconnectSubscription` non-null and open. When `connection.start()` rejects, its catch handler calls `scheduleReconnect()`, whose existing-open-subscription guard immediately returns. Success clears the reference, but failure does not.

The deployed source-map source and [current Bitwarden main file](https://github.com/bitwarden/clients/blob/main/libs/common/src/platform/server-notifications/internal/signalr-connection.service.ts) contain this logic. The main file was checked at Git blob `033e2b61d156942e621fc35540945220109656b9`.

Clear the fired timer's subscription before starting the connection:

```diff
--- a/libs/common/src/platform/server-notifications/internal/signalr-connection.service.ts
+++ b/libs/common/src/platform/server-notifications/internal/signalr-connection.service.ts
@@ -125,5 +125,7 @@
         const randomTime = this.randomReconnectTime();
         const timeoutHandler = this.timeoutManager.setTimeout(() => {
+          reconnectSubscription?.unsubscribe();
+          reconnectSubscription = null;
           connection
             .start()
             .then(() => {
```

This retains the current randomized delay, authentication, cancellation checks, and reconnect-triggered catch-up sync. It does not add a page reload or change the server/proxy.

### Validation of the candidate

- **13 deterministic tests passed**, using the actual TypeScript from the original image's source map and the actual compiled reconnect function. Both unmodified variants reproduce stopped retries. Patched variants cover four consecutive failed scheduled attempts followed by success, initial connection failure, duplicate close notifications, unsubscribe while waiting, and unsubscribe while a failed attempt is in flight. Another test checks the changed script URL and rejection of an unsupported input artifact. These tests use timer/connection/Observable test doubles; they are not presented as the upstream project's full test suite.
- **Real browser regression:** B's path was disconnected for 360.014 seconds. Its first retry failed while offline. After restoration, HTTPS recovered in 24.173 seconds. B then made another retry, received WebSocket 101, completed `/api/sync` with 200, and displayed A's offline edit without a refresh or manual sync. The second retry was 245.267 seconds after the failed attempt, within the unchanged 2–5 minute policy; sync was 163.054 seconds after the network path was restored.
- Bidirectional updates and the original attachment were verified after automatic recovery. A fresh browser also passed login, sync, WebSocket and attachment checks after deploying the candidate as a new application image.

For the local experiment, we applied the equivalent change to the pinned compiled bundle with full input/output SHA-256 checks and a new script URL. That is an experimental delivery adapter, **not** a proposed upstream packaging approach; the two-line source patch above is the proposed fix.

This is a six-minute controlled outage result. It does not establish hours-long recovery, sleep/wake behavior, mobile/extension compatibility, or public relay failover.

## Repository artifacts

- [Minimal source patch](../patches/web-vault-signalr-retry.patch)
- [Source and compiled-bundle regression tests](../tests/web-vault-retry.test.mjs)
- [Regression runner](../scripts/test-web-vault-retry.sh)
- [Sanitized fixed-client evidence](../evidence/20261226-client-retry-fix.json)
- [Sanitized unmodified-client baseline](../evidence/20261226-rtcp-recovery.json)

Run `bash scripts/test-web-vault-retry.sh` from the repository root with Node.js 24, Docker, tar and patch available. The runner extracts the exact upstream image artifacts and runs the tests without installing npm dependencies.
