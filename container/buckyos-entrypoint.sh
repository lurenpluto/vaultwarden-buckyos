#!/bin/sh
set -eu

: "${BUCKYOS_DATA_DIR:?BuckyOS must provide its persistent application data directory}"
: "${DOMAIN:?Set DOMAIN to the externally reachable Vaultwarden URL}"

umask 077
mkdir -p "$BUCKYOS_DATA_DIR"
export DATA_FOLDER="$BUCKYOS_DATA_DIR"
exec /start.sh "$@"
