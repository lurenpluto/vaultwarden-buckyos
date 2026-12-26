#!/usr/bin/env bash
set -euo pipefail
project_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${1:-$project_dir}"
cli=${BUCKYOS_CLI:-buckyos}
package=$(python3 -c 'import json; print(json.load(open("dapp_meta/pikg.json"))["pikg_file"])')
if [[ -e "./dapp_dist/$package" ]]; then
    printf '%s\n' 'Package already exists; preserve its bytes and use a new version or directory.' >&2
    exit 1
fi
docker_output=$(docker info 2>&1) || {
    if [[ "$docker_output" != *"permission denied"* ]]; then
        printf '%s\n' "$docker_output" >&2
        exit 1
    fi
    docker_binary=$(command -v docker)
    sudo -n "$docker_binary" info >/dev/null
    helper=$(mktemp -d)
    trap 'rm -rf "$helper"' EXIT
    printf '#!/usr/bin/env bash\nexec sudo -n %q "$@"\n' "$docker_binary" > "$helper/docker"
    chmod 700 "$helper/docker"
    export PATH="$helper:$PATH"
}
"$cli" pikg doctor ./dapp_meta
"$cli" pikg build ./dapp_meta
"$cli" pikg pack ./dapp_dist
"$cli" pikg info "./dapp_dist/$package"
