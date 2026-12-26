#!/bin/sh
set -eu

root=${1:?web vault directory is required}
old=main.2a13e85efa84d840f2ca.js
new=main.vw-client-001.3448c77e56e276fa3.js
before=f06ba17735159451eddf92c680caafb98e4e3061a6ac0b0b8a60d5372fa0a342
after=3448c77e56e276fa3275302d1284ce43ca76aa6a1e24b757cd1311a92be9854a
needle='t=this.timeoutManager.setTimeout(()=>{n.start()'

actual=$(sha256sum "$root/app/$old")
[ "${actual%% *}" = "$before" ] || { printf '%s\n' 'Unsupported Web Vault artifact; review VW-CLIENT-001 before upgrading.' >&2; exit 1; }
[ "$(grep -oF "$needle" "$root/app/$old" | wc -l)" -eq 1 ]
[ "$(grep -oF "app/$old" "$root/index.html" | wc -l)" -eq 1 ]
[ ! -e "$root/app/$new" ]

temporary=$(mktemp -d)
trap 'rm -rf "$temporary"' EXIT HUP INT TERM
sed -e 's@t=this\.timeoutManager\.setTimeout(()=>{n\.start()@t=this.timeoutManager.setTimeout(()=>{null==s||s.unsubscribe(),s=null,n.start()@' \
    -e '/^\/\/# sourceMappingURL=main\.2a13e85efa84d840f2ca\.js\.map$/d' \
    "$root/app/$old" > "$temporary/main.js"
actual=$(sha256sum "$temporary/main.js")
[ "${actual%% *}" = "$after" ] || { printf '%s\n' 'Patched artifact checksum mismatch.' >&2; exit 1; }
sed "s@app/main\.2a13e85efa84d840f2ca\.js@app/$new@g" "$root/index.html" > "$temporary/index.html"
cp "$temporary/main.js" "$root/app/$new"
cp "$temporary/index.html" "$root/index.html"
printf '{"fix":"VW-CLIENT-001","upstream_sha256":"%s","patched_sha256":"%s","script":"app/%s","retry_delay_changed":false}\n' "$before" "$after" "$new" > "$root/vw-client-001.json"
rm "$root/app/$old" "$root/app/$old.map"
