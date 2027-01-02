# Service cases and notices

[Command reference](../reference.md) · [Access and retries](../commands.md)

See [Report a service problem](../support.md) for private support requests and [Respond to a confirmed impact](../assurance.md) for the policy, operator decisions and recovery checks. Every write needs a fresh idempotency key. Retry the same input with its original key.

## SetServiceActionPolicy

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Send the `review_token` from [PreviewServiceActionPolicy](#previewserviceactionpolicy) with unchanged fields. Choose `site_id`, `service_id`, `expected_version` (zero at first), `enabled` and `reason`. When enabling, include the current `response_version`, `handover_version` and the complete [policy](../assurance.md#choose-what-can-happen). Disable with the current settings version and omit those three fields. The next assessment applies the change, including to an ongoing interruption. Returns `settings`.

## GetServiceActionPolicy

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Supply `site_id` and `service_id`. Returns `settings`, including the pinned support team, site approvals, dependency revisions and response version. A missing record means no policy has been saved.

## CompareServiceActionPolicies

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Supply `tenant_id`, `started_at`, exclusive `ends_at`, `interval_secs`, one to eight distinct `deliveries` (`site_id`, `service_id`), `proposal` and `rates`. Choose whole intervals in an ended window of up to seven days, at most 64 delivery assessments. An empty `proposal` compares current rules with themselves; otherwise change one [policy field or unknown-site rule](../response-comparison.md). Supply an uppercase three-letter `rates.currency` and optional nonnegative integer `case_minor`, `notice_minor`, `approval_minor`.

Returns `report` with policy revisions, evidence, decisions, `changed_deliveries`, `differences` and `comparison_id`. For review or JSON export repeat with `expected_comparison` set to that ID. The command checks present access, reconstructs both runs and refuses a mismatch with 409. No saved snapshot, automatic action, activation or review token.

## ListServiceActions

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Operators, administrators and owners can filter the private `actions` queue by `site_id` and `service_id`. Use `page` to continue. Each result is the most recent decision for one episode. Read `status` for the service finding and `gate` for the policy decision. Both `REDUNDANCY_LOST` (confirmed reduced backup) and `UNCERTAIN` (insufficient evidence) can have `gate: IMPACT_REVIEW`. This gate allows no new case or notice. Check the permission flags and actual effects separately.

## GetServiceAction

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Supply `impact_id` and optional `page`. Returns the latest `action`, the newest decision `events` first and the original `authority` for each committed effect in issue order. The private record includes the paths assessed and the agreement decision. The same staff restrictions apply as on the list.

## ListServiceCases

Read · Access `any` · Scope `tenant` · Retry `read_only`

Supply an active `site_id` with view and support rights. Use `service_id`, `state` and `page` to narrow results. `state` takes `ALL` (default), `ACTIVE`, `CLOSED`, `NEEDS_REPLY` or `AWAITING_CUSTOMER`. Select `NEEDS_REPLY` for open reports where the reporter wrote last and the provider owes a reply. `AWAITING_CUSTOMER` selects reports explicitly waiting on the customer in either `WAITING_CUSTOMER` or `AWAITING_CLIENT_INFO`. Returns `cases` with origin, reference, service label, initial impact or subject, status and dates. Private reports are limited to the reporter in their original role and authorized provider staff. Visibility applies before pagination.

## GetServiceCase

Read · Access `any` · Scope `tenant` · Retry `read_only`

Supply `site_id` and a visible `case_id` from `ListServiceCases`. Requires site view and support. Returns `case`, customer `deadlines` and `messages` newest first. Continue with `page`. A private message has a case `position`, `channel` (`DIRECT` for the workspace or ordinary API, `OFFLINE_EMAIL` or `OFFLINE_CHAT`), `mine` and `from_staff`. Provider staff also see `work_item_id`, `work_version`, eligible `work_states` for staff transitions, any resolution evidence and per-message `deliveries`. Resource paths and supplier clocks stay private.

To follow a simulated peer's link, pass its complete `channel_link` object (`peer`, `token`) alongside the site and case. Only the original reporter in the same role can open it, with the same live grant and consent. A normal direct read by that reporter also lists configured `channels` with `peer`, `version`, `enabled` and effective `active` status. No channel consent is needed for an ordinary portal read.

In both case reads, monitoring cases include `initial_impact`, `current_impact` and `impact_assessed_at`. The current value is the last recorded assessment of that episode: `IMPAIRED`, `OUTAGE`, `REDUNDANCY_LOST`, `UNCERTAIN`, `VERIFYING` or `RECOVERED`. `impact_observed_at` is the oldest contributing reading for that assessment and is omitted for `UNCERTAIN`. Both times use Unix seconds. Repeated readings that leave the assessment unchanged retain its evidence time.

Staff also see `opening_priority`, `priority` and `priority_review_required` on the monitoring case and its linked ticket at an active site. The flag calls for review when a confirmed outage or impairment differs from the opening impact. It confers no authority to change priority or notify a customer. The ticket title and opening severity remain on record.

## GetServiceDeadlineReport

Read · Access `any` · Scope `tenant` · Retry `read_only`

Give one closed UTC `billing_period` as `YYYY-MM`. Optionally restrict by exact `site_id` or `service_id`. The [deadline report](../service-reports.md) includes only active sites where the caller has view and support rights and only cases they may read. Each missed customer clock contributes once when its `completed_at` falls in that period. Use `report.evidence` with `GetServiceCase` to check the result. An empty or partly untimed case set gives `complete:false`. More than 256 eligible cases or 512 misses requires a narrower request. Available with local models disabled.

## ListServiceNotices

Read · Access `any` · Scope `tenant` · Retry `read_only`

Supply an active `site_id` with view rights. Optionally filter by `service_id` or `unread: true` before pagination with `page`. Returns `notices` newest first. Each carries a service, `kind` and creation time. An `acknowledged_at` belongs to this principal.

## AcknowledgeServiceNotice

Write · Access `any` · Scope `tenant` · Retry `require_key`

Supply `site_id` and `notice_id`. Requires current site view access, including on replay. The first acknowledgement for this actor and role fixes `acknowledged_at`. No other reader's inbox changes.

## RequestServiceSupport

Write · Access `any` · Scope `tenant` · Retry `require_key`

Client or requester with `VIEW` and `SUPPORT` at the delivery site. Supply `site_id`, `service_id`, `service_version`, `duty`, a single-line `subject` and a plain-text `message` (1 to 4,000 bytes after trimming). `duty` uses the same 1-to-64-character lowercase slug contract as agreement publication and listing; an out-of-contract historical label is rejected and must be replaced or withdrawn. Optionally include a visible `related_case_id` on this service. On a fresh request, the company, active site, delivery, access and support eligibility are checked before supplier-only calendar or zone files are read; a missing delivery and one outside the selected site receive the same customer-facing refusal. An admitted request still fails when an applicable calendar zone is unavailable, while a saved reply rechecks authorization and case visibility before returning its stored result. Requires current sign-off, eligible support terms and an active purchase if previously linked. Returns a private `case` reference and version.

## PostServiceCaseMessage

Write · Access `any` · Scope `tenant` · Retry `require_key`

An authorized reporter or provider team member supplies `site_id`, `case_id`, `expected_version` and `message`. The first provider reply starts work. A reporter reply resumes a wait for customer information. Returns the updated case reference. Use a related request for a closed case or a monitoring incident.

For an [offline reply](../support.md#try-email-and-chat-offline), the authenticated reporter adds `offline_reply` with the `peer` and `token` from the current channel link, `delivery_id` (a lowercase slug up to 64 bytes), `sender` (the exact authenticated actor) and `audience: "REPORTER_AND_STAFF"`. No subject, caller assertion of verification, attachments or extra fields are accepted. A missing or mismatched sender or audience, or missing token, returns `HELD` for staff review without posting. A verified reply returns `ACCEPTED`. Both return `status`, `channel_version` and a `case` reference. A wrong token cannot authorize a post.

Use the same delivery ID for the same envelope and message even if the command retry key changes. The peer ID space is per company, peer, authenticated actor and role, not per case. Redelivery returns the first decision without advancing the conversation, even with a stale case version. Changing the body or moving the delivery to another case conflicts. Recheck authority before retrying after a consent change.

## SetCaseChannelConsent

Write · Access `any` · Scope `tenant` · Retry `require_key`

Only the reporting requester or client may opt in. Supply `site_id`, `case_id`, `peer` (`OFFLINE_EMAIL` or `OFFLINE_CHAT`), boolean `enabled` and the channel's `expected_version` (zero for first use). Returns `channel` with `case_id`, `peer`, `version` and `enabled`. Enabling pins a live support grant and returns `channel_link`; enabling again rotates it. Disabling invalidates earlier links and queued sends. Consent is independent of the case revision and does not activate an external connector.

## ListCaseChannelActivity

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Provider staff supply `site_id`, `case_id` and optional `page`. Returns `activity` newest first. `HELD` rows include a redacted `held_message` and the uncertain `reason` (`SENDER`, `AUDIENCE` or `LINK`). Review separately; have the reporter resubmit with verified evidence and a new delivery ID. Outbound rows include `id`, `version`, `peer`, `message_id`, `position`, `status` and `attempts`. No token, attachment or internal work note is returned.

## SimulateCaseDelivery

Write · Access `staff` · Scope `tenant` · Retry `require_key`

Provider staff supply `site_id`, `case_id`, the queued `delivery_id`, its `expected_version` and simulated `outcome` (`UNAVAILABLE` or `ACCEPTED`). Returns `delivery`. Try `PENDING` or `RETRY` rows in message order for that peer and consent. Unavailability records another failed attempt with `RETRY`; use the returned version and a new key to try again. An accepted link records `DELIVERED` exactly once in the local exercise. Lost authority records `CANCELLED` without a peer attempt. A suspended site refuses the command. Neither outcome sends traffic.

## ResolveReportedCase

Write · Access `staff` · Scope `tenant` · Retry `require_key`

Owners, administrators and operators send `site_id`, `case_id`, `expected_version`, `expected_work_version` and the resolution `message` for the customer. Record internal `reason` and `evidence_reference` separately. Both versions must still match. Closes the conversation and resolves the provider incident in one transaction. The supplier commitment continues independently.

## PreviewServiceActionPolicy

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Send the [proposed settings](#setserviceactionpolicy) without a review token. Inspect `review.settings`, including the team, site acceptances and input revisions. When enabling, compare `subscription_ok`, direct service permissions and any projected decision under the current evidence. `would_open` and `would_notify` predict new effects after checking the affected paths and prior actions. The next assessment checks authority again. Returns `review_token` for the same actor, company and proposal. This command creates no policy, case or notice.

## ProposeServiceNoticeRoute

Write · Access `owner` · Scope `tenant` · Retry `require_key`

As provider owner, propose delivery of future site notices for one `site_id`, `service_id` and `service_version`. Send `worker_actor`, `callback_url`, `ends_at` (UTC seconds or RFC 3339), `max_age_seconds` and `reason`. Optional `hmac_secret_ref_uri` and `delivery_policy` follow the [worker contract](../worker.md#event-contract). A requested 31-second lease becomes 32 seconds before review. Both remaining consent and maximum age must exceed the effective lease. The `reason` is visible to both companies: before saving, each token delimited by ASCII controls (bytes 0 to 32) or Unicode White_Space and containing `@` or a case-insensitive marker from `[subject:`, `{{subject:`, `[pii:` or `{{pii:` is replaced with `[redacted]`, independent of the directory; the original delimiter bytes and ordinary punctuation or multibyte text outside those tokens are preserved. Returns a proposed `route`. See [site notice delivery](../notice-delivery.md) for the consent and destination rules.

## ListServiceNoticeRoutes

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Supply `site_id`, `service_id` and optional `page`. Returns current and historical `routes` newest first. Use `status` to distinguish a pending decision, active route, rejection, revocation, expiry or changed scope. Each entry includes the approved or proposed destination and delivery policy. Stored proposal, decision and revocation reasons use the same customer-facing projection; actor attribution stays visible.

## GetServiceNoticeRoute

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Supply `site_id`, `service_id`, `route_id` and optional `page`. Returns `route` and newest-first `deliveries` with attempt counts and last HTTP status. A company administrator eligible to decide a pending route receives a `review_token` for the exact proposal. No payloads or worker leases are returned.

## DecideServiceNoticeRoute

Write · Access `admin` · Scope `tenant` · Retry `require_key`

A company administrator distinct from both proposer and worker sends `site_id`, `service_id`, `route_id`, `expected_version`, `review_token`, `decision` (`APPROVE` or `REJECT`) and `reason`. Approval requires a current site, unchanged service and sufficient remaining consent. The decision `reason` uses the same customer-facing redaction as the proposal. Returns `route`. Use its ID as the event subscription ID and its approved version in the pinned worker profile.

## RevokeServiceNoticeRoute

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Send `site_id`, `service_id`, `route_id`, `expected_version` and `reason` to end a pending or approved route. Both the provider owner and company administrator can revoke. The revocation `reason` uses the same customer-facing redaction. Future attempts stop. A send already underway may reach the recipient. Returns `route`.

## RetryServiceNoticeDelivery

Write · Access `admin` · Scope `tenant` · Retry `require_key`

For a single dead letter, send `site_id`, `service_id`, `route_id`, `delivery_id`, the delivery's `expected_version` and `reason`. Rechecks permission and freshness. The retry `reason` uses the same customer-facing redaction, including in stored deliveries and saved replies. Returns the requeued `delivery` with the same event and delivery IDs. The worker must check eligibility again before sending.
