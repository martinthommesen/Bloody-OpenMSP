# Connect a shared service across companies

A provider runs a shared power feed for two cold stores. One has backup power. The other depends on that feed alone. A fault at the provider is one event. Whether either store loses service depends on its own [service map](service-map.md). The same arrangement works for a wholesale link, shared warehouse or telemetry feed.

The supplier owns the measured resource. Each receiving company owns an unbound resource at one of its own [sites](sites.md). A provider owner offers a signal to a particular company. A different person acting as that company's administrator must approve the connection. Neither party gets general access to the other's inventory.

Use [Shared supply in the workspace](sharing-workspace.md) for a guided handoff or follow the command sequence below.

## Offer one local signal

1. In a disposable installation, create a company for the shared infrastructure and a separate one for each customer. Register an active site in each. Treat each company as an independent access boundary, even when all belong to one group.
2. At the supplier, register a [monitor](monitoring.md) with an availability or performance measure. Use [RegisterServiceResource](reference/service-map.md#registerserviceresource) to attach it to a local resource. A shareable resource has no dependencies. Equipment is optional. The provider cannot relay a received signal.
3. As the provider owner with current access to that company, call [OfferSharedResource](reference/sharing.md#offersharedresource). Use the exact resource version. The public label goes to the customer. Omit internal names, customer details, serials and topology from the label. Record the reason privately.

```json
{
  "tenant_id": "supplier",
  "resource_id": "local-resource-id",
  "expected_version": 1,
  "recipient_company": "customer",
  "public_label": "Primary power feed",
  "ends_at": "2027-04-01T00:00:00Z",
  "reason": "Approved supply schedule 42",
  "idempotency_key": "schedule-42-primary"
}
```

Replace the sample identifiers and set a future expiry. Only one pending or accepted offer may connect this resource to the same company at a time. This prevents counting two copies of one signal as separate capacity.

## Connect the customer's resource

As the receiving company's administrator, register a resource at the receiving site. Leave the asset, monitor and requirements empty. Review [ListSharedOffers](reference/sharing.md#listsharedoffers). Decline an unexpected invitation with `REJECT`. No receiving resource is needed to decline.

To connect, copy the reviewed offer ID, version and token into [DecideSharedOffer](reference/sharing.md#decidesharedoffer). Use the local site and resource identifiers.

```json
{
  "tenant_id": "customer",
  "offer_id": "reviewed-offer-id",
  "expected_version": 1,
  "review_token": "token-from-reviewed-offer",
  "decision": "APPROVE",
  "site_id": "receiving-site-id",
  "resource_id": "receiving-resource-id",
  "resource_version": 1,
  "reason": "Confirmed the feed at the receiving dock",
  "evidence_reference": "handover/2027/42",
  "idempotency_key": "customer-approval-42"
}
```

Add that receiving resource as a dependency of the local delivery. For a redundant supply, group it with an independent backup and set the minimum to one. Reuse the same resource for other dependencies in this company.

## Check impact and recovery

Until a new reading arrives **after acceptance**, the receiving resource has unknown health. [EvaluateServiceMap](reference/service-map.md#evaluateservicemap) shows `SHARED` when the signal is usable. `SHARED_UNAVAILABLE` calls for a check of freshness, company status, source availability or maintenance. A future repair cuts validity off at its start. An observation from before the end of a repair cannot establish recovery.

- The provider owner can check [ListSharedExports](reference/sharing.md#listsharedexports) for acceptance and [ListSharedOutages](reference/sharing.md#listsharedoutages) for the supplier incident. A confirmed impaired or failed signal opens one outage for that source. Further failures update the worst observed condition.
- `RECOVERED` requires a healthy observation after detection. Losing contact cannot establish recovery. `ENDED` records that tracking stopped, for example on ending the last connection. Host publication runs on evidence changes and the supplier's `Tick`. A customer's disconnection takes effect immediately for its own reads. The supplier's register catches up on the next publication.
- The receiving company sees an expiring signal through its own resource. For [impact review](impacts.md#check-for-a-short-supplier-interruption) the supplier also retains a bounded mark of the latest failure, impairment or gap in evidence. The receiving site can use that mark only with current consent and a fresh reading. A new connection ignores earlier interruptions. It does not see the supplier's asset, readings, staff identities, incident identifiers, dependencies or other recipients. Site viewers see their own delivery status. Connecting a signal confers no entitlement to support or permission to send a message.

### Reconstruct the supplier response

Use [GetSharedOutage](reference/sharing.md#getsharedoutage) in the supplying company. An exposure records the first eligible fault reading per connection after approval. It does not prove that the receiving site read the signal or lost service. The supplier record contains no receiving-site equipment, case or service data.

[ClaimSharedOutage](reference/sharing.md#claimsharedoutage) and [UpdateSharedOutage](reference/sharing.md#updatesharedoutage) check both the measured outage revision and the latest coordinator revision. Read [the history](reference/sharing.md#listsharedoutageupdates) after a handoff. A new observation can change the outage while an operator is preparing an update.

To check current service health, select one receiving company and call [GetSharedExposure](reference/sharing.md#getsharedexposure) with the connection’s offer ID. It requires independent owner access there, including temporary elevation when configured. The summary covers all current services with an active path to the inlet. Suspending a site removes paths through it. A second, active path can keep a service in the result. Its live health can differ from the latest recorded assessment. Reassess before acting. See the [workspace steps](sharing-workspace.md#record-an-accountable-response).

## Stop or revise supply

Use [RevokeSharedOffer](reference/sharing.md#revokesharedoffer) to withdraw a pending offer or disconnect. Editing the receiving resource requires disconnecting first. The deadline is exclusive. An edit to the source definition or monitor supersedes existing offers in the same transaction. Restore a valid local definition before making a new offer. Reconnection always requires fresh consent and a new observation.

Run `blood test tests/shared tests/state/shared --engine native` to exercise [the finite scopes](verification.md), independent revocation, paging and isolated customer outcomes.
