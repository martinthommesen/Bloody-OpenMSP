# Service cases and notices

[Command reference](../reference.md) · [Access and retries](../commands.md)

See [Respond to a confirmed impact](../assurance.md) for the policy, operator decisions and recovery checks. Every write needs a fresh idempotency key. Retry the same input with its original key.

## SetServiceActionPolicy

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Choose `site_id`, `service_id`, `expected_version` (zero at first), `enabled` and `reason`. When enabling, include the current `response_version`, `handover_version` and the complete [policy](../assurance.md#choose-what-can-happen). Disable with the current settings version and omit those three fields. The next assessment applies the change, including to an ongoing interruption. Returns `settings`.

## GetServiceActionPolicy

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Supply `site_id` and `service_id`. Returns `settings`, including the pinned support team, site approvals, dependency revisions and response version. A missing record means no policy has been saved.

## ListServiceActions

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Operators, administrators and owners can filter the private `actions` queue by `site_id` and `service_id`. Use `page` to continue. Each result is the most recent decision for one episode. Inspect the `gate` alongside both permission flags and the actual effects.

## GetServiceAction

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Supply `impact_id` and optional `page`. Returns the latest `action`, the newest decision `events` first and the original `authority` for each committed effect in issue order. The private record includes the paths assessed and the agreement decision. The same staff restrictions apply as on the list.

## ListServiceCases

Read · Access `any` · Scope `tenant` · Retry `read_only`

Supply an active `site_id` with view and support rights. Optionally filter by `service_id` or continue with `page`. Returns `cases` with the customer reference, service label, initial impact, status and dates.

## GetServiceCase

Read · Access `any` · Scope `tenant` · Retry `read_only`

Supply `site_id` and the public `case_id` from `ListServiceCases`. Requires site view and support. Returns `case` and the customer’s `deadlines`. Internal work, resource paths and supplier clocks stay private.

## ListServiceNotices

Read · Access `any` · Scope `tenant` · Retry `read_only`

Supply an active `site_id` with view rights. Optionally filter by `service_id` or continue with `page`. Returns `notices` newest first. Each carries a service, `kind` and creation time. An `acknowledged_at` belongs to this principal.

## AcknowledgeServiceNotice

Write · Access `any` · Scope `tenant` · Retry `require_key`

Supply `site_id` and `notice_id`. Requires current site view access, including on replay. The first acknowledgement for this actor and role fixes `acknowledged_at`. No other reader’s inbox changes.
