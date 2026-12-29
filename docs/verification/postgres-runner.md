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

1. The owner installs the [schema](../../adapters/database/postgres/schema.sql) in the fresh source database `qualification`. The [live test](../../tests/postgres/live.blood) uses the restricted role.
2. After a confirmed shutdown the runner starts a new server on the original data directory and repeats the native selection with `OPENMSP_TEST_RECOVERY=reopen`. It then uses [the target installation’s dump tool](https://www.postgresql.org/docs/18/upgrading.html) with [quoted identifiers](https://www.postgresql.org/docs/18/app-pgdump.html) to create a private custom archive. The stored record payloads stay encrypted. The archive also contains schema and index metadata.
3. After stopping the source the runner initializes the target independently. It creates the restricted role and an empty database from `template0`, revokes public access to that database and grants the role `CONNECT`. It restores the archive in [one transaction](https://www.postgresql.org/docs/18/app-pgrestore.html) and runs the same recovery check against the target. The target receives its tables, policies and schema, table and column grants from the dump.

Each phase checks the server and peer identities, restricted login and [delegated privileges](https://www.postgresql.org/docs/18/functions-info.html). It verifies that row security is enabled on records and memberships. The fresh fixture also exercises access across companies. The expected grants are database connect, schema usage, select and insert on `work.records`, `work.members` and `work.source_snapshot`, and update only on `work.records.revision` and `work.records.sealed`. Extra grants to other roles or `PUBLIC`, grant options and membership of the application login in another role fail the check.

After **each** native run the owner checks the private database for exactly one source snapshot, three alarms, two deliveries, at least four saved replies, membership for every alarm and a subscription membership. The first run sets the exact totals for records, saved replies and memberships. Both recovery runs must match those totals. This catches an empty first run and count changes after recovery while allowing further receipts in the source fixture. The live test must also check the replayed data.

Look for `PostgreSQL alarm comparison passed.` and equal positive execution and pass counts per run. All three runs must report zero failures, skips, refusals and cache hits.

## Collect paired and concurrent timings

To measure the fresh fixture, set `OPENMSP_TEST_MEASURE=1` on the runner. Leave it unset for an ordinary comparison. Any other value fails before setup.

```sh
OPENMSP_TEST_MEASURE=1 blood run .agents/skills/guide-setup/try_postgres.blood -- /usr/lib/postgresql/17/bin "$(id -un)"
```

Only the fresh native run receives the option and `--show-output`. The runner requires one passing test with both groups of readings. After both recovery checks and cleanup pass, it prints one `OPENMSP_MEASURE=` line. Its JSON object contains `paired` followed by `competition`. The runner checks the exact encoding and discards child diagnostics.

- `paired` covers [seven workloads](record-measure.md) in seven warmup pairs and 42 measured pairs. Read `elapsed_us` in microseconds. The runner checks the order, matching results, valid clocks, unchanged data and 14 expected refusals across the two stores.
- `competition` covers four PostgreSQL reads in separate sessions. The report lists `AcmeFirst`, `WestFirst`, `AcmeSecond` and `AcmePage` in that order, regardless of completion order. The first three look up tickets. The last reads a page of alarms. Each read must commit with status 200 and match its complete reference reply. Both groups must report valid results and unchanged data.

Compare timings within each group. The [paired test](../../tests/postgres/measure.blood) rounds each positive nanosecond interval down to whole microseconds. A call under one microsecond can therefore report zero. The largest interval on an unsigned 64-bit clock gives 18,446,744,073,709,551 microseconds.

The [concurrent test](../../tests/postgres/competition.blood) reports nanoseconds. Its `total_ns` includes opening four connections in sequence, running the batch and closing the connections. The batch must start after tick zero, so its total cannot exceed 18,446,744,073,709,551,614 nanoseconds. The required `open_ns` and `close_ns` measure those two connection phases once per batch. Both must be positive and leave time for the transactions.

Each `offset_ns` runs from the batch start to the client’s scope check. Each positive `elapsed_ns` starts with that check and includes `BEGIN`, checks for a read-only session with cleared scopes, the command and `COMMIT`. A read may start exactly at `open_ns` and finish exactly at `total_ns - close_ns`. A read that enters either connection phase invalidates the report. The runner recomputes `cross_company_overlap` and requires it to be true exactly when West and at least one Acme read shared positive time on the client clock. One batch cannot establish fairness or throughput.

The collector accepts at most 13,722 bytes per report line including the prefix and excluding the line feed. The 98 microsecond readings can each use 17 digits and `total_ns` can use 20. The two connection phases together can use 39 digits, as can each of the four offset and duration pairs. Each sum must fit in the batch duration. The rest of the line takes 11,841 bytes with `cross_company_overlap` set to `false`.

The collector checks individual ranges and batch ordering. It cannot establish that all 98 calls and the batch fit on a single clock timeline.

## If the runner is interrupted

An interruption can leave a postmaster running after the launcher exits. An uncertain shutdown or changed directory identity also leaves private files behind. Do not restart a retained cluster or reuse its archive.

1. Check both recorded paths as the account that started the comparison. Set `ROOT` to one exact printed directory and `BIN` to its matching trusted binary directory. Check `stat -c '%d %i %U %a %F' "$ROOT"` against the printed device and inode. Require that account as owner, mode 0700 and a directory with no symbolic links.
2. For an initialized cluster, run `"$BIN/pg_ctl" -D "$ROOT/data" status`. Check the [reported PID and command](https://www.postgresql.org/docs/18/app-pg-ctl.html) against the running process owner, `/proc/PID/exe`, the exact `-D` directory and the socket directory in `$ROOT/data/postmaster.pid`. Verify the launcher and its test have exited. A PID file alone cannot establish identity.
3. Only if every check agrees, request [fast shutdown](https://www.postgresql.org/docs/18/server-shutdown.html) with `"$BIN/pg_ctl" -D "$ROOT/data" -m fast -w -t 60 stop`. Confirm the process, PID file and `$ROOT/.s.PGSQL.57543` have disappeared. Remove only the verified, unused directories belonging to this invocation. If ownership, process identity or shutdown remains uncertain, leave the files in place and involve the host administrator.

## What the model proves

`PostgresPairedDuration` requires exhaustive `Proved` across three states and nine generated edges. The [model](../../.agents/skills/guide-setup/postgres_model.blood) changes each of the 98 readings in turn, keeping the others at 12 microseconds. The paired validator must accept zero and the largest representable reading and reject one microsecond more.

`PostgresCompetition` requires exhaustive `Proved` across 26 states and 676 generated edges. For each case the model exercises the combined report parser at four job positions with both overlap values and a fixed valid paired group. It accepts the largest representable batch total and rejects one nanosecond more. It checks a one-nanosecond transaction window, exact opening and closing boundaries, touching endpoints and the reported overlap. It rejects zero or excessive connection times, transactions outside the window, missing, extra, swapped, unmatched or unsuccessful jobs, zero durations and failed validity or unchanged-state checks. It cannot observe the live clock.

`PostgresQualification` requires a nonempty exhaustive `Proved` result across 200 states and 1,000 generated edges. It exercises seven fresh stages, six reopened stages and seven restored stages with measurement on and off. Each action supplies a valid reply, nonzero exit, timeout, missing result or wrong reply for one stage. The two archive tools normally produce no output, so the missing case simulates an I/O failure for those commands. Each state checks the production command order, installed tool selection, role, database, forwarded paths, recovery and measurement flags, counted success and refusal at the first bad step. It also checks clean exit, uncertain exit and stale PID and socket markers with a simulated filesystem.

`PostgresArchive` requires `Proved` across eight states and 64 generated edges. Each action supplies a file metadata report. The production check accepts only the populated private file with the original identity. It rejects an empty file, directory, wider permissions, another link, replacement file, changed device or missing identity. A simulated reservation also checks that an existing file survives a second attempt.

`PostgresCleanup` requires `Proved` across six states and 36 generated edges. For each directory observation it tries success, a failed comparison with confirmed shutdown and an uncertain shutdown. Removal requires a confirmed stop and the original private directory. A missing initial identity, replacement, wider permissions, unknown current identity or failed metadata read keeps the files. On POSIX the model checks actual removal or retention of a marker on a simulated disk. On Windows it checks the same decision with simulated metadata because Blood’s simulated paths use POSIX spelling.

The models exclude actual process startup and shutdown, SQL execution, host permissions and storage durability. A successful live run covers the chosen versions, an orderly restart and a logical restore of this fixture. It leaves crash recovery, remote databases, failover, arbitrary backups and production upgrades unverified.
