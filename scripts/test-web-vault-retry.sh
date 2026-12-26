#!/usr/bin/env bash
set -euo pipefail

project_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
image="${VW_WEB_VAULT_IMAGE:-$(sed -n 's/^FROM //p' "$project_dir/container/Dockerfile")}"
docker_cmd=(docker)
error_file=$(mktemp)
temporary=$(mktemp -d)
trap 'rm -f "$error_file"; rm -rf "$temporary"' EXIT
if ! docker info >/dev/null 2>"$error_file"; then
    case "$(cat "$error_file")" in
        *"permission denied"*) docker_cmd=(sudo -n docker); "${docker_cmd[@]}" info >/dev/null ;;
        *) cat "$error_file" >&2; exit 1 ;;
    esac
fi

"${docker_cmd[@]}" run --rm --network none --entrypoint tar "$image" -C /web-vault -cf - \
    index.html app/main.2a13e85efa84d840f2ca.js app/main.2a13e85efa84d840f2ca.js.map \
    | tar --no-same-owner -xf - -C "$temporary"
VW_WEB_VAULT_DIR="$temporary" node --test "$project_dir/tests/web-vault-retry.test.mjs"
