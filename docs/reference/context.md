# Service context and impact

[Command reference](../reference.md) · [Access and retries](../commands.md)

These operations explain how existing services relate to incidents, changes and approved actions. Inspect the [accepted assertion kinds and predicates](../../domains/assertions.blood) and [traversal rules](../../domains/topology.blood) when interpreting a result. Review the evidence before using it to authorize work.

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

Supply 1–1,000 `assertions` with `assertion_kind`, `subject_layer` and `subject_uri`. An edge also needs `predicate`, `object_layer` and `object_uri` in the same tenant. Customer-facing services can set [one of five environment labels](../actions.md#service-environments) in `attributes_json`. An invalid label rejects the batch.

Choose one source for the whole request. A retirement withdraws only that source's observation.

- For connector evidence, send the enabled binding's exact, nonempty `connector_binding_id` string and current `connector_binding_version` as an unsigned JSON integer. Spaces in the ID matter. A quoted number such as `"1"` fails. Workers must use this path.
- For manual evidence, omit **both** fields. Only owners, administrators and company operators may submit manually. An empty ID, a null value or a version alone cannot select manual priority.

For callers allowed to report manually, an empty or non-string ID or a version without an ID returns 400. Workers without a nonempty string ID receive 403. A supplied version of the wrong type returns 400. An unknown ID returns 404, including when extra spaces change it. A disabled binding or an omitted or stale version on a known binding returns 409.

Check `accepted_count` and `latest_jetstream_seq` on success. If validation rejects a new batch, no observations are saved and you can correct it under the same `idempotency_key`. After acceptance, retry with the original key and body. Changing the body under that key returns 409. See [source checks and retries](../verification/record-assertion-writes.md) and [validity and freshness](../protocols.md#interpret-assertion-history).

An `attributes_json` object can fit on its own and exceed the JSON nesting limit inside a graph or action policy. If an impact check fails for this reason, submit a shallower observation from the same source and retry the check. See [service impact checks](../verification/service-impact.md).

## ListNodeAssertions

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Supply `subject_uri` for a page of source `assertions` in reverse recording order. Aliases resolve before matching.

## GetNode

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Supply `sid_uri` or an alias for one projected `node`. The call fails when there is no current node.

## ListNodes

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Returns a page of current `nodes`. Supply `sid_layer`, `subtype` or both. Each nonempty string must match exactly, including any spaces in the subtype. An omitted or empty string leaves that field unrestricted. Non-string values return 400 even when no nodes match. Check freshness before relying on the result.

## GetServiceSubgraph

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Pass `root_sid_uri` to list the `nodes` and `edges` reachable in either direction. If the root does not resolve to a current node, both lists are empty.

Omit `max_depth` or send zero for three hops. To choose a different limit, send an unsigned 64-bit JSON integer. The server stops after eight hops even if you request more. Quoted numbers, `null`, negative values, fractions, exponent notation and integers too large for 64 bits return 400.

If a node's attributes make the graph exceed the JSON nesting limit, the whole read fails with 400.

## GetBlastRadius

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Pass `target_sid_uris` as an array of up to 128 strings, each at most 512 UTF-8 bytes. Duplicates count toward the limit. An empty array returns an empty graph. If the field is missing, contains anything other than an array of strings or exceeds either [request limit](../verification/blast-targets.md), OpenMSP returns 400 `invalid_argument` before building the graph.

Matching preserves spaces and case. OpenMSP resolves aliases, counts each distinct unresolved URI once and sorts the matched URIs. It traces up to six reverse dependency and realization hops. Check `authorized_impacted_services`, `matched_target_sid_uris`, `target_is_stale` and `redacted_summary.unresolved_target_count` alongside the subgraph. An unresolved target can leave affected services unknown.

The graph includes all edges between reached URIs, even when the predicate did not extend the search. If the complete graph exceeds the JSON nesting limit, expect 400. OpenMSP can still derive a ticket's `impacted_cfs_uris` from the service IDs reached by the same search.

## CorrelateRecentChanges

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Pass `origin_sid_uri` to find nearby `changes` linked by modification evidence. `lookback_seconds` defaults to 7,200 and cannot exceed 604,800. `max_hops` defaults to four and cannot exceed six. Check the change evidence before attributing a cause.

## ListPortalServices

Read · Access `any` · Scope `tenant` · Retry `read_only`

Read `services` for the tenant. Each eligible service appears once by `sid_uri`, with its display name when available. A subscription or a provisioned order can grant eligibility. On **New request**, the requester can choose one affected service from this list. The server checks eligibility again when creating the incident.

Omit `page` for the complete list. Supply `page.page_size` for a page and pass the returned `page.next_page_token` as `page.page_token` to continue. The paged response includes `page.total_count`. Paging limits the response size. The server still projects the tenant graph and identifies all eligible services before slicing the list.
