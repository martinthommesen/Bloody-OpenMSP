# Connect an order to a delivered service

A clinic ordered monitoring for two [cold rooms](site-orders.md). The installed service now has its own [delivery record](service-map.md). Before an operator can associate it with that purchase, the customer needs a current [support handover](readiness.md). The customer then checks the proposed association and signs off on it separately.

Use [service activation](reference/service-activation.md) to trace each ordered item to the actual service. Keep the commercial and operational decisions separate. Completing the site order starts billing. Approving the activation records what the customer received. An [agreement](agreements.md) determines the support duties.

In the [Service orders workspace](workspace.md#buy-a-service-at-a-site), open a completed order to propose the assignment. Reviewers can use **Activations** at the same site.

## Prepare the proposal

Use [authenticated clients](transport.md#call-from-a-client) for distinct staff and customer identities. Start with the completed cold-room example. Set up the support team, internal runbook and a declared readiness signal at that clinic. Register the refrigeration delivery with its site, monitor ID and current profile version. Use a fresh healthy observation after both installation and purchase completion. Include each contributing monitor and [shared connection](sharing.md) at the delivery site in the support handover. Use the receiving resource ID for a shared connection. Complete that handover before submitting the activation.

As site staff, use `GetSiteOrder` for the order ID, version and item codes. Require `COMPLETED` and copy `order.activation_basis` into `expected_activation_basis`. Check its current quantity against the installation. If it is absent, confirm the active subscription and plan with the provider. Use `GetSiteReadiness` for the signed version and live `ready` flag. Use `GetServiceDelivery` for the current service ID and version. The server looks up the subscription through the order. Replace the capitalized selectors and example revisions below with your results.

Send this body to [ProposeServiceActivation](reference/service-activation.md#proposeserviceactivation). Use revision 0 for the first proposal.

```json
{
  "tenant_id": "acme",
  "site_id": "SITE",
  "site_order_id": "ORDER",
  "expected_order_version": 3,
  "expected_activation_basis": {"quantity": 2, "subscription_version": 1, "term_index": 0},
  "expected_readiness_version": 2,
  "expected_version": 0,
  "items": [
    {"item_code": "monitor", "service_id": "DELIVERY", "expected_service_version": 1}
  ],
  "summary": "Activate monitoring for the two cold rooms.",
  "reason": "Installation confirmed",
  "evidence_reference": "install/37",
  "idempotency_key": "assign-once"
}
```

Give each ordered item one delivery. A bundle may use the same delivery several times. Different subscriptions can also cover the same delivery, such as connectivity and maintenance for one branch. Follow each subscription once when calculating charges.

## Review as the customer

A different customer signatory with `VIEW` and `SIGN_OFF` reads [GetServiceActivation](reference/service-activation.md#getserviceactivation) with the site and returned `activation.id`. Compare each proposed item, quantity, delivery and summary with the installed service. Check any existing assignment that this decision would replace. Copy the current `version` and `review_token`. The token belongs to the identity and role that opened the review. A buyer with order permission alone cannot sign for the customer.

Send this body to [DecideServiceActivation](reference/service-activation.md#decideserviceactivation).

```json
{
  "site_id": "SITE",
  "activation_id": "ACTIVATION",
  "expected_version": 1,
  "review_token": "TOKEN",
  "decision": "APPROVE",
  "reason": "Checked refrigeration coverage",
  "evidence_reference": "activation/37",
  "idempotency_key": "approve-once"
}
```

Read the activation again. Expect `ACTIVE`, `commercial_active`, `handover_current` and `readiness_current`. Reusing the same request and key returns the original acknowledgement while you retain authority. Use a fresh key for a new decision.

## Handle changes

- **A delivery or dependency changes during review.** Approval checks the current records and measurements again. Reject or withdraw an outdated proposal, obtain the new revisions and propose the corrected mapping. A replacement takes effect only on approval. Reconnecting a supplier changes the reviewed dependency even if the delivery ID stays the same.
- **An outage begins.** A failed or stale measurement prevents new approvals. It preserves the existing commercial association. Use the service evaluation and applicable agreement to decide what support the customer needs.
- **The handover changes.** A new signed scope requires another activation review. An approved replacement retaining the original handover keeps that continuity. Staff can inspect [activation history](reference/service-activation.md#listserviceactivationhistory) for the earlier evidence.
- **A subscription pauses or ends.** The signed assignment keeps its `ACTIVE` status until release or replacement. Use `commercial_active` to check the current contracted service and units. Resuming the same terms can restore the link. A rate change alone keeps the mapping. Changing the supplied units requires another customer review, even if a later amendment restores the old quantity. A different product needs its own order. [Releasing the assignment](reference/service-activation.md#withdrawserviceactivation) leaves the underlying subscription untouched. Use [ChangeSubscription](reference/subscriptions.md#changesubscription) for a financial change.

## Interpret the link for a case

Use `service_purchase_scope` after checking the caller’s access to the company, site and delivery. `NeverLinked` means there has been no customer-approved commercial assignment. `PreviouslyLinked` means none of the earlier assignments supplies a current commercial link. `Active` includes every current item, even if the service is down. A pending proposal cannot change the classification. Inspect both flags on each link. A new supply connection can block readiness while the earlier handover remains on record. An agreement still determines whether to open a case and whom to notify.

To check enrollment during an outage, pass a fresh service assessment and the site’s verified support bindings to `covered_service_inputs(t,map,id,bindings)`. The function compares monitor revisions and local shared connections, including alternate paths. It ignores current health. Remote dependencies may contribute to the service evaluation without conferring access to another site. New approvals also require fresh healthy evidence from all dependencies.

Run `blood test tests/activation tests/state/activation --engine native` for the [verified scenarios and limits](verification.md).
