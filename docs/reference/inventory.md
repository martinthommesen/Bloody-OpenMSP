# Inventory observations and reconciliation

[Command reference](../reference.md) · [Access and retries](../commands.md)

Use the [inventory workflow](../inventory.md) to map a physical installation to a source. Only provider staff and company administrators can read technical evidence or change the manifest. Clients use the site-scoped [asset inventory](assets.md).

## RegisterInventorySource

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Set `site_id`, unique `code`, `name`, exact worker account `source_actor`, `stale_after_secs` (1 to 2,592,000) and `profile` with [format](../discovery-formats.md) and optional `skip_unserialized_logical`. Returns the enabled `source`. The site and code stay fixed. Set `poll_interval_secs` from 1 through one less than `stale_after_secs` for [scheduled inventory](../inventory-worker.md). Omission or 0 selects direct submission.

## UpdateInventorySource

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Send `source_id`, `expected_version`, `reason` and changes to `name`, `enabled`, `source_actor`, `stale_after_secs`, `poll_interval_secs` or `profile`. Omit the interval to leave it unchanged or set 0 to stop polling and accept direct submissions. Returns the new `source`. Every change requires a new observation before verification. Resolve open reviews before disabling a source.

## GetInventorySource

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Supply `source_id`. Returns `source` with its current profile, site name, site status and latest evidence header if any, plus `manifest` when one exists. Scheduled sources include `source.poll` with their current lease outcome and schedule. Only a successful observation advances `last_sample_at`.

## ListInventorySources

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Optionally filter by `site_id`. Returns an authorized page of `sources`, including paused ones. Scheduled sources have the same `poll` summary as `GetInventorySource`.

## PreviewExpectedInventory

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Send `source_id`, `expected_version`, `expected_manifest_version`, a draft `positions` array as in SetExpectedInventory and optional `page`. Returns a page of positions in draft order with an `asset` identity and `current` flag. This checks deployment at the source site and the asset revision. The preview accepts incomplete hierarchies and makes no reservation. Saving rechecks the entire installation.

## SetExpectedInventory

Write · Access `staff` · Scope `tenant` · Retry `require_key`

