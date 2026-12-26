# Service cases and notices

[Command reference](../reference.md) · [Access and retries](../commands.md)

See [Report a service problem](../support.md) for private support requests and [Respond to a confirmed impact](../assurance.md) for the policy, operator decisions and recovery checks. Every write needs a fresh idempotency key. Retry the same input with its original key.

## SetServiceActionPolicy

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Send the `review_token` from [PreviewServiceActionPolicy](#previewserviceactionpolicy) with unchanged fields. Choose `site_id`, `service_id`, `expected_version` (zero at first), `enabled` and `reason`. When enabling, include the current `response_version`, `handover_version` and the complete [policy](../assurance.md#choose-what-can-happen). Disable with the current settings version and omit those three fields. The next assessment applies the change, including to an ongoing interruption. Returns `settings`.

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

Supply an active `site_id` with view and support rights. Use `service_id`, `state` and `page` to narrow results. `state` takes `ALL` (default), `ACTIVE`, `CLOSED`, `NEEDS_REPLY` or `AWAITING_CUSTOMER`. Select `NEEDS_REPLY` for open reports where the reporter wrote last and the provider owes a reply. `AWAITING_CUSTOMER` selects reports explicitly waiting on the customer in either `WAITING_CUSTOMER` or `AWAITING_CLIENT_INFO`. Returns `cases` with origin, reference, service label, initial impact or subject, status and dates. Private reports are limited to the reporter in their original role and authorized provider staff. Visibility applies before pagination.

## GetServiceCase

Read · Access `any` · Scope `tenant` · Retry `read_only`

Supply `site_id` and a visible `case_id` from `ListServiceCases`. Requires site view and support. Returns `case`, customer `deadlines` and `messages` newest first. Continue with `page`. Provider staff also see `work_item_id`, `work_version`, eligible `work_states` for staff transitions and any resolution evidence. Resource paths and supplier clocks stay private.

## ListServiceNotices

Read · Access `any` · Scope `tenant` · Retry `read_only`

Supply an active `site_id` with view rights. Optionally filter by `service_id` or `unread: true` before pagination with `page`. Returns `notices` newest first. Each carries a service, `kind` and creation time. An `acknowledged_at` belongs to this principal.

## AcknowledgeServiceNotice

Write · Access `any` · Scope `tenant` · Retry `require_key`

Supply `site_id` and `notice_id`. Requires current site view access, including on replay. The first acknowledgement for this actor and role fixes `acknowledged_at`. No other reader’s inbox changes.

## RequestServiceSupport

Write · Access `any` · Scope `tenant` · Retry `require_key`

Client or requester with `VIEW` and `SUPPORT` at the delivery site. Supply `site_id`, `service_id`, `service_version`, `duty`, a single-line `subject` and a plain-text `message` (1 to 4,000 bytes after trimming). Optionally include a visible `related_case_id` on this service. Requires current sign-off, eligible support terms and an active purchase if previously linked. Returns a private `case` reference and version.

## PostServiceCaseMessage

Write · Access `any` · Scope `tenant` · Retry `require_key`

An authorized reporter or provider team member supplies `site_id`, `case_id`, `expected_version` and `message`. The first provider reply starts work. A reporter reply resumes a wait for customer information. Returns the updated case reference. Use a related request for a closed case or a monitoring incident.

## ResolveReportedCase

Write · Access `staff` · Scope `tenant` · Retry `require_key`

Owners, administrators and operators send `site_id`, `case_id`, `expected_version`, `expected_work_version` and the resolution `message` for the customer. Record internal `reason` and `evidence_reference` separately. Both versions must still match. Closes the conversation and resolves the provider incident in one transaction. The supplier commitment continues independently.

## PreviewServiceActionPolicy

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Send the [proposed settings](#setserviceactionpolicy) without a review token. Inspect `review.settings`, including the team, site acceptances and input revisions. When enabling, compare `subscription_ok`, direct service permissions and any projected decision under the current evidence. `would_open` and `would_notify` predict new effects after checking the affected paths and prior actions. The next assessment checks authority again. Returns `review_token` for the same actor, company and proposal. This command creates no policy, case or notice.
