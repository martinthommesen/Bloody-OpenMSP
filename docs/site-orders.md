# Order a service for a site

A clinic needs monitoring for two cold rooms. A requester can set the quantity without seeing prices. A second person reviews the monthly rates and confirms the purchase. When installation succeeds, one subscription covers both rooms.

Use [site orders](reference/site-orders.md) for work that purchases a plan. [Ordinary orders](orders.md) handle independent catalog actions. [Direct subscription entry](subscriptions.md) records an existing contract and cannot release installation work or set a site order link.

## Prepare the offer as the provider

Before writing, choose a [fresh private store and key](../README.md#try-a-private-local-database) and stop the setup after creating `acme`. The [storage format](architecture.md#storage-protection) keeps the published labels, units, duration and included entitlements with each purchase. This example uses synthetic data and local fulfillment. Each write needs its own key. Replace the capitalized selectors with the returned values.

```sh
./openmsp call RegisterSite '{"tenant_id":"acme","code":"clinic","name":"North clinic","address":"Building 12","iana_timezone":"UTC","idempotency_key":"clinic-site"}'
./openmsp call ConfigureSubscriptionPlan '{"tenant_id":"acme","code":"storage","name":"Cold storage monitor","currency":"NOK","unit":"room","monthly_unit_minor":2300,"activation_unit_minor":100,"idempotency_key":"storage-plan"}'
./openmsp call ApplyBlueprint '{"key":"storage.monitor","title":"Room monitoring","json_schema":"{\"type\":\"object\",\"properties\":{\"room\":{\"type\":\"string\"},\"temperature\":{\"type\":\"integer\",\"title\":\"Temperature in °C\"}},\"required\":[\"room\",\"temperature\"]}","fulfillment_workflow_name":"recordInventoryWorkflow"}'
./openmsp call ListSiteOfferings '{"tenant_id":"acme","site_id":"SITE","view":"CATALOG"}'
```

Copy `site.id`, `plan.id` and `plan.version`. From `catalog` choose the ready `storage.monitor` row. Use its `blueprint_id` and `expected_spec_digest`. An override changes the effective form, so always read the digest for the intended company.

```sh
./openmsp call ConfigureSiteOffering '{"tenant_id":"acme","site_id":"SITE","code":"cold-room","name":"Monitor a cold room","plan_id":"PLAN","expected_plan_version":1,"items":[{"item_code":"monitor","blueprint_id":"BLUEPRINT","expected_spec_digest":"DIGEST"}],"idempotency_key":"publish-storage"}'
```

First publication reserves each catalog key for site orders across the company. This includes previous editions, future editions and withdrawn offers. The general catalog stops listing that key. Staff can continue to maintain and retire existing standalone targets, but new additions must use a site offer. Use a separate key if you also need a standalone service. Withdrawing an offer leaves approved and completed purchases unchanged.

For a bundle, give each component a unique code. A monitor that needs a connection first can declare `"relies_on_item_codes":["connection"]` when the same offer includes the `connection` item. The first submitted item selects the order’s routing rules. Prerequisites run first and reverse last. Quantity is a count of subscription units for the entire bundle. Each line represents one operation with that quantity, so confirm that the chosen provider supports it.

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

Approval checks that the buyer can still order, the offer is available, the price and effective catalog revisions are current, and the selected provider still matches. A change before approval requires a fresh purchase and review. Reject or cancel the obsolete proposal. A price change after approval leaves the agreed rate intact.

## Fulfill, reconcile or cancel

An approval creates one internal `SERVICE_ORDER`. Site staff can read its `work_item_id` through `GetSiteOrder`. Use the [order worker](orders.md#process-one-step) or send `ClaimOrderStep` as the worker with `{"order_work_item_id":"WORK"}`. For this one local item expect `progress`, then `idle`. The reviewer’s `GetSiteOrder` should return `COMPLETED` and a `subscription_id`. Check [GetSubscription](reference/subscriptions.md#getsubscription) for the purchased quantity, price and `site_order_id`.

Approval checks whether service could start now within the [site billing limits](subscriptions.md#keep-a-month-billable). A worker checks again before each forward step and once more when starting the subscription. Earlier checks reserve no money or space on a bill. If another purchase changes the balance, review the open month before retrying. Always record outstanding provider results. Cancellation and reversal remain available if the purchase can no longer proceed.

Remote orders carry `site_id`, `site_order_id` and `quantity` separately from the submitted characteristics. While a site is suspended, an existing provider lease can report an outcome. Dispatch and publication wait for reactivation. Keep unresolved observations under [independent review](orders.md#cancel-and-reconcile). Never repeat a send after an uncertain outcome.

The buyer or site staff can use `CancelSiteOrder` while an order is pending or approved. Staff can also open the protected work item in the workspace and choose **Cancel order**. Suspending a site hides that control and blocks submission. Staff cannot change the approved inputs or make this work item public. Read the current order version and any work version first. Pending purchases and unstarted work cancel immediately. Active work enters `CANCELLING` while the worker reconciles outstanding effects and reverses applied changes. A change that the provider cannot reverse ends in `COMPENSATION_FAILED` and requires operator follow-up. No cancelled, inconclusive or incomplete order starts billing. Once billing starts, manage future changes through [ChangeSubscription](reference/subscriptions.md#changesubscription). The order remains a record of what was originally purchased. For fixed-duration subscriptions, included allowances and customer requests see [entitlements and changes](entitlements.md).

Site grants govern the order and subscription views. Administrators and provider owners inspect the internal fulfillment journal. Company-wide order callbacks and the general service portal do not publish site order results. After verifying installation, use [service activation](service-activation.md) to connect the purchase to the actual delivery. Evaluate support duties under the applicable agreement.

## Verify changes

Run `blood test tests/site_orders tests/state/site_orders --engine native`. The [HTTP scenario](../tests/site_orders/http.blood) reopens encrypted storage between requests. The [state checks](verification.md) exercise site grants, stale terms, retries, suspended sites, uncertain provider effects and recovery using synthetic identities.
