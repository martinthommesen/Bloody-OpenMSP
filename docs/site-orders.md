# Order a service for a site

A clinic needs monitoring for two cold rooms. A requester can set the quantity without seeing prices. A second person reviews the monthly rates and confirms the purchase. When installation succeeds, one subscription covers both rooms.

Use [site orders](reference/site-orders.md) for work that purchases a plan. [Ordinary orders](orders.md) handle independent catalog actions. [Direct subscription entry](subscriptions.md) records an existing contract and cannot release installation work or set a site order link.

## Prepare the offer as the provider

Before writing, choose a [fresh private store and key](../README.md#try-a-private-local-database) and stop the setup after creating `acme`. The [storage format](architecture.md#storage-protection) keeps the published labels, units, duration and included entitlements with each purchase. This example uses synthetic data and local fulfillment. Each write needs its own key. Replace the capitalized selectors with the returned values.

Follow [Publish subscription plans and site offers](publication.md) to register the North clinic site, review the plan, prepare its catalog form and publish the offer. Save the site ID as `SITE`. The offer bills NOK 23 per room for each full active month plus NOK 1 at activation. Its initial term lasts 31 days.

First publication reserves each catalog key for site orders across the company. This includes previous editions, future editions and withdrawn offers. The general catalog stops listing that key. Staff can continue to maintain and retire existing standalone targets, but new additions must use a site offer. Use a separate key if you also need a standalone service. Withdrawing an offer leaves approved and completed purchases unchanged.

Give every component an explicit, unique `item_code`. Use the [order code rules](orders.md) for both item names and dependencies. A malformed reference rejects the offer before it reserves any catalog keys. A monitor that needs a connection first can declare `"relies_on_item_codes":["connection"]` when the same offer includes the `connection` item. The first submitted item selects the order’s routing rules. Prerequisites run first and reverse last. Quantity is a count of subscription units for the entire bundle. Each line represents one operation with that quantity, so confirm that the chosen provider supports it.

## Place and review a purchase

Use the [Service orders workspace](workspace.md#buy-a-service-at-a-site) to buy, review and follow the installation in a browser. The command sequence below uses the same checks.

Use [authenticated requests](transport.md#call-from-a-client) to select distinct identities. Local `call` always uses one owner named `local`. Grant the buyer `VIEW` and `ORDER` at the [site](sites.md). Grant a different reviewer `VIEW`, `APPROVE` and `SUBSCRIPTIONS` there. Use a separate credential for the worker.

1. As the buyer, request `ListSiteOfferings` with `{"site_id":"SITE"}`. Copy the selected `id` and `version`. Read the item’s `json_schema` and fill its [typed catalog controls](catalog.md). Buyers without `SUBSCRIPTIONS` can see the offer and forms without the price.
2. Send the following `PlaceSiteOrder` request with the buyer’s credentials. The acknowledgement returns the new `order.id`.

```json
{
  "site_id": "SITE",
  "offering_id": "OFFER",
  "expected_version": 1,
  "quantity": 2,
  "values": {"monitor": {"room": "Tromsø", "temperature": "-18"}},
  "idempotency_key": "request-1"
}
```

3. As the reviewer, use `GetSiteOrder` with `{"site_id":"SITE","site_order_id":"ORDER"}`. Verify the buyer, site, components, typed values, unit count, duration, included entitlements, monthly rate, activation charge, currency and any meter rates. For this example each room costs NOK 23 per full month plus NOK 1 at activation.
4. Send `DecideSiteOrder` with the exact version and digest from that review. Use `REJECT` to decline the purchase. An actor cannot decide their own order by switching roles.

```json
{
  "site_id": "SITE",
  "site_order_id": "ORDER",
  "expected_version": 1,
  "expected_terms_digest": "TERMS",
  "decision": "APPROVE",
  "reason": "Confirmed room count",
  "idempotency_key": "approval-1"
}
```

Approval checks that the buyer can still order, the offer is available, the price and effective catalog revisions are current, and the selected provider still matches. A change before approval requires a fresh purchase and review. A price change after approval leaves the agreed rate intact.

Include a [visible explanation](actions.md#reasons-and-independent-evidence) of at most 750 UTF-8 bytes when replacing a request, approving or declining it, or cancelling the order. A rejected explanation leaves the request and its terms unchanged.

## Find orders for one offer edition

Open a saved order with [GetSiteOrder](reference/site-orders.md#getsiteorder). Copy its `site_id`, `offering_id` and `offering_version` into [ListSiteOrders](reference/site-orders.md#listsiteorders). The separate `order.version` tracks changes to the purchase itself.

```json
{
  "site_id": "SITE",
  "offering_id": "OFFER",
  "offering_version": 1,
  "page": {"page_size": 1}
}
```

Suppose one buyer completed an order for edition 1 and another buyer still awaits approval for that edition. Site staff see two matches. Repeat the request with `page.next_page_token` copied into `page.page_token` to read the second order. A buyer with only `VIEW` and `ORDER` sees one match. Publishing or withdrawing edition 2 leaves both edition 1 purchases and their original terms in place.

A completed order may have no activation. To check, send its `site_id` and its `id` as `site_order_id` to [ListServiceActivations](reference/service-activation.md#listserviceactivations). A pending assignment in `proposal.items` can exist on its own or alongside a signed assignment. Releasing a signed assignment removes `accepted`.

If the activation includes `accepted`, match each purchased `item_code` to its entry in `accepted.items`. Send the activation’s `site_id` and that entry’s `service_id` to [GetServiceDelivery](reference/service-map.md#getservicedelivery). Compare the signed `service_version` with the current `delivery.version`.

## When an offer changes before approval

The original quote stays on the pending order. The reviewer can reject it and the buyer can cancel it without accepting a revised price. As the buyer, read `GetSiteOrder` again and check `recovery`.

- `CURRENT` means the order still uses the current offer.
- `UNAVAILABLE` means the buyer can wait or cancel. The provider may need to [publish a revised offer](publication.md).
- `REVIEW_AVAILABLE` means a newer edition of this offer is available. Inspect it with `ListSiteOfferings` using the original `site_id` and `offering_id`. Check every form and prerequisite before submitting new values.

Suppose the clinic’s order is still pending when the provider publishes offer revision 2. The buyer now needs three rooms. Send [PreviewSiteOrderReplacement](reference/site-orders.md#previewsiteorderreplacement) with the original order version and the new offer version.

```json
{
  "site_id": "SITE",
  "site_order_id": "ORDER",
  "expected_version": 1,
  "expected_offering_version": 2,
  "quantity": 3,
  "values": {"monitor": {"room": "Tromsø", "temperature": "-18"}},
  "reason": "Add the third room to the installation"
}
```

Compare `review.before` and `review.after`. Check the term, quantity, prerequisites and form values. If you have `SUBSCRIPTIONS`, compare the rates and included benefits too. To decline, leave the original pending or use [CancelSiteOrder](reference/site-orders.md#cancelsiteorder) with its version, a reason and a new write key.

To proceed, send [ReplaceSiteOrder](reference/site-orders.md#replacesiteorder) with the same fields, the returned `review_token` and a new `idempotency_key`. Use the returned `order.id` for a fresh, independent decision. The old order becomes `SUPERSEDED`. `GetSiteOrder` links the two orders and records who requested the change, when and why. If the reply is lost, repeat the identical write and key. If the offer or order changed, reopen the original to check what happened.

## Fulfill, reconcile or cancel

An approval creates one internal `SERVICE_ORDER`. Site staff can read its `work_item_id` through `GetSiteOrder`. Use the [order worker](orders.md#process-one-step) or send `ClaimOrderStep` as the worker with `{"order_work_item_id":"WORK"}`. For this one local item expect `progress`, then `idle`. The reviewer’s `GetSiteOrder` should return `COMPLETED` and a `subscription_id`. Check [GetSubscription](reference/subscriptions.md#getsubscription) for the purchased quantity, price and `site_order_id`.

Approval checks whether service could start now within the [site billing limits](subscriptions.md#keep-a-month-billable). A worker checks again before each forward step and once more when starting the subscription. Earlier checks reserve no money or space on a bill. If another purchase changes the balance, review the open month before retrying. Always record outstanding provider results. Cancellation and reversal remain available if the purchase can no longer proceed.

Remote orders carry `site_id`, `site_order_id` and `quantity` separately from the submitted characteristics. While a site is suspended, an existing provider lease can report an outcome. Dispatch and publication wait for reactivation. Keep unresolved observations under [independent review](orders.md#cancel-and-reconcile). Never repeat a send after an uncertain outcome.

The buyer or site staff can use `CancelSiteOrder` while an order is pending or approved. Staff can also open the protected work item in the workspace and choose **Cancel order**. Suspending a site hides that control and blocks submission. Staff cannot change the approved inputs or make this work item public. Read the current order version and any work version first. Pending purchases and unstarted work cancel immediately. Active work enters `CANCELLING` while the worker reconciles outstanding effects and reverses applied changes. A change that the provider cannot reverse ends in `COMPENSATION_FAILED` and requires operator follow-up. No cancelled, inconclusive or incomplete order starts billing. Once billing starts, manage future changes through [ChangeSubscription](reference/subscriptions.md#changesubscription). The order remains a record of what was originally purchased. For fixed-duration subscriptions, included allowances and customer requests see [entitlements and changes](entitlements.md).

Site grants govern the order and subscription views. Administrators and provider owners inspect the internal fulfillment journal. Company-wide order callbacks and the general service portal do not publish site order results. After verifying installation, use [service activation](service-activation.md) to connect the purchase to the actual delivery. Evaluate support duties under the applicable agreement.

## Verify changes

Run `blood test tests/site_orders tests/state/site_orders tests/workspace/service_orders tests/state/service_workspace --engine native`. The [HTTP scenario](../tests/site_orders/http.blood) reopens encrypted storage between requests. The [state checks](verification.md) exercise site grants, stale terms, retries, suspended sites, uncertain provider effects and recovery using synthetic identities.

For [copied form values](../tests/workspace/order_revision_generated.blood), run `blood test tests/workspace/order_revision_generated.blood --engine vm --seeds 96037:100`. These 100 cases reorder items and change individual forms. An unrelated edit must leave valid answers intact.
