# Promote a local PostgreSQL standby after a late receipt

Use this exercise to check whether an application acknowledgement and a later receipt survive a planned change of database server. A standby can receive the write-ahead log (WAL) while its records are still stale. This trial pauses replay to make that difference visible.

Use a **new private test pair on one Linux x86-64 host**. Both clusters must use the same PostgreSQL installation, version 17 or 18. Repeat separately for the other major. Use synthetic data, one trusted OS account and local peer authentication. The account controls both directories and must be the only party able to start a server or write to either copy. Disable any service manager for these disposable directories. Never substitute a running installation.

## Copy the empty database

Follow the [private cluster instructions](stage-lab.md) through the preflight and `require_layout` after restart. Stay in that Bash shell. Leave the application tables empty. You also need `pg_basebackup`, `pg_verifybackup` and `pg_waldump` in `BIN`. Keep enough space for two clusters and WAL while replay is paused. Stop the trial if space runs low. A physical backup copies the entire cluster, including all partitions, policies and grants. Keep both copies private.

Create a replication login separate from the application. Only the local test account can use it over the private socket. Restart the source to apply its connection rules. As owner, confirm the [partition layout](postgres-runner.md#check-the-record-layout) before checking that all four logical tables are empty. Count records and memberships through their parents.

```sh
[[ $ACCOUNT != stream_probe && $ACCOUNT != other_server ]]
owner_psql postgres -c 'CREATE ROLE stream_probe LOGIN REPLICATION NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS NOINHERIT'
stop_trial
printf 'replica %s stream_probe\n' "$ACCOUNT" >> "$DATA/pg_ident.conf"
{
    printf 'local replication stream_probe peer map=replica\n'
    cat "$DATA/pg_hba.conf"
} > "$DATA/pg_hba.trial"
mv "$DATA/pg_hba.trial" "$DATA/pg_hba.conf"
clean_pg "$BIN/pg_ctl" -D "$DATA" -l "$SOCKET/server.log" -w start
require_empty_trial() {
    local counts
    require_layout || return 1
    counts=$(owner_psql qualification -Atqc "
        SELECT (SELECT count(*) FROM work.records),
               (SELECT count(*) FROM work.members),
               (SELECT count(*) FROM work.source_snapshot),
               (SELECT count(*) FROM work.transfer_progress)
        WHERE NOT row_security_active('work.records'::regclass)
          AND NOT row_security_active('work.members'::regclass)
          AND NOT row_security_active('work.source_snapshot'::regclass)
          AND NOT row_security_active('work.transfer_progress'::regclass)") || return 1
    test "$counts" = '0|0|0|0'
}
require_empty_trial
CANDIDATE="$SOCKET/candidate"
REPLICA="$SOCKET/replica"
mkdir -m 700 "$CANDIDATE"
conn="host=$SOCKET port=57543 user=stream_probe application_name=openmsp_probe requirepeer=$ACCOUNT require_auth=none passfile=$SOCKET/unused connect_timeout=5"
clean_pg "$BIN/pg_basebackup" -w -d "$conn" -D "$REPLICA" \
    --wal-method=stream --checkpoint=fast --manifest-checksums=SHA256
clean_pg "$BIN/pg_verifybackup" --exit-on-error "$REPLICA"
```

Require a [verified base backup](https://www.postgresql.org/docs/17/app-pgverifybackup.html) before modifying the copy. A valid backup manifest alone cannot establish that a later write reached the standby.

## Delay replay on purpose

The copy inherits the primary's socket directory. Give it a separate socket **before starting it**. Keep TCP disabled and use [standby mode](https://www.postgresql.org/docs/17/warm-standby.html) from the first startup.

```sh
touch "$REPLICA/standby.signal"
printf "unix_socket_directories = '%s'\nprimary_conninfo = '%s'\n" \
    "$CANDIDATE" "$conn" >> "$REPLICA/postgresql.conf"
stop_pair() {
    local failed=0
    if test -f "$REPLICA/postmaster.pid"; then
        clean_pg "$BIN/pg_ctl" -D "$REPLICA" -m fast -w stop || failed=1
    fi
    stop_trial || failed=1
    return "$failed"
}
trap stop_pair EXIT
clean_pg "$BIN/pg_ctl" -D "$REPLICA" -l "$CANDIDATE/server.log" -w start
candidate_query() (
    SOCKET=$CANDIDATE
    owner_psql qualification -At -c "$1"
)
require_candidate() {
    local result
    result=$(candidate_query "$1")
    test "$result" = "$2"
}
identity="SELECT system_identifier FROM pg_control_system()"
system_id=$(owner_psql qualification -At -c "$identity")
[[ $system_id =~ ^[0-9]+$ ]]
require_candidate "$identity" "$system_id"
location="SELECT current_setting('data_directory'), current_setting('unix_socket_directories'), pg_is_in_recovery()"
require_candidate "$location" "$REPLICA|$CANDIDATE|t"
candidate_query "SELECT pg_wal_replay_pause()"
```

Check the [replay state](https://www.postgresql.org/docs/18/functions-admin.html) before making any writes. Wait for `paused`. A pause request may still be pending. Repeat the layout and empty-table checks on the candidate. The temporary `SOCKET` assignment selects that server for just one function call.

```sh
wait_for_candidate() {
    local attempt value
    for attempt in {1..30}; do
        value=$(candidate_query "$1") || return 1
        if test "$value" = t; then return 0; fi
        sleep 1
    done
    return 1
}
wait_for_candidate "SELECT pg_get_wal_replay_pause_state() = 'paused'"
SOCKET="$CANDIDATE" require_empty_trial
```

## Locate the last confirmed write

**Keep both servers running and leave the `stop_pair` trap installed.** Use only the two command blocks below from the other guides. Skip their setup, shutdown and restart steps.

1. In the existing shell, run just the `stage_resume.blood` block from the [live interruption exercise](record-stream.md#live-interruption-exercise) once on the empty source. Require its success marker and one executed, passing test. Save the original `inventory` and `records` fingerprints outside both data directories.
2. Run `require_layout` on the source, then just the `check_return_owner` block from the [return inventory check](return-inventory.md#compare-the-two-observations). Supply the original inventory fingerprint. Require both values to equal 1 and the transaction to commit. Keep the function for the promoted server.

Stop all client work. Leave only the owner checks and the replication connection. Keep every writer stopped through promotion. Record the durable WAL position after the final commit.

```sh
source_path=$(owner_psql qualification -At -c "$location")
test "$source_path" = "$DATA|$SOCKET|f"
connections=$(owner_psql qualification -At -c "
    SELECT count(*) FROM pg_stat_activity
    WHERE datname = current_database() AND pid <> pg_backend_pid()")
test "$connections" = 0
fence=$(owner_psql qualification -At -c "SELECT pg_current_wal_flush_lsn()")
[[ $fence =~ ^[0-9A-F]+/[0-9A-F]+$ ]]
printf 'Last confirmed WAL position %s\n' "$fence"
caught_up="SELECT pg_is_in_recovery() AND pg_last_wal_replay_lsn() >= '$fence'::pg_lsn"
wait_for_candidate "SELECT pg_last_wal_receive_lsn() >= '$fence'::pg_lsn"
require_candidate "$caught_up" f
SOCKET="$CANDIDATE" require_empty_trial
candidate_query "SELECT pg_wal_replay_resume()"
wait_for_candidate "$caught_up"
wait_for_candidate "SELECT pg_get_wal_replay_pause_state() = 'not paused'"
```

The receiver reached the recorded position while the copy was still empty. Even after replay catches up, OpenMSP must refuse a server in recovery. PostgreSQL [does not support serializable transactions on a hot standby](https://www.postgresql.org/docs/18/hot-standby.html). Keep the original transaction checks intact.

```sh
expect_refusal() {
    local result status=0
    result=$(clean_pg timeout 60s ./bin/postgres-preflight \
        "$CANDIDATE" "$1" "$ACCOUNT" 2>&1) || status=$?
    test "$status" = 1
    test "$result" = 'PostgreSQL session verification failed.'
}
require_candidate "$location" "$REPLICA|$CANDIDATE|t"
expect_refusal "$ACCOUNT"
```

## Fence the original and promote the copy

**Promotion creates a new writable history.** Stop if you cannot keep the source offline. These checks rely on exclusive control of the local test environment. A missing socket alone cannot prevent another operator or a supervisor from starting a second writer.

```sh
stop_trial
require_stopped_source() {
    local status=0
    clean_pg "$BIN/pg_ctl" -D "$DATA" status >/dev/null 2>&1 || status=$?
    test "$status" = 3
    test ! -e "$DATA/postmaster.pid"
    test ! -e "$SOCKET/.s.PGSQL.57543"
    test ! -e "$SOCKET/.s.PGSQL.57543.lock"
}
require_stopped_source
require_candidate "$identity" "$system_id"
require_candidate "$location" "$REPLICA|$CANDIDATE|t"
require_candidate "$caught_up" t
SOCKET="$CANDIDATE" require_layout
clean_pg "$BIN/pg_ctl" -D "$REPLICA" -w promote
require_stopped_source
require_candidate "$identity" "$system_id"
require_candidate "$location" "$REPLICA|$CANDIDATE|f"
require_candidate "SELECT pg_current_wal_flush_lsn() >= '$fence'::pg_lsn" t
expect_refusal other_server
clean_pg timeout 60s ./bin/postgres-preflight "$CANDIDATE" "$ACCOUNT" "$ACCOUNT"
```

The wrong server account must fail. Require the [successful session message](postgres-preflight.md) for the correct one. Check [attachment, isolation and record format](postgres-runner.md#check-the-record-layout) again on the promoted server before trusting its inventory. Use the original inventory fingerprint when prompted. The subshell selects the new socket without changing the cleanup paths.

```sh
(
    SOCKET=$CANDIDATE
    require_layout
    check_return_owner
    unset OPENMSP_TEST_RECOVERY OPENMSP_TEST_MEASURE OPENMSP_TEST_CYCLES OPENMSP_TEST_INVENTORY OPENMSP_TEST_CHECKED_ALARM
    export OPENMSP_TEST_STREAM=1 OPENMSP_TEST_SOCKET="$SOCKET" OPENMSP_TEST_USER="$ACCOUNT"
    export BLOOD_NO_VERDICT_CACHE=1 LD_LIBRARY_PATH="$CLIENT_LIB"
    timeout 1800s blood test tests/postgres/stage_readback.blood --engine native --show-output
)
require_stopped_source
```

Require both owner checks to return 1 and commit. Apply only the [native readback criteria](return-records.md#read-back-a-populated-trial). Match **both** fingerprints to the source and use the pair shutdown below. A different receipt or even one failed check leaves the new copy unconfirmed.

## Stop both servers

```sh
stop_pair
require_stopped_source
test ! -e "$REPLICA/postmaster.pid"
test ! -e "$CANDIDATE/.s.PGSQL.57543"
trap - EXIT
```

After an error or interrupted shell, preserve both directories and logs. **Do not follow the single-server restart procedure.** From the private path you saved at setup, inspect `data` and `replica` separately with the matching `pg_ctl -D DIRECTORY status`. Check both sockets and server logs. Status 3 indicates a stopped server. Leave it stopped. Stop each remaining test server before investigating. Never restart the original as a writer or repeat a promotion whose outcome is uncertain. Start any new trial with a fresh pair.

The [identity model](postgres.md), [late receipt checks](return-inventory.md) and [record comparisons](return-records.md) cover the declared client and fixture states. This exercise demonstrates a manual switchover of a quiescent synthetic workload. It cannot establish automatic failover, survival of a host loss, production recovery times or parity for every command.
