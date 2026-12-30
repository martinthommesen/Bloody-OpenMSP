# Verify a staged snapshot before using the test fixture

Use [`stage-records`](stage-cli.md) only for a frozen **synthetic** v25 copy and a private, inactive [qualification database](postgres-preflight.md) with the [current schema](../../adapters/database/postgres/schema.sql). Keep both stores isolated from writers throughout the comparison. This operation leaves the active store unchanged and offers no cutover or fallback.

## Check the result

1. [Record the trusted snapshot ID](../store-recovery.md#record-a-checkpoint) independently of the copy. Supply the original key and that exact 64-character lowercase ID. The [source reader](source.md) checks the complete snapshot before the adapter connects to PostgreSQL.
2. For the first install, select a fresh, empty target. Require the same `snapshot_id`, `reconciled` set to false and a positive `verified_scopes` count. The count includes the provider, every stored company and every directory-only company, including suspended companies.
3. Repeat with the same frozen copy, key, ID and target. Require `reconciled` set to true with the same ID and count. The [transfer](../../adapters/database/postgres/transfer.blood) checks the authenticated header, the [ordered progress and completion rows](record-completion.md), the initial generation of each owner and the complete [ordered readback](record-order.md). A receipt alone can advance the target and block this retry.
4. [Compare the existing target read-only](verify-stage.md). Give the database owner the count and fingerprint from that comparison to [check every scope](stage-owner.md). Row security prevents the application from excluding an unrelated scope. A successful comparison qualifies this fixture alone.

The [adapter](../../adapters/database/postgres/stage.blood) checks the role and settings in the same serializable transaction that stages all owners. The source must reach its verified end. PostgreSQL must confirm the commit before the command returns a report. Budget for the owner list, the largest complete partition and its readback, including history and receipts. Each [sealed value](record-capacity.md) must fit the adapter limits. To commit one scope at a time, start a separate [stream trial](stage-stream.md) with its own recovery rules.

## Handle an interruption

- If the commit outcome is unknown, keep both stores intact. Retry with the same inputs against the same target. A confirmed install or reconciliation resolves that attempt. Still require an unchanged readback and the independent owner check.
- If a checkpoint differs, an owner is missing, readback disagrees or the target has advanced, stop. Preserve both stores and investigate. Never overwrite the target to force a match. For a separate trial use a fresh, empty database.

## Run the checks

Run these checks from the checkout root with the [pinned toolchain](../toolchain.md).

```sh
blood test tests/state/record_stage.blood --engine native
blood test tests/state/record_transfer.blood --engine native
blood test tests/postgres/transfer.blood --engine native
```

Require an exhaustive `Proved` result for [RecordStage](../../tests/state/record_stage.blood) over 8 states and 64 transitions. Start with the provider and vary a stored numeric slug, a directory-only company and whether the target already contains this snapshot. Check exact counts and unchanged retries. A missing directory or a partition count that differs from the source must fail. A conflict, refusal or lost reply must never produce a success report. Model both possible outcomes of a lost commit reply and allow retry from either.

The [transfer model](../../tests/state/record_transfer.blood) also checks a different pin and later writes. Neither model exercises SQL, disk durability, concurrency, unlisted target scopes or whole-database rollback. Run the [private PostgreSQL comparison](postgres-runner.md#exercise-the-private-database) with the [live controls](../../tests/postgres/live.blood) for real transaction and retry evidence.
