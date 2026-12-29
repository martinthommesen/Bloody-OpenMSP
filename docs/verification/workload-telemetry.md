# Run scheduled monitor commands

Prepare real monitor IDs before starting a [workload schedule](workloads.md). The [telemetry fixture](../../adapters/qualification/telemetry.blood) turns a scheduled monitor or frame into a `WorkloadCall` for the authorized operator or worker. It generates inputs one monitor or one frame at a time. The runner owns the clock, command dispatch, durable fixture bindings and [outcome checks](outcomes.md).

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

```sh
blood test tests/state/qualification/telemetry.blood --engine native
blood test tests/qualification/telemetry.blood
blood test tests/qualification/frame_run.blood --engine native
blood test tests/state/qualification/frame_run.blood --engine native
```

## Prepare one company

Use an isolated synthetic company with the plan's [inventory sites and equipment](inventory-workloads.md#load-and-verify-one-company). Keep identical equipment and monitor policies across the two placements. The default dataset seed is 20261229. Changing the schedule seed changes demand independently.

1. For each zero-based monitor index call `workload_monitor(plan,customer,index)?`. Its `site` names the required [company and site setup](workload-sites.md#prepare-the-selected-company). The first 10 units per site are monitored in Small, Medium and Reference. Stress uses all 20. The equipment's CI URI identifies the monitored resource. A monitor alone establishes no asset ownership or service health.
2. Pass the installed `WorkloadSite` with 20 distinct asset IDs to [`install_workload_monitor(path,secret,plan,customer,index,site)?`](../../adapters/qualification/frame_run.blood). The administrator checks the received asset and current graph node, calls [RegisterMonitor](../reference/performance.md#registermonitor) and checks the live monitor against the receipt. Keep the returned `InstalledMonitor` by company and index. These four commands commit separately. On interruption, repeat the same setup with its original inputs. The fixture reuses the registration key and rejects a changed monitor.
3. Before the trial epoch call `prime_workload_frame(path,secret,plan,bindings,at)?` once per batch of 1 to 128 consecutive bindings in one company. Use Unix seconds at or after registration. The collector submits a baseline frame and the helper returns the verified count of new samples. A duplicate fails this setup check. A verification failure leaves earlier commits in place. Stop and inspect the store before continuing.

## Dispatch a slot

Call `telemetry_offer(plan,slot,bindings,epoch)?` with the original slot from `workload_slot`. Keep the trial epoch fixed. Use the returned `who`, `op` and `input` together. A changed offer, missing binding, incorrect order or repeated ID fails before dispatch.

- For `.Frame(first,count)`, supply exactly the consecutive bindings beginning at `first`. The company collector submits [RecordMonitorFrame](../reference/performance.md#recordmonitorframe). All samples share the Unix second at the start of that collection period. Dispatch at the slot's jittered `due_us` offset. A delayed attempt must keep the original observation time and all original rows.
- For `.Monitor(index)`, supply just that binding. The company operator requests either [GetMonitor](../reference/performance.md#getmonitor) for current settings and signals or [GetPerformanceHistory](../reference/performance.md#getperformancehistory) for up to 120 raw points of the `work` counter under the installed revision. The History lane and interactive history queries share this input.
- Send no idempotency key with a frame or read. Reconcile a lost frame response by retrying the whole retained frame under the original authority. A matching replay has `duplicate` set and contributes zero new samples. Verify the actual retained points and count the confirmed original frame at most once. A mix of fresh and repeated readings must roll back together.

| Tier | Monitors per company | Measures | Period | Full frames + tail per period |
| --- | ---: | ---: | ---: | --- |
| Small | 300 | 4 | 60 s | 2 × 128 + 44 |
| Medium | 1,000 | 4 | 60 s | 7 × 128 + 104 |
| Reference | 3,000 | 4 | 60 s | 23 × 128 + 56 |
| Stress | 10,000 | 6 | 30 s | 78 × 128 + 16 |

Each declared push profile retains up to 120 raw points and 168 hourly [summary segments](../performance-history.md) per measure. Freshness expires at three collection periods. Utilization follows a site trend with variation by equipment. Response time tracks utilization. Stress adds cumulative errors and memory usage.

Priming uses step zero. Scheduled collection starts at step one. In each 120-step cycle, sites numbered 9, 19, 29 and so on lose readiness for steps one and two. With timely contiguous delivery the second low sample raises an alarm and the second healthy sample clears it at step four. Step three omits the response value and step four resets the work counter. Check for an absent observation and a counter discontinuity. A dropped or stale observation can change those transitions.

## Reproduce a delayed frame

Run the [paired scenario](../../tests/qualification/telemetry.blood) from the checkout root. It uses a simulated clock and in-memory commands.

```sh
blood test tests/qualification/telemetry.blood -k "delayed paired frame" --engine native
```

The [pilot](workload-pilot.md) arguments `paired distributed 20 42` schedule telemetry slot 1 for `tenant-007` at 8,647,047 µs. Its five monitors share `observed_at = 1800000000`, the start of the period. The test submits that frame against separate copies of the primed state.

- At age 179 seconds, all 20 samples are accepted. The confirmed write is late because more than 60 seconds have elapsed since the scheduled release.
- At age 180 seconds, a new observation has [expired](../../domains/telemetry/policy.blood). The command returns 409 and leaves the tenant and directory unchanged. The [dispatcher](../../adapters/qualification/dispatch.blood) records a refusal with unknown admission. The pilot counts a rejection and continues.

Use the original observation time when diagnosing a backlog. Replaying an already accepted frame tests duplicate handling. The pilot's aggregate refusal count alone cannot identify the cause of a particular 4xx response.

## Verify a dispatched reply

Record the reply time when `run_command(path,secret,call.who,call.op,call.input)?` returns. Immediately call `confirm_workload_telemetry(path,secret,plan,slot,bindings,epoch,reply)?` with the original inputs. It opens one encrypted snapshot of the directory and company, releases the transaction and checks the operator's current read authority. Use one [outcome](outcomes.md) per slot.

- A matching operator read returns `.Verified(0)`. Detail must include an observation for every signal. History must include at least one point. The helper checks the selected monitor, store epoch and sequence, then compares the entire reply with the same command on the snapshot.
- A monitor can become stale between dispatch and readback without a write. For example, Small signals expire at 180 seconds. A detail read at 179 seconds can still show a healthy monitor. If every measure expires together after the scheduled start and the entire reply matches the last second before expiry, a later check returns `.Unresolved`. The reply carries no server read time. A partial change to health or signals remains `.Incorrect`. History keeps the recorded statuses.
- A new frame returns `.Verified(1)` for one business change. Check sample throughput separately. Each series must end with the offered observation time, value and collection epoch under the installed profile. The helper verifies monitor, sample and alert counts and the current audit seal. A matching duplicate with zero new counts returns `.Verified(0)` even after newer observations arrive, provided the original points remain in history. It earns no new write credit. A lost original reply needs separate evidence to count that original effect.
- Incorrect evidence returns `.Incorrect`. A later company write before readback returns `.Unresolved`. Storage and authorization failures propagate. Record them without awarding success.

Keep setup outside the timed offers. Measure verification separately from dispatch and retain its effect on subsequent launch lag. Each check reads both active partitions. A full Stress frame restores up to 768 histories of up to 120 points each. Synchronous verification may limit the dispatched rate. Report that constraint alongside the offered rate and confirmed outcomes.

## What the checks establish

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Monitor offer](../../tests/state/qualification/telemetry.blood) | Small distributed, one hour, seed 42. Each of two monitor targets has eight cases before and after an in-memory partition round trip. Require exhaustive `Proved` across 32 states and 320 transitions. Six cases check exact replay and rejection of changed values, stale revisions, other workers, other companies and misplaced bindings. Two check new observations. Accept at 179 seconds. Refuse at 180 without writes, then accept the next period's observation. An exact replay after expiry preserves the history and journal. | Full frames, pilot timing and dispatch, other placements and seeds, persistent restart, concurrent delivery, throughput and retention over time |
| [Frame readback](../../tests/state/qualification/frame_run.blood) | Small distributed, one hour, seed 214. Two monitors with four measures each. Select any of 18 cases from every state for 324 transitions. Only an exact fresh frame receives write credit. Verification leaves the partition unchanged across replay, repeated bindings, bad counts, missing readings, an altered value, a different reader, seal or epoch and a later write. | Encrypted storage, read projections, concurrency, clock changes, other profiles and eviction |
| [Monitor readback](../../tests/state/qualification/frame_run.blood) | Small distributed, one hour, seed 214. Four timing cases at 179 and 180 seconds cross nine binding, request and reply variants for 36 states and 1,296 transitions. Exact current detail receives credit. Only an exact pre-expiry reply from a slot due before expiry can become unresolved at the same position. Checks preserve the clock and partition. | Concurrent writes, differing expiry times, other profiles, clock reversal and encrypted storage |

The [behavior tests](../../tests/qualification/telemetry.blood) exercise real in-memory commands for a 128-monitor Small frame and a 16-monitor Stress tail, setup replay, mixed replay rollback, caller isolation, alarm recovery, point reads and summaries. They check 127, 128 and 129 bindings and generated placements across tiers. The tests use synthetic clocks and selected monitors. They do not load a full deployment or measure capacity.

The [encrypted-store checks](../../tests/qualification/frame_run.blood) install selected sites in disposable stores. Small seed 214 checks interactive slot 12 and history slot 0 on monitor 241. Stress seed 42 checks four successive 16-monitor tails starting at telemetry slot 78,999, including duplicate delivery, alarm changes and the missing response value. Both use one-hour plans and simulated clocks.
