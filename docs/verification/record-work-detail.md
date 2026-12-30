# Check one ticket in the record store

A requester who knows an incident number must still see only their own public work. Staff need the same ticket and running service clock whether they use its ID or display key. This private qualification compares [`GetWorkItem`](../reference/workspace.md#getworkitem) with a local v25 source.

## Follow one read

The [record transaction](../../adapters/database/postgres/transactions.blood) checks the company, current authority, requested consistency and time zones before loading the detail. The [reader](../../adapters/database/postgres/work_detail.blood) tries the item ID first. On a miss, it looks up one tenant-scoped [display selection](../../adapters/database/postgres/membership.blood). A missing selection normally means no match. Reject a declared count other than one, a mismatched ticket or a conflict with the supporting ticket already loaded for an access check.

[Visibility](../../kernel/access.blood) applies before any clock lookup. The [handler](../../domains/work.blood) returns the same missing-item error for hidden and absent work. When a visible nonterminal item has timers, the reader follows its assigned policy and optional calendar. A timer that survived removal of the assignment continues on the default clock. The existing [service clock](../../domains/sla.blood) projects the read without saving new milestones.

## Run the offline checks

```sh
blood test tests/postgres/work_detail.blood tests/postgres/work_calendar.blood tests/state/record_work_detail.blood --engine native
```

The [native tests](../../tests/postgres/work_detail.blood) exercise bad membership counts and identities, a previously loaded ticket, malformed and missing references, a future minimum sequence and a fresh retry. The [model](../../tests/state/record_work_detail.blood) requires an exhaustive `Proved` result over 120 states and 840 generated edges. It combines six tickets, five readers, two reference forms and two instants. At each state compare the complete reply or error with the full partition. Check the number of loaded rows, the saved ticket and the absence of new journal entries and receipts.

| Ticket | Expected result for staff two hours after Monday 08:00 UTC |
| --- | --- |
| `INC-1` | A detached timer accrues 7,200 seconds. |
| `INC-2` | Office coverage ends at 09:00, so 3,600 seconds accrue. |
| `INC-3` | A policy pauses the timer while the incident is open. |
| `INC-4` | A resolved incident stays at its saved time. |
| `INC-5` | A tenant-internal incident has no timer. |
| `INC-6` | An MSP-internal incident uses the same office calendar as `INC-2`. |

The reporter sees the first four tickets. Another requester sees none. A client also sees `INC-5`. The operator sees all six. An auditor cannot call the command.

The [office calendar test](../../tests/postgres/work_calendar.blood) repeats the model's `INC-2` timing case in a separate v25 store with just one ticket. It checks that the selected rows are exactly the saved ticket, policy and calendar. Removing either clock record from the offline copy must give a missing-record error. The stored timer stays at zero after the read.

## Compare the private database

The fresh [Linux database exercise](postgres-runner.md#exercise-the-private-database) compares a public ticket and a hidden ticket within the [staged service transfer](record-services.md). A separate transaction stages the single timed ticket. Closing each session rolls back its transfer before the main fixture starts.

The timed ticket opens on Monday, 2 November 2026 at 08:00 UTC. Its three-hour resolution target counts only weekdays from 08:00 to 09:00 UTC. At 10:00 Monday an operator should see 3,600 active seconds and a projected breach at 09:00 Wednesday. The PostgreSQL replies by ID and display key must each match the complete v25 reply.

The database role cannot revise imported tickets or calendars. In the same transaction the test inserts copies of the ticket and policy under new IDs, preserving the saved timer. The copied policy refers to a missing calendar. Reading the copied ticket by ID must return 404. Insert the missing calendar with no weekly limits and repeat the read. Expect 7,200 active seconds and a breach at 11:00 Monday. The encrypted record digest must stay unchanged across each read. These provisional rows test dependency loading only and are never committed.

On the committed alarm fixture, fresh connections compare ID and display reads, an assigned provider operator, a ticket-backed support lease, a requester, a foreign tenant, missing input, an invalid zone and a mismatched epoch.

The finite model supplies rows from a complete partition and excludes SQL execution. The PostgreSQL clock check covers one UTC schedule in an uncommitted transaction. Neither check establishes concurrent behavior, recovery of the timed ticket, ticket writes, list queries, deployment readiness or throughput.
