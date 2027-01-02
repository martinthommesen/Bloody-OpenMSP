# Service inventory and impact

[Command reference](../reference.md) · [Map a service](../service-map.md) · [Read a dependency assessment](../topology.md)

Owners, administrators and operators manage an active company’s map. The handler narrows the `staff` route to those roles. Clients and requesters can see delivery summaries at a named active site with `VIEW`. No operation grants access to another company. Every write requires an `idempotency_key`. Register and update commands accept `reviewed_at` and `review_token` together to require a current [preview](#previewservicechange).

## RegisterServiceResource

Write · Access `staff` · Scope `tenant` · Retry `require_key`

Send `site_id`, `code`, `name` and `category`. Optionally supply [requirements and versions](../service-map.md#change-a-definition), `asset_id` with `asset_version`, or `monitor_id` with `monitor_profile_version`. Both bindings can coexist at the same site. Returns the stored `resource`.

## UpdateServiceResource

Write · Access `staff` · Scope `tenant` · Retry `require_key`

Supply `resource_id`, `site_id`, `expected_version` and `reason`. Change `name`, `category`, requirements, direct dependency versions or bindings. Use `detach_asset` and `detach_monitor` to remove existing bindings. Removing equipment also requires detaching its monitor. Returns the updated `resource`.

## GetServiceResource

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Supply `resource_id` and optionally `site_id`. Returns the stored `resource` with its current `status` and `shared_inlet` flag. Read `EvaluateServiceMap` for the evidence behind that status. Pass the same `sharing` selector as in `ListServiceResources` to confirm eligibility. A selected resource that no longer qualifies returns `409`. The [shared supply commands](sharing.md) check the resource revision and eligibility again before any write.

## ListServiceResources

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Read a page of `resources` ordered by ID. Optionally filter by `site_id`, `category` and `service_id`. The service filter includes direct and transitive dependencies along active site paths, including backups. The site filter applies to the returned resources. `shared_inlet` identifies a current, accepted incoming connection for [site handover](../readiness.md). It does not certify signal health. Use `search` for a case-insensitive match on name, code or category and `status` for one current health value. `counts` groups matching resources before the status filter and pagination. `as_of` is the server assessment time in Unix seconds.

Only resource queries support the optional `sharing` selector. Use `EXPORT` as the provider owner for directly measured resources with current bindings and no dependencies. Use `RECEIVE` as the receiving administrator for separate unbound resources available to connect. The server checks eligibility before counting and paging. A temporarily unavailable supplier still reserves a receiving resource until the connection ends.

## RegisterServiceDelivery

Write · Access `staff` · Scope `tenant` · Retry `require_key`

Send `site_id`, `code`, `name` and `category`. Optionally add `requirements` with `dependency_versions` and a direct `monitor_id` with `monitor_profile_version`. Link equipment through a resource. Returns the stored `delivery`.

## UpdateServiceDelivery

Write · Access `staff` · Scope `tenant` · Retry `require_key`

Supply `service_id`, `site_id`, `expected_version` and `reason`. Change `name`, `category`, `requirements` with `dependency_versions` or the monitoring binding. To remove the monitor send `detach_monitor: true`. Returns the updated `delivery`.

## GetServiceDelivery

Read · Access `any` · Scope `tenant` · Retry `read_only`

Supply `service_id` and, for clients and requesters, `site_id`. The `delivery` summary includes `id`, `tenant_id`, `site_id`, `code`, `name`, `category`, `version` and current `status`. Only inventory staff receive the full definition.

## ListServiceDeliveries

Read · Access `any` · Scope `tenant` · Retry `read_only`

Read a page of `deliveries` ordered by ID. The site and summary rules for `GetServiceDelivery` apply. Optionally filter by `category`. Only inventory staff can filter by `resource_id` for direct and transitive dependencies through active sites. Use `search` for a case-insensitive match on name, code or category and `status` for one current health value. `counts` covers the accessible search results before the status filter and pagination. Omitted statuses have a zero count. `as_of` is the server assessment time in Unix seconds.

## EvaluateServiceMap

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Read `as_of` and a page of `nodes` ordered by ID. Optionally restrict returned nodes by `site_id` or `node_id`. Each node has a [status, witnesses and reverse impact](../topology.md) plus an [evidence basis](../service-map.md#interpret-the-evidence). Add `recovery_after` in unsigned Unix seconds to include the advisory `recovery_ready` flag and effective `recovery_after` cutoff, which advances to the latest edit on this path. Evaluation always includes the company’s full graph.

## ReconstructServiceMap

Read · Access `any` · Scope `tenant` · Retry `read_only`

Supply one `node_id`, a positive whole Unix second `at` no later than the server clock, and optionally `site_id`. For a client or requester, `site_id` is required and the node must be a delivery at that active site with a current `VIEW` grant. Invalid selectors and future times return `400`; unavailable targets and lost access return `403`. Example request after selecting a company:

```json
{"node_id":"delivery-id","site_id":"site-id","at":1800000000}
```

The [comparison](../service-map.md#compare-an-incident-with-the-live-map) returns `known` (receipts through `at`), `revised` (same instant, including later receipts) and `current` (server time). Each has `at`, `node_id`, `status`, `incomplete`, `late` and, where known, `name`, `code` and `version`. A root `gap` explains a missing definition. These summaries are the entire customer response.

Staff also receive `nodes` in each view, root first, then each reachable input once in breadth-first declaration order. Match on `node_id`, not position. The returned definition includes `version`, `updated_at`, `dependency_versions` and applicable monitor and asset bindings. `requirements` include membership, minimums and [witnesses](../topology.md#interpret-the-result). Each node reports `status`, `best`, `worst`, `root_candidates`, `shared_dependencies` and either a definition `gap` or its `basis` and `evidence`. A measured source reports `observed_at`, `received_at`, `age_secs`, `valid_until`, `signal`, `evidence_id` and `late`. `evidence.gap` names a missing, ineligible or expired input. Follow member IDs for derived status. This read neither pins a future response nor grants recovery or approval authority.

When metrics have different retention limits, `evidence.measure_gaps` identifies missing readings by metric key. `incomplete` can be true even for a confirmed outage: an evicted informational reading does not invalidate a retained availability failure.

## GetOutageTimeline

Read · Access `any` · Scope `tenant` · Retry `read_only`

Supply `site_id`, `node_id` and a positive whole Unix second `at` no later than now. Use the [map history](#reconstructservicemap) selectors. A provider owner, operator or currently assigned provider operator may start at a resource. Other readers must select one delivery at an active site with current `VIEW`. A missing or inaccessible target returns `403`. Unknown fields and future instants return `400`.

The [outage timeline](../service-map.md#follow-an-outage) contains `timeline.incident` (revised assessment), `resource` and `deliveries`. A resource selects deliveries through the retained requirements at `at`, including standby and nested paths. Each delivery appears once with `site_id`, current `site_name`, `service_id`, `known`, `revised`, `current`, chronological `updates`, `cases` and `periods`. A missing definition yields no inferred links. The current map never supplies missing historical paths.

- **Response.** For a recorded impact spanning `detected_at ≤ at < recovered_at` (or still active), provider staff see assessments, permission decisions and `checks`. A permission is not a case or a notice. Readers can see linked site inbox notices. Cases and customer clocks need `SUPPORT` and case access. Private reports are separate: only authorized staff or the reporter see a report opened during that episode or linked to its monitoring case. No message body is exported.
- **Period.** Staff and authorized `SIGN_OFF` reviewers see decisions on this delivery for `starts_at ≤ at < ends_at`. When starting at a resource, the decision’s accepted dependencies must include that resource and revision. The `selected` result is for the whole period. `reported_loss` is the reported interval containing `at`, when present. Neither a map finding nor the duration of an impact is an availability calculation.
- **Finance.** Only the provider owner sees supplier duties and progress, filing terms and `remedies`. A supplier event must have `occurred_at` equal to `at`; it appears only on its originating decision. Use the event reference to confirm the relationship: a time match alone cannot prove cause. Customer credits reference the reconciled [frozen line](subscriptions.md#getsitebillline) once authorized. `parent_id` links a separate reduction. Only `settlement_recorded: true` indicates an explicit matching [settlement](decision-finance.md#recorddecisionsettlement), not an actual funds transfer.

The read and workspace JSON download each use a fresh authorized snapshot. Neither produces an accounting packet, issues a notice, acknowledges a message, updates a case or bill, or contacts another system. Map retention limits apply. More than 32 exposed deliveries, 256 updates per delivery or a 1 MiB timeline returns `409`; inspect a single delivery or its source histories instead.

## GetServiceTopology

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Supply `site_id` and `node_id` as a provider owner, company administrator or operator. Returns `topology` with one `as_of` time, the selected `node`, its `result`, the evidence `basis` and `links` indexed by node ID. The response covers direct requirements, shared dependencies, possible causes and dependent services. A suspended site has no followable link. Use the service and resource lists to locate nodes.

## GetServiceInputs

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Send `site_id` and optionally the current `node_id` when editing. Returns other active company nodes, plus up to 50 available site monitors and assets per kind. Use `search` to narrow these two lists. Include a selected `monitor_id` or `asset_id` to retain an eligible choice across searches. Check `more_monitors` and `more_assets`.

## PreviewServiceChange

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Send `kind` (`RESOURCE` or `SERVICE`) and `definition` with exactly the fields of one register or update command. Keep request metadata on the outer request. Returns the projected status, affected deliveries, monitoring state, `reviewed_at` and `review_token`. To commit, send the original definition fields to the matching write with both review fields and a fresh idempotency key. Refresh the preview after a conflict or after 15 minutes.

## ForecastServiceImpact

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Choose exactly one selector. Use `node_ids` for explicit resource or delivery IDs. Use `resource_uris` for every active path bound to the same physical identity. Send 1 to 32 distinct strings. An unknown or suspended node ID fails the request. A URI and its current alias count as the same target. Both submitted and resolved URIs must contain 1 to 512 bytes without whitespace or control characters. An input with no accessible mapped monitor appears in `unmapped` exactly as submitted.

Returns `as_of` in UTC epoch seconds, matched `targets`, `unmapped` and potentially affected `deliveries` for one company. Each node includes its site, code, name, kind, version and current and hypothetical capacity bounds in `before` and `after`. Count a delivery once even if it uses several selected targets. A selected delivery also appears in `deliveries`. Read the [forecast limits](../service-map.md#forecast-a-loss) before relying on a result.

## PreviewServiceMapImport

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Supply `source_reference`, `reason`, `expected_count` and `nodes` using the [service map format](../service-map-import.md). Returns `review`, `reviewed_at` and `review_token` without recording a change. Check the resolved site, equipment and monitor in `review.bindings` and the existing dependencies in `review.external`.

## ImportServiceMap

Write · Access `staff` · Scope `tenant` · Retry `require_key`

Repeat the reviewed manifest with `review_token`, `reviewed_at` and a new `idempotency_key` within 15 minutes. Returns `import` with the original review and the new IDs in `entries` in input order. A company can use each source reference once. Keep the key to retry the same request.

## GetServiceMapImport

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Supply `import_id` to read the original `import` for a map whose sites and current links are still available. This historical receipt includes no live health assessment.

## ListServiceMapImports

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Optionally supply `page`. Returns visible `imports` with their IDs, source references, expected counts, reasons, authors and creation times. An import spanning a suspended site is omitted before counting and paging.
