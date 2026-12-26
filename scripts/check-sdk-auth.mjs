#!/usr/bin/env node
import assert from "node:assert/strict"
import { createHash } from "node:crypto"
import { pathToFileURL } from "node:url"
import { resolve } from "node:path"

const [sdkFile, deliveryDir] = process.argv.slice(2)
assert.ok(sdkFile && deliveryDir, "Usage: node check-sdk-auth.mjs SDK/dist/node.mjs COOKBOOK/tools/pikg-delivery")
const sdk = await import(pathToFileURL(resolve(sdkFile)).href)
const { sessionFor, sudo, temporary } = await import(pathToFileURL(resolve(deliveryDir, "runtime.mjs")).href)
const { failureMessage } = await import(pathToFileURL(resolve(deliveryDir, "cli.mjs")).href)
globalThis.fetch = () => { throw Error("Unexpected real network request") }
const owner = "alice"
const secret = "synthetic-only-中文-password"
const signal = new AbortController().signal
const calls = []
let reject = false
const digest = value => createHash("sha256").update(value, "utf8").digest("base64")
const fetcher = async (url, init) => {
  assert.equal(url, "http://127.0.0.1:3180/kapi/verify-hub")
  assert.equal(init.redirect, "error")
  const req = JSON.parse(init.body)
  calls.push(req.method)
  let result
  if (req.method === "logout") {
    assert.equal(req.params.refresh_token, "synthetic-refresh")
    result = true
  } else {
    assert.ok(["login_by_password", "sudo_by_password"].includes(req.method))
    assert.equal(req.params.username, owner)
    assert.equal(req.params.login_nonce, req.sys[0])
    assert.deepEqual(req.params.target, { kind: "system", service_id: "control-panel" })
    assert.equal(req.params.password, digest(digest(secret + owner + ".buckyos") + req.params.login_nonce))
    assert.ok(!init.body.includes(secret))
    if (req.method === "sudo_by_password") assert.equal(req.params.expires_in_secs, 180)
    if (reject) return Response.json({ sys: req.sys, error: "Invalid password" })
    result = { session_token: "synthetic-session", refresh_token: "synthetic-refresh" }
  }
  return Response.json({ sys: req.sys, result })
}
await temporary(async dir => {
  const session = await sessionFor(dir, { owner }, () => { throw Error("Unexpected CLI command") },
    signal, sdk, "password", async () => secret, fetcher)
  assert.equal(await session.close(), true)
})
assert.equal(await sudo(sdk, owner, secret, signal, fetcher, 180), "synthetic-session")
reject = true
await temporary(async dir => {
  await assert.rejects(sessionFor(dir, { owner }, () => { throw Error("Unexpected CLI command") },
    signal, sdk, "password", async () => secret, fetcher), error => {
      assert.equal(error.name, "RPCError")
      assert.equal(error.message, "RPC call error: Invalid password")
      assert.match(failureMessage(error, signal), /密码校验未通过/)
      return true
    })
})
console.log(JSON.stringify({ scope: "real-sdk-with-synthetic-transport", passed: true,
  network_requests: 0, real_credentials_used: false, cli_commands: 0, methods: calls,
  checks: ["UTF-8 credential serialization", "nonce and request sequence", "control-panel target",
    "ordinary login and logout", "180-second confirmation request", "password rejection message"] }, null, 2))
