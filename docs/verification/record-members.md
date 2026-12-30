# Check alarm selections after a restore

A restored alarm can appear in the wrong position even when the record itself is intact. A missing subscription can also prevent an acknowledgement from queuing a required delivery. Run these checks from the checkout root with the [pinned toolchain](../toolchain.md).

```sh
blood test tests/postgres/verify_members.blood --engine native
blood test tests/state/record_members.blood --engine native
```

## What the checks cover

The [model](../../tests/state/record_members.blood) requires `Proved` across 28 states and 392 edges. Two alarms or an alarm hub and a ticket hub surround an unrelated record. Each case can read intact evidence or one of thirteen faults, including repeated failures and a corrected retry. Only the intact selection may pass. Every read must leave the logical partition unchanged.

The faults cover a missing or incorrect sealed count, a shortage or surplus in either physical total, an omitted, repeated, swapped, altered or foreign row, a wrong position and a wrong binding. The [native tests](../../tests/postgres/verify_members.blood) also check all sixteen placements for a linked alarm, an explicit zero count, active subscription order, the 128-hub qualification limit and the last member of a 501-row selection.

## Check the private database

Use the [synthetic PostgreSQL fixture](postgres-runner.md#exercise-the-private-database) and [record readback](record-order.md). The [verifier](../../adapters/database/postgres/verify_members.blood) starts with the verified rows in their original order. It derives [alarm selections](alarm-index.md), one [delivery hub selection](record-deliveries.md) for active TMF621 and TMF642 subscriptions, [detail selections](record-detail-index.md), [ticket timelines](record-timeline.md), [site inventory](record-asset-selection.md) and six [company lists](record-company-lists.md) for that owner. The hub and company list counts are mandatory even at zero. In the same transaction, it reconciles the two physical totals and each sealed count. It reads up to 500 members at a time, validates their positions and bindings, and compares each complete document with its source row.

The [rollback control](../../tests/postgres/verify_members.blood) adds one fully bound member to an unexpected selection in a temporary transaction. Require rejection, close without committing and verify the owner again through a fresh connection. Discard a failed trial.

The model excludes database queries, transaction isolation, concurrent writers and crash recovery. The database check applies only to the selected owner. It does not establish checkpoint freshness or qualify a production cutover. Budget for the complete logical partition, its membership ordinals and a page of decoded records during offline validation.