Supply `source_id`, the source's `expected_version`, `expected_manifest_version` (0 on first setup), `reason` and all `positions`. Each position requires a unique `source_key`, deployed `asset_id`, the asset's `expected_version` and optional `parent_key`. Returns the new `manifest`. A report acquired in a later second must confirm it. A match stays provisional until the [onboarding lead approves](readiness.md#decidesiteonboarding).

## SetInventoryFieldPolicy

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Supply the active `site_id`, installed `asset_id`, asset `expected_version`, `expected_policy_version` (0 initially), `reason` and the full `sources` array. Each of 1 to 16 distinct enabled sources needs `source_id`, `source_version`, exact `source_key` and integer `manufacturer_rank`, `model_rank` and `serial_rank` from 1 through 100. The position must not belong to another installed unit. If the source has a manifest it must map the position to this asset. Returns `policy`, sorted by source ID. This grants no manifest or replacement authority.

## GetInventoryFieldReconciliation

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Supply the exact `site_id` and `asset_id`. Returns `policy`, current `asset_version`, overall `status` and `fields` keyed by `manufacturer`, `model` and `serial`. Each contains `baseline`, `candidates`, `status`, `reason`, `evidence_digest`, a `winner` when eligible and the latest `review` if any. `current_assignee` is true only when the caller holds the open review under the matching role and, for a provider, the original company assignment. The command checks this again on submission. See [how to interpret conflicts](../inventory.md#compare-fields-across-sources). No snapshot, grant or approval is issued.

## AssignInventoryFieldDiscrepancy

Write · Access `staff` · Scope `tenant` · Retry `require_key`

Send `site_id`, `asset_id`, `field` (one of the three keys above), review `expected_version` (0 if no review yet), `expected_evidence` from that field's current `evidence_digest`, exact actor `owner` and `owner_role` (`admin`, `operator`, `provider_operator` or `owner`). Operators can claim unassigned work for themselves. Administrators and owners can assign or reassign staff. Provider operators need the same active company assignment at resolution. Returns `review` including the original finding. Assignment does not grant access.

## ResolveInventoryFieldDiscrepancy

Write · Access `staff` · Scope `tenant` · Retry `require_key`

Only the assigned actor and role can resolve. Send `site_id`, `asset_id`, `field`, review `expected_version`, current `expected_evidence`, `reason` and `evidence_reference`. Requires fresh, unambiguous agreement with the baseline for that field. Returns the resolved `review` with its `finding` and `verification`. Stale versions or evidence return 409 without saving a decision. An exact keyed retry replays the historical reply, not current validity. Read the field again before relying on it.

## RecordInventorySnapshot

Write · Access `worker` · Scope `tenant` · Retry `no_receipt`

For a direct submission source only, the bound worker sends `source_id`, `expected_version`, `observed_at` (Unix seconds) and the original UTF-8 string in `snapshot_json`. Omit idempotency keys. Returns `sequence`, `equipment_count`, `skipped_logical` and `duplicate`. A byte-identical, still fresh repeat of the newest observation has no effect. All other reports must advance acquisition time.

## ClaimInventoryPoll

Write · Access `worker` · Scope `tenant` · Retry `no_receipt`

Supply `sources` with 1 to 128 unique `{id,version}` entries matching the local deployment. Omit an idempotency key. Only the bound worker actor may claim an enabled, scheduled source at an active site. Returns `unavailable` and `idle`. A due claim also returns `tenant_id`, `source_actor`, `source_id`, `site_id`, `format`, `expected_version`, a single-use `lease` and `expires_at` in Unix seconds. Keep the lease local.

## ReportInventoryPoll

Write · Access `worker` · Scope `tenant` · Retry `no_receipt`

Before expiry send `source_id`, `expected_version` and the exact `lease` as the same worker. Include either `observed_at` with `snapshot_json` as for direct submission, or `failure` set to `TRANSPORT`, `REFUSED`, `CREDENTIAL` or `UNREADABLE`. Omit an idempotency key. Returns `outcome` (`COLLECTED`, `DUPLICATE` or `FAILED`), `next_poll_at`, `consecutive_failures` and the snapshot receipt or failure category. A rejected payload leaves the lease unchanged. If still valid the worker reports its failure separately.

## ListInventoryHistory

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Send `source_id` to read a page of `snapshots` in descending sequence. This includes capture and receipt times, equipment counts, source and manifest versions, `evidence_revision` and the original document digest. The most recent 16 valid snapshots remain available per source.

## GetInventorySnapshot

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Specify `source_id` and `sequence` for the retained `snapshot` and its normalized `equipment`. An overwritten sequence is unavailable.

## GetInventoryReconciliation

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Send `source_id` for current `status`, `onboarding_status`, `differences`, referenced `assets` by ID, `open_reviews`, versions and the latest evidence header when present. A fresh match is `PROVISIONAL` until covered by current lead approval, then `VERIFIED`. Closing a review alone cannot confer approval. See the [status guide](../inventory.md#read-the-result).

## ListInventoryReviews

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Optionally filter by `site_id`, `source_id` and `status` (`OPEN` or `RESOLVED`). Returns a page of `reviews`, newest first, with the observations behind each discrepancy.

Use `view: "SUMMARY"` for the discrepancy count, source and site names in place of the full differences.

## GetInventoryReview

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Supply `review_id`. Returns the full `review` including the original differences and any recorded resolution, even after the observation rotates out of history. The accompanying `assets` map gives current unit labels by ID without purchase details. When the open review is eligible for a risk exception, `exception_deadline` gives the latest permitted UTC deadline. The [exception command](exceptions.md#requestinventoryexception) rechecks eligibility before writing.

## DecideInventoryReview

Write · Access `staff` · Scope `tenant` · Retry `require_key`

After fresh evidence verifies every expected position, supply the open `review_id`, `expected_version`, numeric `expected_sequence` from the latest reconciliation, a one-line `reason` and `evidence_reference`. Malformed `expected_sequence` returns 400 before consistency guards and receipt lookup; a well-formed different sequence returns 409. Returns the resolved `review` with the reviewer and verifying sequence. This cannot change the expected or purchased equipment.
