# Compare a completed transfer with the frozen copy

Use `verify-stage` to check a **synthetic** v25 snapshot against an existing, inactive PostgreSQL target. The [command](../../adapters/verify_stage_cli.blood) reads both stores. It cannot install a missing transfer, resume an interrupted stream or repair a mismatch. **Keep both stores isolated. A passing trial does not authorize cutover.**

## Prepare the comparison

1. Use the [private trial shell](stage-lab.md) on Linux x86-64 as the original unprivileged account. Start with a completed [atomic transfer](stage-cli.md) or [stream](stage-stream.md) on the [current schema](../../adapters/database/postgres/schema.sql). For a restart or restore, [reconnect to the existing trial](stage-lab.md#recover-an-interrupted-shell) and verify the selected socket and account. Skip all creation and staging commands.
2. Stop writers, workers and external actions independently of the application. Disconnect other sessions. In a separate source shell, run `./openmsp verify-store --expect "$TRUSTED_ID"` against the frozen **original** before and after the trial. Require exit 0 with the [independently retained checkpoint](../store-recovery.md#record-a-checkpoint). Reading a copy cannot detect a later write to the original.
3. In the trial shell, set `RESTORED_DB` to the absolute filename of the frozen copy and `TRUSTED_ID` to that same checkpoint. Use the saved `SOCKET`, `ACCOUNT` and matching `CLIENT_LIB`. Keep tracing off and start without `PG` variables or exported credentials. The server and client use the same OS account in this lab.

## Check one receipt

Run the block in Bash from the checkout root. Enter the original synthetic key at the private prompt. The command receives it through the environment. Only the operator should have access to the account, terminal and receipt files. Each attempt gets a new file. The five-minute deadline limits this exercise. The [client](../../adapters/database/postgres/client/connect.blood) also sets shorter statement and transaction limits.

```sh
set +x
umask 077
: "${RESTORED_DB:?set the restored path}" "${TRUSTED_ID:?set the trusted snapshot ID}"
: "${CLIENT_LIB:?set the client library path}" "${SOCKET:?select the existing socket}" "${ACCOUNT:?select the trial account}"
unset stage_key OPENMSP_SECRET
compare_stage_once() {
    local stage_key status=0
    IFS= read -r -s -p 'Synthetic store key: ' stage_key || return 1
    printf '\n' >&2
    LD_LIBRARY_PATH="$CLIENT_LIB" OPENMSP_DB="$RESTORED_DB" OPENMSP_SECRET="$stage_key" \
      timeout 300s ./openmsp verify-stage --synthetic "$SOCKET" "$ACCOUNT" "$ACCOUNT" \
        --expect "$TRUSTED_ID" || status=$?
    unset stage_key
    return "$status"
}
comparison_file=$(mktemp "$SOCKET/comparison.XXXXXXXX")
comparison_status=0
compare_stage_once > "$comparison_file" || comparison_status=$?
unset -f compare_stage_once
printf 'Verification exit %s, private receipt file %s\n' "$comparison_status" "$comparison_file"
if (( comparison_status == 0 )) && IFS= read -r receipt < "$comparison_file" &&
    [[ -n $receipt && $(wc -c < "$comparison_file") -eq ${#receipt}+1 ]]; then
    printf '%s\n' "$receipt"
else
    printf 'Unconfirmed comparison. Preserve both stores.\n' >&2
fi
unset receipt
```

Require exit 0 and one complete, newline-terminated JSON object containing exactly these fields. The byte check assumes the lab’s `LC_ALL=C`. Compare the values with your independent records.

| Field | Required value |
| --- | --- |
| `snapshot_id` | All 64 lowercase hexadecimal characters of the trusted ID. |
| `verified_scopes` | An integer from 1 through 65,535. Match the atomic receipt’s count or the completed stream’s terminal ordinal. Include the provider and every company, even one known only to the directory. |
| `transfer_fingerprint` | A 64-character lowercase hexadecimal digest of this transfer’s ordered progress, including completion. A stream receipt’s binding cannot substitute for it. |

**Run the [independent owner check](stage-owner.md)** on the same target with the count and fingerprint from this one receipt. The application checks every expected scope but row security can hide unrelated owners. The database owner checks the wider inventory without the application key. Keep writers stopped across both checks. Each transaction has its own snapshot.

Retain the receipt privately outside the trial directory. Repeat both checks after a clean restart or logical restore. Require the same three values. A separately randomized install of the same source should have a different fingerprint. An exact clone can share it. A fingerprint alone cannot identify a server or detect later writes. After the trial, [stop the private cluster](stage-lab.md#stop-the-cluster).

## Handle a refusal

Exit 2 indicates invalid arguments or an unsupported host or account. Exit 1 indicates an unconfirmed comparison or output failure. A timeout, lost reply, partial line, extra output or failed owner check also leaves the trial unconfirmed. Preserve both stores and the private evidence. Confirm the prior process ended before retrying in a fresh session with the same inputs.

An empty target, an unfinished stream, a wrong key or checkpoint and a later target write must fail. Even saving a new receipt can advance a scope without advancing its journal. Investigate the mismatch before taking further action. Avoid both staging commands while gathering evidence because they can write. See the [comparison protocol](verify-stage-protocol.md) for readback, cost and limits.

## Verify the command controls

Run the [command tests](../../tests/verify_stage_cli.blood) and [state check](../../tests/state/verify_stage_cli.blood) from the checkout root.

```sh
blood test tests/verify_stage_cli.blood
blood test tests/state/verify_stage_cli.blood --engine native
```

Require a nonempty exhaustive `Proved` result for `VerifyStageCli` with 22 states and 484 transitions. Every attempt can follow any other, including retry after failure. Ten argument cases must refuse admission. Twelve valid requests exercise the first and last allowed counts, both adjacent invalid counts, mismatched or malformed IDs, three malformed fingerprints, refusal, uncertain completion and failed output. The model checks the production parser, status and exact captured output using typed results. It excludes host selection, storage, process termination and PostgreSQL. The generated test changes one argument at a time. The Linux test checks an encrypted copy and forces connection refusal before a handshake. Use the separate private trial for live evidence.
