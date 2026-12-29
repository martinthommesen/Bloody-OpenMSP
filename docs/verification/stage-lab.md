# Prepare a private target for one staging trial

Use an isolated, unprivileged Linux x86-64 account and a trusted local disk. Run these steps in **one fresh Bash shell** from the checkout root. The shell exits on error. Start without credentials, password files, `PG` variables or an active OpenMSP store. Use synthetic data only.

## Prepare the tools

Install the [pinned Blood toolchain and Linux dependencies](../toolchain.md), matching PostgreSQL server, client and libpq development files, GNU Coreutils and Bash. Use PostgreSQL 17 or 18 for the whole trial. Set linker and runtime paths for the build as needed. Build both programs **before** loading a key.

```sh
set -euo pipefail
set +x
umask 077
test -z "${OPENMSP_SECRET-}"
mkdir -p bin
blood pkg fetch
blood build --dev -o openmsp
blood build openmsp.postgres.main --dev -o bin/postgres-preflight
```

## Start an empty cluster

Set `BIN` to the absolute directory containing `postgres`, `initdb`, `pg_ctl` and `psql`. Set `CLIENT_LIB` to the matching directory containing `libpq.so.5`. The example uses Debian paths. Use only trusted tools and libraries. Check the [account requirements](postgres-runner.md#exercise-the-private-database) before starting.

This example creates a new directory under sticky `/tmp`. Keep the printed path private. Save it with the selected tool and client library paths in case you need to reopen the same trial. The server listens only inside that directory. The same OS user connects as the database owner for setup and as the restricted `openmsp` role for staging. Use neither identity for a shared service.

```sh
export LC_ALL=C
BIN=/usr/lib/postgresql/17/bin
CLIENT_LIB=/usr/lib/x86_64-linux-gnu
ACCOUNT=$(id -un)
test "$(id -u)" -ne 0
[[ $ACCOUNT =~ ^[a-zA-Z_][a-zA-Z0-9_-]{0,62}$ ]]
[[ $ACCOUNT != root && $ACCOUNT != openmsp && $ACCOUNT != pg_* ]]
test -z "${OPENMSP_SECRET-}"
SOCKET=$(mktemp -d /tmp/openmsp-stage.XXXXXXXX)
DATA="$SOCKET/data"
printf 'Private trial directory %s\n' "$SOCKET"
clean_pg() {
    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$SOCKET" \
        LD_LIBRARY_PATH="$CLIENT_LIB" "$@"
}
clean_pg "$BIN/initdb" -D "$DATA" --username="$ACCOUNT" --encoding=UTF8 \
    --no-locale --data-checksums --auth-local=peer --auth-host=reject
cat > "$DATA/postgresql.conf" <<CONFIG
listen_addresses = ''
unix_socket_directories = '$SOCKET'
unix_socket_permissions = 0700
port = 57543
jit = off
shared_buffers = '32MB'
max_connections = 20
fsync = on
full_page_writes = on
synchronous_commit = on
log_statement = 'none'
log_min_error_statement = 'panic'
log_parameter_max_length = 0
log_parameter_max_length_on_error = 0
CONFIG
printf 'application %s openmsp\n' "$ACCOUNT" > "$DATA/pg_ident.conf"
cat > "$DATA/pg_hba.conf" <<RULES
local qualification openmsp peer map=application
local all "$ACCOUNT" peer
local all all reject
host all all all reject
RULES
stop_trial() {
    if test -f "$DATA/postmaster.pid"; then
        clean_pg "$BIN/pg_ctl" -D "$DATA" -m fast -w stop
    fi
}
trap stop_trial EXIT
clean_pg "$BIN/pg_ctl" -D "$DATA" -l "$SOCKET/server.log" -w start
owner_psql() {
    local database=$1
    shift
    clean_pg "$BIN/psql" -X -w -P pager=off -v ON_ERROR_STOP=1 \
        -h "$SOCKET" -p 57543 -U "$ACCOUNT" \
        -d "dbname=$database requirepeer=$ACCOUNT require_auth=none passfile=$SOCKET/unused connect_timeout=5" "$@"
}
owner_psql postgres \
    -c 'CREATE ROLE openmsp LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOREPLICATION NOBYPASSRLS' \
    -c 'CREATE DATABASE qualification TEMPLATE template0' \
    -c 'REVOKE ALL ON DATABASE qualification FROM PUBLIC' \
    -c 'GRANT CONNECT ON DATABASE qualification TO openmsp'
clean_pg timeout 60s ./bin/postgres-preflight "$SOCKET" "$ACCOUNT" "$ACCOUNT"
owner_psql qualification -f adapters/database/postgres/schema.sql
```

Require a successful [preflight](postgres-preflight.md), a final schema `COMMIT` and no errors. Keep this shell and its variables for the [staging command](stage-cli.md#install-and-repeat) and [owner check](stage-owner.md). The preflight does not authenticate a later session. The command checks the peer and role again.

## Recover an interrupted shell

A failed stage call leaves the interactive shell available. If the **shell itself** ended, keep the original directory. Never run the creation block again to resume a trial. In a fresh credential-free Bash shell, repeat the shell settings from the build block, then restore the same `BIN`, `CLIENT_LIB`, `ACCOUNT`, `SOCKET` and `DATA` settings and the three function definitions above. Verify the saved paths, ownership, permissions and account before accessing the cluster.

Capture the [server status](https://www.postgresql.org/docs/18/app-pg-ctl.html) without exiting the shell when the server is stopped.

```sh
trial_status=0
clean_pg "$BIN/pg_ctl" -D "$DATA" status || trial_status=$?
printf 'Cluster status %s\n' "$trial_status"
```

- **0** means the server is running. Confirm its data directory and socket match this trial before restoring the exit trap.
- **3** means the server is stopped. Verify clean shutdown and that no process owns the data directory. Restore the exit trap and run only the original `pg_ctl` start command.
- **Any other status** or uncertainty about the server's identity or shutdown requires investigation. Do not start a second server.

Repeat the preflight against the same target. Skip role, database and schema creation. After all checks pass, follow the interruption procedure for the original [atomic import](record-stage.md#handle-an-interruption) or [stream](stage-stream.md#recover-an-interrupted-stream).

## Stop the cluster

Run this in the same shell after both checks or when abandoning a trial.

```sh
unset stage_key OPENMSP_SECRET
stop_trial
test ! -e "$DATA/postmaster.pid"
trap - EXIT
```

The exit trap attempts a fast stop on ordinary shell exit. An interrupted shell can leave a server running. If that happens, locate the exact private path printed at startup. As the original account, use the same trusted `pg_ctl` with `-D` pointing to its `data` subdirectory. Check `status` and confirm the process and data directory before issuing `-m fast -w stop`. A missing client connection alone cannot establish shutdown.

Preserve the source, target and private logs if a result needs investigation. Never reuse an incompletely initialized cluster or remove a running server's directory. After confirming shutdown and recording the result, retire only the disposable trial directory according to your local data policy.
