# Service activation

[Command reference](../reference.md) · [Connect an order to a delivered service](../service-activation.md) · [Site orders](site-orders.md) · [Support handover](readiness.md)

Select one active company and one active site. Each write requires a distinct `idempotency_key` and returns an `activation` acknowledgement with `id`, `site_id`, `version` and `status`. Retrying the same request with current authority returns the original acknowledgement. Use a read to check the current assignment. Keep each `reason` and `evidence_reference` to one line of at most 128 characters. Use an opaque reference to the retained evidence. No activation command starts, stops or duplicates a subscription.

## ProposeServiceActivation

Write · Access `staff` · Scope `tenant` · Retry `require_key`

An owner, operator or company administrator supplies `site_id`, `site_order_id`, `expected_order_version`, `expected_activation_basis`, `expected_readiness_version`, `expected_version`, `items`, `summary`, `reason` and `evidence_reference`. Use a non-sensitive customer-facing `summary` of up to 150 characters. Use version 0 for the first proposal on a completed purchase. Use the existing activation version for later proposals. The order identifies exactly one active subscription. A direct subscription or a free-text order reference cannot establish that link.

Use [GetSiteOrder](site-orders.md#getsiteorder) and copy the entire `order.activation_basis` into `expected_activation_basis`. It pins the current `quantity`, `subscription_version` and effective `term_index`. A scheduled change can take effect without a new subscription version. Read and confirm the new quantity before resubmitting.

Each item requires `item_code`, `service_id` and `expected_service_version`. Include every purchased item exactly once. Use deliveries at this site with fresh, healthy observations after purchase completion. The signed site handover must include every local monitor and shared connection on the delivery and its dependencies. An open proposal blocks another submission. Refresh stale records before retrying. A pending replacement leaves the last signed assignment in effect.

## GetServiceActivation

Read · Access `any` · Scope `tenant` · Retry `read_only`

Supply `site_id` and `activation_id`. A site staff member, a customer with `SIGN_OFF` or `SUBSCRIPTIONS`, or the buyer with `ORDER` may read the assignment. All need `VIEW`. Only a customer who can decide receives a `review_token`. It is bound to their identity, role and reviewed proposal. On `GetServiceActivation`, the reviewer also receives `can_accept`. This repeats the approval checks without saving a decision. If the proposal is stale the reviewer can still reject it. Only `SUBSCRIPTIONS` reveals the `subscription_id`.

The `activation` contains the `proposal` and `accepted` assignments when present. Each lists the item codes, deliveries, quantity and summary. `ACTIVE` records customer acceptance. `commercial_active` checks that assignment against the current contract. `handover_current` checks whether the original handover remains on record. `readiness_current` reports whether the site still meets its current handover requirements. An accepted delivery can keep its earlier handover while a changed dependency blocks readiness. A service outage alone preserves the accepted commercial link.

## ListServiceActivations

Read · Access `any` · Scope `tenant` · Retry `read_only`

Send `site_id` and optional `site_order_id`, `service_id` or [page](../reference.md#common-fields). Returns `activations` visible under the same rules as `GetServiceActivation`. Filter by the proposed or accepted delivery. The server checks visibility before pagination.

## DecideServiceActivation

Write · Access `any` · Scope `tenant` · Retry `require_key`

A company administrator, client or requester with `VIEW` and `SIGN_OFF` sends `site_id`, `activation_id`, `expected_version`, `review_token`, `decision` (`APPROVE` or `REJECT`), `reason` and `evidence_reference`. The proposer cannot decide, even after a role change. Approval rechecks the purchase, subscription, handover, delivery revisions and live service evidence. Rejection can close a stale proposal while preserving an existing assignment.

## WithdrawServiceActivation

Write · Access `any` · Scope `tenant` · Retry `require_key`

Supply `site_id`, `activation_id`, `expected_version`, `target`, `reason` and `evidence_reference`. Use `PROPOSAL` to cancel a pending change as staff or a customer signatory. Only a customer signatory can release an `ACCEPTANCE`. Resolve a pending change first. Releasing the assignment preserves its history and leaves billing and agreement duties unchanged.

## ListServiceActivationHistory

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Site staff supply `site_id`, `activation_id` and optional [page](../reference.md#common-fields). Returns newest events first in `events`, including actors, revisions and evidence references. Each event includes the assignment record and the supporting observations available at proposal or approval. Staff can trace the preserved handover key. Only `SUBSCRIPTIONS` reveals the contract ID.
