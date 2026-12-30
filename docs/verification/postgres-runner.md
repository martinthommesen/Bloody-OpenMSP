# Compare alarms after restart and logical restore

Run the [runner checks](../../.agents/skills/guide-setup/postgres_model.blood) from the checkout root with the [pinned compiler](../toolchain.md). These tests work without a database.

```sh
cd .agents/skills
blood test guide-setup/postgres_model.blood --engine native
cd ../..
```

## Exercise the private database

Use an unprivileged Linux x86-64 account, a trusted checkout and matching PostgreSQL 17 or 18 server, client and [libpq](postgres.md) installations. Keep credentials and customer data out of the environment. Use only the synthetic fixture. PostgreSQL warns that [restoring a dump can execute code chosen by the source administrator](https://www.postgresql.org/docs/18/app-pgrestore.html). The [runner](../../.agents/skills/guide-setup/try_postgres.blood) accepts no archive, data directory, connection string or extra database flags.

Check your account with `/usr/bin/id -un`. The runner requires that exact username. Use 1 to 63 ASCII characters starting with a letter or underscore. Later characters can also be digits or hyphens. The runner rejects `root`, `openmsp` and names starting with `pg_`. If your name falls outside these rules, run the comparison under a different unprivileged account.

Supply an absolute directory containing `initdb`, `postgres`, `psql`, `pg_dump` and `pg_restore`, followed by your OS username. Configure your runtime and linker paths for the source libpq. To exercise both clusters with a Debian installation of PostgreSQL 17, run this from the checkout root.

```sh
blood run .agents/skills/guide-setup/try_postgres.blood -- /usr/lib/postgresql/17/bin "$(id -un)"
```

For a separate target installation, append its absolute binary directory. The runner accepts any patch release within the same major version, or a logical upgrade from 17 to 18. It rejects a transfer from PostgreSQL 18 to 17 before initialization.

```sh
blood run .agents/skills/guide-setup/try_postgres.blood -- /opt/pgsql17/bin "$(id -un)" /opt/pgsql18/bin
```

Use a target with its own matching libpq. For distinct binary directories the runner puts [the target’s library directory](https://www.postgresql.org/docs/18/app-pgconfig.html) first in the target library paths. It expects `pg_config --libdir` to locate both `libpq.so` and `libpq.so.5`. Multiple server packages can share a single system libpq. Check both the server and the library versions before interpreting the result.

The runner prints two private directories under `/tmp` before launching any server. Record both paths. Each cluster uses checksums and synchronous writes, a private Unix socket on port 57543, peer authentication and no TCP listener. The owner and the restricted `openmsp` role map to the same OS account. No child inherits ambient `PG` variables. Only the native test commands receive Blood’s build and package cache settings, including `BLOOD_CACHE_DIR` and `BLOOD_PKG_CACHE`.

1. The owner installs the [schema](../../adapters/database/postgres/schema.sql) in the fresh source database `qualification`. The restricted role runs the [temporary comparisons](../../tests/postgres/temporary.blood) for finance, services, saved reply capacity and calendar failures. The owner checks that `work.source_snapshot`, `work.records` and `work.members` are all empty before the [alarm test](../../tests/postgres/live.blood) installs the durable fixture as the restricted role.
2. After a confirmed shutdown the runner starts a new server on the original data directory and repeats only the alarm test with `OPENMSP_TEST_RECOVERY=reopen`. It runs a separate [rollback check](#check-rollback-after-restart) and verifies the record counts. Only then does it use [the target installation’s dump tool](https://www.postgresql.org/docs/18/upgrading.html) with [quoted identifiers](https://www.postgresql.org/docs/18/app-pgdump.html) to create a private custom archive. The stored record payloads stay encrypted. The archive also contains schema and index metadata.
3. After stopping the source the runner initializes the target independently. It creates the restricted role and an empty database from `template0`, revokes public access to that database and grants the role `CONNECT`. It restores the archive in [one transaction](https://www.postgresql.org/docs/18/app-pgrestore.html) and runs the same recovery check against the target. The target receives its tables, policies and schema, table and column grants from the dump.

Each phase checks the server and peer identities, restricted login and [delegated privileges](https://www.postgresql.org/docs/18/functions-info.html). It verifies that row security is enabled on records and memberships. The fresh fixture also exercises access across companies. The expected grants are database connect, schema usage, select and insert on `work.records`, `work.members` and `work.source_snapshot`, and update only on `work.records.revision` and `work.records.sealed`. Extra grants to other roles or `PUBLIC`, grant options and membership of the application login in another role fail the check.

After the native tests in each phase, the owner checks the private database for exactly one source snapshot, three alarms, two deliveries, at least four saved replies, membership for every alarm and a subscription membership. The first run sets the exact totals for records, saved replies and memberships. Both recovery runs must match those totals. The live test also checks the replayed data.

The owner query computes a SHA-256 digest of the UTF-8 bytes of the [sealed source header](record-order.md#retry-an-interrupted-import). The runner keeps the first digest in memory and checks it after restart and restore. The header must remain identical even when all totals match. A missing, malformed or different digest stops the run at `Records`. The runner prints neither the header nor its digest. This comparison covers one run. A newly created v25 fixture has fresh encryption and its own snapshot ID.

Look for `PostgreSQL alarm comparison passed.` and `executed=1 passed=1` for each of the three main runs. All three must report zero failures, skips, refusals and cache hits. The separate temporary and rollback checks must also pass. They leave the main counts unchanged.

The temporary comparisons and alarm import each have their own native test deadline. `Controls` requires one uncached direct pass with the exact line `PostgreSQL temporary checks verified.` in private child output. `Empty` checks for rows across all tenants. A failure at either stage stops the run before alarm installation. Neither recovery phase runs the temporary comparisons.

The [alarm test](../../tests/postgres/live.blood) can pass offline when the database profile is absent. The runner captures `--show-output` and checks the exact direct native test name, summary and one line printed only after the database assertions finish. The fresh run prints `PostgreSQL fresh alarms verified.` or the requested measurement. Reopen and restore each print `PostgreSQL recovered alarms verified.` to the runner. A summary alone cannot establish that the database was read.

## Check rollback after restart

Allow for a deliberate 12-second pause on the reopened source. The runner invokes the [timeout test](../../tests/postgres/rollback_timeout.blood) once, after the main recovery test and before the owner checks counts or creates a dump. It runs with or without paired timings. The fresh and restored phases skip it.

The runner calls `blood test tests/postgres/rollback_timeout.blood --engine native --show-output` with the source socket, OS account and `OPENMSP_TEST_RECOVERY=reopen`. It omits the measurement flag.

1. The test checks the [read-only session](postgres-preflight.md#check-the-current-transaction), `idle_in_transaction_session_timeout=10s` and `transaction_timeout=30s`. It verifies two deliveries, one sending and one pending, and saves an ordinary `ListAlarms` reply with three alarms for an Acme administrator.
2. The administrator requests a minimum sequence beyond the stored checkpoint. After rollback the command must return 409 `aborted` with `replica behind requested sequence`.
3. The test repeats that request and pauses after reading the checkpoint. The timed call must take more than 10 and less than 30 seconds. The client can no longer confirm rollback, so the command must return 503 `store_unavailable`. A second 409 fails the check.
4. A fresh connection must return the same ordinary list reply. The test compares the source header, the [records visible under Acme’s selection](record-scope.md) and Acme’s list members with their earlier values.

The runner requires one uncached direct native pass and the exact line `PostgreSQL command rollback timeout verified.` in the private child output. A passing test with the database disabled cannot supply the marker. A missing or wrong marker, a failed test or a timeout stops the run before the owner inventory and dump. The runner identifies the `Rollback` stage of the `Reopen` phase and keeps child output private. This check exercises [command completion](records.md#wait-for-transaction-completion) on one idle connection. It excludes lost commit replies and normal service latency.

## Check the test profile

The runner supplies the private socket and OS account to its child tests. Use the runner for live checks. When running the [native alarm test](../../tests/postgres/live.blood) directly without a database, unset all four variables below. The profile reader returns 400 for an incomplete connection pair, an empty value, invalid UTF-8 or an unknown selector.

| Child setting | Meaning |
| --- | --- |
| `OPENMSP_TEST_SOCKET`, `OPENMSP_TEST_USER` | Both are required for a database run. By themselves they select a fresh import. |
| `OPENMSP_TEST_RECOVERY=reopen` | Check existing data after restart or restore. Only the runner’s reopened source phase also invokes the timeout test. |
| `OPENMSP_TEST_MEASURE=1` | Measure a fresh comparison. Combining this with recovery is invalid. |

Run the [profile model](../../tests/state/record_read_admission.blood) from the checkout root without a database.

```sh
blood test tests/state/record_read_admission.blood --engine native
```

Require exhaustive `Proved` with 256 states and 4,096 generated edges. For each setting, try absence, the fixture value, an empty value or one invalid UTF-8 byte. Replace one setting per step, including retries and corrections. The profile reader must skip the database for one combination, select the exact socket, account, port and mode for three, and reject the other 252 with status 400. The two auxiliary selectors must also reject all 252 invalid combinations and stay offline without a profile. The temporary selector accepts only the two fresh profiles. The rollback selector accepts only the recovery profile. Both must return exactly the same connection settings as the alarm test. The model uses a simulated environment and excludes arbitrary input bytes, host permissions and connections.

## Collect paired timings

To measure the fresh fixture, set `OPENMSP_TEST_MEASURE=1` on the runner. Leave it unset for an ordinary comparison. Any other value fails before setup.

```sh
OPENMSP_TEST_MEASURE=1 blood run .agents/skills/guide-setup/try_postgres.blood -- /usr/lib/postgresql/17/bin "$(id -un)"
```

The runner passes the measurement option only to the fresh alarm test. The runner requires one passing test, six warmup pairs and 36 measured pairs. It checks the order, matching results, valid clocks, unchanged data and 14 expected refusals across the two stores. Each duration is a whole number of microseconds from a 64-bit unsigned nanosecond interval. A positive interval shorter than one microsecond reports zero. A value above 18,446,744,073,709,551 is impossible. After both recovery checks and cleanup pass, it prints one `OPENMSP_MEASURE=` line containing the validated JSON timings and counters. It discards child diagnostics. These measurements describe six operations on this fixture.

## If the runner is interrupted

An interruption can leave a postmaster running after the launcher exits. An uncertain shutdown or changed directory identity also leaves private files behind. Do not restart a retained cluster or reuse its archive.

1. Check both recorded paths as the account that started the comparison. Set `ROOT` to one exact printed directory and `BIN` to its matching trusted binary directory. Check `stat -c '%d %i %U %a %F' "$ROOT"` against the printed device and inode. Require that account as owner, mode 0700 and a directory with no symbolic links.
2. For an initialized cluster, run `"$BIN/pg_ctl" -D "$ROOT/data" status`. Check the [reported PID and command](https://www.postgresql.org/docs/18/app-pg-ctl.html) against the running process owner, `/proc/PID/exe`, the exact `-D` directory and the socket directory in `$ROOT/data/postmaster.pid`. Verify the launcher and its test have exited. A PID file alone cannot establish identity.
3. Only if every check agrees, request [fast shutdown](https://www.postgresql.org/docs/18/server-shutdown.html) with `"$BIN/pg_ctl" -D "$ROOT/data" -m fast -w -t 60 stop`. Confirm the process, PID file and `$ROOT/.s.PGSQL.57543` have disappeared. Remove only the verified, unused directories belonging to this invocation. If ownership, process identity or shutdown remains uncertain, leave the files in place and involve the host administrator.

## What the model proves

`PostgresQualification` requires a nonempty exhaustive `Proved` result across 230 states and 1,150 generated edges. The fresh phase has nine stages, including `Controls` and `Empty` between `Client` and `Live`. Reopen and restore each have seven stages. The model exercises each phase with measurement on and off. The reopened sequence places `Rollback` between `Live` and `Records`, followed by `Dump`. Each action supplies a valid reply, nonzero exit, timeout, missing result or wrong reply for one stage. The two archive tools normally produce no output, so the missing case simulates an I/O failure for those commands. Each state checks the production command order, installed tool selection, role, database, forwarded paths, recovery and measurement flags, counted success and refusal at the first bad step. It also checks clean exit, uncertain exit and stale PID and socket markers with a simulated filesystem. The wrong-reply cases for `Controls` and `Live` also reject a bare summary, an incompatible phase or measurement, the wrong test, a cached result and extra output. The [runner tests](../../.agents/skills/guide-setup/postgres_model.blood) separately reject a changed test name, missing marker, extra output or a cached result from the rollback check.

With measurement enabled, the model rejects a final reading one microsecond above the representable limit on either store. The runner tests also check zero, the last representable value and the largest unsigned 64-bit input. These checks cover report consistency. They cannot establish that the host clock was accurate.

In each recovery phase the model supplies a wrong inventory twice. One case changes only the record count. The other changes only the header digest while keeping all counts fixed. Both must stop at `Records` and preserve the fresh inventory. The parser tests also require exactly 64 lowercase hexadecimal characters for the digest.

`PostgresArchive` requires `Proved` across eight states and 64 generated edges. Each action supplies a file metadata report. The production check accepts only the populated private file with the original identity. It rejects an empty file, directory, wider permissions, another link, replacement file, changed device or missing identity. A simulated reservation also checks that an existing file survives a second attempt.

`PostgresCleanup` requires `Proved` across six states and 36 generated edges. For each directory observation it tries success, a failed comparison with confirmed shutdown and an uncertain shutdown. Removal requires a confirmed stop and the original private directory. A missing initial identity, replacement, wider permissions, unknown current identity or failed metadata read keeps the files. On POSIX the model checks actual removal or retention of a marker on a simulated disk. On Windows it checks the same decision with simulated metadata because Blood’s simulated paths use POSIX spelling.

The models exclude actual process startup and shutdown, SQL execution, host permissions and storage durability. A successful live run covers the chosen versions, an orderly restart and a logical restore of this fixture. It leaves crash recovery, remote databases, failover, arbitrary backups and production upgrades unverified.
