# Prepare a private target for one staging trial

Use an isolated, unprivileged Linux x86-64 account and a trusted local disk. Run these steps in **one fresh Bash shell** from the checkout root. The shell exits on error. Start without credentials, password files, `PG` variables or an active OpenMSP store. Use synthetic data only.

## Prepare the tools

Install the [pinned Blood toolchain and Linux dependencies](../toolchain.md), matching PostgreSQL server, client and libpq development files, GNU Coreutils, Bash and `jq`. Use one trusted PostgreSQL 17 or 18 installation throughout. Configure the build and runtime library paths for your checkout. Build all three programs **before** loading any application key.

```sh
set -euo pipefail
set +x
umask 077
test -z "${OPENMSP_SECRET-}"
mkdir -p bin
blood pkg fetch
blood build --dev -o openmsp
blood build openmsp.postgres.main --dev -o bin/postgres-preflight
(cd .agents/skills && blood pkg fetch && blood build pgprepare.main --dev -o ../../bin/prepare-stage)
```

## Start an empty cluster

The [preparer](prepare-stage.md) owns a fresh server until it shuts down. It creates the database and application role, runs [preflight](postgres-preflight.md), installs the [schema](../../adapters/database/postgres/schema.sql) and verifies the [record layout and grants](postgres-runner.md#check-the-record-layout) before accepting empty tables. Start that same cluster and check the peer and layout again.

Choose the absolute directories containing the server tools and client libraries. The example uses Debian paths. Run as the [unprivileged lab account](postgres-runner.md#exercise-the-private-database). This one OS account acts as both database owner and restricted application user through peer authentication on a private Unix socket. Keep it isolated from other users and services.

```sh
export LC_ALL=C
BIN=/usr/lib/postgresql/17/bin
CLIENT_LIB=/usr/lib/x86_64-linux-gnu
ACCOUNT=$(id -un)
test -z "${OPENMSP_SECRET-}"
notices=$(mktemp /tmp/openmsp-notices.XXXXXXXX)
printf 'Keep this private setup log %s\n' "$notices"
env -i PATH=/usr/bin:/bin LC_ALL=C TZ=UTC \
    ./bin/prepare-stage --synthetic "$BIN" "$CLIENT_LIB" "$ACCOUNT" >"$notices"
```

**Stop if preparation fails.** The first line records a reservation. Only exit 0 and the matching second line confirm a stopped, empty target. Keep the log and the original tool paths. Follow the [failure instructions](prepare-stage.md#if-preparation-stops) for an incomplete run.

```sh
load_target() {
    local fields
    fields=$(jq -ers --arg user "$ACCOUNT" '
        select(length == 2 and .[0].format == "openmsp-stage/1" and
          .[0].state == "RESERVED" and .[0].data == null and
          .[1].state == "STOPPED" and .[1].owner == $user and
          (.[0] | del(.data,.state)) == (.[1] | del(.data,.state))) |
        .[1] | [.socket,.root.device,.root.inode,.data.device,.data.inode] | @tsv
    ' "$notices") || return 1
    IFS=$'\t' read -r SOCKET root_device root_inode data_device data_inode <<<"$fields"
    [[ $SOCKET =~ ^/tmp/\.openmsp-stage\.blood-tmp-[0-9]+-[0-9]+$ ]] || return 1
    DATA="$SOCKET/data"
    same_target
}
same_target() {
    [[ -d $SOCKET && ! -L $SOCKET && -d $DATA && ! -L $DATA ]] &&
        [[ $(stat -c '%u:%a:%d:%i' "$SOCKET") == "$EUID:700:$root_device:$root_inode" ]] &&
        [[ $(stat -c '%u:%a:%d:%i' "$DATA") == "$EUID:700:$data_device:$data_inode" ]]
}
clean_pg() {
    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$SOCKET" \
        LD_LIBRARY_PATH="$CLIENT_LIB" "$@"
}
owner_psql() {
    local database=$1
    shift
    clean_pg "$BIN/psql" -X -w -P pager=off -v ON_ERROR_STOP=1 \
        -h "$SOCKET" -p 57543 -U "$ACCOUNT" \
        -d "dbname=$database requirepeer=$ACCOUNT require_auth=none passfile=$SOCKET/unused connect_timeout=5" "$@"
}
require_layout() {
    local result
    if result=$(owner_psql qualification -Atqc \
        'SELECT attached::text, isolated::text, record_format FROM work.record_layout') &&
        test "$result" = 'true|true|record-qualification/12'; then
        return 0
    fi
    printf '%s\n' 'Could not confirm the required record layout.' >&2
    return 1
}
stop_trial() {
    same_target || return 1
    if test -f "$DATA/postmaster.pid"; then
        clean_pg "$BIN/pg_ctl" -D "$DATA" -m fast -w stop
    fi
}
load_target
for marker in "$DATA/postmaster.pid" "$SOCKET/.s.PGSQL.57543" "$SOCKET/.s.PGSQL.57543.lock"; do
    [[ ! -e $marker && ! -L $marker ]]
done
trap stop_trial EXIT
clean_pg "$BIN/pg_ctl" -D "$DATA" -l "$SOCKET/server.log" -w start
clean_pg timeout 60s ./bin/postgres-preflight "$SOCKET" "$ACCOUNT" "$ACCOUNT"
require_layout
```

The preflight must print `PostgreSQL peer and read-only transaction verified.` and exit 0. The owner check `require_layout` must exit 0 silently. It requires exactly one row with both flags true and `record_format` equal to `record-qualification/12`. A missing column, empty format or other mismatch stops the trial before you load a key, even if all four tables appear empty.

Preserve older targets. The [record format](../../adapters/database/postgres/records.blood) also determines the stored company and row identifiers. Never edit a constraint or view to make a target pass. For a new trial, prepare a fresh cluster with the current schema. Keep the layout and permissions fixed unless the exercise explicitly changes them.

Keep this shell and its functions for the [staging command](stage-cli.md#install-and-repeat) and [owner check](stage-owner.md). Each new application connection still checks its peer, login and transaction settings.

## Recover an interrupted shell

A failed startup wait can leave the server running even if the exit trap tried to stop it. Keep the original directory and check the server status and identity before attempting a restart. Follow the same steps if the **shell itself** ended during a transfer. Never rerun preparation to resume a transfer. In a fresh credential-free Bash shell, restore the original shell settings, working directory, trusted `BIN`, `CLIENT_LIB`, `ACCOUNT` and private `notices` path. Confirm the OS account with `id -un`. Restore all six function definitions from `load_target` through `stop_trial` and run only `load_target`. It must verify both directory identities and permissions before you access this cluster.

Capture the [server status](https://www.postgresql.org/docs/18/app-pg-ctl.html) without exiting the shell when the server is stopped.

```sh
trial_status=0
clean_pg "$BIN/pg_ctl" -D "$DATA" status || trial_status=$?
printf 'Cluster status %s\n' "$trial_status"
```

- **0** means the server is running. Confirm its data directory and socket match this trial before restoring the exit trap.
- **3** means the server is stopped. Verify clean shutdown and that no process owns the data directory. Restore the exit trap and run only the original `pg_ctl` start command.
- **Any other status** or uncertainty about the server's identity or shutdown requires investigation. Do not start a second server.

Repeat the preflight and `require_layout` against the same target. Skip role, database and schema creation. After both checks pass, follow the interruption procedure for the original [atomic import](record-stage.md#handle-an-interruption) or [stream](stage-stream.md#recover-an-interrupted-stream).

## Stop the cluster

Run this in the same shell after both checks or when abandoning a trial.

```sh
unset stage_key OPENMSP_SECRET
stop_trial
test ! -e "$DATA/postmaster.pid"
trap - EXIT
```

The exit trap attempts a fast stop on ordinary shell exit. An interrupted shell can leave a server running. If that happens, read the exact socket directory from the private setup log. As the original account, use the same trusted `pg_ctl` with `-D` pointing to its `data` subdirectory. Check `status` and confirm the process and data directory before issuing `-m fast -w stop`. A missing client connection alone cannot establish shutdown.

Preserve the source, target and private logs if a result needs investigation. Never reuse an incompletely initialized cluster or remove a running server's directory. After confirming shutdown and recording the result, retire only the disposable trial directory according to your local data policy.
