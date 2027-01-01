# Reconcile a site installation

Use [Inventory checks in the workspace](inventory-workspace.md) to enroll a source, map deployed units and review discrepancies through the same commands.

A carrier reports a router in a rack. Its serial belongs to a spare in the warehouse. Keep the purchased assets where the records place them. Compare the evidence with the installation plan, inspect the rack and record the outcome. A later healthy report alone cannot settle that discrepancy.

## Establish the expected equipment

1. Create the company's [site](sites.md) and [receive and install its equipment](assets.md). Keep each unit's ID and current version. Stock, retired equipment and assets held at another site cannot be assigned to this installation.
2. Use [RegisterInventorySource](reference/inventory.md#registerinventorysource) as an owner or company administrator. Choose an exact account provisioned as a worker. Assign a unique source code in the company, a freshness window appropriate for the collection interval and one [document format](discovery-formats.md). A report belongs to one site. No field in the document selects its destination.
3. If the locations of the components are unknown, record a report first. Read the retained equipment through [GetInventorySnapshot](reference/inventory.md#getinventorysnapshot) and compare the physical labels with the purchase records. Newly discovered equipment cannot create a purchase or install itself. An [approved replacement](replacements.md) can transfer an installation only under the exact customer-reviewed conditions.
4. Send [SetExpectedInventory](reference/inventory.md#setexpectedinventory) as a provider operator, owner or company administrator. Map each position to one installed asset. Give each child its direct parent, including when multiple assemblies share the site. Require a new reading after recording or changing these expectations.

An example enrollment and the first manifest follow. Replace the sample identifiers with the issued site, source and asset IDs. Use the latest source and unit versions.

```json
{
  "tenant_id": "acme",
  "idempotency_key": "warehouse-1",
  "site_id": "site-id",
  "name": "Receiving dock",
  "code": "dock",
  "source_actor": "equipment-feed",
  "profile": { "format": "DECLARED" },
  "stale_after_secs": 300
}
```

```json
{
  "tenant_id": "acme",
  "idempotency_key": "dock-manifest-1",
  "source_id": "source-id",
  "expected_version": 1,
  "expected_manifest_version": 0,
  "reason": "Checked installation against the delivery note",
  "positions": [
    { "source_key": "chassis", "asset_id": "rack-id", "expected_version": 4 },
    { "source_key": "linecard-2", "parent_key": "chassis", "asset_id": "card-id", "expected_version": 4 }
  ]
}
```

A manifest specifies the whole expected installation for this source. Its hierarchy cannot contain a cycle. An enabled source has exclusive use of each mapped asset. To transfer collection duties to another source, resolve any open reviews, disable the first, establish the new manifest and collect fresh evidence. A disabled source cannot resume while another enabled source holds those same assets.

## Record evidence

Use a worker account bound to this company and source. Send [RecordInventorySnapshot](reference/inventory.md#recordinventorysnapshot) with the source ID, source version, acquisition time in Unix seconds and the original UTF-8 document as a JSON string. Omit an idempotency key. This is an example for an installation with the two positions above.

```json
{
  "tenant_id": "acme",
  "source_id": "source-id",
  "expected_version": 1,
  "observed_at": 1800000000,
  "snapshot_json": "{\"equipment\":[{\"source_key\":\"chassis\",\"manufacturer\":\"Fjord\",\"model\":\"Edge 4\",\"serial\":\"N-101\"},{\"source_key\":\"linecard-2\",\"parent_key\":\"chassis\",\"manufacturer\":\"Fjord\",\"model\":\"Link 2\",\"serial\":\"N-102\"}]}"
}
```

Substitute a real acquisition instant from your synthetic source. The server checks the worker role and account, active site, current source revision and freshness against receipt time. Observations cannot predate configuration or come from the future. After a site resumes they must be newer than its resumption time. Only a byte-identical retry of the latest valid report at the same instant and source revision can repeat. A report must be acquired strictly after the second in which the manifest changed. An earlier or same-second report can enter history but cannot verify the new manifest or open a discrepancy for it. An identical retry after a manifest change still belongs to the prior manifest.

The last 16 valid reports per source retain normalized equipment and a digest of the original document. [ListInventoryHistory](reference/inventory.md#listinventoryhistory) exposes their sequence numbers. A number never selects the contents of a later report after its slot is overwritten. Invalid documents are rejected as a unit. They cannot erase prior evidence or refresh its timestamp. Watch collection errors at the sender as well as evidence age. Use only enrolled authenticated sources. This workflow never contacts an address in a document.

## Read the result

Use [GetInventoryReconciliation](reference/inventory.md#getinventoryreconciliation). The answer checks the current installation, even when the newest evidence remains unchanged.

| Status | Next step |
| --- | --- |
| `PAUSED` | Check whether the source or site is inactive. |
| `UNMAPPED` | Match positions to installed assets and submit a manifest. |
| `UNOBSERVED` | Obtain a report under the current settings, site activation and manifest. |
| `STALE` | Check the source clock and collection process. At the freshness limit the report has already expired. |
| `DRIFT` | Check each missing or unexpected position, unavailable asset, changed manufacturer and serial identity, model or parent. |
| `REVIEW` | The latest equipment matches. Resolve earlier changes with a reason and evidence. |
| `PROVISIONAL` | Fresh evidence matches all mapped positions and no source review remains open. The current installation still needs onboarding approval. |
| `VERIFIED` | Fresh matches are covered by the current lead-approved scope. Check customer acceptance separately. |

Check `onboarding_status` alongside the comparison. A changed installation can still match every position while the earlier approval is `SUPERSEDED`. [Obtain a fresh lead decision](readiness.md#obtain-lead-approval). The latest header’s `evidence_revision` identifies the first observation of this uninterrupted set of normalized facts. The sequence advances on each newer report. An identical poll keeps the evidence revision. Changes to equipment, skipped logical counts, source or manifest start another revision.

The same reported discrepancy stays in one open review. Even after report rotation, [ListInventoryReviews](reference/inventory.md#listinventoryreviews) retains the initial discrepancy and a reference to the original observation. Inspect the installation. Fix the physical condition or correct recorded expectations through an authorized change. After fresh evidence matches all positions, use [DecideInventoryReview](reference/inventory.md#decideinventoryreview) with the review ID, review version, `expected_sequence` matching the latest observation you inspected, a brief reason and an opaque reference to the inspection. A closure never marks a missing device as disposed.

For a missing component or incorrect model with other confirmed equipment, consider [a time-limited risk exception](exceptions.md). It leaves reconciliation in `DRIFT`. Only [site handover](readiness.md) can use the independently approved exception.

Only staff and company administrators can inspect source reports. A client with delegated site access sees the approved asset projection through [ListAssets](reference/assets.md#listassets). Company groups and department associations confer no additional access.

## Compare fields across sources

Staff can [compare discovery fields from the installed asset](inventory-workspace.md#compare-discovery-fields) after an administrator sets the field policy.

Use the command API to investigate two feeds that describe the same installed unit. The administrator matches exact source positions to the purchase record at an active site, not to a similar name or an unverified serial. The manifest keeps exclusive authority over expected positions. An additional, unmapped feed can contribute observations here, but still counts as unverified during [site handover](readiness.md). A field winner cannot clear that blocker, authorize a replacement or edit the accepted equipment.

1. Enroll sources A and B at the same site. Suppose A covers `chassis` in the manifest, B calls that position `shelf`, and their freshness windows are 300 and 30 seconds. Confirm the physical mapping. Submit [SetInventoryFieldPolicy](reference/inventory.md#setinventoryfieldpolicy) with the site, installed unit, current versions, a reason and these `sources` (replace the sample source IDs and versions):

   ```json
   [
     {"source_id":"A","source_version":1,"source_key":"chassis","manufacturer_rank":2,"model_rank":1,"serial_rank":2},
     {"source_id":"B","source_version":1,"source_key":"shelf","manufacturer_rank":1,"model_rank":2,"serial_rank":1}
   ]
   ```

2. Have the bound workers report `Fjord / Edge 4 / N-101` and `Fjord / Edge 5 / N-501` respectively. Use a later second than the installation or manifest change. In this example `N-501` does not identify another registered unit. Read [GetInventoryFieldReconciliation](reference/inventory.md#getinventoryfieldreconciliation). Lower rank wins independently: A supplies `Edge 4`, B supplies `N-501`, in either arrival order. These are candidates, not a new combined identity. Both fields show `DISCREPANCY` even if the winner agrees with the baseline.
3. At 30 seconds after B's observation, each affected field shows `REVIEW` with `EXPIRED`, not a fallback winner. Compare the retained values, source keys, ranks, reported and current revisions, sequences, observation times and `fresh` flags. A tie for first rank, missing report or position, disabled source, incompatible revision or ambiguous identity also withholds the winner. A known spare at the bound position or the installed serial and manufacturer reported at another position needs investigation, not an automatic match. Recheck the policy after asset or source edits.
4. Use [AssignInventoryFieldDiscrepancy](reference/inventory.md#assigninventoryfielddiscrepancy) to claim a field or assign staff. A detected discrepancy stays open after reports agree. For a problem first visible on read, such as expiry, assignment saves the finding. Inspect the rack, correct the underlying source and collect fresh evidence. Read again, then use [ResolveInventoryFieldDiscrepancy](reference/inventory.md#resolveinventoryfielddiscrepancy) with the latest evidence digest and review version. Every source must now agree with the accepted field. Resolve any separate manifest review independently.

If B reports a disputed label or a known spare before A first reports, the comparison keeps that evidence while it waits. The pending comparison follows the latest report from each peer until the disputed value or its binding changes, even with a third collector still missing. A fresh poll of the same disputed value updates its observation time and sequence. You can assign the field immediately. If A reports before anything changes, an unassigned finding includes both sources. If B corrects the report first, the discrepancy stays open. Inspect the original finding for B's earlier sequence, time and value. A is still marked `UNOBSERVED` in that finding. No winner was available then. The current comparison can show `AGREED` once A arrives, but the overall view stays in `REVIEW` until a reviewer resolves the discrepancy.

Check the revisions on that finding. A collector rename or new manifest can supersede a valid report. The review retains the earlier binding. A spare observed before the manifest covered the position cannot establish a discrepancy against that installation. A missing position or expired peer withholds the winner while a different source's valid disagreement remains open for review.

A later report changes the digest even if its labels are identical. A stale submission fails. A prior resolution shows `INVALIDATED` or a new open discrepancy. The view keeps the current case's original finding and verification after the source history rotates. Changing the policy does not transfer an old unit's bindings to a replacement.

Run `blood test tests/discovery tests/state/discovery tests/inventory tests/state/inventory --engine native` for the decoder, command scenarios and finite models. See [verification bounds](verification.md) for their limits.
