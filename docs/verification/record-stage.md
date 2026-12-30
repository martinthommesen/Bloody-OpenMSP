# Verify a staged snapshot before using the test fixture

Use [`stage-records`](stage-cli.md) only for a frozen **synthetic** v25 copy and a private, inactive [qualification database](postgres-preflight.md) with the [current schema](../../adapters/database/postgres/schema.sql). Keep both stores isolated from writers throughout the comparison. This operation leaves the active store unchanged and offers no cutover or fallback.

## Check the result

1. [Record the trusted snapshot ID](../store-recovery.md#record-a-checkpoint) independently of the copy. Supply the original key and that exact 64-character lowercase ID. The [source reader](source.md) checks the complete snapshot before the adapter connects to PostgreSQL.
2. For the first install, select a fresh, empty target. Require the same `snapshot_id`, `reconciled` set to false and a positive `verified_scopes` count. The count includes the provider, every stored company and every directory-only company, including suspended companies.
3. Repeat with the same frozen copy, key, ID and target. Require `reconciled` set to true with the same ID and count. The [transfer](../../adapters/database/postgres/transfer.blood) checks the authenticated header, the [ordered progress and completion rows](record-completion.md), the initial generation of each owner and the complete [ordered readback](record-order.md). A receipt alone can advance the target and block this retry.
4. [Compare the existing target read-only](verify-stage.md). Give the database owner the count and fingerprint from that comparison to [check every scope](stage-owner.md). Row security prevents the application from excluding an unrelated scope. A successful comparison qualifies this fixture alone.

The [adapter](../../adapters/database/postgres/stage.blood) checks the role and settings in the same serializable transaction that stages all owners. The source must reach its verified end. PostgreSQL must confirm the commit before the command returns a report. Budget for the owner list, the largest complete partition and its readback, including history and receipts. Each [sealed value](record-capacity.md) must fit the adapter limits. To commit one scope at a time, start a separate [stream trial](stage-stream.md) with its own recovery rules.

## Handle an interruption

- If the adapter cannot confirm a rollback, preserve both stores and inspect the target before retrying. An error alone cannot establish that the target is unchanged.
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

Require `Proved` for the [transfer model](../../tests/state/record_transfer.blood) over 3 states and 18 transitions. It checks a different pin, later writes and lost replies. A changed target can report its original conflict only after a confirmed rollback. A failed rollback must surface as a database error. Neither model exercises SQL, disk durability, concurrency, unlisted target scopes or whole-database rollback. Run the [private PostgreSQL comparison](postgres-runner.md#exercise-the-private-database) for real transaction and retry evidence. After the [three temporary checks](postgres-runner.md#check-the-temporary-comparisons), the [durable trial](../../tests/postgres/live.blood) interrupts imports and compares retries against the committed target.

## Reproduce a failed rollback during import

In a fresh Bash shell, follow the [private cluster procedure](stage-lab.md) from tool preparation through the preflight and layout check. Continue in that shell with the empty, disposable target. Keep other clients off the target. The adapter sets a ten-second idle-in-transaction timeout. This standalone [import rollback test](../../tests/postgres/stage_rollback.blood) uses the same `controls` setting as the ordinary comparison. It runs separately and cannot replace any of the three temporary checks.

```sh
(
    unset OPENMSP_TEST_MEASURE OPENMSP_TEST_CYCLES OPENMSP_TEST_STREAM
    unset OPENMSP_TEST_INVENTORY OPENMSP_TEST_CHECKED_ALARM
    export OPENMSP_TEST_SOCKET="$SOCKET" OPENMSP_TEST_USER="$ACCOUNT"
    export BLOOD_NO_VERDICT_CACHE=1 BLOOD_TOOLCHAIN_AUTO=0 LD_LIBRARY_PATH="$CLIENT_LIB"
    check_empty_target() {
        require_layout || return 1
        local counts
        counts=$(owner_psql qualification -Atqc "
            SELECT (SELECT count(*) FROM work.source_snapshot),
                   (SELECT count(*) FROM work.transfer_progress),
                   (SELECT count(*) FROM work.records),
                   (SELECT count(*) FROM work.members)") || return 1
        test "$counts" = '0|0|0|0'
    }
    check_empty_target || exit 1
    OPENMSP_TEST_RECOVERY=controls timeout 7200s blood test tests/postgres/stage_rollback.blood --engine native --show-output || exit "$?"
    check_empty_target
)
```

Require exit 0, one uncached pass, no skips or refusals and a single `PostgreSQL stage rollback timeout verified.` line. Confirm one idle-in-transaction termination for this run in the private `$SOCKET/server.log`. Then [stop the cluster](stage-lab.md#stop-the-cluster).

The [test](../../tests/postgres/stage_rollback.blood) interrupts the first partition after inserting the transfer header. An immediate failure returns the original 409 after rollback. A 12-second pause lets the server close the connection first. The adapter must return 503 `store_unavailable` because it cannot confirm the rollback. Both attempts must leave the frozen source unchanged and the target empty. A lost commit reply requires [separate recovery](#handle-an-interruption).
