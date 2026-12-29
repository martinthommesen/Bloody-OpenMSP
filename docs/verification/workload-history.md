# Prepare and check ticket history

Use the [ticket generator](../../adapters/qualification/history.blood) and [history runner](../../adapters/qualification/ticket_run.blood) with the [workload schedule](workloads.md) in an isolated synthetic installation. The runner prepares records through the [command boundary](../../adapters/database/transactions.blood). The caller controls the fixture clock, dispatches scheduled calls and retains the evidence.

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

```sh
blood test tests/qualification/history.blood tests/state/qualification/history.blood --engine native
blood test tests/qualification/ticket_run.blood tests/state/qualification/ticket_run.blood --engine native
```

## Build one customer's history

Use the same UTC start in whole Unix seconds and the same initial data for both placements. Create the company before its oldest incident. Keep these fixtures free of default SLA policies and automatic routing. Run the historical commands in order with a controlled test clock. Do not backdate a live system.

| Tier | Prior tickets per customer | Most recent seven days | All active | Closed |
| --- | ---: | ---: | ---: | ---: |
| Small | 300 | 12 | 60 | 240 |
| Medium | 1,000 | 40 | 200 | 800 |
| Reference | 3,000 | 120 | 600 | 2,400 |
| Stress | 5,000 | 200 | 1,000 | 4,000 |

1. Start with `workload_plan(.Small,.Distributed,1,42)?` and a start such as `1800000000`. Set the simulated clock to 90 days before the start. Initialize a disposable encrypted store and [install each company and shift](workload-authority.md). In the `openmsp` namespace create one `ticket_run(plan,customer,start)?` per customer.
2. Compare the `at` values from `pending_ticket_step(plan,run)?`. For a company with the earliest pending command call `seed_ticket_step(path,secret,plan,mut run)?`. This advances the clock to the assigned second and executes one write. Companies can share that second. The runner refuses to move backwards. A completed company has no pending step and returns `false` from the seed call.
3. Each ticket takes five writes. Creation supplies the ID for the acknowledgement, company note, provider update and public follow-up. Closed tickets go through resolution. Active tickets finish in `WAITING_VENDOR`. After the last write, the runner rereads the ticket and its [timeline](../work.md#read-activity). It binds the ID and revision only when all four distinct entries match the expected authors, times, text, audiences and transitions. The company note matters because it leaves the ticket revision unchanged.
4. Stop on errors. Each command commits separately. An uncertain reply can be retried at the same second with the same run, actor, input and key. A failed final check leaves the rank unbound even if its writes committed. Investigate the discrepancy and discard an incomplete fixture before measuring it.
5. Advance to the workload start when every company is ready. Keep setup and verification reads outside measured demand. Bindings accumulate oldest first. Rank zero is newest. At Reference, ranks 0–119 occupy the last seven days. The other 480 active tickets and 2,400 closed tickets span the preceding 83 days. The schedule selects recent ranks for 48 of every 60 ticket detail reads.

## Dispatch a scheduled offer

Pass the original offer from `workload_slot(plan,.Interactive,index)` to `ticket_intent(plan,slot,run)?`. Retain this intent across attempts. Dispatch `intent.call` as its named principal. A company operator and an assigned provider use their own credentials. Naming a customer cannot authorize a provider.

Pass a successful reply to `accept_ticket_reply(path,secret,plan,mut run,intent,reply)?`. Record one outcome per offer, including any retry. Confirmed reads return `Verified(0)` and confirmed mutations return `Verified(1)`.

| Offer | Call and expected outcome |
| --- | --- |
| `GetWorkItem` or `UpdateWorkItem` | Reads must match the retained binding for the rank. Edits cycle priority from 1 through 5, advance exactly one version and preserve other fields except update time. Only a matching fresh detail read advances the binding. |
| `ListWorkItems` | The intent retains one page of up to 25 bindings. The offer rotates among first, middle and last pages of active and closed history, newest first. Reserve the search text `Service history ` for these records. Expect exact rows, order, totals and continuation token even after approvals, swarm incidents, alarm correlation and new requests add work. |
| `CreateWorkItem` | The scheduled requester must see one exact match for the new public incident in a complete search page of up to 25 rows. Longer desk numbers can match the search text and do not count as duplicates. New requests stay outside prior history. |

Compare pages against bindings from the same read snapshot. For writes the runner checks the returned audit sequence against the reply position and requires a fresh read from the same store epoch at or beyond that position. A later revision or truncated requester page needs reconciliation and returns `Unresolved`. Unexpected rows and duplicate submissions return `Incorrect`. Store errors propagate. None of these advances the binding.

## Verification limits

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Ticket outcomes](../../tests/state/qualification/history.blood) | 27 states and 324 transitions pair three Small offers at seed 42 with the original reply and eight altered replies. Each state runs the five setup writes and a recent read, closed read or reviewed edit. Check missing and wrong bindings, unchanged reads, stale and conflicting retries, exact replay, one committed edit and rejection of altered identity, company, version, priority, date, state, audience or title. | Other offers and mutations, concurrent writes, durable restart, actual assignments and performance |
| [History preparation](../../tests/state/qualification/ticket_run.blood) | 26 states and 338 transitions pair active and closed tickets with intact evidence and 12 alterations. Only a complete, ordered timeline and matching final and current rows establish a binding. | Other histories, durable storage and scheduling |
| [Requester submission](../../tests/state/qualification/ticket_run.blood) | 11 states and 121 transitions check a retried Small submission at seed 42. One exact match survives a longer desk number. Missing or duplicate rows, changed evidence, incomplete pages and inconsistent positions cannot establish a single confirmed submission. | Other workloads, concurrent readers, journal authentication and restart |

The [native scenarios](../../tests/qualification/history.blood) check tier boundaries, requester visibility and unassigned provider denial. They stream one Small company's 300 tickets through an in-memory transaction, check 1,200 timeline entries, 1,500 receipts and 2,400 journal entries, then replay a requester submission and compare six queue pages. They do not measure storage cost or deployment capacity.

The [runner scenarios](../../tests/qualification/ticket_run.blood) use a simulated clock, disk and random source with seeds 55 and 56. Two Medium companies interleave their oldest tickets. A separate reduced fixture uses 30 prior tickets, 150 writes and 240 journal entries before adding other work. These checks cover lost replies, changed retries, skipped notes, missed times, mixed queues, later revisions and duplicate requests. The `HistoryAppointments` property samples 48 rank and customer choices across the four tiers with seed 20261229.
