#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
action=${1:-check}
case "$action" in
    check|plan|upgrade|status) ;;
    *) printf 'Usage: %s [check|plan|upgrade|status]\n' "$0" >&2; exit 2 ;;
esac
node=${LAB_NODE:-./runtime/node}
tool=${LAB_DELIVERY_TOOL:-./cookbook/cli.mjs}
package=./dapp_dist/vaultwarden-lab-0.1.1.pikg
sha=$(cat ./private/package-0.1.1.sha256)
args=("$package" --config ./private/deploy.json --sha256 "$sha")
if [[ "$action" != check ]]; then
    args+=(--auth password)
fi
if [[ "$action" == upgrade ]]; then
    args+=(--apply)
fi
umask 077
mkdir -p ./private/receipts
"$node" "$tool" "$action" "${args[@]}" | tee "./private/receipts/$(date -u +%Y%m%dT%H%M%SZ)-0.1.1-$action.json"
