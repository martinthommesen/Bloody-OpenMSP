# Read a mixed workload report

Use the [reporter](../../adapters/qualification/report.blood) to account for a fixed prefix of a [scheduled workload](workloads.md). A finished report includes every command and unchanged inspection due in the selected interval, even if no attempt launched. Check the verified outcomes and missed demand before comparing latencies.

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

```sh
blood test tests/qualification/report.blood --engine native
blood test tests/state/qualification/report.blood --engine native
```

## Account for one interval

1. Build a [valid plan](workloads.md#select-the-load). In this package's `openmsp` namespace, call `trial_report(plan,seconds)?` before dispatch. Select whole seconds from the schedule origin. A slot exactly at the end belongs outside the interval. The selection fails if it exceeds the plan, is empty or would require over 20,000 slots in any lane.
2. Read `next_offer(report.cursor)` until it returns `.None`. Keep the original due time and [scheduled authority](workloads.md#execute-with-the-scheduled-authority). Verify the actual response and its durable effects separately. For a worker poll, retain command timings for the claim and any completion. Give that slot a single terminal outcome.
3. Submit `add_offer_result(mut report,slot,attempts,proof)?` in release order. Follow the [attempt and proof rules](outcomes.md#choose-the-final-evidence) even when a result arrives after the selected interval. Use `.Dropped` for unsent work. The reporter advances its own cursor. A gap, duplicate, altered slot or invalid proof leaves the next offer available for correction.
4. Read `finish_trial_report(report)?` after the last slot. An incomplete report fails. Keep plan, source revision, fixture and measurement context alongside the report. Keep identities, leases, grants, inputs, responses and fault details in protected evidence.

Read [company outcomes](workload-customers.md) under `customers` to see which scheduled companies fell behind. Before computing lane totals the reporter checks the schedule again and groups a temporary copy of the rows by company. It releases that copy before collecting rows for the overall summary. Allow for up to 20,000 rows in each of eight lanes, including each row’s attempts.

## Interpret the JSON

- `seconds` is the scheduled interval. It excludes any later drain time. `summary` contains [counts and latency distributions](outcomes.md#interpret-a-summary) for the entire interval. Percentiles use the individual observations pooled across lanes.
- Each key of `lanes` names a scheduled lane, such as `Interactive`. Read its `summary`, or select a single entry under `cohorts` or `operations`, such as `Provider` or `GetAsset`. Names preserve their exact case. Absent lanes and groups have zero scheduled slots. Cohorts and operations describe overlapping groups.
- For every summary, divide `on_time` by `offered` when the denominator is positive. Unchanged inspections appear in `inspected` and `missed_inspections` outside this denominator. The top-level `late_inspections` counts the subset of completed unchanged inspections that missed the hourly cutoff.
- Each distribution reports `n`, `finite` and nearest-rank p50, p95 and p99 in microseconds. A JSON `null` rank means no observations if `n` is zero. With positive `n`, it denotes an unbounded rank because too few offers succeeded. Read `offered_us` alongside `success_us` to see this cost.

## Check the prospective deadlines

Each lane reports `deadlines_us` by operation. The `deadline_origin` is `scheduled` for a budget relative to the original offer and `hour_start` for inventory. Equality counts as on time. Retries keep the original deadline.

| Budget | Operations |
| --- | --- |
| 1 second | Detail reads for assets, nodes, tickets, monitors, tenants and support access |
| 2 seconds | Lists of assets, nodes, tickets and authorized tenants, performance history, ticket creation and edits, team changes and alarm ingestion |
| 3 seconds | Service and impact traversals, swarm children and broadcasts, approval decisions, entitlement usage, statement exports and purchase imports |
| 5 seconds | Worker poll including any immediate completion |
| One sampling period | Monitor frames, 30 seconds for Stress and 60 seconds for the other sizes |
| End of the scheduled hour | Inventory inspections and changed configuration items |

These budgets classify pilot offers. A worker slot measures from the scheduled poll. Measuring queue eligibility, delivery age or downstream acceptance requires separate evidence. A frame result alone cannot establish per-point freshness. A complete report can still show failures, incorrect effects or unresolved work. The report alone cannot establish throughput, isolation or service readiness.

## What the checks establish

The [MixedReport model](../../tests/state/qualification/report.blood) requires a nonempty exhaustive `Proved` result over 21 states and 63 transitions. Small, distributed, one hour, seed 42 yields five reads and one unchanged inspection in the first second. Check all seven prefixes for each of three traces with commands at the deadline, one microsecond late or dropped. Actions advance, refuse or restart. Check release order, rejection without advancement, recovery, incomplete reports, deadline counts and unbounded offered ranks.

The [native cases](../../tests/qualification/report.blood) cover all eight lanes, mixed cohorts, lost replies and retries, idle polls, late inspections, exact cutoff and per-lane bounds. A generated check varies the seed, size, lane and release instant. Retain the Blood replay token on failure. The upper bound is 160,000 slots and 480,000 attempts. Final aggregation makes one additional copy of the bounded observations. These synthetic checks exclude live dispatch, clock accuracy, durable reconciliation, concurrent submissions and measured capacity.
