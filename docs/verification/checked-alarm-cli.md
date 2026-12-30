# Rehearse one local alarm read

Use `checked-alarm` only on a private, frozen **synthetic** copy. It runs [GetAlarm](../reference/incidents.md#getalarm) for the local owner `local`. Ordinary `call`, listeners, exports and workers stay on v25. This check grants no permission to switch stores or resume writers.

## Keep the inputs private

Use an unprivileged Linux x86-64 account, Bash, GNU Coreutils, `cmp`, `jq` and PostgreSQL 17 or 18 with matching libpq. Repeat the exercise independently for each major. Use a dedicated account with no other clients or `PG` variables. Keep tracing off, exclude other users from the terminal and process environment, and store the receipt and reply outside the cluster.

Both modes take `--synthetic SOCKET_DIR SERVER_OS_ACCOUNT CLIENT_OS_ACCOUNT` before the mode flag. Pass the following lines on **standard input**, each ending with LF. Use no padding, blank lines or extra fields. Close the stream after the final line.

| Line | Required content |
| --- | --- |
| 1 | The trusted v25 snapshot ID kept separately from the target, 64 lowercase hexadecimal characters. |
| 2 | The exact company slug, 1–64 lowercase ASCII letters, digits or internal hyphens. |
| 3 | The internal `alarm.id` in canonical lowercase version 8 UUID form. The third group starts with `8` and the fourth with `8`, `9`, `a` or `b`. |
| 4 | Only for `--read`, the original single-line JSON receipt from `--prepare`, byte for byte. |

[Preparation](../../adapters/checked_alarm_cli.blood) uses `OPENMSP_DB` and `OPENMSP_SECRET` to reconcile the source with the target. It returns the comparison, transfer token and selected binding. The comparison contains `snapshot_id`, `verified_scopes` and `transfer_fingerprint`. Each digest is 64 lowercase hex characters. The transfer fingerprint and token serve different purposes. Keep the exact receipt, including field order and newline.

The fresh read uses only the secret and the supplied inputs. The [record adapter](checked-alarm.md#what-the-read-checks) rechecks current authority and the selected facts in a fresh read-only transaction. Success returns one full JSON reply with `alarm` and `consistency` after confirmed commit. No operation, role, SQL, arbitrary request body or fallback store can be supplied.

## Prepare the receipt

Complete [the native frozen alarm exercise](checked-alarm.md#prepare-one-alarm) through the repeated owner check. Require all three refusals and the successful frozen read. **Pause before unsetting the key or stopping the cluster.** Continue in the same private shell with the [trial exit trap](stage-lab.md#start-an-empty-cluster). Keep the original frozen and ensure all writers and existing file handles have drained. See [the writer fence](stage-fence.md#freeze-the-original) for limitations.

Restart the private server to drop earlier sessions. Verify the data directory and [partition layout](postgres-runner.md#check-the-record-layout), then repeat the [independent owner check](stage-owner.md). Require both results to be 1 and a final `COMMIT` each time it runs.

```sh
set -euo pipefail
set +x
umask 077
alarm_trial=$(mktemp -d /tmp/openmsp-selection.XXXXXXXX)
printf '%s\n' "$alarm_comparison" >"$alarm_trial/comparison"
alarm_fingerprint=$(jq -er 'select(.verified_scopes == 2) | .transfer_fingerprint' "$alarm_trial/comparison")
alarm_stop() {
    local current status=0
    current=$(owner_psql qualification -Atqc 'SHOW data_directory')
    test "$current" = "$DATA"
    stop_trial
    clean_pg "$BIN/pg_ctl" -D "$DATA" status >/dev/null || status=$?
    test "$status" = 3
    test ! -e "$DATA/postmaster.pid"
}
alarm_stop
clean_pg "$BIN/pg_ctl" -D "$DATA" -l "$SOCKET/server.log" -w start
current=$(owner_psql qualification -Atqc 'SHOW data_directory')
test "$current" = "$DATA"
require_layout
check_stage_owner <<<"2"$'\n'"$alarm_fingerprint"
```

Select the only alarm in the verified fixture. Save the v25 reply, the input and the successful receipt privately. Check the complete comparison against the one retained outside the target.

```sh
alarm_id=$(alarm_cli call ListAlarms '{"tenant_id":"acme"}' |
    jq -er 'select(.alarms | length == 1) | .alarms[0].id')
[[ $alarm_id =~ ^[0-9a-f-]{36}$ ]]
printf '{"tenant_id":"acme","alarm_id":"%s"}\n' "$alarm_id" |
    alarm_cli call GetAlarm - >"$alarm_trial/local"
printf '%s\nacme\n%s\n' "$alarm_pin" "$alarm_id" >"$alarm_trial/selection"
alarm_cli checked-alarm --synthetic "$SOCKET" "$ACCOUNT" "$ACCOUNT" --prepare \
    <"$alarm_trial/selection" >"$alarm_trial/receipt"
single_alarm_line() {
    local line size
    IFS= read -r line <"$1"
    size=$(wc -c <"$1")
    test "$size" -eq "$((${#line}+1))"
}
single_alarm_line "$alarm_trial/receipt"
jq -e 'keys == ["binding","comparison","token"] and
    ([.binding,.token] | all(test("^[0-9a-f]{64}$")))' "$alarm_trial/receipt" >/dev/null
jq -c '.comparison' "$alarm_trial/receipt" >"$alarm_trial/prepared"
cmp "$alarm_trial/comparison" "$alarm_trial/prepared"
check_stage_owner <<<"2"$'\n'"$alarm_fingerprint"
```

## Read without the source

Make only the disposable source unreadable. A missing receipt must give exit 2. A well-formed changed binding must give exit 1. Neither refusal may produce a reply. Then use the intact receipt and compare the complete result to v25, including the alarm, linked work ID and consistency fields.

```sh
read_frozen_alarm() (
    unset OPENMSP_DB
    LD_LIBRARY_PATH="$CLIENT_LIB" OPENMSP_SECRET="$alarm_key" timeout 300s \
        ./openmsp checked-alarm --synthetic "$SOCKET" "$ACCOUNT" "$ACCOUNT" --read
)
chmod 000 "$alarm_db"
test ! -r "$alarm_db"
code=0
read_frozen_alarm <"$alarm_trial/selection" >"$alarm_trial/out" 2>"$alarm_trial/error" || code=$?
test "$code" = 2
test ! -s "$alarm_trial/out"
grep -Fxq 'Expected a private frozen alarm selection and the exact receipt for a read.' "$alarm_trial/error"
jq -c '.binding |= ((if startswith("0") then "1" else "0" end) + .[1:])' \
    "$alarm_trial/receipt" >"$alarm_trial/changed"
code=0
cat "$alarm_trial/selection" "$alarm_trial/changed" |
    read_frozen_alarm >"$alarm_trial/out" 2>"$alarm_trial/error" || code=$?
test "$code" = 1
test ! -s "$alarm_trial/out"
grep -Fxq 'Frozen alarm check could not be confirmed. Keep both stores isolated.' "$alarm_trial/error"
cat "$alarm_trial/selection" "$alarm_trial/receipt" |
    read_frozen_alarm >"$alarm_trial/answer"
single_alarm_line "$alarm_trial/answer"
jq -es 'length == 2 and .[0] == .[1]' "$alarm_trial/local" "$alarm_trial/answer" >/dev/null
```

Restore read access only. Verify the full transfer again, disable the target login, confirm shutdown and recheck the trusted source.

```sh
chmod 400 "$alarm_db"
alarm_cli verify-stage --synthetic "$SOCKET" "$ACCOUNT" "$ACCOUNT" --expect "$alarm_pin" \
    >"$alarm_trial/rechecked"
cmp "$alarm_trial/comparison" "$alarm_trial/rechecked"
check_stage_owner <<<"2"$'\n'"$alarm_fingerprint"
owner_psql qualification -c 'ALTER ROLE openmsp NOLOGIN'
login=$(owner_psql qualification -Atqc "SELECT rolcanlogin FROM pg_roles WHERE rolname='openmsp'")
test "$login" = f
alarm_stop
trap - EXIT
alarm_cli verify-store --expect "$alarm_pin" >/dev/null
unset alarm_key OPENMSP_SECRET
```

Exit 2 indicates invalid arguments, private input or host. Exit 1 indicates an unconfirmed operation or output failure. Discard any partial line. A timeout, unexpected output or failed independent check also leaves the trial unconfirmed. Preserve both stores and the private evidence, check that the process ended and [confirm shutdown](stage-lab.md#stop-the-cluster). A possible write, worker claim or dispatch needs reconciliation before any recovery. Permissions alone cannot exclude an administrator or revoke an existing file handle.

## Check the local contract offline

```sh
blood test tests/checked_alarm_cli.blood
blood test tests/state/checked_alarm_cli.blood --engine native
```

Let Blood choose the engine for the [CLI tests](../../tests/checked_alarm_cli.blood). The generated argument and input check takes `std.Tape` and requires the VM. Run the state model separately with the native engine.

The CLI tests cover malformed input, a stale source and a blocked connection. Both modes exercise all 16 first digits of the fourth UUID group. A wrong variant returns exit 2 before storage access. Standard input is capped at 1,024 bytes with one additional byte probed for overflow. The longest valid selection uses 167 bytes. A receipt for 65,535 scopes adds 364 bytes, giving 531 in total.

Require nonempty exhaustive `Proved` from the [model](../../tests/state/checked_alarm_cli.blood) over 29 states and 841 edges. Each fresh invocation can follow any other, including retry after refusal. Only a confirmed receipt for the supplied source or the matching tenant and alarm reply can succeed. Check both output failures, lost commit, malformed selections including wrong UUID version and variant, wrong results and private fault text. The model starts with an actual local GetAlarm response and substitutes database outcomes. It excludes SQL execution, identity at the socket, arbitrary byte streams, concurrent changes, writer exclusion and durable storage of stdout.
