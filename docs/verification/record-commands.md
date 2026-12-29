# Check the record transaction boundary

The [PostgreSQL comparison](../adr/0006-record-storage.md) has a narrow entry point. Run the offline controls from the checkout root with the [pinned toolchain](../toolchain.md).

```sh
blood test tests/postgres/records.blood tests/state/record_commands.blood --engine native
```

| Commands | What to verify |
| --- | --- |
| `ListAlarms`, `GetAlarm` | Read an [ordered page](alarm-index.md) or a single row. |
| `GetWorkItem`, `GetAsset`, `GetNode` | Check [ticket visibility](record-work-detail.md), [site grants](record-asset-detail.md) and [current topology](record-node-detail.md) on selected records. |
| `ListAssets` | Supply `site_id` and an optional `page`. Check the [inventory order and visible count](record-asset-page.md) for staff and site viewers. Other asset filters and company-wide listings remain outside the comparison. |
| `ListNodeAssertions` | Return [observations for one subject](record-assertion-history.md), including withdrawals of outgoing relationships. |
| `IngestAssertions` | Check the [source, aliases and batch](record-assertion-writes.md). Save [both assertion selections](record-fact-counts.md) with the journal, row order and any receipt. |
| `AppendTimelineEntry` | Verify the [ticket, audience and tokenized note](record-note.md) before committing a new row. Replay the original entry only after checking current visibility. |
| `AcknowledgeAlarm` | Lock the checkpoint, save effects together and replay only under current authority. |
| `ClaimDelivery`, `CompleteDelivery` | Lock the checkpoint and verify [worker scope and lease ownership](record-deliveries.md). A claim writes even though it has no saved reply. |

A [published detail](../../application/details.blood) uses the matching list command and a separate typed selector. A selector can load one alarm with `ListAlarms`, one published kind of work with `ListWorkItems` or one [service or resource](record-inventory-detail.md) with `ListNodes`. Check current access and the requested work kind or layer. The result is the individual record. `ListWorkItems` and `ListNodes` without selectors remain outside the exercise.

The [entry point](../../adapters/database/postgres/transactions.blood) rejects other commands or mismatched selectors before connecting. It resolves the company again before using an existing transaction. A valid route still requires current authorization within the transaction. The [live comparison](postgres-runner.md#exercise-the-private-database) exercises these reads and writes with a disposable database.

The [route model](../../tests/state/record_commands.blood) crosses every operation with four inputs. Omit the tenant, specify the principal’s company, name a different company or supply conflicting company fields. From each case try every input again. Require an exhaustive `Proved` result with four states and 16 transitions per operation, currently 1,920 states and 7,680 transitions. At every state try the command alone and with each of the eleven published collections. Only the twelve commands in the table may pass without a detail selector. The `ListAssets` cases include a site. The native tests also reject a missing site and unsupported filters. The seven supported detail collections must pair with their read-only command. All accepted calls must use the principal’s company and preserve the input.

The model uses an operator for ordinary commands and a worker for the two delivery commands. It excludes login, provider assignments, SQL, domain decisions and recovery. The [native controls](../../tests/postgres/records.blood) also check that an operator cannot use the worker path.
