# Parallel monitoring and connections

Compare independent observations and test topology under different evidence policies.

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

Check that one missing or late observation invalidates a comparison interval. Run this command from the checkout root.

```sh
blood test tests/state/shadow/frame.blood --engine native
```

## Compare independent collectors

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Parallel workspace](../../tests/state/parallel/) | 120 states and 1,824 edges. TrialPlanner exercises both reference modes and 14 form variations through real HTTP retries. TrialControls compares eight actors at nine stages to live command decisions. TrialTimeline checks four reading scenarios at five points in the collection and cancellation workflow. | Browser layout and operational independence of the reviewers |
| [Worker matching](../shadow-workspace.md#match-two-enrolled-workers) | [64 states and 704 edges](../../tests/state/parallel/pairing.blood) cover eight input cases, duplicates on either side and both input orders. Only unique, equivalent measurements from distinct workers and feeds can pair. Excluding one pair must leave the other available and the draft unconfirmed. [Planner tests](../../tests/workspace/parallel/pairing.blood) check the 32-pair limit, stable ordering, site authority and scheduling as a separate action. | Operators verify the meaning and independence of the selected feeds. |
| [Complete observer intervals](../shadow.md#submit-a-complete-interval) | [88 states and 2,112 edges](../../tests/state/shadow/frame.blood) cover 22 inputs, both submission orders, restarts and withdrawals. [Command tests](../../tests/shadow/frame.blood) cover two observer assignments, 32 conditions, replay after sealing and rollback after a late failure. | The accuracy of the observer’s readings and transport delay |
| [Parallel comparison](../../tests/state/shadow/) | Eighteen models with 1,487 states and 26,392 edges cover [delivery evidence](../shadow-workspace.md#check-a-delivery), [company evidence coverage](../shadow-workspace.md#check-company-coverage), authority, reported and enrolled references, [two leased gateways](../shadow.md#exercise-two-enrolled-poll-workers), [four port histories](../shadow.md#compare-four-monitored-ports), intervals, timing, cancellation and independent review. This total includes the complete observer intervals above. See [the two-source exercise](../shadow.md#reproduce-a-two-source-trial). | Independence of live collectors and downstream impact handling |
| [Customer outcomes](../service-exercises.md) | [84 states and 1,932 edges](../../tests/state/reliability/exercise.blood) cover 21 timeline and count changes, exact or delayed matching and JSON round trips. [56 more states and 896 edges](../../tests/state/reliability/history.blood) check registration order, carry-over, the exclusive end and history limits. [Service tests](../../tests/reliability/exercise.blood) compare the actual committed investigation, case and notification records with a supplied reference. | Independence of the expectation, supplier delivery and exact placement of all quiet intervals |
| [Exercise worksheet](../service-exercises.md#compare-in-the-workspace) | [84 states and 1,932 edges](../../tests/state/reliability/worksheet.blood) cover staff access, time limits, all event names, duplicates and invalid input. A [browser route test](../../tests/workspace/reliability/exercise.blood) checks customer exclusion and read-only comparison. | The origin of the independent plan and the order of events that share a timestamp |

## Verify observed links

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Observer and connection forms](../observed-links.md#inspect-a-connection-in-the-workspace) | [Observer settings](../../tests/state/service_workspace/observer_settings.blood) covers 48 states and 672 transitions. [Connection review](../../tests/state/service_workspace/connections.blood) covers 40 states and 480 transitions. Both check form authority, identity and version binding. | Physical wiring and worker availability |
| [Interface groups](../restconf.md#share-one-device-reading) | [92 states and 2,300 edges](../../tests/state/yang_groups.blood) check 23 binding and request choices, both formats and both orders. [Three port test](../../tests/yang/group.blood) counts calls, per-port history and one missing interface. | Devices that present different data under identical approved bindings, or simultaneous reads across sweeps |
| [Connection polling](../observed-links.md#poll-a-known-source) | [Lease scope](../../tests/state/link_evidence/polling.blood) covers 56 states and 896 edges. [RESTCONF binding](../../tests/state/link_evidence/client.blood) covers 48 states and 672 edges. [Worker checks](../../tests/worker/links.blood) exercise retry and an empty report. | Live LLDP age or completeness at the source |
| [Observer access and decisions](../reference/observed-links.md) | [Receipt and worker scope](../../tests/state/link_evidence/ingest.blood) covers 48 states and 672 edges. [Review](../../tests/state/link_evidence/review.blood) covers 56 states and 896 edges across time, revision changes, authorization and restart. | Physical independence or field accuracy |
| [Observed connections](../observed-links.md) | [Input](../../tests/state/links/advertisement.blood) covers 72 states and 1,440 transitions. Reject invalid identifiers or timing. Preserve withdrawals with a zero lifetime. [Pairing](../../tests/state/links/compare.blood) covers 88 states and 1,232 transitions. Corroboration requires matching reports in opposite directions before either the observer’s freshness limit or the advertisement’s lifetime expires. | Physical reachability, supplier independence or customer impact |
| [Service evidence](../../tests/state/service_map/signals.blood) | 72 states and 864 edges cover nine measurement conditions, both signal values, two impacts and direct or indirect service monitoring. [Equipment placement](../../tests/state/service_map/placement.blood) checks 40 states and 400 edges across four installation states, five actions and a direct sensor or none. The [dependency proofs](../topology.md#bounds-and-verification) check quorum, cause, shared paths and strict recovery. | Live sources, physical route diversity, entitlements and customer sign-off |
