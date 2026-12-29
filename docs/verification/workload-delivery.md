# Exercise scheduled alarm delivery offline

Use the [delivery fixture](../../adapters/qualification/delivery.blood) to follow an alarm from an [integration offer](workloads.md#keep-background-work-fixed) to a durable queue and an offline response. The fixture uses real commands in a disposable synthetic store. It supplies the receiver's response locally and opens no network connection. Keep external workers away from this store.

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

```sh
blood test tests/state/qualification/delivery.blood --engine native
blood test tests/qualification/delivery.blood
```

## Bind the destination

Start each placement with a fresh store. In this package's `openmsp` namespace, prepare the company with `install_workload_company(path,secret,plan,customer,start)?` using UTC seconds. Call `install_workload_delivery(path,secret,plan,customer)?` once and retain the returned route for that customer.

The company administrator [registers a subscription](../reference/delivery.md#registerhubsubscription) for fresh TMF642 alarm events containing the customer's synthetic alarm prefix. The destination is `https://offline.invalid/tenant-000` for customer zero. Each worker pins its own subscription ID, revision 1, URL and empty secret reference. Setup replays its original key and [checks the current route](../reference/delivery.md#gethubsubscription). Stop if it has changed or retired.

## Run the two lanes

Keep each offer's scheduled time. Resolve `workload_delivery_call(plan,slot,route)?` and pass its principal, operation and input to [run_command](../../adapters/database/transactions.blood). Both lanes use the company's worker. Check each successful reply with `workload_delivery_outcome(call,reply)?`.

| Offer or step | Evidence and next action |
| --- | --- |
| [IngestAlarm](../reference/incidents.md#ingestalarm) every minute | `Enqueued(alarm_id)` identifies a new alarm. The customer and integration index determine the retry key and condition. Compare the queue with the unique alarm offers before crediting an enqueue. |
| [ClaimDelivery](../reference/delivery.md#claimdelivery) every five seconds | `Idle` requires no report. `Claimed(delivery_id,attempt)` identifies a lease. An unavailable destination, expired work, cancellation, wrong actor or foreign alarm fails the check. |
| [CompleteDelivery](../reference/delivery.md#completedelivery) after a claim | Use `workload_delivery_finish(call,reply,success)?` with the original claim call and reply. It returns `.None` for idle. Run the returned command for a claim. Success supplies 204 and requires `Delivered`. Failure supplies 503 and requires `Retry` or, on attempt five, `DeadLetter`. |

Retain the same actor, key and body for an uncertain ingestion or completion. A changed report for the same attempt conflicts. Claims have no retry key. A later eligible poll can acquire a new lease and attempt. Count each delivery ID at most once. An idle poll, lease, scheduled retry or exhausted delivery earns no delivery credit. Keep leases, event bodies, store secrets and raw replies out of reports.

Between batches call `workload_delivery_backlog(path,secret,plan,route)?`. It checks the current destination and [lists deliveries](../reference/delivery.md#listwebhookdeliveries) in up to three pages of 500 rows per company. A 24-hour schedule permits 1,440 events per customer. Compare the sum of pending, sending, delivered and dead-letter counts with unique enqueues. Retry the review if the journal position changes between pages. Totals alone cannot establish which offer reached the receiver.

## What the checks establish

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Offline delivery](../../tests/state/qualification/delivery.blood) | One Small customer, seed 42, one new alarm, one pinned subscription and five eligible attempts. The 11 states and 21 transitions include acceptance on any attempt, refusal through exhaustion, stale pins and terminal polls. Each transition uses real command handlers. Check the reported outcome, attempt and retry time, preserved state on replay and idle, and refusal to complete an unavailable claim. | Disk persistence, other seeds and subscriptions, lease expiry, overlapping workers, network dispatch, capacity and timing under load |

The [behavior tests](../../tests/qualification/delivery.blood) reopen a simulated store across commands, exercise a failed attempt followed by recovery, compare stored state after conflicting retries, check backlog and retirement, and reject a changed URL or foreign event. A generated check compares paired placement requests. Retain the Blood replay token for any failing sample.
