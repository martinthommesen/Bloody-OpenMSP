# Review a carrier outage against independent evidence

[Verification guide](../verification.md) · [Site setup](../../tests/decisions/carrier/branches.blood) · [Scenario](../../tests/decisions/carrier/period.blood)

Read the [answer key](decision-carrier-answers.md) before running the comparison. The [inputs and expected results](../../tests/decisions/carrier/fixtures) were committed at [21e82cec](https://github.com/martinthommesen/Bloody-OpenMSP/commit/21e82cec2df2a872e293c5d2d40cf45bd1c78568). You can inspect them without running OpenMSP. Run these checks from the checkout root with Blood 0.0.30. They use synthetic identities, a simulated clock and disposable stores.

```sh
blood test tests/decisions/carrier tests/decisions/period/comparison.blood tests/state/topology/shared.blood tests/state/decisions/period/evidence.blood --engine native --show-output
```

## Independent comparison

The [input reader](../../tests/decisions/carrier/sources.blood) loads separate operator and witness reports. The [comparison](../../tests/decisions/carrier/control.blood) assigns each report to a service, records the buyer's response and requires a separate resolver. The depot adds a control to the three-site exercise: both reports use the same original signal. The result is `NOT_INDEPENDENT`, even though the authors and report references differ.

The [reopen check](../../tests/decisions/carrier/reopen.blood) reads each decision through `GetServiceDecision` after reopening SQLite. It checks the service, status, calculation, proposals, retry receipt and audit chain. Here is the mismatch report against the original answer key:

| Input | Warehouse | Store | Clinic | Depot |
| --- | --- | --- | --- | --- |
| Original streams | Match | Match | Match | Match |
| Only the store witness end changes to 11:01 | Match | **Mismatch** | Match | Match |

With the changed input the store is `CONTRADICTORY` and `UNRESOLVED`. It has no selected calculation or credit. The supplier claim remains a separate warehouse proposal. Matching the clinic and depot means they correctly remain unresolved.

The [notice and timing checks](../../tests/decisions/carrier/notices.blood) move the eligible 20-minute window, reject reuse, preserve the earlier decision in history and void the pending credit. They also check a window entirely outside the interruption, escalation exactly at the challenge deadline, the last fresh report and the exclusive supplier filing deadline.

The [period evidence model](../../tests/state/decisions/period/evidence.blood) explores 1,210 states and 33,880 transitions across the two reports and five combinations of source identifiers. It checks how the production comparison classifies evidence. Source identifiers are assertions: the exercise cannot verify a physical probe's origin, the independence of two real organizations or the terms of a real contract.

## Three-site service and access checks

Three sites in one company share a carrier resource. At each site a worker fulfils a reviewed order. The site accepts the handover and activates the service. Each authorized buyer approves a separate April 2027 schedule covering 43,200 minutes.

On 14 April at 10:00 UTC the shared circuit fails. After an hour fresh samples show recovery at all three sites. The monthly review uses separate operator and witness reports. A recovery sample alone cannot establish availability for the preceding hour.

| Site | Service map during the outage | April evidence | Reviewed result |
| --- | --- | --- | --- |
| Warehouse | The radio carries service with redundancy lost | Both reports show zero unavailable minutes | 100.0000% and explicit close without remedy |
| Store | The active service fails | Both reports confirm the same 60 minutes | 99.8611% and a separate £100 credit proposal |
| Clinic | Standby status is unknown | Both reports are missing | The customer flags missing evidence and the reviewer leaves the case unresolved |

The fictional schedule sets a 99.9% target and a credit of 5% of £2,000. An operator must propose the £100 credit separately after the buyer and resolver review the reports. A stale buyer submission, a cross-site submission and a proposal after a subscription resize all fail. The [maintenance comparison](../../tests/decisions/period/comparison.blood) retains both computations when a reviewer excludes 20 minutes.

A separate supplier agreement permits a proposed £35 claim for the carrier interruption, even from the protected warehouse. Replaying the same request returns the saved reply. Reusing the event ID at the store or the evidence reference at the clinic fails. Reopening the partition confirms one claim, an unchanged store proposal and an intact audit chain. The test stops before export authorization or settlement.

Each buyer reads only their own list, detail and revision history. The test checks all six ordered site pairs, including attempts to request another site's decision under the buyer's own site ID. Supplier identities, standing and private proof stay out of customer responses.

The [shared-path model](../../tests/state/topology/shared.blood) checks how shared inputs, uncertain readings and redundancy requirements affect the service assessment. The scenario tests application decisions and persistence separately. It exercises no external carrier, billing or payment system.

## Follow the money

The [timeline exercise](../../tests/decisions/carrier/timeline.blood) extends the three-site case with enrolled response policies, a frozen statement and offline accounting evidence. The [access checks](../../tests/decisions/carrier/timeline_access.blood) cover the workspace and JSON file. Run from the checkout root:

```sh
blood test tests/decisions/carrier tests/state/service_map/timeline.blood tests/decisions/period/credit.blood tests/decisions/reconciliation.blood --engine native
```

1. Select the shared carrier in [Map history](../service-map.md#follow-an-outage) at 14 April 2027 10:00 UTC. The reconstructed delivery findings differ: warehouse on backup, store unavailable, clinic unknown. Only the store opens a monitoring case; its notice is not permitted. A second scenario permits both an interruption and a recovery notice in a disposable inbox. No external route is configured.
2. Review the 11:00 samples and a second fresh set one second later. A transient incomplete path during collection can restart verification. Recovery alone supplies no period finding. The separate private report and supplier duty stay open even when the monitoring case resolves. A supplier update changes only the owner's timeline, not the reporter's.
3. Apply the pinned operator and witness reports, then review each delivery. The warehouse shows 100.0000%; its separate supplier event has one £35 claim, including after retry. The clinic remains unresolved. For the store, count all 60 minutes out of 43,200. The £100 proposal has no approved line until a separate owner reviews April line 1 on the £2,000 frozen statement.
4. A simulated accounting acknowledgement leaves the £100 reserved, not settled. A separate £10 reduction has buyer approval but still needs finance review. It does not release that reservation. Reopen the same SQLite partition twice and compare the complete partition and timeline each time. Neither amount has settlement evidence. This read does not import margin, count a proposed recovery as cash, or alter a bill.
5. Download the warehouse timeline as its buyer. Compare `known`, `revised` and `current` with that buyer's own map. Check the site, supplier, private and financial exclusions; revoke the grant and retry the bookmarked page and download.

On a separate copy only, authorize the £35 export, record an acknowledgement and reject settlement for £34.99. The matching simulated settlement changes just the supplier item. Select a different incident second and that event is absent. Another scenario reroutes a nested delivery, checks the old and new dependencies separately, then removes the old resource revision to check that no current path substitutes for it.

The [OutageTimeline model](../../tests/state/service_map/timeline.blood) requires a nonempty exhaustive `Proved` result over 84 states and 1,176 generated edges. It combines four readers (provider operator, customer, revoked, foreign), three standby readings (working, failed, missing) and seven receipt histories (none, uncertain, refused, acknowledged, settled, premature settlement, wrong amount). It checks the public map read, unchanged company state and the receipt projection. The three-site joins, case clocks, sign-off, line reconciliation, browser responses and persistence are separate scenarios, not exhaustive proofs. No physical outage, independent witness, real supplier filing or settlement is asserted.
