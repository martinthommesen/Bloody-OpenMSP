# Discovery, synchronization and evidence

[Command reference](../reference.md) · [Access and retries](../commands.md)

Use [sync](../sync.md) to maintain a view, [audit](../commands.md#drain-a-tenants-audit-backlog) to inspect integrity and [usage](../usage.md) to reconcile a month. The journal, anchors and statements use the application store and secret. They cannot independently prove that a store is the latest copy.

## Schema

Read · Access `any` · Scope `tenant` · Retry `read_only`

Returns `methods` with every command's name, domain, access, scope, effect and retry policy. This is a service-wide catalog. Authorization still runs on each command.

## BootstrapSyncSnapshot

Read · Access `any` · Scope `tenant` · Retry `read_only`

Omit `subscribed_collections` or send an empty list to get every collection your [access](../reference.md#read-an-entry) allows. Roles with `any` access can select `WORK_ITEMS` and `CFS_HEALTH`. `ALARMS` requires `operations`. `APPROVALS` requires `staff`. Keep the returned sets with their `cursors` and `store_epoch_id` to [resume the snapshot](../sync.md#load-and-resume).

## StreamDeltas

Read · Access `any` · Scope `tenant` · Retry `read_only`

Supply the same selection, `expected_store_epoch_id`, `resume_snapshot` set to true and the saved `cursors`. Apply the finite `deltas` batch and timer updates, replace any complete sets, then save `updated_cursors`. On a reset conflict discard the old view and bootstrap again.

## IssueBrowserCacheSessionKey

Read · Access `any` · Scope `tenant` · Retry `read_only`

Send `browser_device_fingerprint` for base64 `aes256_gcm_key_material`, `tenant_scopes` and a 15-minute `lease_expires_at`. Treat the key and cached data as memory-only. The client must enforce expiry. The same principal, device and store epoch can yield the same key material.

## ListAuditEntries

Read · Access `audit` · Scope `tenant` · Retry `read_only`

Supply inclusive `from_seq` and `to_seq` bounds as unsigned integers for a page of `entries`. Omit a bound or use zero to leave that end open. Use JSON booleans for `descending` and `verify`. Set `descending` to true to reverse the order or `verify` to true to include whole-chain `verification`, including `sealed_through` and any pending range. For a monitoring comparison, `seal.entity_id` names the block and `seal.member_index` gives the absolute zero-based interval in that change. Other rows can omit the index.

For directory writes, `seal.provisioning_role` distinguishes a SCIM credential from an owner or administrator. When the role is `scim`, `seal.actor` is the [public credential ID](../protocols.md#provision-people-and-groups). Older provisioning entries may contain only an authentication lookup value. The view substitutes `unattributed` and sets `attribution_unavailable: true` on those entries. Do not guess the credential from its description or issuer. The original hash remains available. Use `VerifyAuditChain` and inclusion proofs to check the sealed history, since the redacted view cannot reproduce that hash.

## VerifyAuditChain

Read · Access `audit` · Scope `tenant` · Retry `read_only`

Check `chain_intact` in the response. The verifier walks the journal and recorded anchors. A mismatch can identify `first_corrupted_seq` or `corrupted_anchor_id`. Success includes verified counts.

## SealMerkleAnchor

Write · Access `admin` · Scope `tenant` · Retry `replay`

Use unsigned integers for `max_batch_entries` and `expected_from_seq`. On a fresh request a malformed control returns 400 even on an idle poll. A positive size is capped at 100,000. Omit it or use zero to cover all pending entries. Send `expected_from_seq` to require the same first pending entry.

Check `anchor` or `no_unanchored_entries`. A successful poll with an idempotency key saves its reply even when nothing is pending. Reuse the key only to retrieve that reply. Changing the request under a used key returns 409. To check for new entries, omit the key or use a fresh one.

## ListMerkleAnchors

Read · Access `audit` · Scope `tenant` · Retry `read_only`

Read a page of `anchors` and find the inclusive `from_seq` to `to_seq` interval covering an entry. Set `verify` to the JSON boolean `true` to include whole-chain `verification`.

## GetMerkleProof

Read · Access `audit` · Scope `tenant` · Retry `read_only`

Pass a covered `tenant_seq` as an unsigned integer. Returns `anchor`, the entry and leaf hashes, `proof_path` and `proof_verified` after checking inclusion. An entry outside every sealed range has no proof yet.

## GenerateTenantUsageStatement

Write · Access `admin` · Scope `tenant` · Retry `replay`

Choose `billing_period` in `YYYY-MM` format or omit it for the current UTC month. Supply both `period_start` and `period_end` to select an exact UTC month by its boundaries. An equivalent offset or all-zero fraction is valid.

The first call issues a `statement`. Later calls for the same month return the latest saved statement unless you set `allow_new_revision` to `true` to recalculate it. This optional JSON boolean defaults to `false`.

To check the latest revision before retrieval or recalculation, supply `expected_revision` as an unsigned 64-bit integer. If no statement exists or its latest revision differs, the command returns 409. On a fresh request, a wrong type for either control, including a quoted value or `null`, returns 400. Neither error saves a statement or retry receipt.

## ListTenantUsageStatements

Read · Access `audit` · Scope `tenant` · Retry `read_only`

Read a page of saved `statements` in reverse creation order. Filter by `billing_period` before paging. Check `statement_revision` to select the intended copy.

## VerifyUsageStatementSignature

Read · Access `audit` · Scope `tenant` · Retry `read_only`

Supply `statement_id` to recompute `computed_sha256` and verify the saved `statement`. Check both `digest_valid` and `signature_valid`. This verifies the record's integrity and authenticity within the deployment.

## ExportTenantUsageStatements

Read · Access `audit` · Scope `tenant` · Retry `read_only`

Supply `statement_id` for one saved revision. Optionally add `billing_period` in `YYYY-MM` to require that exact UTC month. Supply only `billing_period` for all its saved revisions in ascending order. The [usage CSV](../usage.md#export-verified-usage) includes the signed counters, generation time and verification evidence. Returns `billing_period`, `row_count`, `filename`, `content_type`, `sha256` and the UTF-8 CSV in `content`.

A missing selector or a paging option returns 400. An empty month, a missing ID or a revision in a different month returns 404. Failed verification, a gap in the selected month’s revision sequence or more than 500 revisions in a monthly export returns 409. No partial file is returned. Use the individual revision selector for larger histories.
