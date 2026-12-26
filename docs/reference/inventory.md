# Inventory observations and reconciliation

[Command reference](../reference.md) · [Access and retries](../commands.md)

Use the [inventory workflow](../inventory.md) to map a physical installation to a source. Only provider staff and company administrators can read technical evidence or change the manifest. Clients use the site-scoped [asset inventory](assets.md).

## RegisterInventorySource

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Set `site_id`, unique `code`, `name`, exact worker account `source_actor`, `stale_after_secs` (1–2,592,000) and `profile` with [format](../discovery-formats.md) and optional `skip_unserialized_logical`. Returns the enabled `source`. The site and code stay fixed.

## UpdateInventorySource

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Send `source_id`, `expected_version`, `reason` and changes to `name`, `enabled`, `source_actor`, `stale_after_secs` or `profile`. Returns the new `source`. Every change requires a new observation before verification. Resolve open reviews before disabling a source.

## GetInventorySource

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Supply `source_id`. Returns `source` with its current profile, plus `manifest` when one exists.

## ListInventorySources

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Optionally filter by `site_id`. Returns an authorized page of `sources`, including paused ones.

## SetExpectedInventory

Write · Access `staff` · Scope `tenant` · Retry `require_key`

Supply `source_id`, the source's `expected_version`, `expected_manifest_version` (0 on first setup), `reason` and all `positions`. Each position requires a unique `source_key`, deployed `asset_id`, the asset's `expected_version` and optional `parent_key`. Returns the new `manifest`. A report acquired in a later second must confirm it.

## RecordInventorySnapshot

Write · Access `worker` · Scope `tenant` · Retry `no_receipt`

Only the bound worker can send `source_id`, `expected_version`, `observed_at` (Unix seconds) and the original UTF-8 string in `snapshot_json`. Omit idempotency keys. Returns `sequence`, `equipment_count`, `skipped_logical` and `duplicate`. A byte-identical, still fresh repeat of the newest observation has no effect. All other reports must advance acquisition time.

## ListInventoryHistory

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Send `source_id` to read a page of `snapshots` in descending sequence. This includes capture and receipt times, equipment counts, source and manifest versions, and the original document digest. The most recent 16 valid snapshots remain available per source.

## GetInventorySnapshot

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Specify `source_id` and `sequence` for the retained `snapshot` and its normalized `equipment`. An overwritten sequence is unavailable.

## GetInventoryReconciliation

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Send `source_id` for current `status`, `differences`, `open_reviews`, versions and the latest evidence header when present. See the [status guide](../inventory.md#read-the-result).

## ListInventoryReviews

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Optionally filter by `site_id`, `source_id` and `status` (`OPEN` or `RESOLVED`). Returns a page of `reviews`, newest first, with the observations behind each discrepancy.

## DecideInventoryReview

Write · Access `staff` · Scope `tenant` · Retry `require_key`

After fresh evidence verifies every expected position, supply the open `review_id`, `expected_version`, a one-line `reason` and `evidence_reference`. Returns the resolved `review` with the reviewer and verifying sequence. This cannot change the expected or purchased equipment.
