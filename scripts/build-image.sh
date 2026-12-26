#!/usr/bin/env bash
set -euo pipefail

project_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
image="${1:-local/buckyos-vaultwarden:0.1.1-amd64}"
docker_cmd=(docker)
error_file="$(mktemp)"
trap 'rm -f "$error_file"' EXIT
if ! docker info >/dev/null 2>"$error_file"; then
    case "$(cat "$error_file")" in
        *"permission denied"*) docker_cmd=(sudo -n docker); "${docker_cmd[@]}" info >/dev/null ;;
        *) cat "$error_file" >&2; exit 1 ;;
    esac
fi

"${docker_cmd[@]}" build --platform linux/amd64 --tag "$image" "$project_dir/container"
"${docker_cmd[@]}" image inspect "$image" --format '{{.Id}}'
