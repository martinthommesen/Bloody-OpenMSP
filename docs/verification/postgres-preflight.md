# Check a local PostgreSQL session

Use the [standalone check](../../adapters/database/postgres/client/preflight.blood) before loading synthetic data into a private qualification cluster. It verifies the peer, login and transaction on one connection. It leaves application tables, business records and service configuration untouched. The ordinary OpenMSP executable still uses the [local store](../architecture.md#storage-protection).

## Prepare the connection

Use an unprivileged Linux x86-64 account, the [pinned toolchain](../toolchain.md) and matching PostgreSQL and libpq majors, either 17 or 18. Start with a clean environment without any `PG`-prefixed variables. Supply no credentials. Keep the server, client library and [private Unix socket directory](postgres.md#qualify-each-linux-pair-independently) under trusted control.

The server must already listen on the private socket at port 57543 with TCP disabled. Use peer authentication to map your OS account to the `openmsp` login in the empty `qualification` database. The login needs `CONNECT`, no memberships and no administrative, inheritance, replication or row-security bypass rights. A separate role owns the database. Neither `CREATE` nor `TEMPORARY` may be available to the login, including through public grants.

## Run the check

From the repository root, build a separate binary. Replace the example socket directory and server OS account. The last argument is your current OS account. Use an external deadline for synchronous native calls.

```sh
mkdir -p bin
blood build openmsp.postgres.main --dev -o bin/postgres-preflight
timeout 60s ./bin/postgres-preflight /run/qualification postgres "$(id -un)"
```

Accept only exit 0 and `PostgreSQL peer and read-only transaction verified.` Exit 2 indicates unsupported host, account or arguments. Exit 1 indicates a failed check or output error. Treat a timeout as unverified. The check prints no supplied values or server diagnostics.

## Check the current transaction

After the [client identity checks](postgres.md), the standalone check starts a serializable, read-only [transaction](../../adapters/database/postgres/client/session.blood). It reports success only after commit and close. A failed check discards the connection. A pass leaves schema readiness, emptiness and storage behavior unverified.

[`check_qualification(mut s,read_only)`](../../adapters/database/postgres/client/preflight.blood) borrows the open session before any company or directory selection. Two fixed queries each require exactly one row. They check serializable isolation, the expected read-only setting, row security, an empty listener address list, SQL NULL (absent) tenant and directory settings, and the restricted login. Connection admission treats an absent or empty placeholder as clear, but this qualification check is stricter and requires both settings to be NULL. The caller retains responsibility for completing the transaction and closing the session.

Connection admission requires the exact `peer:<client>` system user before this check. The public standalone check is one consumer: `check_installation` starts a serializable, read-only transaction, calls `check_qualification(mut s,true)` before commit and close, and never selects tenant or directory scopes. The standalone check and the [rollback evidence reads](../../tests/postgres/rollback_timeout.blood) require `transaction_read_only=on`. Fresh alarm commands choose `on` for `GetAlarm` and `ListAlarms` and `off` for `AcknowledgeAlarm`, `ClaimDelivery` and `CompleteDelivery`, and run `check_qualification` before selecting tenant or directory scopes. A pre-existing application scope is refused as 503 `store_unavailable`. The [alarm importer](../../adapters/database/postgres/bootstrap.blood) checks its own transaction with `transaction_read_only=off`, even when reconciling an unchanged import. A caller that uses the shared check for another transaction owns its matching mode, must call it before selecting any company or directory scope, and must complete or discard the transaction. A previous standalone pass cannot authorize a later transaction.

## Verify the controls

These [tests](../../adapters/database/postgres/client/preflight_tests.blood) need no running database.

```sh
blood test adapters/database/postgres/client/preflight_tests.blood tests/state/postgres/preflight.blood --engine native
blood test adapters/database/postgres/client tests/state/postgres --engine native
```

The [PostgresPreflight](../../tests/state/postgres/preflight.blood) model checks that both transaction modes retain serializable isolation, only the requested mode adds read-only access and only exact session and login rows pass. Linux tests also check missing sockets, an ambient PostgreSQL variable and fixed failure output. The model excludes OS account discovery, native execution, server behavior, durability and concurrency.

## Exercise a real peer

Use only a disposable Linux cluster prepared as [above](#prepare-the-connection). For this test the same unprivileged OS account must run PostgreSQL and Blood. The administrator of the synthetic cluster maps that account to the restricted `openmsp` login. Use a new private socket directory and leave all `PG*` environment variables unset. The [Linux job](../../.github/workflows/blood.yml) shows the complete setup and teardown.

From the checkout root, replace the socket directory with your fixture's path.

```sh
OPENMSP_TEST_PEER_SOCKET=/run/qualification OPENMSP_TEST_PEER_USER="$(id -un)" \
  BLOOD_NO_VERDICT_CACHE=1 timeout 10m blood test adapters/database/postgres/client/peer_tests.blood \
  tests/state/postgres/peer_selection.blood --engine native --show-output
```

Require two passing tests, no skips or refusals and a line beginning `PostgreSQL peer fixture passed with libpq` followed by the loaded library version. The [native test](../../adapters/database/postgres/client/peer_tests.blood) checks a real read-only commit, refuses wrong client and server identities, pre-start query or commit with successful cleanup, mismatched results, and nonempty tenant or directory or `row_security=off` settings, while accepting clean empty placeholders using only the identity query and its scope flags (never raw setting values). It observes socket readable or hangup readiness within 5s for a private 100ms idle transaction timeout, requires failed cleanup, preserves an earlier failure when deferred cleanup fails, and opens a new session after rollback. Each dirty-scope probe is a separate disposable connection with no `BEGIN` or `COMMIT`, and no command is sent after commit. A readiness timeout itself fails; the socket observation does not prove server state beyond close failure. CI also checks two commits and one rollback in the disposable server log, checks for remaining sessions, runs the separate executable and stops the server.

CI also builds `openmsp.postgres.main --release`, checks which `libpq.so.5` the loader selects and runs the optimized binary against the same disposable peer. The development and optimized preflights must each emit exactly the success line with empty standard error. Including the fixture, the log must now contain four commits and no qualification session may remain open.

With both settings absent, the offline tests still check invalid selections and give no evidence of a live session. Supplying only one setting fails. The [PeerSelection](../../tests/state/postgres/peer_selection.blood) model checks that only a complete valid pair can enable the fixture. This model excludes the host environment, database calls and process cleanup.
