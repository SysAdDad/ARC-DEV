# Operations and recovery

ARC stores installation state in `/state`: saved provider connections, local settings, OIDC client secret, restricted DDNS keys, monitoring preferences, customer images and the operation audit database. Keep this state outside Git. Back up the container-manager environment separately; it includes the local administrator password and deployment choices.

## Back up

Record the current image tag or commit and the actual volume mounted at `/state`. Stop only ARC in its own Compose project for a consistent filesystem backup, then copy the complete volume with ownership and permissions preserved. Restart ARC after the copy. Alternatively, use an online SQLite backup for the audit database and copy other state files; do not copy only the database while its WAL file is active. Store backups in a restricted directory and encrypt off-host copies.

## Restore or upgrade

Restore into a new volume first. Use the same UID/GID as the image (65532) and retain private-file permissions. Start an isolated copy with `LIVE_WRITE=0`, no published ports and no provider network access. Check `/healthz`, sign-in, required confirmation, saved connections, customer images and audit history. Never run two writable copies against the same providers or share a writable state volume between independent instances.

When validation passes, stop ARC, retain a backup, update its source/image, and reuse its existing volume. Verify health, setup progress and provider access before making changes. Keep administrator confirmation enabled. A rollback requires both the matching old image and a compatible state backup; do not assume every future schema can be downgraded.

## Multi-service failures

DNS, DDNS and proxy changes are not atomic. The result lists completed, failed and unattempted steps. Inspect the hostname again before retrying; a consumed or stale plan cannot be replayed. Do not recreate every step after a partial success. Verify DDNS tracking is stopped before removing a public address record. Audit history is retained when removing a service.

## Verified recovery scope

An isolated dev-state copy was restored, booted on dev.10, upgraded to dev.11, rolled back to dev.10 and booted/restarted on dev.11. Settings/assets were preserved and missing/wrong confirmation was rejected. This is evidence for that version pair, not a guarantee for arbitrary releases. The check had networking disabled and made no provider changes.
