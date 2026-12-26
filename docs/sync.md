# Resume a tenant cache

Use one cache per authenticated principal and tenant. Keep rows and cursors in memory. Every command rechecks the principal, tenant state and any required temporary support access. A cursor cannot grant access. Follow the [transport policy](transport.md) for remote clients.

## Load and resume

1. Call `BootstrapSyncSnapshot` with the selected `tenant_id` and a list in `subscribed_collections`. If the list is absent or empty, requesters get `WORK_ITEMS` and `CFS_HEALTH`. Client staff also get `APPROVALS`. Operators, administrators and owners additionally get `ALARMS`. When updating a client cache that included raw alarms, discard that cache and bootstrap the currently authorized collections. Repeating a collection keeps its first position. Unsupported names or malformed selections fail with 400. An unavailable collection fails with 403.
2. Replace the cache with the returned collection arrays and save `store_epoch_id` and `cursors` together. Each cursor covers one collection in the tenant's journal. Treat the complete cursor as opaque. Keep its exact field values and numeric precision.
3. Call `StreamDeltas` with the same selection, `expected_store_epoch_id` set to that epoch, `resume_snapshot` set to `true` and the saved `cursors` array. This command returns a finite batch. Apply one request at a time.
4. Apply the batch and save `updated_cursors` atomically. Use that complete array as `cursors` for the next call. Retry an interrupted batch with the last fully applied array. Bootstrap again to change the selected collections.

For a [private local store](../README.md#try-a-private-local-database) with tenant `acme`, a request for work and health looks like this.

```sh
./openmsp call BootstrapSyncSnapshot '{"tenant_id":"acme","subscribed_collections":["WORK_ITEMS","CFS_HEALTH"]}'
```

Expect two cursors, `work_items` and `cfs_health`. To resume, run `./openmsp call StreamDeltas -` and supply the request from step 3 as JSON on standard input. With no intervening writes, expect two `updated_cursors`, empty `deltas`, a health replacement and the current timer updates. The [reconnection test](../tests/boundaries.blood) shows the complete sequence.

Access checks take precedence over cursor checks. An authorized resume needs one valid cursor per selected collection. A missing, repeated, extra or altered cursor, a different actor or role, a changed epoch or a different journal prefix requires a reset (409). Discard the cache and reload. Without `resume_snapshot` a missing cursor starts its collection at sequence zero. Use that mode only to build an empty cache. Clear local data on logout, loss of access, expiry of a browser lease or a change of principal.

## Apply a batch

- Process `deltas` in sequence order by collection and `entity_id`. An `UPSERT` carries the latest visible `work_item` or `alarm` including its durable version. A `TOMBSTONE_SCOPE` removes the cached record. A batch coalesces repeated changes to one row. Restricted work cursors remember previously visible IDs so a removal can be sent without disclosing unrelated tickets.
- For each `work_timer_updates` entry, match the cached work row by `id` and `version`. Replace `sla_timers` and `sla_breached` together. If the row is missing or the version differs, discard the inconsistent cache and bootstrap. Changed rows already include current timers in the upsert. A timer refresh does not advance the journal or the work version.
- Replace `approvals` and `cfs_health` whenever present, even for an empty array or an unchanged journal position. These sets reflect the current clock, linked work and subscription validity. Do this even when `deltas` is empty.

The same [live service timers](deadlines.md) feed work detail, snapshots and service health. A service has current SLA risk if visible, nonterminal work impacting it has a warned or breached timer without completion. A response that met its deadline retains its warning history and stops contributing risk. An outstanding second target can still keep the service at risk. Current risk and active alarms each cause a `DEGRADED` state.

Use `cfs_uri` to identify the service in each health replacement. The server resolves the tenant's current aliases when reading visible tickets. For example, if `sid:portal-login` names `sid:login`, a ticket referencing either or both contributes risk to the single `sid:login` row. The ticket keeps its original `impacted_cfs_uris`. This lookup leaves `active_alarm_count` and unrelated services unchanged.

## Implementation and limits

[Cursor validation](../domains/sync/cursor.blood) authenticates a cursor with the existing tenant signing primitive, the principal, the store epoch and the journal hash at its watermark. No additional state is written. The client must retain its cursor and rows together. The server cannot remotely erase a client's memory. A valid signature cannot prove that a restored store is the latest one.

[Sync](../domains/sync.blood) evaluates a consistent tenant snapshot. [Journal deltas](../domains/sync/changes.blood) represent durable changes. [Service health](../domains/sync/health.blood) reflects current subscriptions and projections. Poll cost includes a scan of subscribed collections. Restricted work cursor size grows with visible work IDs, timer updates with open timed items and replacement sets with their current row counts. This implementation targets the [local deployment size](architecture.md#trade-offs).

Run `blood test tests/sync tests/state/sync_clock.blood tests/state/sync_cursor.blood --engine native` from the package root, then follow the [verification guide](verification.md).
