# Count correct workload outcomes

Use the [trial reducer](../../adapters/qualification/outcomes.blood) to reconcile a small window of [scheduled demand](workloads.md). One correct outcome can require multiple attempts. Count it once, with latency measured from its scheduled instant. Keep every missed offer in the denominator.

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

```sh
blood test tests/state/qualification/outcomes.blood --engine native
blood test tests/qualification/outcomes.blood
```

## Record one trial

1. From this package's `openmsp` namespace, call `workload_window(plan,.Interactive,0,400)?` for the first block. Supply a [valid plan](workloads.md#select-the-load), one lane, a zero-based starting index and 1 to 20,000 consecutive slots within the lane. For a placement comparison keep the seed, tier, hours, lane, indices, budgets and fixture fixed. Use a fresh window per run.
2. Dispatch using the [scheduled authority](workloads.md#execute-with-the-scheduled-authority) and [retry rules](../commands.md#retry-a-command). Use the same monotonic origin and integer microseconds for the schedule and all observations. Set a positive `budget_us` before dispatch. The absolute deadline must fit in `u64`.
3. Collect independent evidence of the result. Retain the actor, request, binding, receipt and expected state in protected fixture data. Keep them out of metric labels. Assemble reports in schedule order after observation, even when completions arrive out of order.
4. Call `record_trial(mut run,slot,budget_us,attempts,proof)?` once per index. A changed slot, gap, duplicate or inconsistent report fails before the cursor advances. A dropped slot still needs a report.
5. Call `trial_summary(run)?` on the completed window. Use `trial_summary(run,.Some(.Quiet))?` for one cohort or `trial_summary(run,.None,.Some(.GetAsset))?` for one command. Supplying both filters selects their intersection. Incomplete windows and empty selections fail.

A `TrialAttempt` records `start_us`, `end_us`, `admission` and `result`. Start at or after the scheduled instant. Each end must be at or after its start. Allow up to two further attempts, including authorized recovery reads. Start each at or after the prior end and by the original deadline. A first launch or final completion can be late. Record explicit admission as `.Admitted`, `.NotAdmitted` or `.Unknown`.

Use `.Reply` for a terminal response available for verification, `.Refused` for a refusal and `.Failed` for a definitive error reply. A local `.SetupFailed` requires known nondispatch. A `.Timeout`, `.LostReply` or accepted but unfinished `.Pending` leaves the outcome uncertain. A later refusal alone cannot resolve that uncertainty.

## Choose the final evidence

| `TrialProof` | What the runner established | How the reducer counts it |
| --- | --- | --- |
| `.Verified(0)` on a read | The last reply has the authorized result for the right snapshot and no business changes. | One successful command |
| `.Verified(1)` on a write | A usable reply or authorized recovery confirms one intended change across **all** attempts. Check ownership, revision, evidence and required effects. | One successful command and one confirmed write (`once`) |
| `.Verified(0)` on a write | The command made no change, such as an idle poll. | A miss in `failed` and `no_change` |
| `.Incorrect`, a changed read or multiple business changes for one intent | The result, scope or effects were wrong. | A miss in `failed` and `incorrect`. Disqualify the run. |
| `.Rejected` or `.Failed` | A confirmed refusal, definitive error or setup failure with no earlier unresolved attempt. | A miss in `failed`. A refusal also increments `rejected`. |
| `.Unresolved` | An uncertain attempt remains unresolved or the final reply lacks verification. | A miss in `unresolved` |
| `.Dropped` | No attempt launched. | A miss in `dropped` for a command or `missed_inspections` for unchanged inventory |
| `.Inspected(at_us)` | An unchanged inventory slot was inspected at or after its scheduled time, with no command attempts. | One `inspected` slot outside command totals |

Count the logical change promised by the command. A replay that confirms the original edit adds no second effect. The receipt, journal entry and required secondary rows belong to that one edit. The reducer checks the report's consistency. The caller verifies the actual business outcome, including durable state and downstream acceptance when promised. Keep deliberate negative probes separate from positive offers.

## Interpret a summary

- `slots = inspected + missed_inspections + offered`. Command totals satisfy `offered = on_time + late + failed + unresolved + dropped` and `successful = on_time + late`. Report the deadline fraction as `on_time / offered` when the denominator is positive. Equality with the deadline counts as on time.
- `launched` counts intents with an attempt, including setup failures. `admitted` requires at least one explicit admission. `unknown_admission` requires an unknown attempt and no confirmed admission. `answered` counts intents ending in a usable reply, refusal or error reply. Each counts at most once per intent.
- `attempts = launched + retries`. Attempt counters retain admissions, unknowns, refusals, errors, setup failures, timeouts, lost replies and pending responses even after recovery.
- `lag_us` measures first start minus scheduled time for launched commands. `attempt_us` measures individual attempt durations. `success_us` measures final verified reply time minus scheduled time, including launch lag and retries. `offered_us` uses the same successful observations and places all misses at positive infinity.
- Each distribution reports `n`, `finite` and nearest-rank p50, p95 and p99. Sort finite durations in ascending order and take one-based rank `(n * percent + 99) / 100` with integer division. A missing percentile means no observations when `n == 0`, or an infinite upper tail when `n > 0`. With 95 successes and five drops, offered p95 is the slowest success and p99 is infinite.

The window retains at most 20,000 rows and 60,000 attempts. Summaries sort bounded duration vectors. Compare like windows separately. Do not average percentiles across windows or infer throughput from offered demand.

## What the checks establish

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Trial prefix](../../tests/state/qualification/outcomes.blood) | Reference distributed, one hour, seed 42. Interactive indices 5 and 6 are a read and a write. Submit one of nine outcomes or restart. The 91 prefixes and 910 transitions check ordered acceptance, incomplete summaries, duplicate rejection, recovery, drop and failure counts, single write credit and finite ranks. | Other slots, inspection handling, real clocks, independent verification, capacity, transport, persistence and concurrency |

The [behavior tests](../../tests/qualification/outcomes.blood) execute a scheduled `SetTeamMember` edit and exact replay in an in-memory transaction, check the saved revision and membership, then account for a simulated lost response. They also exercise malformed reports, integer limits, cohort totals, inspection slots and generated deadlines. Times are synthetic. No load test or durable recovery is implied.
