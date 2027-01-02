# Resume a tenant cache

Use one cache per authenticated principal and tenant. Keep rows and cursors in memory. Every command rechecks the principal, tenant state and any required temporary support access. A cursor cannot grant access. Follow the [transport policy](transport.md) for remote clients.

## Load and resume

1. Call [`BootstrapSyncSnapshot`](reference/evidence.md#bootstrapsyncsnapshot) with the selected `tenant_id` and a list in `subscribed_collections`. An absent or empty list selects `WORK_ITEMS` and `CFS_HEALTH`, then `ALARMS` for callers with `operations` access and `APPROVALS` for callers with `staff` access. Repeating a collection keeps its first position. Unsupported names or malformed selections fail with 400. Requesting a collection outside your [access class](reference.md#read-an-entry) fails with 403. For example, a `client` can subscribe to approvals but cannot request alarms. Discard any old client cache that included raw alarms and bootstrap again.
2. Replace the cache with the returned collection arrays and save `store_epoch_id` and `cursors` together. Each cursor covers one collection in the tenant's journal. Treat the complete cursor as opaque. Keep its exact field values and numeric precision.
3. Call [`StreamDeltas`](reference/evidence.md#streamdeltas) with the same selection, `expected_store_epoch_id` set to that epoch, `resume_snapshot` set to `true` and the saved `cursors` array. This command returns a finite batch. Apply one request at a time.
4. Apply the batch and save `updated_cursors` atomically. Use that complete array as `cursors` for the next call. Retry an interrupted batch with the last fully applied array. Bootstrap again to change the selected collections.

Try one poll as the local owner of the [private example store](../README.md#try-a-private-local-database) with tenant `acme`. This Bash example uses Python 3 to preserve integer precision. It prints the first batch and discards the snapshot rows.

```bash
(
  set -euo pipefail
  query='{"tenant_id":"acme","subscribed_collections":["WORK_ITEMS","CFS_HEALTH"]}'
  resume=$(./openmsp call BootstrapSyncSnapshot "$query" | python3 -c '
import json, sys
request = json.loads(sys.argv[1])
snapshot = json.load(sys.stdin)
request.update(expected_store_epoch_id=snapshot["store_epoch_id"],
               resume_snapshot=True, cursors=snapshot["cursors"])
json.dump(request, sys.stdout)
' "$query")
  printf '%s\n' "$resume" | ./openmsp call StreamDeltas -
)
```

The snapshot arrays are `work_items` and `cfs_health`. The two cursors have `collection` values `WORK_ITEMS` and `CFS_HEALTH`, in that order. With no intervening writes, expect two entries in `updated_cursors` and an empty `deltas` array. The batch also includes a complete `cfs_health` replacement and `work_timer_updates`. Either array can be empty. The [reconnection test](../tests/boundaries.blood) shows repeated polls.

Access checks take precedence over cursor checks. An authorized resume needs one valid cursor per selected collection. A missing, repeated, extra or altered cursor, a different actor or role, a changed epoch or a different journal prefix requires a reset (409). Discard the cache and reload. Without `resume_snapshot` a missing cursor starts its collection at sequence zero. Use that mode only to build an empty cache. Clear local data on logout, loss of access, expiry of a browser lease or a change of principal.

## Apply a batch

- Process `deltas` in sequence order by collection and `entity_id`. An `UPSERT` carries the latest visible `work_item` or `alarm` including its durable version. A `TOMBSTONE_SCOPE` removes the cached record. A batch coalesces repeated changes to one row. Restricted work cursors remember previously visible IDs so a removal can be sent without disclosing unrelated tickets.
- For each `work_timer_updates` entry, match the cached work row by `id` and `version`. Replace `sla_timers` and `sla_breached` together. If the row is missing or the version differs, discard the inconsistent cache and bootstrap. Changed rows already include current timers in the upsert. A timer refresh does not advance the journal or the work version.
- Replace `approvals` and `cfs_health` whenever present, even for an empty array or an unchanged journal position. These sets reflect the current clock, linked work and subscription validity. Do this even when `deltas` is empty.

The same [live service timers](deadlines.md) feed work detail, snapshots and service health. A service has current SLA risk if visible, nonterminal work impacting it has a warned or breached timer without completion. A response that met its deadline retains its warning history and stops contributing risk. An outstanding second target can still keep the service at risk. Current risk and active alarms each cause a `DEGRADED` state.

Use `cfs_uri` to identify the service in each health replacement. The server resolves the tenant's current aliases when reading visible tickets. For example, if `sid:portal-login` names `sid:login`, a ticket referencing either or both contributes risk to the single `sid:login` row. The ticket keeps its original `impacted_cfs_uris`. This lookup leaves `active_alarm_count` and unrelated services unchanged.

## Rebuild a requester cache

When a poll is lost or a work item becomes private, stop showing the old list until you have applied a complete authorized batch or replaced it with a new snapshot. Never reuse rows or cursors for another requester. The server owns the work, permissions and journal. Keep them in the verified backup. A replacement client needs none of the old cache files.

Try the [installed cache check](../evidence/private-install/cache.py) with one staged build. Use an isolated Linux x86-64 lab and synthetic records only. Follow the [private installation checks](deployment/single-server.md#1-receive-two-selected-builds) for the selected stage. Reserve loopback port 3000, private memory-backed `/dev/shm` and at least 64 MiB free on a local volume. Keep workers, gateways and other clients off. Start with no inherited `OPENMSP_*` settings.

Use the reviewed script beside [its installation helper](../evidence/private-install/rehearse.py) with Python 3.11 or later. Set `volume` and `NEW` to the absolute paths of the private lab volume and stage. Use independent records for the commit, executable SHA-256 and manifest SHA-256. Run from the checkout root in Bash as the unprivileged lab owner.

```bash
set +x
set -euo pipefail
umask 077
lab=$(mktemp -d "${volume:?select a private lab volume}/cache.XXXXXXXX")
printf 'Private lab %s\n' "$lab"
python3 -IB evidence/private-install/cache.py "$lab" \
  --stage "$NEW" "$NEW_REV" "$NEW_SHA" "$NEW_PIN"
```

Require exit zero and one JSON report. On a refusal, preserve all files and the separate lab keys, discard client state and verify the selected build, backup and current access before retrying in a new directory.

1. River can see two Acme tickets that match `reception`. A staff ticket and West's separate `INC-1` with the same requester name also match. Neither belongs in River's results. Compare the in-memory snapshot with direct reads and both list counts.
2. Ada edits the first ticket twice, restricts the second between edits and updates the staff ticket. The test scenario checks a successful poll but discards its result. It stops the service, saves the verified snapshot ID in `checkpoint` under the lab directory and checks a backup and a fresh restore against it.
3. Retry the original cursor against the restore. Only the second ticket's removal and first ticket's revision 4 may appear, in that order. Check that the next poll is empty. A new client sends no cursors and must obtain the same single row and position. Compare search, list and direct reads again. The restricted tickets and West's ticket must read like an absent ticket for River. Verify staff and owner reads separately and require the three closed files to match.

River's `annex` search must drop from one match to zero even though the restricted title still contains that word. The `open` search must rise from zero to one. Check both counts and the returned rows before and after the restore.

`retry_seconds` and `bootstrap_seconds` measure one request and its local checks each, after startup. This exercise uses tickets without SLA timers and one `WORK_ITEMS` subscription through the installed HTTP service. It does not measure the browser, a shared cache service, an external search index or failover between live writers.

## Implementation and limits

[Cursor validation](../domains/sync/cursor.blood) authenticates a cursor with the existing tenant signing operation, the principal, the store epoch and the journal hash at its watermark. No additional state is written. The client must retain its cursor and rows together. The server cannot remotely erase a client's memory. A valid signature cannot prove that a restored store is the latest one.

[Sync](../domains/sync/commands.blood) evaluates a consistent tenant snapshot. [Journal deltas](../domains/sync/changes.blood) represent durable changes. [Service health](../domains/sync/health.blood) reflects current subscriptions and projections. Poll cost includes a scan of subscribed collections. Restricted work cursor size grows with visible work IDs, timer updates with open timed items and replacement sets with their current row counts. This implementation targets the [local deployment size](architecture.md#trade-offs).

Run `blood test tests/sync tests/state/sync_clock.blood tests/state/sync_cursor.blood --engine native` from the package root, then follow the [verification guide](verification.md).
