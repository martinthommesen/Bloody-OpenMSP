# Match each measured reply to its offer

Use the [in-process dispatcher](../../adapters/qualification/dispatch.blood) with a private synthetic [workload](workloads.md) and a disposable encrypted store. Two offers can request the same change at the same revision. A matching record alone cannot tell you which offer succeeded.

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

```sh
blood test tests/qualification/dispatch.blood tests/state/qualification/dispatch.blood --engine native
```

## Dispatch one scheduled command

1. [Prepare the fixtures](workloads.md#prepare-and-verify-the-offers). Inside the package's `openmsp` namespace, choose one `origin_ns = std.perf.now_ns()` for the trial. Keep the UTC fixture clock separate from this monotonic origin.
2. Resolve the scheduled `WorkloadCall` from the correct fixture binding. Retain that call and its original `WorkloadSlot`. For an unchanged inventory inspection, [record the inspection](outcomes.md#record-one-trial) without a command.
3. Release each command at or after its due time. Call `dispatch_offer(path,secret,plan,slot,call,origin_ns)?`. It checks the schedule, operation, principal, customer and route before invoking [run_command](../../adapters/database/transactions.blood). A provider directory read still needs the intended company. The unfiltered assigned directory takes no company selector. The command checks current authorization.
4. Use `checked_offer_reply(dispatch,slot,call)?` with the original slot and call before any outcome check. It returns the actual reply or propagates the recorded fault. A mismatch fails with 409. Disqualify a mismatched observation even if a fresh read shows the expected change. Check the returned document against the original fixture and the current state required by that workflow.
5. Retain `dispatch.attempt` for the [trial reducer](outcomes.md#choose-the-final-evidence). Count one outcome per offer. Resolve lost replies with the [command's retry rules](../commands.md#retry-a-command). For an authorized keyed retry, keep the original slot, actor, request and key. Never assign another offer's reply to a missing attempt.

The dispatcher compares the full input, including the retry key and any lease. Object member order is immaterial. List order and number spelling matter. An in-memory fingerprint covers the slot, principal, operation, input, timing and actual result. It detects mixed fixture data inside one process. It supplies no durable receipt or independent proof of a committed change. Keep the retained records private. Export aggregate timings and counts without request bodies, leases or credentials.

## Report an offline delivery

Pass the checked claim reply to [workload_delivery_finish](workload-delivery.md) with the original poll and the simulated receiver's outcome. An idle claim has no report. For an issued lease call `dispatch_worker_report(path,secret,plan,slot,claim,report,origin_ns)?` where `claim` is the timed poll and `report` is its completion call. The dispatcher reconstructs the expected report from that lease and attempt. Use `checked_offer_reply(completion,slot,report)?` before confirming the result.

Keep the poll and its completion under the same offer. Retain both command measurements. The reducer accepts a single terminal reply per offer, so the claimed lease remains intermediate until the report arrives. A 503 report may schedule another attempt. A later lease's 204 response cannot establish success for the first lease. Verify actual delivery and backlog separately.

## Interpret a measurement

The elapsed interval starts with the due-time check immediately before command execution and ends when the call returns. Start and end use integer microseconds since the common origin, rounded down. Validation of the fixture, fingerprinting and outcome checks happen outside that interval. A clock that fails to advance after dispatch invalidates the measurement. Reconcile the command before any retry because the write may have committed.

A successful answer records `Admitted` and `Reply`. A 4xx fault records `Refused` and other command faults record `Failed`. Admission remains `Unknown` on faults because the adapter can fail before or after handler entry. A preflight failure issues no command. Keep that offer in the trial's denominator.

## Verification limits

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Dispatch evidence](../../tests/state/qualification/dispatch.blood) | 45 states and 810 transitions. One Small subscription, alarm and claim at seed 42. Combine an initial 503 report, its exact replay or a refused change to 204 with 15 observations. Only the matching initial reply and replay can supply a successful result. Altered schedule, actor, operation, input, answer, clock or attempt evidence cannot. Retry and refusal leave the stored transaction unchanged. | Other schedules, durable restart, real clock behavior, overlapping workers, external delivery and throughput |

The [native scenarios](../../tests/qualification/dispatch.blood) use the simulated store and real elapsed clock. They isolate concentrated roster offers 188 and 225 at seed 214, reduced 30-ticket offers 26 and 55 at seed 42, and two delivery leases at seed 42. They also check a missing store, shift activation and an approval. The `DistinctWorkerPolls` property samples 48 pairs of identical requests in successive Stress periods at seed 20261229. Retain the replay token on failure. These tests release short sequences ahead of observation and establish no capacity or service-level result.
