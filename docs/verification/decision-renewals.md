# Verify supplier renewals

[Command contracts](../reference/decision-renewals.md) · [Verification guide](../verification.md)

Run the focused [native command scenarios](../../tests/decisions/renewals/) and [finite checks](../../tests/state/decisions/renewals/) from the repository root. Use the default engine for the generated capacity test.

```sh
blood test tests/decisions/renewals
blood test tests/state/decisions/renewals --engine native
```

| Production boundary | Exhaustive scope and property | Exclusions |
| --- | --- | --- |
| [Renewal stages](../../tests/state/decisions/renewals/stages.blood) | 9 reachable states and 90 edges. Check ten commands or findings against the stage table. Planning reserves the commitment. Refresh cannot discard the plan. A receipt consumes it even after uncertainty. Corrections can reopen review and cannot cause another execution. | Caller rights, dates and arbitrary interleavings |
| [Observation chronology](../../tests/state/decisions/renewals/chronology.blood) | 5 states and 15 edges. Two observation dates and an absent feed exercise repeated gaps, equality, advancing dates and rejection of an earlier date. | Other timestamps, source version ordering and persistence |
| [Forecast eligibility](../../tests/state/decisions/renewals/forecast.blood) | 32 states and 384 edges. Four options cross protected demand, a higher minimum, an exit without remaining demand, a shortfall, a missing feed, an observation before the signed term, an expired observation and ambiguous mapping. Check eligible quantities and unchanged storage when planning is blocked. | Arbitrary supplier agreements and settlement periods |
| [Receipt and independent evidence](../../tests/state/decisions/renewals/verification.blood) | 36 states and 360 edges. Three receipt results, two actor relationships and six evidence conditions exercise real commands. Reopen a serialized partition and replay the exact receipt. Check an unresolved plan after expiry, a changed purchase, missing and early observations, recovery with a first effective statement, supplier line ownership, a one-unit charge mismatch and conflicting corrections. | Vendor-side behavior, external identity changes and operating-system crashes |
| [Signed and proposed terms](../../tests/state/decisions/renewals/terms.blood) | 7 states and 49 edges. A missing response and six durations cover zero, just under the proposed target, each exact target, 41 minutes and the largest unsigned value. An absent target remains unknown. | All calendar configurations and other metrics |
| [Workspace permissions](../../tests/state/decisions/renewals/workspace.blood) | 36 states and 432 edges. Each case starts from a separate copy of the same offer and site grants. Six readers inspect offered, expired, approved, planned, receipted and historical decisions. Check which commercial details each reader sees and which actions are available, including proposal and replacement with or without a snapshot, voting, review, recording a result, independent verification and replay. | Browser layout, concurrent form submissions and external identity changes |

The [form scenarios](../../tests/decisions/renewals/workspace.blood) exercise both proposal and replacement without a snapshot, reject unexpected snapshot fields, and require new approval when a permitted snapshot arrives. A customer decision alone cannot authorize a supplier action.

The [chronology scenarios](../../tests/decisions/renewals/chronology.blood) cover replacing an outstanding plan, switching roles after customer approval, restoring a missing feed after restart, changing dates after a decline, correcting an early observation and attempting to use one statement line for two different charges. A successor snapshot must agree with a result verified at that instant. Earlier snapshots are rejected. The workspace distinguishes a reported charge from a finalized charge. Each rejected write must leave the partition and directory unchanged.

The [bundle scenario](../../tests/decisions/renewals/bundle.blood) exercises a 100-to-80 seat offer, protected capacity, private margin, a lost reply, statement mismatch and correction. The [historical replay](../../tests/decisions/renewals/replay.blood) binds a real synthetic incident, completes its first response after 41 minutes and checks that repeat reads preserve both the partition and supplier duty. Replacing the agreement leaves the original comparison intact. The replay rejects a different service at the same site. [Generated quantities](../../tests/decisions/renewals/generated.blood) vary demand, reserve and floors and exercise overflow. These checks use synthetic supplier observations. They establish no real vendor result or entitlement to payment.
