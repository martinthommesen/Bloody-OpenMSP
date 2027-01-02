# Site offers and customer orders

[Command reference](../reference.md) · [Order a service for a site](../site-orders.md) · [Site rights](../sites.md)

Select one active company and one active site. Every write requires an `idempotency_key`. Retrying the same request returns its original acknowledgement if the actor still has the necessary rights. Read the current record for fresh state. Lists accept [standard pagination](../reference.md#common-fields).

## PreviewSiteOffering

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Send the offer fields below without `review_token`. Inspect `review` for the site and its revision, the previous offer on edits, proposed terms, item dependencies, routing, new permanent catalog reservations and pending approval count. Previewing reserves nothing. Keep `review_token` for this exact request and owner. See the [walkthrough](../publication.md#review-the-site-offer).

## ConfigureSiteOffering

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Supply `site_id`, a lowercase `code` unique at the site, `name`, `plan_id`, `expected_plan_version` and 1 to 128 `items`. Each item needs a unique `item_code`, `blueprint_id` and `expected_spec_digest` from the catalog view below. Optional `relies_on_item_codes` lists distinct prerequisites. Optional `available` defaults to true. Making an offer available reserves all its item keys for new site orders throughout the company, including older and future editions. Saving an unavailable offer leaves new keys unreserved. Staff can still maintain or retire existing standalone services. Returns `offering` with `id`, `site_id`, `version` and `available`.

For edits, supply `site_id`, `offering_id`, `expected_version` and changed fields. Site and code stay fixed. To adopt a plan revision, send both plan selectors. To update any item, resubmit the complete item list. Setting `available` to false withdraws the offer and preserves its key reservations.

All writes, including withdrawal, require the original fields with a `review_token` from [PreviewSiteOffering](#previewsiteoffering) and a write key. Review again if the edition, plan, pending approval set, site or reservation changes the proposal. If a response is lost, retry the identical write and key.

## ListSiteOfferings

Read · Access `any` · Scope `tenant` · Retry `read_only`

Send `site_id`. The default `view` is `OFFERS`. Optional `offering_id` selects one exact offer in this view. An unknown or hidden offer returns an empty list. `can_order` reflects current placement rights and catalog visibility. Buyers, commercial reviewers and site staff can read `offerings`. Every offer shows `initial_term_days`, zero for an open duration. Only `SUBSCRIPTIONS` grants access to `price`, including any [included entitlements](../entitlements.md). The provider owner also sees withdrawn or stale offers. A customer sees only current available offers that satisfy every item's catalog visibility rules.

For `view` set to `CATALOG`, only the provider owner can read `catalog`. Each entry supplies the current effective form, `key`, `blueprint_id`, `expected_spec_digest`, `reserved_for_site` and `ready`. Readiness checks the registered fulfillment workflow and provider selection. Include reserved keys when refreshing an offer.

In `CATALOG`, choose at most one of `q` for a case-insensitive substring of key or title, `blueprint_id` for an exact edition, or `blueprint_ids` for 1 to 128 distinct editions. The last option returns compact metadata, omitting form schemas and layouts. Missing or outdated editions stay out of the result.

## PlaceSiteOrder

Write · Access `any` · Scope `tenant` · Retry `require_key`

Requires `VIEW` and `ORDER` at `site_id`. Supply `offering_id`, its `expected_version`, a positive integer `quantity` and `values`. Give each item code exactly one map of form field names to strings, including an empty object for a line without inputs. Optional `value_mode` selects `explicit` (the default) or `browser_form` conversion. The monthly and activation totals must each fit in a signed 64-bit integer. The initial end must be representable and entitlement totals must each fit in an unsigned 64-bit integer. Returns `order` with `id`, `site_id`, `status`, `version` and timestamps. A new order starts at `PENDING_APPROVAL`.

## PreviewSiteOrderReplacement

Read · Access `any` · Scope `tenant` · Retry `read_only`

The original buyer needs current `VIEW` and `ORDER` at the active site and must use the same actor and role. Supply `site_id`, `site_order_id`, the pending order's `expected_version`, `expected_offering_version`, `quantity`, `values`, optional `value_mode` and a `reason` with text beyond whitespace, up to 750 UTF-8 bytes. Use the [placement input rules](#placesiteorder) for all items. The server selects the offer from the original order and requires a newer, current edition available to this buyer. Omit offer, plan and price selectors.

Returns `review_token` and `review` with `site_id`, `site_version`, the redacted `reason` and both `before` and `after` terms. Compare the offer version, quantity, items, prerequisites, submitted values, field titles and initial term. Only `SUBSCRIPTIONS` reveals prices and allowances. Preview leaves the original order pending. Use [CancelSiteOrder](#cancelsiteorder) to cancel instead, even when the offer is unavailable.

## ReplaceSiteOrder

Write · Access `any` · Scope `tenant` · Retry `require_key`

Repeat the [preview fields](#previewsiteorderreplacement) unchanged with `review_token` and a new `idempotency_key`. The command checks the buyer's current rights, price visibility, site revision, original terms, revised offer and validated forms in one transaction. A change requires another preview. Keep prices and personal details out of the reason because readers of both orders can see it.

The original becomes `SUPERSEDED`. Returns the replacement `order` acknowledgement with its own ID and `PENDING_APPROVAL` status. No decision, work or subscription transfers. An independent reviewer must [decide](#decidesiteorder) the new order. Repeat the same command and key after a lost reply to recover the acknowledgement. A retry checks live buyer access to both orders even if the offer has changed again.

## GetSiteOrder

Read · Access `any` · Scope `tenant` · Retry `read_only`

Supply `site_id` and `site_order_id`. The current buyer with `ORDER`, a reviewer with `APPROVE` and `SUBSCRIPTIONS`, or site staff can inspect `order`. The response includes the submitted forms, ordered items, quantity, purchased `initial_term_days` and any `work_version`, `work_status` or review flag. `field_titles` maps item codes to the published titles of submitted fields. Use the field name if no title was provided. These titles preserve the units shown at purchase. `can_decide` and `can_cancel` describe the caller's actions for this order state. On an open decision, `GetSiteOrder` adds `can_approve`. It checks buyer access, the offer, rates and selected provider without creating work. A reviewer may still reject a stale order. Only staff see `work_item_id`. On completed purchases with an eligible active subscription, staff also receive `activation_basis`. Copy this object into [ProposeServiceActivation](service-activation.md#proposeserviceactivation). Only readers with `SUBSCRIPTIONS` see `price`, `terms_digest` and any `subscription_id`.

For the original buyer with current `ORDER`, a pending order includes `recovery` set to `CURRENT`, `UNAVAILABLE` or `REVIEW_AVAILABLE`. See [changed offers](../site-orders.md#when-an-offer-changes-before-approval). The order status stays `PENDING_APPROVAL` until a decision, cancellation or replacement.

An order that replaces another has `supersedes`. An order that was replaced has `superseded_by`. Both links contain `original_id`, `original_version`, `replacement_id`, `actor`, `at` and `reason`. Read the adjacent order at the same site, with the same access checks. One order can have both links.

## ListSiteOrders

Read · Access `any` · Scope `tenant` · Retry `read_only`

Send `site_id` and optional `status` and [page](../reference.md#common-fields). To [find orders for one offer edition](../site-orders.md#find-orders-for-one-offer-edition), also supply `offering_id` and `offering_version` together. Use the exact ID and positive integer version saved on the order. Supplying just one field fails. Omit both to include every edition.

Returns `orders` visible under the same rules as `GetSiteOrder`. The edition and status filters apply together to the saved orders, even after the offer changes or is withdrawn. Only visible matches count toward `page.total_count` and pagination. An edition with no visible matches returns an empty list. The list includes buyer `recovery` where applicable. Use `status` set to `SUPERSEDED` for replaced orders and `GetSiteOrder` for individual links.

## DecideSiteOrder

Write · Access `any` · Scope `tenant` · Retry `require_key`

A different actor with `VIEW`, `APPROVE` and `SUBSCRIPTIONS` at the site must review the terms. Send `site_id`, `site_order_id`, `expected_version`, `expected_terms_digest`, `decision` of `APPROVE` or `REJECT` and a `reason` with text beyond whitespace, up to 750 UTF-8 bytes. Approval rechecks the buyer's rights, current terms and [billing limits](../subscriptions.md#keep-a-month-billable) for an immediate start, then releases one protected fulfillment order. Rejection can close a stale proposal. Buyers see the reason, so keep prices out of it. Returns the `order` acknowledgement.

## CancelSiteOrder

Write · Access `any` · Scope `tenant` · Retry `require_key`

The original buyer with `VIEW` and `ORDER`, or site staff, can cancel a pending or approved purchase. Send `site_id`, `site_order_id`, `expected_version` and a `reason` with text beyond whitespace, up to 750 UTF-8 bytes. Approved purchases also require `expected_work_version`. Returns an `order` acknowledgement. Active work enters `CANCELLING` until the provider effects are reconciled. For an already completed sale, use the [subscription lifecycle](subscriptions.md#changesubscription).
