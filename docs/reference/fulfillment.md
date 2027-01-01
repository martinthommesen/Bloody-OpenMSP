# Catalog and fulfillment

[Command reference](../reference.md) · [Access and retries](../commands.md)

Start with [the catalog](../catalog.md) and [order processing](../orders.md). To place an order, submit a reviewed `catalog_request` with [CreateWorkItem](workspace.md#createworkitem). A service specification, tenant override, accepted order and provider operation each have a distinct identity.

## ValidateBlueprintManifest

Read · Access `owner` · Scope `directory` · Retry `read_only`

Provide `manifest` with a native `schema` object and optional `source_ref`. Returns the normalized `manifest` and `manifest_sha256` without creating a revision. Review [the admitted schema and expression subset](../blueprint-releases.md#write-a-manifest).

## SimulateBlueprintWorkflow

Read · Access `owner` · Scope `directory` · Retry `read_only`

Supply a [workflow manifest](../service-workflows.md), its `expected_manifest_sha256`, a typed `example` object and `scenario` (`APPROVED`, `REFUSED`, `TIMEOUT` or `FULFILLMENT_FAILED`). Returns visited `steps`, `outcome`, `scenario`, `example`, `manifest_sha256` and `live_effects: false`. A digest mismatch returns 409. The simulation never calls a provisioner.

## PlanBlueprintRelease

Read · Access `owner` · Scope `directory` · Retry `read_only`

Pass `manifest` and `source_ref`. Inspect `action`, `can_publish`, `in_sync`, `changes` and any `target_changes`. Compare [company overrides and orders](../blueprint-upgrades.md) in `companies`. Keep `plan_digest` with the exact input you reviewed. This operation leaves source ownership unchanged.

## PublishBlueprintRelease

Write · Access `owner` · Scope `directory` · Retry `replay`

Repeat the reviewed input with `expected_plan_digest`. The server recomputes the plan, rejects drift or incompatible publication and saves the edition and ownership together. Returns `blueprint`, `source`, `action` and `manifest_sha256`. Existing orders never move with a publication.

## ExportBlueprintManifest

Read · Access `owner` · Scope `directory` · Retry `read_only`

Supply `key`, optional `owner_tenant_id` and `major_version` (default 1). Add `minor_version` for an exact edition or omit it for the newest in that major series. Returns the normalized `manifest`, its digest and `source`.

## ReleaseBlueprintSource

Write · Access `owner` · Scope `directory` · Retry `replay`

Copy `expected_source` from the latest plan or export. Clears source ownership for the owner and key across all major versions. Returns the inactive `source` at a new version. Existing editions remain.

## ApplyBlueprint

Write · Access `owner` · Scope `directory` · Retry `replay`

For a directly maintained edition, send a unique `key`, `title` and encoded `json_schema`. Choose version, kind, lifecycle status and workflow. A published edition cannot be edited in place except for deprecation. A managed key requires the source release path. Returns `blueprint`.

## GetBlueprint

Read · Access `any` · Scope `tenant` · Retry `read_only`

Supply `blueprint_id` as an exact revision ID or key. Owners, administrators and operators can inspect the original edition by ID or the newest published edition by key. Clients and requesters receive the current effective offering or 404. Returns `blueprint`. See [catalog views](../catalog.md#choose-a-catalog-view).

## ListBlueprints

Read · Access `any` · Scope `tenant` · Retry `read_only`

Read a page of `blueprints`, optionally filtered by `kind` and the boolean `has_workflow_graph`. Set it to `true` for graph-bearing definitions, `false` for definitions without a graph, or omit it for both. Filters apply before counting and paging. For clients and requesters the page contains only current effective offerings. Owners, administrators and operators see the original definitions, including drafts and deprecated editions. Use `ResolveEffectiveCatalog` for a list of offers under the reader’s current role.

## ResolveEffectiveCatalog

Read · Access `any` · Scope `tenant` · Retry `read_only`

Returns a page of `effective_catalog_specs` with current tenant restrictions. An optional `blueprint_id` selects an exact current offering. Disabled, ineligible and site-reserved offerings stay out of this list. Use [ListSiteOfferings](site-orders.md#listsiteofferings) to inspect or order a site offer.

## ApplyTenantBlueprintOverride

Write · Access `admin` · Scope `tenant` · Retry `replay`

Select a canonical `blueprint_key` and positive integer `compatible_major_version` identifying the latest published edition in that major series. Reject malformed keys, revision IDs, missing targets and unpublished series before saving. Set `enabled`, `schema_subtype_patch_json`, `cel_guard_extensions` or `autonomy_cap` to restrict a published series. `enabled` accepts a boolean and defaults to true on each write. `expected_override_id` and `expected_override_version` are optional exact controls; when present they must be a non-padded string and unsigned integer matching the current override, and malformed values return 400 instead of being ignored. Supply both on replacement. Send the complete desired settings. Returns `override`.

Supply [tenant rules](../catalog.md#restrict-tenant-inputs) as a JSON object of expression strings. An unknown rule, invalid type or invalid expression returns 400 before saving the override or its receipt. You can correct the request and retry with the same key. Provider rules still run before tenant rules.

## GetTenantBlueprintOverride

Read · Access `operations` · Scope `tenant` · Retry `read_only`

Supply the canonical `blueprint_key` and positive `compatible_major_version` to read the current `override`. Capture its ID and override version before making changes.

## ListTenantBlueprintOverrides

Read · Access `operations` · Scope `tenant` · Retry `read_only`

Returns a page of `overrides` for the selected organization, including disabled series.

## DeleteTenantBlueprintOverride

Write · Access `admin` · Scope `tenant` · Retry `replay`

Supply the canonical `blueprint_key`, positive `compatible_major_version`, `expected_override_id` and `expected_override_version`. Removal restores the provider settings for future selections. Existing orders keep their pinned transition rules. Recreating the override assigns a new ID. Replaying the original keyed deletion returns the original reply and leaves the new override in place. A fresh deletion with the old ID returns 409.

## ClaimOrderStep

Write · Access `worker` · Scope `tenant` · Retry `no_receipt`

Optionally choose `order_work_item_id` and supply approved `destinations` or `connector_binding_ids`. Without remote destinations only local progress is possible. Check `action`. Only `dispatch` calls for a send. A site purchase must still fit the [billing limits](../subscriptions.md#keep-a-month-billable) before a new forward step. Reporting an outstanding operation and reversing a cancelled order remain possible. Keep the 120-second lease private and report the outcome before expiry. A worker dispatch includes a `payload_digest` for checking the exact provider input and identifying any [delayed reply](../orders.md#preserve-a-delayed-reply). Keep this digest out of provider requests.

## ReportOrderStep

Write · Access `worker` · Scope `tenant` · Retry `no_receipt`

Pass the claimant's `lease` and a `receipt` containing `operation_id`, `outcome` and the required provider reference. Give a visible provider reference of up to 512 bytes for applied and partial changes. References, resource fields and supplied grant values accept Unicode on a single line without outer whitespace or controls. For an applied role grant, include `requester_pseudonym_id` and `expires_at` in the receipt. The service checks the exact authorized instant across time zone offsets. A definitive outcome can be published by a later claim. An unknown result requires review. Never resend a change to recover a missing acknowledgement.

## GetOrderDispatchProgress

Read · Access `worker` · Scope `tenant` · Retry `read_only`

As the original dispatch worker send `operation_id`, `connector_binding_id`, `connector_binding_version` and `payload_digest` from the claim. The response contains only `progress.expected_version` and `progress.expected_order_version`. Use it for an elapsed dispatch or a review awaiting evidence. An active lease, a superseding result or a different actor blocks this read.

## RecordDelayedOrderReceipt

Write · Access `worker` · Scope `tenant` · Retry `no_receipt`

Send the four original dispatch fields from [GetOrderDispatchProgress](#getorderdispatchprogress), both returned revisions at the top level, and a `receipt` as in [ReportOrderStep](#reportorderstep). The receipt must be definitive. Omit the lease and idempotency key. A successful call returns `action=review`, `order_work_item_id` and `operation_id`. An exact duplicate under the unchanged review is safe. A different answer, stale version or completed decision is rejected.

## PreviewOrderUpgrade

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Pass `tenant_id`, `order_work_item_id`, exact `target_blueprint_id` and a short, single-line `reason`. Inspect `order_version`, `from_blueprint_id`, `target_blueprint_id`, `from_plan`, `to_plan`, effective `changes`, `source`, `reviewer`, `completed`, `move_items` and `plan_digest`. Only [compatible additions between steps](../blueprint-upgrades.md#move-unstarted-work) qualify.

## ApproveOrderUpgrade

Write · Access `owner` · Scope `tenant` · Retry `require_key`

As the same owner, repeat the preview fields with `approved: true`, `expected_plan_digest` and a fresh `idempotency_key`. On success check `upgrade_id`, `order_work_item_id`, `order_version` and `blueprint_id`. Retry a lost reply with the identical request and key. The [order journal](#getorderjournal) includes `upgrades` after a move.

## GetOrderJournal

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Send `order_work_item_id` for the order revision and saved `steps`. Inspect the operation, phase, pinned destination, receipts and current `review_rights` before resolving uncertainty. An optional `delayed_receipt` includes the reported receipt, arrival time, waiting start and any earlier unknown result. It remains separate from the decision.

## CancelServiceOrder

Write · Access `any` · Scope `tenant` · Retry `replay`

Supply `order_work_item_id`, `expected_version` and a requester-visible `reason` of up to 750 bytes. Returns `work_item`. An unstarted order can stop immediately. A started order waits for outstanding observations and reverses confirmed changes in dependency order, starting with dependents. A protected site purchase requires [CancelSiteOrder](site-orders.md#cancelsiteorder).

## ListOrderReviews

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Use an empty object for all unresolved orders in this company. Optional `site_id`, `search` (one line, at most 150 characters, case-insensitive title or display key), `state` and `page` narrow the result. Use exact selectors without padding. The [review queue](../orders.md#find-orders-that-need-a-check) explains `ELIGIBLE`, `NEEDS_PEER`, `EXPIRED` and the separate `RETAINED` history.

Returns `orders`, `page`, `counts` and `as_of` in Unix seconds. Each order includes `order_work_item_id`, `display_key`, `title`, optional `site_id` and `site_name`, `item_code`, `direction` (`apply` or `reverse`), `state`, `delayed` and `since` in UTC. The delayed flag reveals whether a late reply reached the journal. Receiving a reply preserves the original waiting time. Counts use the site and search filters before applying the state or page. Follow [GetOrderJournal](#getorderjournal) for evidence and fresh decision rights.

## ReconcileOrderStep

Write · Access `admin` · Scope `tenant` · Retry `replay`

An independent administrator supplies `order_work_item_id`, `expected_order_version`, `expected_version` of the step, `evidence_reference`, `decision_reason` and a definitive `receipt`. Give a visible evidence reference and reason, each on a single line without outer whitespace. The limits are 512 and 750 bytes respectively. If a delayed report arrived, use both updated revisions and a separate evidence reference without `@`. Spacing, zero-width marks and soft hyphens do not establish a separate record. An applied role grant requires the observed requester and exact expiry instant. Set `retain_applied` only after a confirmed refusal to undo an already published change. Check [the decision rules](../orders.md#cancel-and-reconcile).
