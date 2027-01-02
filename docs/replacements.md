# Recognize an approved replacement

A provider will replace the controller in a cold room. The new unit is in stock at the site. The customer wants to approve a specific unit for a specific position during an agreed window. The engineer may still encounter the wrong crate or be delayed. Leave the installation unchanged until fresh equipment evidence shows exactly the approved substitution.

## Use the workspace

1. Open **Assets**, choose the site and select the installed unit. Choose **Replace unit**, then select a local spare. The workspace checks stock, the installation position and the signed evidence. A site can have one open plan.
2. Review the serial numbers and position. Enter the UTC window, a notice the customer can read, your reason and the internal evidence reference. Select **Request approval**.
3. The signatory opens **Assets**, then **Replacements** at the same site. Check the customer notice, window and unit references against the work order. Approve or reject with a reason and reference. Only a different person with approval and sign-off rights can decide. Opening the notice gives a link to just this record.
4. Follow that link to check the outcome. An approved plan waits for a matching observation. Staff or a site approver can cancel an open plan with a reason. Cancellation cannot reverse an applied replacement.

## Plan the work

1. Read [site readiness](readiness.md). Use an active site with a current signed handover and no outstanding risk exceptions. Check that the inventory still matches.
2. Choose the old unit in service and the spare in stock at that site. [PreviewAssetReplacement](reference/replacements.md#previewassetreplacement) returns the current units and, when eligible, the proposed binding. If the spare is elsewhere, complete a documented transfer first.
3. Read [GetInventorySource](reference/inventory.md#getinventorysource). Match the current source, manifest version and position. Record an exact start and end in RFC 3339 whole seconds. A window may last up to seven days and end up to 90 days from now.
4. As an operator, administrator or owner, send [PlanAssetReplacement](reference/replacements.md#planassetreplacement). Identify the work in a customer-facing notice. Give a reason and a reference to the approved maintenance plan. Include `rma_reference` when the displaced unit must be returned for repair.

Replace each sample identifier, version and date with current values from your synthetic installation.

```json
{
  "tenant_id": "acme",
  "idempotency_key": "change-834",
  "site_id": "site-id",
  "old_asset_id": "installed-unit-id",
  "expected_version": 4,
  "new_asset_id": "stock-unit-id",
  "expected_new_version": 1,
  "source_id": "source-id",
  "source_key": "controller",
  "expected_source_version": 1,
  "expected_manifest_version": 1,
  "expected_readiness_version": 2,
  "starts_at": "2027-01-04T09:00:00Z",
  "ends_at": "2027-01-04T11:00:00Z",
  "notice": "Replace the controller in the receiving dock cold room.",
  "reason": "Maintenance window 834",
  "evidence_reference": "changes/834",
  "rma_reference": "returns/25"
}
```

One site has one open plan at a time. An approved swap changes the signed manifest. Start the next plan with the resulting revisions. Stock is not reserved by the proposal. A stock movement or change to the installation invalidates the reviewed pair.

A [service resource](service-map.md) attached to the old unit is part of the plan. Changing the resource or monitor profile after approval requires a new review. After an exact match, the resource points at the new unit and keeps the same dependencies. Its health is unknown until a later observation arrives. An old reading cannot clear an outage on the new unit.

## Review the exact pair

A different customer reviewer must hold both `APPROVE` and `SIGN_OFF` at this site. Read [ListAssetReplacements](reference/replacements.md#listassetreplacements). Check the notice, dates and both model descriptions. The opaque unit references distinguish units of the same model without sharing serials or stock records. In Assets, expand each short reference to check the complete value against the provider's order. Review both UTC times before approving.

Send [DecideAssetReplacement](reference/replacements.md#decideassetreplacement) with the displayed token and version. Use `REJECT` for a plan the customer declines. To stop a pending or approved change, send [CancelAssetReplacement](reference/replacements.md#cancelassetreplacement). Cancellation leaves the equipment untouched. A completed transfer requires a separate documented movement.

## Confirm what happened

Use the site's normal [equipment feed](inventory.md). No report can select a plan or an asset. For automatic recognition, all of these checks must pass together.

- The sample was acquired after the approval second and no earlier than the planned start. Both acquisition and receipt precede the end. The source and manifest revisions still match.
- The prior handover still qualifies, with a fresh matching installation. A new discrepancy since planning prevents automatic recognition even if staff subsequently resolved it.
- Delegated approval and sign-off rights remain in force. A new delegation cannot revive an old approval.
- Only the planned position changed. Its reported manufacturer, serial, model and parent match the approved spare and position. Every other position retains the same normalized evidence, including descriptions. The count of skipped logical components also stays the same. A second change leaves both units in place and opens an inventory review.

On success the server records the paired [asset movements](assets.md), revises the manifest, retains the report, marks the plan `APPLIED` and records the changed support evidence in one transaction. The old unit enters stock or the return process. The installed unit inherits its location and custodian. The original sign-off remains in history. Repeating the report cannot apply the plan again.

If the report shows a different replacement, neither unit moves. Review the discrepancy and inspect the installation. An approved plan alone cannot clear it. An expired plan has no effect. A delayed or invalid report may be refused by the feed before reconciliation. Check both the collection outcome and the latest evidence.

Run `blood test tests/replacements tests/state/replacements tests/state/inventory --engine native`. The [verification record](verification.md) describes the modeled limits. These tests cannot verify a physical delivery or an external repair.
