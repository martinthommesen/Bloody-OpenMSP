# Confirm a scheduled alarm or delivery

Use [worker confirmation](../../adapters/qualification/worker_result.blood) after dispatching an [offline alarm or delivery offer](workload-delivery.md). A positive count requires the reply for that exact attempt and matching current storage. A claim alone earns no delivery credit.

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

```sh
blood test tests/qualification/offer.blood --engine native
blood test tests/state/qualification/delivery.blood --engine native
blood test tests/qualification/worker_result.blood --engine native
blood test tests/state/qualification/worker_result.blood --engine native
```

## Keep the offer and response together

1. Resolve the original `WorkloadCall` with `workload_delivery_call(plan,slot,route)?`. Keep the result of `dispatch_offer` and extract the response with `checked_offer_reply(dispatch,slot,call)?`. Preserve a refused attempt as a refusal. Never attach another attempt's successful reply to it.
2. Call `confirm_workload_worker(path,secret,plan,slot,route,call,reply)?` with the command and checked reply. For an ingestion this is the final check. For a poll continue only on `Verified(0)`. A mismatched claim can leave a real lease in storage. Withhold the report and inspect the backlog.
3. Use `workload_delivery_finish(call,reply,success)?` on the confirmed poll. An idle reply yields no report. For a lease, dispatch the returned completion immediately with `dispatch_worker_report(path,secret,plan,slot,dispatch,report,origin_ns)?`. Keep the claim's slot and monotonic origin. Check the returned dispatch against that slot and report.
4. Confirm the **completion** call and reply with `confirm_workload_worker`. Completion supersedes the claim's journal position and removes the lease. The checked dispatch establishes which lease and attempt produced the response. Charge each comparison read separately from the measured attempts.

| Confirmed result | Evidence | Trial proof |
| --- | --- | --- |
| Fresh alarm | Exact saved alarm, matching incident and one new pending delivery with zero attempts | `Verified(1)` for ingestion |
| Idle | No eligible work on the pinned route | `Verified(0)` |
| Claim inspected before completion | Exact current ID, attempt, event, worker and live lease | `Verified(0)` |
| Offline 503 | Current report key matches the stored ID and attempt. The delivery awaits retry or reached the fifth failure. | `Verified(0)` |
| Offline 204 | Current report key matches the stored ID and attempt. Both reply and delivery record success. | `Verified(1)` for delivery |

Preserve both command timings for a non-idle poll and submit one terminal result for its slot. Record exact retries under the same offer. Count a successful delivery only once per ID. Check the [backlog totals](workload-delivery.md#run-the-two-lanes) against independently recorded enqueues and completions. An unavailable comparison or an authorization failure gives no credit. Keep credentials, leases, event bodies and raw responses out of reports.

## What the checks establish

The observer reads one current company snapshot with its directory, checks administrator and worker authority and verifies the active hub pin. Every scheduled alarm must match exactly one queued event by identity and content. Event IDs, delivery IDs and source sequences must be unique on the route. Monitor alarms outside the scheduled prefix do not enter the comparison. The observer visits current alarm and delivery rows and retains at most 60 scheduled alarms per hour per company, up to 1,440. This comparison has a cost even for empty polls.

The [alarm check](../../adapters/qualification/delivery.blood) reconstructs the expected alarm from the tenant and integration index. Both external ID and fingerprint must use the canonical decimal index. The alarm must concern that tenant's sensor, report `MAJOR` severity and `Sensor offline`, and carry no extra connector, alarm type or probable cause. The first revision must be raised and unsuppressed.

At the matching journal position, the observer looks up every scheduled alarm's `work_item_id` in the same company. The ticket must have that exact ID and tenant, kind `TROUBLE_TICKET` and a primary resource that resolves to the alarm's sensor. [Correlation](../../domains/alarms.blood) can reuse a customer's existing ticket, including one with a resource alias. Several alarms can share it. A missing or mismatched ticket yields `Incorrect` even on an idle poll or when a different alarm is being confirmed.

The reply must match the store epoch and position. Writes must also match the journal head. When present, the active journal identifies the last changed delivery for a claim or completion. A newer snapshot, newly eligible work after an idle poll or an expired claim yields `Unresolved`. Mismatched evidence yields `Incorrect`. The observer does not restore archived journal segments or recover lost replies.

The [WorkerEvidence model](../../tests/state/qualification/worker_result.blood) requires a nonempty exhaustive `Proved` result for 78 states and 1,482 transitions. Small, seed 42, one tenant and one event supply six phases from enqueue through lease, deferred delivery, recovery, exhaustion and idle. Each phase has 13 observations. Eight cover correct evidence, omission, duplication, a foreign event, an altered attempt, another epoch, later activity and an unauthorized reader. Five remove the linked ticket or change its tenant, ID, kind or primary resource. Actions select a phase or change one observation. Each check preserves company and directory data.

The [ScheduledAlarm model](../../tests/state/qualification/delivery.blood) requires an exhaustive `Proved` result for 13 states and 169 transitions. Each action selects one fresh Small fixture with seed 42, a single subscription, integration slot 0 and worker slot 12. It commits the original alarm or varies the problem, type, cause, connector, source, severity, resource, external ID, fingerprint, index spelling or maintenance status. A missing problem is a separate case. Only the original earns enqueue credit and produces a completion command. The model compares actual replies and event content. It covers one variation at a time and cannot establish who submitted an identical event from its payload alone.

The [pilot scenarios](../../tests/qualification/offer.blood) dispatch a swarm read, alarm, claim, completion and idle poll against a simulated store. They check the saved backlog, exported attempt counts and per-command timings. A changed membership earns no read credit. A substituted problem causes a conflicting retry and leaves one sending delivery without a completion. The scenarios release the selected slots before dispatch and establish no throughput or latency bound.

The [native scenarios](../../tests/qualification/worker_result.blood) reopen simulated stores. One rejects a refused first report paired with the next attempt's success and checks an exact replay, two alarms sharing a ticket, a changed lease and expiry. Another keeps a newer alarm intact while removing or retargeting the first alarm's ticket. Confirmation leaves the store unchanged and succeeds again when the original ticket is restored. These checks exclude concurrent dispatch, transport, external delivery, full-scale throughput and independent reconstruction of the original request from a released lease.
