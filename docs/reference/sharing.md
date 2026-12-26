# Shared infrastructure

[Command reference](../reference.md) · [Access and retries](../commands.md)

See [shared infrastructure](../sharing.md) for the two-company workflow. Each write requires a new `idempotency_key` for a new intent. A retry receipt describes the past command. List live offers to check current access.

## OfferSharedResource

Write · Access `owner` · Scope `tenant` · Retry `require_key`

As the provider owner in the supplying company, send `resource_id`, `expected_version`, `recipient_company`, a customer-safe `public_label`, future `ends_at` in RFC 3339 whole seconds and a private `reason`. Only a local resource with a current direct monitor and no dependencies qualifies. Returns an `offer` to review.

## ListSharedExports

Read · Access `owner` · Scope `tenant` · Retry `read_only`

As the provider owner in the supplying company, use optional `page` to list outbound `offers` and statuses. Includes the source resource, revision and receiving company. Omits the receiving company's topology.

## ListSharedOffers

Read · Access `admin` · Scope `tenant` · Retry `read_only`

List this company's incoming `offers` with optional `page`. A company administrator receives a `review_token` for each open invitation. Pending offers do not convey a reading. Only the receiving company sees its chosen `site_id` and `inlet_id` here.

## DecideSharedOffer

Write · Access `admin` · Scope `tenant` · Retry `require_key`

As an independent administrator of the receiving company, send `offer_id`, `expected_version`, `review_token`, `decision` (`APPROVE` or `REJECT`), `reason` and `evidence_reference`. Approval also needs `site_id`, `resource_id` and `resource_version` for an unbound resource at an active site. Omit those three for rejection. Returns the decided `offer`.

## RevokeSharedOffer

Write · Access `admin` · Scope `tenant` · Retry `require_key`

A provider owner at the source or administrator in the receiving company can end an open invitation or connection. Send `offer_id`, `expected_version` and `reason`. Returns the revoked `offer`. Reconnection requires a new offer, approval and fresh observation.

## ListSharedOutages

Read · Access `owner` · Scope `tenant` · Retry `read_only`

As the provider owner in the supplying company, list `outages` with optional `resource_id`, `status` (`OPEN`, `RECOVERED` or `ENDED`) and `page`. Returns supplier-side detection and recovery times. See [shared infrastructure](../sharing.md) for the difference between recovery and an ended observation.
