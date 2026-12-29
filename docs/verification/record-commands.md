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

The private [`run_record_command` entry point](../../adapters/database/postgres/transactions.blood) uses a serializable transaction for each admitted command, including reads. The separate [read cycle](record-read-cycles.md) explicitly requests a read-only transaction. The [live comparison](postgres-runner.md#exercise-the-private-database) exercises the commands with a disposable database.

## Handle a failed command

Before connecting, `run_record_command` returns 400 for an unsupported command or a mismatched detail selector. A principal restricted to one company gets 403 when selecting another company. Inside the transaction the adapter resolves the company again. Missing or invalid [transfer completion evidence](record-completion.md) returns 409 before company selection. Commands that pass this check still require current access. Domain faults keep their status, code and message.

The adapter reports three [database client failures](../../adapters/database/postgres/client/protocol.blood) with status 503.

| Code | What to do |
| --- | --- |
| `store_busy` | The database confirmed a conflict. Retry the same command with the same input and key, if any. The retry requires current authorization. |
| `store_unavailable` | The client could not complete the operation. Investigate the store failure before retrying. |
| `commit_unknown` | The client could not confirm the commit. Reconcile the outcome or replay the exact request with its original key where supported. |

If the commit for [`ClaimDelivery`](record-deliveries.md) is uncertain, discard the provisional lease. Never send a delivery on an unconfirmed claim.

## Check route coverage

The [route model](../../tests/state/record_commands.blood) crosses every operation with four inputs. Omit the tenant, specify the principal’s company, name a different company or supply conflicting company fields. From each case try every input again. Require an exhaustive `Proved` result with four states and 16 transitions per operation, currently 1,920 states and 7,680 transitions. At every state try the command alone and with each of the eleven published collections. Only the twelve commands in the table may pass without a detail selector. The `ListAssets` cases include a site. The native tests also reject a missing site and unsupported filters. The seven supported detail collections must pair with their read-only command. All accepted calls must use the principal’s company and preserve the input.

The model uses an operator for ordinary commands and a worker for the two delivery commands. It excludes login, provider assignments, SQL, domain decisions and recovery. The [native controls](../../tests/postgres/records.blood) also check that an operator cannot use the worker path.
