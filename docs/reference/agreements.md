# Agreements and support coverage

Use the [agreement guide](../agreements.md) for publication and change control and the [terms guide](../terms.md) for the exact decision rules. All operations run in one company. Owner access also requires live elevation when configured. Party and agreement codes are independent lowercase slugs unique within that company.

## RegisterAgreementParty

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Register a named party with `code`, `name` and `role` of `PROVIDER`, `CUSTOMER` or `SUPPLIER`. Returns `party` with stable `id`. A party identifies an obligation holder and grants no account access.

## ListAgreementParties

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Returns `parties` with identifiers and roles for publication. Use `page` to retrieve more.

## PreviewAgreement

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Send a proposed `PublishAgreement` body without an idempotency key. Returns `preview` with the proposed version, checked clauses, dates and pinned calendar data. Duty names use 1 to 64 lowercase ASCII letters, digits or interior hyphens. This check reserves no code, revision or calendar. Publication validates all references and duty names again at commit time. Historical revisions keep their exact stored labels; the lowercase contract applies to the proposed clauses.

## PublishAgreement

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Supply `code` for a new agreement. To replace terms, supply `agreement_id` and `expected_version` instead. Each publication needs `name`, `reason` and a complete array of [clauses](../terms.md#bind-an-agreement). Clause duties use the same validated 1-to-64-character lowercase contract as preview and support intake. A replacement preserves earlier revisions unchanged, including reference-valid historical labels outside the lowercase contract. Optional `starts_at` defaults to now. Optional `ends_at` is exclusive. Use RFC 3339 whole seconds. The serialized map of unique selected calendars is limited to 256 KiB: repeated references to one calendar version store one snapshot, while distinct calendars and revised versions are selected separately. Returns `agreement` with the new version. Earlier publications and calendar snapshots remain immutable.

## WithdrawAgreement

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Require `agreement_id`, `expected_version` and `reason`. Immediately end all authority, including scheduled revisions. Returns `agreement` with `withdrawn_at`, the actor and the reason. Withdrawal is final. Earlier decisions still use the terms effective at their assessment instant. Withdrawal preserves every stored revision unchanged, including historical labels outside the lowercase contract.

### Historical duty labels

Older publications may contain a reference-valid duty label outside the lowercase contract, for example `Repair`. Stored revisions remain unchanged and still participate in history, replacement and withdrawal; malformed blank, padded or control-character evidence still fails generic integrity. Provider-only `ResolveAgreement` and `BindWorkAgreement` accept the exact reference-valid label, but `ListSupportDuties`, `ListBindingDuties`, customer `GetSupportCoverage` and `RequestServiceSupport` require the lowercase contract. Recover by publishing a replacement with a contract-valid duty or withdrawing the agreement; never rewrite the stored label or reset the store.

## ListAgreements

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Returns `agreements` with current record versions, including withdrawn agreements. Use `page` to retrieve more. Optional `site_id` selects the latest publications with a company clause or a scope at that site. An exclusion does not remove an entry from the directory. Expired, withdrawn and scheduled records remain available for review. Resolve coverage for a specific duty and time before acting.

## GetAgreement

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Supply `agreement_id`. Returns `agreement`, `revisions` and the selected `publication` including its published clauses and calendar snapshots. Optional `version` selects a published revision, defaulting to the latest publication. Historical revisions retain their exact stored labels, including reference-valid labels outside the lowercase contract. Use `page` for revision summaries.

## ResolveAgreement

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Supply `site_id`, `duty` and relevant `service_id`, `resource_id` and `asset_id`. For multiple affected resources on one service, send `service_id` and a nonempty list of distinct `resource_ids`. Omit the singular resource and asset fields. Optional `at` is an RFC 3339 whole second, defaulting to now. Provider-only resolution accepts the exact reference-valid duty label, including a historical label outside the lowercase contract, so past promises remain inspectable without transformation. Returns `decision`, `customer_clocks` and `supplier_clocks` for the verified paths. For multiple paths, `decision.subject` names the delivery and `decision.paths` gives each linked resource and equipment. This provider-only assessment does not create cases, notify anyone or start clocks.

A live assessment without `at` also returns `coverage_token`. This provider-specific check covers the entire decision, affected subjects, versions, supplier commitments, specifications and pinned schedules. Its value stays stable as the clock advances until the evidence changes. It never grants access.

## ListBindingDuties

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Supply `site_id` and the same path selectors as `ResolveAgreement`. Omit `duty` and `at`. Returns paged candidate `duties` for the verified paths, each with a `duty` label. All selected paths must support the duty and agree on accountability. Only contract-valid labels are offered; historical out-of-contract labels remain private in history. Always resolve the selected duty again for the combined decision.

## ListSupportDuties

Read · Access `any` · Scope `tenant` · Retry `read_only`

Supply a `site_id` with live `VIEW` access. Include `service_id` to select a specific delivery at that site. Returns paged `duties` sorted by `duty`, one label per effective, unambiguous support grant. Excluded obligations and supplier commitments cannot introduce labels. Each label uses the same validated lowercase duty contract as publication and support submission. Out-of-contract historical labels are omitted rather than exposed. Use `page` to retrieve more.

## GetSupportCoverage

Read · Access `any` · Scope `tenant` · Retry `read_only`

Requires a live `VIEW` right on `site_id`. Supply `duty` (the same 1-to-64-character lowercase slug contract as publication and support submission) and optionally a delivered `service_id` at that site. Historical out-of-contract labels are rejected here. Returns current `coverage` with support status, customer targets and review indication. Supplier duties, party IDs, business calendar data and automation gates stay private.

Before composing a private report, a requester or client with `VIEW` and `SUPPORT` can also send `check_intake: true`, `service_id` and the current numeric `service_version`. Only this check returns `coverage.report_available`. A false result can mean a change to readiness, activation, coverage or the availability of a published supplier clock. It never identifies a supplier. The check neither reserves access nor creates a report. `RequestServiceSupport` checks eligibility again when submitted.

Checked reads validate the flag, reporter, delivery, service revision and duty before loading time zones. A malformed flag or duty returns `400 invalid_argument`, a disallowed reporter or delivery returns `403 permission_denied`, and a stale revision returns `409 aborted`. If current zone data or a published customer clock is unavailable, the check returns `503 coverage_unavailable` without disclosing calendar details. Choose another duty or contact the provider. Ordinary coverage reads keep their existing response and error behavior.

## BindWorkAgreement

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Bind one open incident to the current support commitments. Supply `work_item_id`, the work item's `expected_version`, `site_id`, `duty`, `reason` and any relevant `service_id`, `resource_id` and `asset_id`. For multiple affected resources use `service_id` and `resource_ids` as in `ResolveAgreement`. A service case already belongs to its own binding workflow. Include `expected_coverage_token` from the live assessment to require the exact reviewed commitments. Returns the private `binding`, including verified `paths` when several apply. See [work deadlines](../work-deadlines.md) for the distinction between manual binding and automatic case creation.

## AddSupplierDuties

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Supply `work_item_id`, the binding's `expected_version`, `reason` and the additional affected `resource_id` or `asset_id`. The original site, service and duty stay fixed. For a reviewed addition use `expected_coverage_token` from a live `ResolveAgreement` on that new path with those original selectors. Returns the new `binding` and `added` count. No customer clock changes.

## TransitionSupplierDuty

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Record an independently verified supplier update. Supply `work_item_id`, `duty_id`, that supplier duty's `expected_version`, `target_lifecycle_state`, `reason` and `evidence_reference`. Returns the updated `duty`. This records evidence inside the company. It sends no external request.

## GetWorkAgreement

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Supply `work_item_id` for the current `binding`, `customer` and `supplier` duties, plus paged `history`. Each duty contains a revision, status, original agreement and clause references, and live clocks. Use `page` for earlier events. When `include_unbound` is `true`, an incident without a binding returns `bound: false` instead of a missing-record fault. A failed lookup of a linked obligation still fails the whole read.

## GetWorkDeadlines

Read · Access `any` · Scope `tenant` · Retry `read_only`

Supply `site_id` and `work_item_id`. Both current `VIEW` access at the bound site and visibility of the work item are required. A service case uses this work route internally. External recipients must use the authorized case view. Returns projected customer `deadlines`. Supplier records, party IDs, agreement terms and internal evidence stay private.

## ListAgreementDeadlines

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Page `deadlines` across incidents in one company, projected at `as_of` using each accepted calendar. Optional filters include `promise` (`CUSTOMER` or `SUPPLIER`), `metric_kind`, `site_id`, `party_id`, `work_item_id` (ID or display key) and `search` for site, party, ticket key or title. Select a `bucket` of `ACTIVE` (default), `ATTENTION`, `BREACHED`, `UPCOMING`, `PAUSED`, `COMPLETED` or `MISSED`. Set `window_seconds` from 1 through 604800 for upcoming deadlines. The default is 3600. The separate `customer` and `supplier` totals follow the filters before bucket selection and paging. See [deadline review](../agreement-workspace.md#prioritize-deadlines).
