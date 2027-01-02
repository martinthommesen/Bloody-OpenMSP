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

Supply optional inclusive `from_seq` and `to_seq` bounds for a page of `entries`. Set `descending` to true to reverse the order or `verify` to include whole-chain `verification`, including `sealed_through` and any pending range. For a monitoring comparison, `seal.entity_id` names the block and `seal.member_index` gives the absolute zero-based interval in that change. Other rows can omit the index.

For directory writes, `seal.provisioning_role` distinguishes a SCIM credential from an owner or administrator. When the role is `scim`, `seal.actor` is the [public credential ID](../protocols.md#provision-people-and-groups). Older provisioning entries may contain only an authentication lookup value. The view substitutes `unattributed` and sets `attribution_unavailable: true` on those entries. Do not guess the credential from its description or issuer. The original hash remains available. Use `VerifyAuditChain` and inclusion proofs to check the sealed history, since the redacted view cannot reproduce that hash.

## VerifyAuditChain

Read · Access `audit` · Scope `tenant` · Retry `read_only`

Check `chain_intact` in the response. The verifier walks the journal and recorded anchors. A mismatch can identify `first_corrupted_seq` or `corrupted_anchor_id`. Success includes verified counts.

## SealMerkleAnchor

Write · Access `admin` · Scope `tenant` · Retry `replay`

Supply `max_batch_entries` to bound the next range. It must be an unsigned JSON integer: null, quoted, fractional, negative or overflowing values return 400 before consistency guards and receipt lookup. A positive size is capped at 100,000; omit it or use zero to cover all pending entries. Send `expected_from_seq` as an unsigned JSON integer to require the same first pending entry; malformed values return 400, while a well-formed different start or an empty backlog returns 409. Unknown control members return 400. Returns `anchor` or `no_unanchored_entries` when only previous seals remain.

## ListMerkleAnchors

Read · Access `audit` · Scope `tenant` · Retry `read_only`

Read a page of `anchors` and find the inclusive `from_seq` to `to_seq` interval covering an entry. Set `verify` to true to include whole-chain `verification`.

## GetMerkleProof

Read · Access `audit` · Scope `tenant` · Retry `read_only`

Pass a covered `tenant_seq`. Returns `anchor`, the entry and leaf hashes, `proof_path` and `proof_verified` after checking inclusion. An entry outside every sealed range has no proof yet.

## GenerateTenantUsageStatement

Write · Access `admin` · Scope `tenant` · Retry `replay`

Choose `billing_period` in `YYYY-MM` format or omit it for the current UTC month. Supply both `period_start` and `period_end` to select an exact UTC month by its boundaries. An equivalent offset or all-zero fraction is valid. Returns the latest saved `statement` or issues one if absent. For an intentional recalculation set `allow_new_revision` to true and supply numeric `expected_revision` to reject a changed statement. A malformed `expected_revision` returns 400 before consistency guards and receipt lookup; a well-formed different revision returns 409.

## ListTenantUsageStatements

Read · Access `audit` · Scope `tenant` · Retry `read_only`

Read a page of saved `statements` in reverse creation order. Filter by an exact `billing_period` in `YYYY-MM` before paging; padded or non-string values return 400. Check `statement_revision` to select the intended copy. See the [usage guide](../usage.md) for revision controls and retry examples.

## VerifyUsageStatementSignature

Read · Access `audit` · Scope `tenant` · Retry `read_only`

Supply an exact `statement_id` to recompute `computed_sha256` and verify the saved `statement`; padded or non-string values return 400. Check both `digest_valid` and `signature_valid`. This verifies the record's integrity and authenticity within the deployment.

## ExportTenantUsageStatements

Read · Access `audit` · Scope `tenant` · Retry `read_only`

Supply an exact `statement_id` for one saved revision. Optionally add an exact `billing_period` in `YYYY-MM` to require that exact UTC month. Supply only `billing_period` for all its saved revisions in ascending order. The [usage CSV](../usage.md#export-verified-usage) includes the signed counters, generation time and verification evidence. Returns `billing_period`, `row_count`, `filename`, `content_type`, `sha256` and the UTF-8 CSV in `content`.

A missing selector or a paging option returns 400. An empty month, a missing ID or a revision in a different month returns 404. Failed verification, a gap in the selected month's revision sequence or more than 500 revisions in a monthly export returns 409. No partial file is returned. Use the individual revision selector for larger histories.
