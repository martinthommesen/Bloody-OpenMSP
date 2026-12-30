# Check a local PostgreSQL session

Use the [standalone check](../../adapters/database/postgres/client/preflight.blood) before loading synthetic data into a private qualification cluster. It verifies the peer, login and transaction on one connection. It leaves application tables, business records and service configuration untouched. The OpenMSP service still uses the [local store](../architecture.md#storage-protection).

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

After the [client identity checks](postgres.md), the [session](../../adapters/database/postgres/client/session.blood) starts a serializable, read-only transaction. Two fixed queries each require exactly one row. They check the transaction mode, row security, listener, absence of tenant and directory scopes, and database role restrictions. The check reports success only after commit and close. A failed check discards the connection. A pass leaves schema readiness, emptiness and storage behavior unverified. A successful check confers no authority on a later connection. The [synthetic staging command](stage-cli.md) repeats the checks in the actual write transaction before selecting a scope. It requires read-only mode to be off. The [stream](stage-stream.md) checks read-only mode during the initial progress inspection and write mode for every trial and commit.

## Verify the controls

These [tests](../../adapters/database/postgres/client/preflight_tests.blood) need no running database.

```sh
blood test adapters/database/postgres/client/preflight_tests.blood --engine native
blood test adapters/database/postgres/client --engine native
```

Require a nonempty exhaustive `Proved` verdict for `PostgresPreflight`. Twelve session replies, ten login replies and two transaction modes give 240 states and 5,520 transitions. The model checks the serializable BEGIN for both modes. It requires exact session and login rows, including read-only mode on for inspection and off for staging. Linux tests also check missing sockets, an ambient PostgreSQL variable and fixed failure output. The model excludes OS account discovery, native execution, server behavior, durability and concurrency.
