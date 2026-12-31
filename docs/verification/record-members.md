# Check alarm selections after a restore

A restored alarm can appear in the wrong position even when the record itself is intact. A missing subscription can also prevent an acknowledgement from queuing a required delivery. Run these checks from the checkout root with the [pinned toolchain](../toolchain.md).

```sh
blood test tests/postgres/verify_members.blood --engine native
blood test tests/state/record_members.blood --engine native
```

## What the checks cover

The [model](../../tests/state/record_members.blood) requires `Proved` across 28 states and 392 edges. Two alarms or two subscriptions surround an unrelated record. Each case can read intact evidence or one of thirteen faults, including repeated failures and a corrected retry. Only the intact selection may pass. Every read must leave the logical partition unchanged.

The faults cover a missing or incorrect sealed count, a shortage or surplus in either physical total, an omitted, repeated, swapped, altered or foreign row, a wrong position and a wrong binding. The [native tests](../../tests/postgres/verify_members.blood) also check all sixteen placements for a linked alarm, an explicit zero count, active subscription order, the 128-hub qualification limit and the last member of a 501-row selection. The mixed-subscription case in that file is a helper-only fixture for `expected_record_members`; whole-company admission rejects inactive or non-TMF642 subscription rows before selection readback.

The [qualification admission model](../../tests/state/record_members.blood) requires `Proved` across 4 states and 16 edges. It binds production `delivery_index` and `check_restored_partition` for an active hub, an inactive hub, a mixed TMF621 subscription and a cancelled delivery. Only the active hub is admitted; each excluded row fails admission and readback with 409 and unchanged data. The [native test](../../tests/postgres/verify_members.blood) checks the same cases.

## Check the private database

Use the [synthetic PostgreSQL fixture](record-linux.md#exercise-the-private-database) and [record readback](record-order.md). The [verifier](../../adapters/database/postgres/verify_members.blood) starts with the verified rows in their original order. It derives [alarm selections](alarm-index.md) and active TMF642 subscriptions for that owner. In the same transaction, it reconciles the two physical totals and each sealed count. It reads up to 500 members at a time, validates their positions and bindings, and compares each complete document with its source row. Whole-company admission and readback reject inactive or mixed subscription rows and cancelled deliveries before this selection check is reached.

The [rollback control](../../tests/postgres/verify_members.blood) adds one fully bound member to an unexpected selection in a temporary transaction. Require rejection, close without committing and verify the owner again through a fresh connection. Discard a failed trial.

The models exclude database queries, transaction isolation, concurrent writers and crash recovery. The database check applies only to the selected owner. It does not establish checkpoint freshness or qualify a production cutover. Budget for the complete logical partition, its membership ordinals and a page of decoded records during offline validation.
