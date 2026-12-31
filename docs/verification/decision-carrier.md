# Review a carrier outage against independent evidence

[Verification guide](../verification.md) · [Site setup](../../tests/decisions/carrier/branches.blood) · [Scenario](../../tests/decisions/carrier/period.blood)

Read the [answer key](decision-carrier-answers.md) before running the comparison. The [inputs and expected results](../../tests/decisions/carrier/fixtures) were committed at [21e82cec](https://github.com/martinthommesen/Bloody-OpenMSP/commit/21e82cec2df2a872e293c5d2d40cf45bd1c78568). You can inspect them without running OpenMSP. Run these checks from the checkout root with Blood 0.0.23. They use synthetic identities, a simulated clock and disposable stores.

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
