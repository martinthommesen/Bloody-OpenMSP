# Reserve workers for a mixed trial

Use the [admission policy](../../adapters/qualification/admission.blood) to decide which scheduled intents may occupy the trial's workers. Keep one coordinator in charge of each trial. It can grant several workers before receiving a completion. Serialize access to its state and keep the original offer and evidence with each task.

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

```sh
blood test tests/qualification/admission.blood --engine native
blood test tests/state/qualification/admission.blood --engine native
```

## Choose the worker count

Pass a fresh [mixed report](workload-report.md) and the number of available intent workers to `workload_admission(report,workers)?`. Use the same worker count for both [placements](workloads.md#compare-placement). Multiple companies need 4 to 128 workers. One company can use 2 to 128.

The initial policy gives each protected interactive class at least one worker. Each gets one eighth of the pool rounded down, with a minimum of one. Background work gets a quarter rounded down, also with a minimum of one. The remaining workers serve ordinary and hot interactive requests together. A single company in a multi-company trial can use at most one eighth of the pool rounded down, with a minimum of one, across all classes combined.

| Workers | Ordinary and hot | Quiet | Provider | Background | Maximum per company |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 4 | 1 | 1 | 1 | 1 | 1 |
| 8 | 4 | 1 | 1 | 2 | 1 |
| 32 | 16 | 4 | 4 | 8 | 4 |
| 128 | 64 | 16 | 16 | 32 | 16 |

These multi-company limits leave capacity for independent work when three companies concentrate demand. An idle reserve stays available to its class. Every intent counts against the company on the scheduled slot, including the fixture company for a directory read. A company at its limit must defer its own provider and background work too. With one company, the company cap and quiet reserve are unnecessary. At two workers, provider and ordinary requests share one interactive worker and the other serves background work.

## Handle pressure without losing an offer

1. Copy `report.cursor` for release. Use [schedule order](workloads.md#replay-an-offer) and stop at `report.seconds * 1000000` microseconds, exclusive. Keep the report's own cursor for publishing confirmed outcomes in release order.
2. At or after the due time, call `admit_offer(mut gate,slot,now_us)?` using elapsed microseconds from the same monotonic origin. Keep a bounded record of each deferred slot and continue considering other due work. Give waiting companies a turn when workers finish.
3. On `.Launch`, [dispatch](workload-dispatch.md) the original request once. Keep the worker for the entire intent, including retries, worker completions and verification. A launch alone establishes neither authorization nor application admission. Use the actual attempt evidence.
4. On `.Backpressure(reason)`, retain the original due time and retry the admission decision after progress. `.Company` indicates the shared company limit, `.Capacity` a full pool and `.Class` a full allocation for this class. No attempt has launched. On `.Active` or `.Settled`, the intent already holds a worker or has a terminal record. Never launch it again.
5. After the task stops, call `complete_offer(mut gate,slot)?`. Use `complete_offer(mut gate,slot,.Dropped)?` only for work that will never launch. The first close returns true, an exact replay returns false and a different disposition fails. A stale completion cannot release a replacement worker. Preserve uncertain outcomes for [reconciliation](outcomes.md#choose-the-final-evidence).
6. Account for every slot once with `add_offer_result`, including missed inspections and dropped commands. A worker release carries no success credit. Only the independently verified proof establishes what happened.

## What the checks establish

The [ProtectedCapacity model](../../tests/state/qualification/admission.blood) requires an exhaustive `Proved` result for 960 states and 14,400 transitions. Medium, concentrated, seed 42, the first second and four workers supply five offers. Two hot companies compete for one foreground worker. Three other companies supply quiet, provider and inventory offers. For each intent try admission, completion and permanent omission from every reachable combination of waiting, running, finished and dropped states. Check class protection, recovery after a release, exact active membership, refusal without mutation and idempotent close.

The [native scenarios](../../tests/qualification/admission.blood) also exercise eight workers, shared company limits, changed slots, early launches, the two-worker case, report accounting and generated demand. Retain the Blood replay token on failure. The coordinator retains at most 128 active slots and one terminal marker per selected slot, up to 20,000 in each of eight lanes. It inspects only the bounded active set and lane headers when making a decision.

These checks cover a pure policy. They exclude task scheduling, queue discipline, crash recovery, storage contention, wall-clock progress, throughput and latency guarantees. Measure stalls, backlog, missed offers and per-class deadlines with the actual runner. The [listener's admission rules](../transport.md#recover-from-capacity-limits) apply independently.
