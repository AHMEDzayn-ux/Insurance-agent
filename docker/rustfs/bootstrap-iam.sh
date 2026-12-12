#!/bin/sh
set -eu

export RC_HOST_local="http://${RUSTFS_ROOT_ACCESS_KEY}:${RUSTFS_ROOT_SECRET_KEY}@rustfs:9000"

if ! rc admin policy info local claims-app >/dev/null 2>&1; then
  rc admin policy create local claims-app /bootstrap/claims-app-policy.json
fi
if ! rc admin user info local "${CLAIMS_STORAGE_ACCESS_KEY}" >/dev/null 2>&1; then
  rc admin user add local "${CLAIMS_STORAGE_ACCESS_KEY}" "${CLAIMS_STORAGE_SECRET_KEY}"
fi
rc admin policy attach local claims-app --user "${CLAIMS_STORAGE_ACCESS_KEY}"
