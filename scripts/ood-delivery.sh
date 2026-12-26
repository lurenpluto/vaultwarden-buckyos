#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
action=${1:-check}
case "$action" in
    check|plan|install|status) ;;
    *) printf 'Usage: %s [check|plan|install|status]\n' "$0" >&2; exit 2 ;;
esac
node=${LAB_NODE:-./runtime/node}
tool=${LAB_DELIVERY_TOOL:-./cookbook/cli.mjs}
package=./dapp_dist/vaultwarden-lab-0.1.0.pikg
sha=$(cat ./private/package.sha256)
args=("$package" --config ./private/deploy.json --sha256 "$sha")
if [[ "$action" != check ]]; then
    args+=(--auth password)
fi
if [[ "$action" == install ]]; then
    args+=(--apply)
fi
umask 077
mkdir -p ./private/receipts
"$node" "$tool" "$action" "${args[@]}" | tee "./private/receipts/$(date -u +%Y%m%dT%H%M%SZ)-$action.json"
