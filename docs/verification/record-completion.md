# Decide whether an imported copy can answer commands

A successful read from one company tells you nothing about the last company in a transfer. Keep the destination isolated until [staging](record-stage.md), a full replay and the [owner check](stage-owner.md) agree. If any check fails, preserve both copies. Never repair a missing row by hand.

## What each check establishes

1. The [importer](../../adapters/database/postgres/transfer.blood) records the encrypted header and uses its digest as the transfer token. It numbers owners from 1 in source order. When it reaches the provider it first includes companies known only to the directory, in directory order. A numeric company ID may precede the provider.
2. After reading an owner back, the importer writes a [keyed binding](../../adapters/database/postgres/transfer_progress.blood) for the exact token, position and owner. Positions must fit a positive PostgreSQL `bigint`. Only after verified end of input and a matching scope count can the transaction write position 0, reserved for completion. In a [stream](stage-stream.md), each earlier scope commits with its own position and the last one commits with position 0 as well.
3. A [record command](../../adapters/database/postgres/transactions.blood) checks that completion binding against the header token before selecting a company, acquiring a write lock or returning a saved reply. A missing or invalid binding gives a conflict. This check does not decrypt the header or scan all owners.
4. An [atomic retry](record-order.md#retry-an-interrupted-import) opens the header and checks every position, the total, each owner's initial generation and the ordered content. The application cannot enumerate unrelated companies. The [read-only comparison](verify-stage.md) and the [database owner](stage-owner.md) must agree on the scope count and transfer fingerprint.

These rows reveal transfer size and order to the database operator. Keep the token and bindings private. They cannot detect a rollback of the entire database to an earlier valid copy. Retain the [independent source checkpoint](../store-recovery.md#record-a-checkpoint).

## Exercise the boundary

From the checkout root, [select the PostgreSQL client](postgres-preflight.md) and run the offline checks.

```sh
blood test tests/postgres/transfer_progress.blood
blood test tests/state/record_completion.blood --engine native
```

Require exhaustive `Proved` for [RecordCompletion](../../tests/state/record_completion.blood) across 168 states and 2,352 generated edges. With one to four owners, stage the next owner, discard the trial or inspect any of 12 cases. Only a complete sequence, verified end of input, exact count and matching bindings may pass. All other cases must return a conflict. The model excludes SQL constraints, concurrent writers, commit outcomes and durability.

The [private PostgreSQL exercise](postgres-runner.md#exercise-the-private-database) covers those [SQL checks](../../tests/postgres/scope_progress.blood) on synthetic data. It stops before the last company and separately invalidates the final source check. A read, a saved reply and a new write must all fail without changing the selected company or its records, even with another owner's binding copied to position 0. A surplus position must block reconciliation. After rollback require the original progress rows, then compare the completed transfer across restart and restore.
