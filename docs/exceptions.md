# Accept a temporary inventory risk

A depot has two controllers. The source can identify the primary controller, but a standby unit is missing from its report. The provider can staff a fallback desk while a technician visits the site. The customer needs to know what could fail, how the provider will respond and who is responsible. If the customer accepts that risk, the original discrepancy stays open.

The [handover workspace](handover-workspace.md#handle-an-inventory-exception) lets staff request an exception and an independent customer review it.

## Check the discrepancy

Use [inventory reconciliation](inventory.md) to compare the installed assets and the latest authenticated report. An exception requires all of the following.

- Exactly one open review and one current difference on the source. At least one other position on that source must match.
- The difference is `MISSING` or `MODEL`. A reported unit must still have its expected manufacturer, serial and parent. Unknown equipment, a new identity and a changed assembly require investigation.
- The report is fresh and matches the review's source revision, manifest and discrepancy. A paused source, an old reading or a review from a different site cannot qualify.
- Staff assign the work to a named, available member of a responsible team. The provider records the member's identifier internally. Customers see the name of the team.
- A future deadline no later than 30 days after the first review opened. An expired or revoked proposal permits a new request with fresh evidence. The same 30-day deadline applies. Each new request needs a separate decision. An earlier approval grants no authority over it.

## Agree on the risk

1. As staff, submit [RequestInventoryException](reference/exceptions.md#requestinventoryexception). Write the risk and safeguard for everyone who can view the site. Keep internal references in the evidence fields.
2. A company administrator or customer with `APPROVE` at the site reads [ListInventoryExceptions](reference/exceptions.md#listinventoryexceptions). Check the controls and deadline. Neither the requester nor the named owner can approve or reject their own proposal.
3. Send [DecideInventoryException](reference/exceptions.md#decideinventoryexception) with the current token and exception version. An approval must still match fresh evidence and a staffed owner. A rejection leaves the discrepancy open.
4. Prepare the [site handover](readiness.md). The signatory sees each approved exception relied on by the proposal. The site still requires a separate `SIGN_OFF` decision.

Here is the request for the depot. Replace the sample IDs, deadline and review version with the ones for your exercise.

```json
{
  "tenant_id": "acme",
  "idempotency_key": "depot-variance-42",
  "site_id": "site-id",
  "review_id": "review-id",
  "expected_version": 1,
  "owner_team_id": "team-id",
  "owner_id": "responder-id",
  "risk": "The standby controller may be unavailable.",
  "safeguard": "A staffed fallback desk can transfer operations to the secondary depot.",
  "due_at": "2027-01-02T12:00:00Z",
  "reason": "A technician will confirm the installation",
  "evidence_reference": "visits/42"
}
```

## Recheck and resolve

Staff can use [ListInventoryExceptions](reference/exceptions.md#listinventoryexceptions) to find the latest approval for each open discrepancy. At `due_at` the exception becomes `EXPIRED`, `active` becomes false and `risk_review.overdue` becomes true. Follow up with the recorded `owner_id`. Check `owner_available` and the current `observation` in `risk_review` before deciding what to do. A missing device in a fresh report can still be the same discrepancy. An absent or stale report cannot establish that the device returned.

A pending or rejected replacement leaves the earlier reminder in place. A separate approval moves the review to the new exception, even if the two records appear on different pages. The earlier record keeps its original deadline, reasons and evidence references. The list never renews an approval or closes a discrepancy.

An `APPROVED` record states the customer's decision. Read `active` for its current effect. The handover is blocked if the deadline arrives, the named responder leaves the team, a different fault appears or supporting evidence expires. A new reading of the same discrepancy may restore freshness. It cannot extend the deadline. Restoring the original equipment requires inspection and [closing the inventory review](reference/inventory.md#decideinventoryreview). The exception then shows `RESOLVED`. Closing the review also prevents a pending rejection or revocation from replacing that outcome, even when someone still has an earlier form open. Withdraw and resubmit the handover to sign off the corrected scope without the earlier exception.

Use [RevokeInventoryException](reference/exceptions.md#revokeinventoryexception) to stop a pending or approved exception early. As with all prior decisions, replaying the old receipt preserves its original result. Read current state again before acting on it.

Run `blood test tests/exceptions tests/state/exceptions --engine native`. See the [verification limits](verification.md) for what this establishes.
