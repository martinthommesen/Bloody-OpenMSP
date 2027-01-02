# Service context and impact

[Command reference](../reference.md) · [Access and retries](../commands.md)

These operations explain how existing services relate to incidents, changes and approved actions. Inspect the [accepted assertion kinds and predicates](../../domains/assertions_commands.blood) and [traversal rules](../../domains/topology_commands.blood) when interpreting a result. Review the evidence before using it to authorize work.

## UpsertEntityAliases

Write · Access `admin` · Scope `tenant` · Retry `replay`

Pass `aliases` with `alias_uri` and `canonical_sid_uri` in each entry. When changing a mapping include its latest `revision`. Chains, cycles and aliases hiding recorded evidence fail. Returns `upserted_count`.

## ListEntityAliases

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Returns a page of `aliases`. Supply `canonical_sid_uri` to match a stored destination exactly. An alias for the destination does not match. Omit the filter or send an empty string to list all aliases. Non-string values return 400. Use the returned revision for the next change.

## DeleteEntityAlias

Write · Access `admin` · Scope `tenant` · Retry `replay`

Supply `alias_uri` and `expected_revision` to remove the current mapping. A changed revision prevents deletion.

## IngestAssertions

Write · Access `ingest` · Scope `tenant` · Retry `replay`

Supply 1 to 1,000 `assertions` with `assertion_kind`, `subject_layer` and `subject_uri`. An edge also needs `predicate`, `object_layer` and `object_uri` in the same tenant. For connector input provide `connector_binding_id` and `connector_binding_version`. Customer-facing services can set [one of five environment labels](../actions.md#service-environments) in `attributes_json`. An invalid label rejects the batch. Manual input is limited to owners, administrators and operators. [Validity and freshness](../protocols.md#interpret-assertion-history) govern when each observation appears and when it becomes stale. Returns `accepted_count` and `latest_jetstream_seq`.

Omit both binding fields for manual input. Empty IDs and versions without IDs are invalid. A matching retry rechecks manual authority or the enabled binding's company, identity and exact revision. It returns the saved acknowledgement without ingesting the batch again. Observation expiry alone does not invalidate that acknowledgement.

`valid_from` defaults to receipt time. Omit `valid_to` for an open interval or supply a [timestamp](timestamps.md) in a later whole second than `valid_from`. An explicit Unix epoch end rejects the entire batch on both intake paths. Existing history retains its original interpretation: a stored end of zero means open-ended. A retirement applies only to the reporting source.

Supply the exact binding ID as a string and its revision as an unsigned JSON integer. `ttl_seconds` also takes an unsigned integer, `confidence` a number from zero to one, and `freshness_policy` and `attributes_json` strings. Correct a rejected batch with the same request key.

`attributes_json` reserves six levels for projections, graph responses, action and approval policies, saved approval replies and stored discovery graphs. With the default depth of 16, the embedded object may use 10 counted levels. A field containing eight nested arrays fits; one more level rejects the whole batch and preserves prior evidence and receipts. If historical attributes cannot be decoded, projected reads and proposals return 400. Parseable attributes remain usable while the complete representation fits the storage and response limits.

### Recover a node after connector deletion

Use [ListNodeAssertions](#listnodeassertions) to inspect the source history even when projection fails. A corrected observation must come from the same source. A manual update cannot replace a connector observation. If the binding still exists, restore its configuration and submit the correction with its current revision.

For a **deleted** binding, a company administrator or owner can retire one current node observation. Copy the exact stored `subject_uri`, `source_binding_id` and numeric `assertion_id` from the history. Send this form of `IngestAssertions` with a fresh request key and a visible reason of up to 512 UTF-8 bytes:

```json
{"tenant_id":"acme","idempotency_key":"retire-west-72","retire_orphaned_node":{"subject_uri":"sid:cfs:app","source_binding_id":"west-feed","assertion_id":72,"reason":"The retired feed supplied unreadable attributes."}}
```

Omit the normal batch and connector controls. Edge submission is unavailable. The command refuses an existing binding, including a disabled one, or an observation that expired, was superseded or has already been retired. It appends a `NODE_RETIRE` under that source, records `retired_assertion_id` and `retirement_reason` and keeps the original evidence. An exact retry rechecks access, binding absence and the current retirement before returning the saved acknowledgement.

Check the remaining sources, including any later effective dates. Supply replacement evidence if needed, then rerun [GetBlastRadius](#getblastradius) and review the full service set and approval requirements. A cancelled action requires a fresh proposal.

## ListNodeAssertions

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Supply `subject_uri` for a page of source `assertions` in reverse recording order. Aliases resolve before matching.

## GetNode

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Supply `sid_uri` or an alias for one projected `node`. The call fails when there is no current node. If the complete node response exceeds the JSON nesting limit, the read fails with 400.

## ListNodes

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Filter the current projection by `sid_layer` or `subtype`. Returns a page of `nodes`. Check freshness before relying on the result. Only the rows selected by the filter and page are checked against the response envelope; if a selected row makes the complete response exceed the JSON nesting limit, the read fails with 400.

## GetServiceSubgraph

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Pass `root_sid_uri` and an optional unsigned integer `max_depth`. Zero or omitted means three hops. Values over eight select eight hops. Strings, fractions, negatives and null return 400 before projection. The result contains the `nodes` and `edges` reached in either direction. If node attributes make the complete graph exceed the JSON nesting limit, the whole read fails with 400.

## GetBlastRadius

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Pass `target_sid_uris` as an array of up to 128 strings, each at most 512 UTF-8 bytes. Duplicates count toward the limit. An empty array returns an empty graph. If the field is missing, contains anything other than an array of strings or exceeds either [request limit](../verification/blast-targets.md), OpenMSP returns 400 `invalid_argument` before building the graph.

Matching preserves spaces and case. OpenMSP resolves aliases, counts each distinct unresolved URI once and sorts the matched URIs. It traces up to six reverse dependency and realization hops. Check `authorized_impacted_services`, `matched_target_sid_uris`, `target_is_stale` and `redacted_summary.unresolved_target_count` alongside the subgraph. An unresolved target can leave affected services unknown.

The graph includes all edges between reached URIs, even when the predicate did not extend the search. If the complete graph exceeds the JSON nesting limit, expect 400. A mutation requires that complete preview through dispatch, including properties outside the policy. OpenMSP can still derive a ticket's `impacted_cfs_uris` from the service IDs reached by the same search.

## CorrelateRecentChanges

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Pass `origin_sid_uri` to find nearby `changes` linked by modification evidence. `lookback_seconds` defaults to 7,200 and cannot exceed 604,800. `max_hops` defaults to four and cannot exceed six. Check the change evidence before attributing a cause. If a returned change's copied properties make the complete response exceed the JSON nesting limit, the read fails with 400; unrelated projected rows do not cause refusal.

## ListPortalServices

Read · Access `any` · Scope `tenant` · Retry `read_only`

Read `services` for the tenant. The result includes service references from subscriptions and provisioned orders, deduplicated by URI with display names. Supply `page` to receive only the selected services with page metadata. Omit `page` for the whole set. Creating a requester ticket checks the selected URI against current company eligibility rather than the page that was displayed.
