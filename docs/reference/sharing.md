# Shared infrastructure

[Command reference](../reference.md) · [Access and retries](../commands.md)

See [shared infrastructure](../sharing.md) for the two-company workflow. Each write requires a new `idempotency_key` for a new intent. A retry receipt describes the past command. List live offers to check current access.

## OfferSharedResource

Write · Access `owner` · Scope `tenant` · Retry `require_key`

As the provider owner in the supplying company, send `resource_id`, `expected_version`, `recipient_company`, a customer-safe `public_label`, future `ends_at` in RFC 3339 whole seconds and a private `reason`. Only a local resource with a current direct monitor and no dependencies qualifies. Returns an `offer` to review.

Use one line of up to 150 characters for `public_label` after trimming. Before saving the offer, OpenMSP replaces each token delimited by ASCII controls (bytes 0 to 32) or Unicode White_Space and containing `@` or a case-insensitive marker from `[subject:`, `{{subject:`, `[pii:` or `{{pii:` with `[redacted]`; the original delimiter bytes and ordinary punctuation or multibyte text outside those tokens are preserved. The result is independent of the supplier's directory. The private reason can still link registered contacts.

Both companies see the same redaction on existing labels, including in decision, revocation and retry replies. Reading or retrying leaves the stored offer and receipt intact. This cannot recall labels already delivered.

## ListSharedExports

Read · Access `owner` · Scope `tenant` · Retry `read_only`

As the provider owner in the supplying company, list outbound `offers`. Filter by `site_id`, `resource_id`, `offer_id` or effective `status`. The server applies the filters before `page`. Each row includes the source `resource_id`, offered `host_revision`, current `resource_name`, `site_id`, `site_active` and receiving company. The receiving company's topology stays private. `can_revoke` shows when the current caller may withdraw or disconnect the offer.

## ListSharedOffers

Read · Access `admin` · Scope `tenant` · Retry `read_only`

List incoming `offers` for this company. Use `offer_id` to select one invitation or `status` to narrow the page. Both lists accept `OFFERED`, `ACCEPTED`, `REJECTED`, `REVOKED`, `EXPIRED` and `SUPERSEDED`. The status includes the effect of time at the start of the read. Omit unused selectors. Incoming queries cannot search supplier identities or resources.

Only an independent receiving administrator sees `review_token` and `can_approve` on an open invitation. A false value permits rejection while the source company is unavailable. The token binds the company, offer, reviewer and role. Each administrator must read the offer independently.

An accepted connection includes the local site and resource references and a single `signal` of `HEALTHY`, `IMPAIRED`, `FAILED` or `UNKNOWN`. A stale reading, suspended site or unavailable supply returns `UNKNOWN`. Other statuses omit the signal. The receiving company sees its own local names and IDs. `can_revoke` identifies current recipient withdrawal rights. Supplier metrics, observation times, equipment, reviewers and other recipients stay private.

## DecideSharedOffer

Write · Access `admin` · Scope `tenant` · Retry `require_key`

As an independent administrator of the receiving company, send `offer_id`, `expected_version`, `review_token`, `decision` (`APPROVE` or `REJECT`), `reason` and `evidence_reference`. Approval also needs `site_id`, `resource_id` and `resource_version` for an unbound resource at an active site. Omit those three for rejection. Returns the decided `offer`.

## RevokeSharedOffer

Write · Access `admin` · Scope `tenant` · Retry `require_key`

A provider owner at the source or administrator in the receiving company can end an open invitation or connection. Send `offer_id`, `expected_version` and `reason`. Returns the revoked `offer`. Reconnection requires a new offer, approval and fresh observation.

## ListSharedOutages

Read · Access `owner` · Scope `tenant` · Retry `read_only`

As the provider owner in the supplying company, list `outages` with optional `site_id`, `resource_id`, `status` (`OPEN`, `RECOVERED` or `ENDED`) and `page`. Each row includes the current resource label, site and access state, recorded resource version, worst signal, observation and detection times. Escalation, recovery and end times appear when those events occur. These event clocks use Unix seconds. See [shared infrastructure](../sharing.md) for the difference between recovery and an ended observation.

## GetSharedOutage

Read · Access `owner` · Scope `tenant` · Retry `read_only`

In the supplying company, send `outage_id`. Inspect the supplier `outage`, optional `coordination` and a page of `recipients`. Each record gives the first fault eligible for that accepted connection. `connected` describes current consent. Exposure alone cannot establish a delivery failure.

## ListSharedOutageUpdates

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Supply `outage_id` to page through private coordinator claims, handoffs, evidence and decisions, newest first.

## GetSharedExposure

Read · Access `owner` · Scope `tenant` · Retry `read_only`

In one receiving company, send `offer_id` for a current connection. The owner needs independent access to this company. Read `signal`, `as_of` (Unix seconds) and a page of dependent `services` on active paths. Check `health` separately from the latest active `impact` and its recorded `action`. A read never issues a case or notice.

`summary` covers all services on this connection before paging. Each contributes once to `services` and one of `healthy`, `reduced`, `unknown`, `impaired` or `failed`. `monitored` counts enabled service response policies. `impacts` counts active assessments and includes `uncertain` and `verifying`. `cases` and `notices` count services with recorded links from these assessments. They establish neither cause nor receipt of a notification. A service can appear under more than one connection.

## ClaimSharedOutage

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Supply `outage_id`, `expected_version` for the outage, `coordination_version` (zero before the first claim), `reason` and `evidence_reference`. The authenticated provider owner takes responsibility. A later handoff preserves the current phase.

## UpdateSharedOutage

Write · Access `owner` · Scope `tenant` · Retry `require_key`

As the current coordinator, supply the same fields as a claim plus `phase` of `INVESTIGATING`, `ESCALATED`, `MONITORING` or `CLOSED`. Only a recovered or ended outage admits closure. An ended outage lacks confirmed restoration. The decision does not resolve customer cases.
