# Agreements and support coverage

Use the [agreement guide](../agreements.md) for publication and change control and the [terms guide](../terms.md) for the exact decision rules. All operations run in one company. Owner access also requires live elevation when configured. Party and agreement codes are independent lowercase slugs unique within that company.

## RegisterAgreementParty

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Register a named party with `code`, `name` and `role` of `PROVIDER`, `CUSTOMER` or `SUPPLIER`. Returns `party` with stable `id`. A party identifies an obligation holder and grants no account access.

## ListAgreementParties

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Returns `parties` with identifiers and roles for publication. Use `page` to retrieve more.

## PublishAgreement

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Supply `code` for a new agreement. To replace terms, supply `agreement_id` and `expected_version` instead. Each publication needs `name`, `reason` and a complete array of [clauses](../terms.md#bind-an-agreement). Optional `starts_at` defaults to now. Optional `ends_at` is exclusive. Use RFC 3339 whole seconds. Returns `agreement` with the new version. Earlier publications and calendar snapshots remain immutable.

## WithdrawAgreement

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Require `agreement_id`, `expected_version` and `reason`. Immediately end all authority, including scheduled revisions. Returns `agreement` with `withdrawn_at`, the actor and the reason. Withdrawal is final. Earlier decisions still use the terms effective at their assessment instant.

## ListAgreements

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Returns `agreements` with current record versions, including withdrawn agreements. Use `page` to retrieve more. The latest publication can be scheduled. Resolve coverage for a specific duty and time before acting.

## GetAgreement

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Supply `agreement_id`. Returns `agreement`, `revisions` and the selected `publication` including its published clauses and calendar snapshots. Optional `version` selects a published revision, defaulting to the latest publication. Use `page` for revision summaries.

## ResolveAgreement

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Supply `site_id`, `duty` and relevant `service_id`, `resource_id` and `asset_id`. Optional `at` is an RFC 3339 whole second, defaulting to now. Returns `decision`, `customer_clocks` and `supplier_clocks` for that path. This provider-only assessment does not create cases, notify anyone or start clocks.

## GetSupportCoverage

Read · Access `any` · Scope `tenant` · Retry `read_only`

Requires a live `VIEW` right on `site_id`. Supply `duty` and optionally a delivered `service_id` at that site. Returns current `coverage` with support status, customer targets and review indication. Supplier duties, party IDs, business calendar data and automation gates stay private.
