# Review one carrier outage across three sites

[Verification guide](../verification.md) · [Site setup](../../tests/decisions/carrier/branches.blood) · [Scenario](../../tests/decisions/carrier/period.blood)

Run the following command from the checkout root with Blood 0.0.23. The scenario uses synthetic identities, a simulated clock and a disposable store.

```sh
blood test tests/decisions/carrier tests/decisions/period/comparison.blood tests/state/topology/shared.blood --engine native
```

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

Compare the results with the [independent carrier decision answer key](decision-carrier-answers.md).
