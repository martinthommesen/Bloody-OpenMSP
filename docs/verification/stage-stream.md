# Resume a frozen transfer one scope at a time

Use `stage-stream` to exercise recovery after an interruption on a **synthetic** copy. Use [`stage-records`](stage-cli.md) when all owners must commit together. Both commands leave the application on its local store. Keep both copies offline to other writers throughout the trial. Never route traffic to the target.

## Start a stream

Follow [Prepare both stores](stage-cli.md#prepare-both-stores) through the source and target checks. Start with an empty private cluster. Stay in the dedicated Linux trial shell with tracing off and `umask 077`. Only the original operator should have access to the receipt files and command arguments.

Define this helper in that shell. It prompts for the synthetic store key and saves each invocation's output in a new file. The five-minute limit is a trial budget. A timeout can leave committed work.

```sh
: "${RESTORED_DB:?set the restored path}" "${TRUSTED_ID:?set the trusted snapshot ID}"
unset stage_key OPENMSP_SECRET
stream_copy() {
    local stage_key receipt_file status=0
    receipt_file=$(mktemp "$SOCKET/receipts.XXXXXXXX") || return 1
    printf 'Private receipt file %s\n' "$receipt_file" >&2
    IFS= read -r -s -p 'Synthetic store key: ' stage_key || return 1
    printf '\n' >&2
    LD_LIBRARY_PATH="$CLIENT_LIB" OPENMSP_DB="$RESTORED_DB" OPENMSP_SECRET="$stage_key" \
      timeout 300s ./openmsp stage-stream --synthetic "$SOCKET" "$ACCOUNT" "$ACCOUNT" \
        --expect "$TRUSTED_ID" "$@" > "$receipt_file" || status=$?
    unset stage_key
    return "$status"
}
stream_status=0
stream_copy --begin || stream_status=$?
printf 'Stream exit %s\n' "$stream_status"
```

The [command](../../adapters/stage_stream_cli.blood) writes one newline-terminated JSON object per confirmed scope. Keep the files private and retain the most recent intact receipt independently of the database. A successful write to standard output does not establish that the file survived a storage failure.

| Field | What to check |
| --- | --- |
| `snapshot_id` | The exact trusted checkpoint on every line. |
| `ordinal` | First scope 1, then one higher per scope. It includes the provider directory and companies known only to the directory. |
| `binding` | The 64 lowercase hexadecimal characters for this transfer and position. Never substitute a value from a different trial. |
| `complete` | True only for the last scope, after the [completion check](record-completion.md). |

The stream has no summary line. Exit 0 requires a terminal receipt. Exit 2 indicates invalid usage or an unsupported account or host. Exit 1, a timeout or missing output leaves the result unconfirmed. Keep all earlier receipts.

## Recover an interrupted stream

1. Stop competing activity. Confirm the original command has ended. If the shell ended, [recover the same cluster](stage-lab.md#recover-an-interrupted-shell), restore the original copy and checkpoint settings and redefine the helper without running it. Otherwise run `require_layout` in the original lab shell. Stop if the [record layout](postgres-runner.md#check-the-record-layout) check fails. Do not recreate the target.
2. Ignore an incomplete final line. If no attempt has produced an intact receipt, use `--begin` again. It allows an empty target or one confirmed owner with a lost reply. Otherwise use the **latest intact receipt across all attempts**. Keep its ordinal in decimal without signs, spaces or leading zeroes. The binding is an opaque identifier visible to local processes through the argument list. Keep the key out of the arguments.
3. Use the same frozen copy, key, checkpoint and target. To continue after a receipt, enter its two values at the prompts.

```sh
IFS= read -r -p 'Confirmed ordinal: ' ordinal
IFS= read -r -s -p 'Receipt binding: ' binding
printf '\n'
stream_status=0
stream_copy --after "$ordinal" "$binding" || stream_status=$?
unset ordinal binding
printf 'Stream exit %s\n' "$stream_status"
```

If the database is one commit ahead, the first line reports the missing receipt. If it matches the receipt, the next line advances by one. A completed transfer returns its terminal receipt again. A missing position, a rollback behind the receipt, a larger gap, a different source or a later write must stop recovery. Preserve both stores and the files for investigation. Do not guess a position or edit the progress table.

## Verify completion

Require a successful call and a terminal receipt with the trusted ID. Repeat `--after` with that receipt and require the same single line. Run the [atomic retry](stage-cli.md#install-and-repeat) on the same completed target. Both successful calls must now return `reconciled` true and `verified_scopes` equal to the terminal ordinal. Run the [read-only comparison](verify-stage.md). Require the [independent owner check](stage-owner.md) with its count and fingerprint, then [stop the trial](stage-lab.md#stop-the-cluster).

## Cost and limits

The [inventory pass](../../adapters/database/postgres/stage_inventory.blood) records ordered scope identifiers and content digests. The [trial pass](../../adapters/database/postgres/stage_stream.blood) verifies earlier owners and imports each remaining owner in a transaction that rolls back. That catches an unsupported late owner before advancing the target. Only then does a third pass commit the remaining owners. The final owner waits for verified end of input.

This bounds the size of each write transaction by one scope. Allow for repeated reads of the entire source, a fresh connection per trial and commit, header and progress checks, the largest partition and its readback. It cannot divide an oversized company, synchronize active writers or detect loss of both a confirmed prefix and the independent receipt. See [the state checks and live exercise](record-stream.md).
