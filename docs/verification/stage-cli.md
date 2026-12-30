# Stage a synthetic store from the command line

Use `stage-records` for one offline qualification trial on Linux x86-64. The [command](../../adapters/stage_cli.blood) reads a frozen v25 copy and writes to a private PostgreSQL database. It leaves the active store and service configuration unchanged. Keep real customer data out of the trial. By supplying `--synthetic` you confirm the copy contains only test data. The command cannot establish where the data came from.

For one commit per scope and recovery from a saved receipt, use [the stream procedure](stage-stream.md). Decide before loading the target. A partial stream cannot pass an atomic comparison.

## Prepare both stores

1. [Start a private qualification cluster](stage-lab.md). Prepare a fresh database with the [schema](../../adapters/database/postgres/schema.sql). After restart, run the peer preflight and `require_layout` **before loading a key**. Stop if either check fails. Use the same dedicated Bash shell and keep other sessions disconnected.
2. In a **separate private source shell**, stop writers and [record a checkpoint](../store-recovery.md#record-a-checkpoint) for the synthetic store. Restore a consistent copy to a private directory. Keep the source and copy offline. Return to the trial shell without exporting any key. Set `RESTORED_DB` to the copy's absolute filename and `TRUSTED_ID` to the independently retained `snapshot_id`, all 64 lowercase hexadecimal characters. Use the original key only for this synthetic store.
3. Check the [record adapter limits](../adr/0006-record-storage.md). The target must support the ordered company lists in [`record-qualification/12`](postgres-runner.md#check-the-record-layout). The [delivery comparison](record-deliveries.md) accepts only active TMF621 ticket and TMF642 alarm hubs. Both types share limits of 128 hubs and 16 pending or sending jobs per company. An unsupported fixture can fail even if the source passes `verify-store`.
4. Before either import, count the provider directory and every company in the fixture, including suspended companies and those without a local partition. The required [read-only comparison](verify-stage.md) and [owner check](stage-owner.md) cover at most 65,535 scopes. The `partitions` count alone can miss directory-only companies. A larger trial cannot complete these checks.

## Install and repeat

Use the private terminal to enter the test key at the prompt. Keep shell tracing off. The first account identifies the server peer and the second identifies the client. This trial runs both as the same unprivileged user. The deadline applies separately to each call.

```sh
: "${RESTORED_DB:?set the restored path}" "${TRUSTED_ID:?set the trusted snapshot ID}"
unset stage_key OPENMSP_SECRET
IFS= read -r -s -p 'Synthetic store key: ' stage_key
printf '\n'
stage_copy() {
    LD_LIBRARY_PATH="$CLIENT_LIB" OPENMSP_DB="$RESTORED_DB" OPENMSP_SECRET="$stage_key" \
      timeout 60s ./openmsp stage-records --synthetic "$SOCKET" "$ACCOUNT" "$ACCOUNT" --expect "$1"
}
```

First try a different, well-formed checkpoint. Require exit 1, a refusal on standard error and no receipt. The [reader](source.md) verifies the source before connecting. A refused call alone cannot prove the target is empty.

```sh
wrong=0${TRUSTED_ID:1}
if [[ $wrong == "$TRUSTED_ID" ]]; then wrong=1${TRUSTED_ID:1}; fi
status=0
received=$(stage_copy "$wrong") || status=$?
test "$status" = 1
test -z "$received"
```

Now stage the trusted copy twice. The command cannot create a missing source or fall back to another store. It checks the login and settings inside each serializable write transaction. The [importer](../../adapters/database/postgres/transfer.blood) checks partition attachment, isolation and the membership format before reading or creating the transfer header. A mismatch stops the import before any insert. Exit 1 alone cannot identify the failed check.

```sh
stage_status=0
stage_copy "$TRUSTED_ID" || stage_status=$?
if (( stage_status == 0 )); then
    stage_copy "$TRUSTED_ID" || stage_status=$?
fi
unset stage_key
unset -f stage_copy
if (( stage_status != 0 )); then
    printf 'Staging unconfirmed (exit %s). Preserve both stores.\n' "$stage_status" >&2
fi
```

Require `stage_status` to be zero and a single JSON receipt for each call. The second call runs only if the first succeeded. Compare both results before using the fixture.

| Field | First install on an empty target | Identical replay |
| --- | --- | --- |
| `snapshot_id` | Matches the trusted checkpoint | Matches the same checkpoint |
| `reconciled` | `false` | `true` |
| `verified_scopes` | Positive count of the provider and each company, including directory-only companies | Same count |

[Check the completed transfer](verify-stage.md) in a read-only session. Require the same snapshot ID and count as the replay. Give the [database owner](stage-owner.md) the count and fingerprint from that comparison. Keep the destination out of service.

Exit 2 indicates unsupported host, account or arguments. Exit 1 indicates an unconfirmed operation or output error. If a call times out or the result is uncertain, preserve both stores and follow the [interruption procedure](record-stage.md#handle-an-interruption). If the shell ended, [recover the original cluster](stage-lab.md#recover-an-interrupted-shell) first. Otherwise repeat `require_layout` on that same target. After verifying the target and original inputs, repeat the key prompt and trusted pair. If the initial receipt was lost after commit, two successful retries can both return `reconciled` true. Never reset the target to reproduce the first receipt.

## Verify the controls

Run the [command tests](../../tests/stage_cli.blood), [model](../../tests/state/stage_cli.blood) and shared preflight checks from the repository root.

```sh
blood test tests/stage_cli.blood
blood test tests/state/stage_cli.blood --engine native
blood test adapters/database/postgres/client/preflight_tests.blood --engine native
```

Require a nonempty exhaustive `Proved` result for `StageCli`. Its 22 cases give 484 transitions, including repetition and recovery after refusal. Fourteen argument variants cannot start staging. Eight valid requests exercise install, reconciliation, wrong ID, zero scopes, refusal, uncertain commit and mismatched fault status or code. The model checks the production parser, target selection and exact receipt or redacted error. It supplies typed outcomes and excludes host discovery, file access, network and commit behavior. Linux tests exercise an encrypted local copy and force rejection before the database handshake. Run the private trial separately to verify the executable and database together.
