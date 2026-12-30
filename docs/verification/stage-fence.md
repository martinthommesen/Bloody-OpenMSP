# Rehearse returning to the original store after a failed check

Use this exercise only on **new, disposable Linux fixtures**. A ticket and its reply must survive an abandoned handoff. A local write must fail while the original is frozen and succeed exactly once after the PostgreSQL target is offline.

The application stays on v25 throughout. Staging writes the copy to PostgreSQL. No business command, worker or external action runs against that target. This exercise cannot authorize a [production cutover](../adr/0006-record-storage.md#conditions-for-cutover).

## Prepare one private shell

Use a fresh, unprivileged Linux x86-64 account, Bash, GNU Coreutils, cmp, jq and lsof. Use trusted local storage with SQLite locking. Keep listeners, schedulers, workers and other clients off. Never point these commands at an existing service. They change file permissions and the login and grants of a disposable database role.

1. From the checkout root, follow [Prepare a private target](stage-lab.md) through the preflight and `require_layout` after restart. Use PostgreSQL 17 or 18 with matching tools and libpq. Stay in that shell with its exit trap and lab functions.
2. In the same shell, run just [Set up the trial](../deployment/native.md#set-up-the-trial) and [Save three checkpoints](../deployment/native.md#save-three-checkpoints). Leave the key unexported and tracing off. The final backup contains Acme's ticket and public reply, two West retry receipts and a directory entry for North.
3. Keep the original key and latest checkpoint private and separate from the backup. This rehearsal keeps them in shell variables. Exiting loses them. If any unexpected result occurs, stop, preserve both stores and [confirm shutdown](stage-lab.md#stop-the-cluster). Never use an exit trap to restore write access.

## Freeze the original

Finish all earlier commands and close their file handles before changing permissions. Start one request and withhold its closing brace. The [CLI reads to EOF](../../adapters/console.blood) before opening the database. Finish the request and close the pipe after the freeze. This ensures an interruption before the freeze leaves an incomplete request. A permission change cannot revoke an already open descriptor or prevent the file owner from changing permissions again.

```sh
# Verify command status before comparing its output.
require_output() {
    local expected=$1 actual
    shift
    actual=$("$@") || return 1
    test "$actual" = "$expected"
}
test "$db" = "$lab/live/openmsp.db"
require_output "$db" realpath "$db"
test -f "$db"
test -O "$db"
require_output 1 stat -c %h "$db"
files=("$lab/live/"*)
test "${#files[@]}" = 1
exec {reader}< "$db"
lsof -t -a -p "$$" -- "$db" | grep -Fx "$$"
exec {reader}<&-
if holders=$(lsof -t -- "$db" 2>&1); then exit 1; else test "$?" = 1; fi
test -z "$holders"
backup="$lab/backup/latest.db"
copy="$lab/restored/latest.db"
test ! -e "$copy"
test ! -L "$copy"
cp -- "$backup" "$copy"
cmp "$db" "$backup"
cmp "$copy" "$backup"
original=$(local_openmsp verify-store --expect "$latest_pin")
jq -e '.partitions == 3 and .receipts == 4' <<<"$original"

probe='{"tenant_id":"west","idempotency_key":"seal-2"}'
coproc LATE { local_openmsp call SealMerkleAnchor - >"$lab/out" 2>"$lab/error"; }
pending=$LATE_PID
input=${LATE[1]}
printf '%s' "${probe%?}" >&"$input"
chmod 400 "$db"
chmod 500 "$lab/live"
printf '}' >&"$input"
exec {input}>&-
code=0
wait "$pending" || code=$?
test "$code" = 1
test ! -s "$lab/out"
jq -se 'length == 1 and (.[0] | .status == 500 and .code == "internal" and
  .message == "database transaction failed")' "$lab/error"
require_output "$original" local_openmsp verify-store --expect "$latest_pin"
cmp "$db" "$backup"
```

The first lsof check must find the shell’s own test descriptor. The next must find no open handle. The error alone cannot establish the cause. The same request must succeed after the return. Keep the source and its directory read-only until then.

## Stage the copy

Stage only the restored copy of the latest closed backup. Check the transferred data and retain the comparison receipt. The expected four scopes are the provider and three companies.

```sh
stage_call() {
    LD_LIBRARY_PATH="$CLIENT_LIB" OPENMSP_DB="$copy" OPENMSP_SECRET="$key" \
      timeout 300s ./openmsp "$1" --synthetic "$SOCKET" "$ACCOUNT" "$ACCOUNT" --expect "$latest_pin"
}
require_output "$DATA" owner_psql qualification -Atqc 'SHOW data_directory'
stage_call stage-records | jq -se --arg pin "$latest_pin" \
  'length == 1 and (.[0] | .snapshot_id == $pin and .verified_scopes == 4 and .reconciled == false)'
stage_call verify-stage > "$lab/comparison"
fingerprint=$(jq -ser --arg pin "$latest_pin" '
  select(length == 1) | .[0] | select(.snapshot_id == $pin and .verified_scopes == 4) |
  .transfer_fingerprint | select(test("^[0-9a-f]{64}$"))' "$lab/comparison")
printf 'Verified scopes 4, private transfer fingerprint %s\n' "$fingerprint"
```

Run the **first** [owner check block](stage-owner.md) now. Enter 4 and the fingerprint just printed. Require both checks to return 1 and a final `COMMIT`. Keep the function in this shell. The refusal below replaces that page's separate control.

## Remove write access

First try a statement that requires update privileges and matches no rows. Roll it back. Revoke the application role's insert and column-update privileges. Restart this private server to close prior sessions. A second attempt must fail with SQLSTATE `42501`. The independent owner retains administrative access.

After restart, repeat `require_layout` from the [private lab](stage-lab.md#start-an-empty-cluster). Revoking writes must leave the [partition layout and membership format](postgres-runner.md#check-the-record-layout) intact. Check the role's effective privileges separately. Count exactly four logical tables. The two partitioned parents and two standalone tables must all remain readable without any mutation rights, including column grants. The 32 leaves have no direct application grants.

```sh
write_probe() {
    clean_pg "$BIN/psql" -X -w -v ON_ERROR_STOP=1 -v VERBOSITY=verbose \
      -h "$SOCKET" -p 57543 -U openmsp \
      -d "dbname=qualification requirepeer=$ACCOUNT require_auth=none passfile=$SOCKET/unused connect_timeout=5" \
      -c 'BEGIN; UPDATE work.records SET revision=revision WHERE false; ROLLBACK;'
}
stop_checked() {
    local result=0
    require_output "$DATA" owner_psql qualification -Atqc 'SHOW data_directory'
    stop_trial
    clean_pg "$BIN/pg_ctl" -D "$DATA" status || result=$?
    test "$result" = 3
    test ! -e "$DATA/postmaster.pid"
}
write_probe
owner_psql qualification <<'SQL'
BEGIN;
REVOKE INSERT ON work.source_snapshot, work.transfer_progress, work.records, work.members FROM openmsp;
REVOKE UPDATE (revision, sealed) ON work.records FROM openmsp;
COMMIT;
SQL
stop_checked
clean_pg "$BIN/pg_ctl" -D "$DATA" -l "$SOCKET/server.log" -w start
require_output "$DATA" owner_psql qualification -Atqc 'SHOW data_directory'
require_layout
require_output 4 owner_psql qualification -Atqc "
  SELECT count(*) FROM pg_catalog.pg_class c
  WHERE c.relnamespace = 'work'::regnamespace
    AND c.relname IN ('records','members','source_snapshot','transfer_progress')
    AND c.relkind IN ('r','p') AND NOT c.relispartition
    AND has_schema_privilege('openmsp',c.relnamespace,'USAGE')
    AND NOT has_schema_privilege('openmsp',c.relnamespace,'CREATE')
    AND has_table_privilege('openmsp','work.record_layout','SELECT')
    AND has_table_privilege('openmsp',c.oid,'SELECT')
    AND NOT has_any_column_privilege('openmsp',c.oid,'INSERT,UPDATE,REFERENCES')
    AND NOT has_table_privilege('openmsp',c.oid,'DELETE,TRUNCATE,TRIGGER,MAINTAIN')"
if write_probe >"$lab/probe" 2>&1; then exit 1; fi
grep -F '42501:' "$lab/probe"
stage_call verify-stage > "$lab/checked"
cmp "$lab/comparison" "$lab/checked"
```

Require `UPDATE 0` and `ROLLBACK` on the first probe. A connection failure cannot demonstrate denial of the second probe. The [read-only comparison](verify-stage.md) must still work.

## Refuse the handoff

Deliberately supply a different, well-formed fingerprint. Require the owner session check to return 1 before the inventory check fails. A diagnostic naming `private_owner.sql` means the session or layout failed before the fingerprint comparison. Abandon the handoff. Using the original evidence, verify both stores again before disabling the target.

```sh
wrong=0${fingerprint:1}
if [[ $wrong == "$fingerprint" ]]; then wrong=1${fingerprint:1}; fi
code=0
check_stage_owner <<<"4"$'\n'"$wrong" >"$lab/refused" 2>"$lab/refused-error" || code=$?
test "$code" = 3
grep -Ex '[[:space:]]*private_owner[[:space:]]*' "$lab/refused"
grep -Ex '[[:space:]]*1[[:space:]]*' "$lab/refused"
grep -E '/stage_inventory[.]sql:[0-9]+: ERROR:[[:space:]]+division by zero$' "$lab/refused-error"
match=0
grep -Eq 'scopes_match|COMMIT' "$lab/refused" || match=$?
test "$match" = 1

stage_call verify-stage > "$lab/rechecked"
cmp "$lab/comparison" "$lab/rechecked"
check_stage_owner <<<"4"$'\n'"$fingerprint"
require_output "$original" local_openmsp verify-store --expect "$latest_pin"
cmp "$db" "$backup"
cmp "$copy" "$backup"
return_pin=$latest_pin
```

Require both owner checks to return 1 and the correct comparison to commit. If any outcome is unknown, leave the original frozen.

## Reopen only the original

**If the target could have accepted a business write, stop here instead of reopening v25.** Even a [receipt-only target write](record-stream.md#live-interruption-exercise) can leave the journal and transfer fingerprint unchanged. Keep both stores isolated and reconcile committed writes, worker claims and uncertain external actions before recovery. An actual authority switch, dispatch, failover and recovery after a target write remain untested here.

Disable the application login and require a confirmed shutdown. Keep the cluster stopped. Check the original against the retained pin once more, then retry the blocked command twice. West has no unanchored work. The first successful call adds one saved reply. The second replays it.

```sh
test "$return_pin" = "$latest_pin"
require_output "$DATA" owner_psql qualification -Atqc 'SHOW data_directory'
owner_psql qualification -c 'ALTER ROLE openmsp NOLOGIN'
require_output f owner_psql qualification -Atqc "SELECT rolcanlogin FROM pg_roles WHERE rolname='openmsp'"
stop_checked
trap - EXIT
require_output "$original" local_openmsp verify-store --expect "$latest_pin"
cmp "$db" "$backup"
chmod 700 "$lab/live"
chmod 600 "$db"
accepted=$(local_openmsp call SealMerkleAnchor "$probe")
jq -e '.no_unanchored_entries == true' <<<"$accepted"
after=$(local_openmsp verify-store)
jq -e --argjson before "$original" '
  .snapshot_id != $before.snapshot_id and .receipts == 5 and
  .journal_entries == $before.journal_entries and .rows == $before.rows' <<<"$after"
require_output "$accepted" local_openmsp call SealMerkleAnchor "$probe"
require_output "$after" local_openmsp verify-store
local_openmsp call ListAuditEntries '{"tenant_id":"west","verify":true}' |
  jq -e '.verification.chain_intact and .head_seq == 0 and .entries == []'
local_openmsp call ListTimelineEntries '{"tenant_id":"acme","work_item_id":"INC-1"}' |
  jq -e --argjson reply "$posted" '.entries == [$reply.entry]'
unset key return_pin
```

Retain the evidence privately and retire only these disposable fixtures after confirming shutdown. Never use the old checkpoint to accept a backup of the resumed source.
