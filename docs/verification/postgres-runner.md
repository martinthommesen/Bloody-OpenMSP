# Compare alarms after restart and logical restore

Use the [pinned compiler](../toolchain.md) from the checkout root. The [runner checks](../../.agents/skills/guide-setup/postgres_model.blood), [completion checks](../../.agents/skills/guide-setup/postgres_completion.blood) and [shared setup checks](prepare-stage.md) work without a database. Also run the [serial read examples](../../.agents/skills/guide-setup/read_cycles.blood), [timing models](../../.agents/skills/guide-setup/read_cycles_model.blood) and [stream checks](stream-runner.md#check-the-runner-offline) to verify that each option selects the right tests.

```sh
cd .agents/skills
blood test guide-setup/postgres_model.blood guide-setup/postgres_completion.blood guide-setup/postgres_setup_model.blood --engine native
blood test guide-setup/read_cycles.blood guide-setup/read_cycles_model.blood guide-setup/stream.blood guide-setup/stream_model.blood --engine native
cd ../..
```

## Exercise the private database

Use this procedure for alarm commands. To recover an interrupted import and check a later acknowledgement through restart and restore, run the [stream exercise](stream-runner.md) separately. It uses a different fixture and readback test.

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

1. The owner installs the [schema](../../adapters/database/postgres/schema.sql) in the fresh source database `qualification`. As the restricted role, the runner performs [three temporary checks](#check-the-temporary-comparisons) in sequence on that empty database. Only after all three succeed does the [live test](../../tests/postgres/live.blood) install the durable alarm fixture at `Phase.Fresh Stage.Live`.
2. After a confirmed shutdown the runner starts a new server on the original data directory and runs `live.blood` with `OPENMSP_TEST_RECOVERY=reopen`. It runs the [rollback timeout test](../../tests/postgres/rollback_timeout.blood) once on that same reopened source. Both tests and the owner inventory must pass before the runner uses [the target installation’s dump tool](https://www.postgresql.org/docs/18/upgrading.html) with `--quote-all-identifiers --load-via-partition-root` to create a full private custom archive. The stored record payloads stay encrypted. The archive also contains schema and index metadata.
3. After stopping the source the runner initializes the target independently. It creates the restricted role and an empty database from `template0`, revokes public access to that database and grants the role `CONNECT`. It restores the archive in [one transaction](https://www.postgresql.org/docs/18/app-pgrestore.html) and repeats the `live.blood` readback and owner inventory on the target. The archive preserves the partition definitions, view, policies, ownership and grants.

Each phase checks the server and peer identities, [record layout and grants](#check-the-record-layout) and restricted login before running native tests. The fresh fixture also exercises access across companies.

The owner checks the database after installation and after each recovery. The checks require exactly one source snapshot, three alarms, two deliveries, at least four saved replies, membership for every alarm and a subscription membership. Each of the four scopes must have one active checkpoint. The owner also requires [progress ordinals](record-completion.md) 0 through 4, distinct bindings and an exact match between each token and the digest of the sealed header. The runner keeps a private fingerprint of the ordered token and binding pairs. Both recovery runs must reproduce it and the initial totals for records, saved replies and memberships. This catches an empty first run and count changes after recovery while allowing further receipts in the source fixture. The live test must also check the replayed data.

## Check the temporary comparisons

During `Phase.Fresh`, the runner executes the three groups below **one at a time, in this order, on the same empty database**. Each group gets a separate native test with the usual 30-second case deadline and a 7,200-second command timeout. Never run them on the durable fixture, during reopen or restore, or in the stream exercise.

Before and after each group, the restricted role [opens a new connection](../../tests/postgres/transfer.blood). It must find no snapshot header or transfer progress and no records or memberships for `_provider` or `acme`. These checks cannot rule out rows hidden from that role.

After all three comparisons, the database owner runs the [same query as the stage preparer](../../.agents/skills/guide-setup/prepare_checks.blood). `Stage.Empty` requires the expected private database and owner, inactive row filtering and zero rows in `work.records`, `work.members`, `work.source_snapshot` and `work.transfer_progress`. It stops before installing alarms if any row remains, even for a different company. This guard runs only on the fresh alarm database.

| Stage and file | Direct test title | `controls` marker | `timing-controls` marker |
| --- | --- | --- | --- |
| [`Stage.ReadControls`](../../tests/postgres/read_controls.blood) | `private read controls preserve the empty target` | `PostgreSQL alarm read controls verified.` | `PostgreSQL timing read controls verified.` |
| [`Stage.AssertionControls`](../../tests/postgres/assertion_controls.blood) | `private assertion controls preserve the empty target` | `PostgreSQL alarm assertion controls verified.` | `PostgreSQL timing assertion controls verified.` |
| [`Stage.CommandControls`](../../tests/postgres/command_controls.blood) | `private command controls preserve the empty target` | `PostgreSQL alarm command controls verified.` | `PostgreSQL timing command controls verified.` |

- Ordinary runs use `OPENMSP_TEST_RECOVERY=controls` for 27 comparisons. The 16 read comparisons cover finance, services, asset detail, asset pages and node detail, then [issued bills and exports](record-bill-detail.md) together with [site and subscription detail](record-site-detail.md), [staged alerts](record-scope.md), [company settings](record-commands.md#compare-company-settings-on-both-stores), [command discovery and SCIM groups](record-descriptors.md), [retained inventory](record-commands.md#read-retained-observations), [connection reports](record-link-detail.md), [linked reviews](record-commands.md#check-linked-reviews), [action status](record-commands.md#check-action-status), [order dispatch progress](record-commands.md#check-order-dispatch-progress), [company lists](record-company-lists.md) and [cited articles](record-knowledge-detail.md).
- Paired measurements and read cycles use `OPENMSP_TEST_RECOVERY=timing-controls` for 16 comparisons. Only the first five read comparisons run.

Both profiles then compare [ordinary ingestion](record-assertion-ingest.md), [an edge chunk](record-assertion-ingest.md#compare-an-edge-chunk) and [provider directory reads](record-commands.md#check-the-provider-directory). They finish with eight command comparisons covering mixed subscriptions, assertion batches, published inventory detail, work calendars, notes, [service notice acknowledgements](record-notice.md), reply size and unavailable time zones.

Select each file separately. Never run the entire test directory with a live profile. The [interrupted import check](record-stage.md) also uses `controls` and can compete for the empty database. `live.blood` rejects both temporary modes before installation.

The runner checks each child’s output privately. The manual commands use `--format=compact --color=never` to print the same plain text in an interactive terminal. For [manual rollback checks](record-commands.md#observe-a-failed-rollback) or [manual read cycles](record-read-cycles.md#run-on-a-fresh-fixture), require exit 0 and the exact Blood output for each group. The first ordinary selection produces the following output.

```text
query-v2 test scope=reaching
openmsp.private read controls preserve the empty target (depth 0, Direct) native
  pass cases=1
PostgreSQL alarm read controls verified.

ok listed=0 picked=1 executed=1 passed=1 failed=0 skipped=0 refused=0
```

For the other selections, only the title after `openmsp.` and the marker change. The final newline is optional. Stop if a command fails, times out, lacks its own marker or prints a different title, summary or extra output. An offline pass alone gives no database evidence. Never substitute a different group or profile. Start a new trial on an empty target after investigating a failure.

## Check completion and recovery

At `Phase.Reopen Stage.Rollback` the runner calls `blood test tests/postgres/rollback_timeout.blood --engine native --show-output` with the same private socket, username and reopen setting as the preceding readback. Allow for a deliberate 12-second pause. The [failed rollback check](record-commands.md#observe-a-failed-rollback) requires an ordinary 409 refusal, a 503 after the pause and unchanged evidence on a new connection. The runner requires the exact direct test name, `PostgreSQL command rollback timeout verified.` and one uncached pass. A missing marker, extra output, timeout or nonzero exit stops the run before the owner inventory and dump. The runner keeps the rollback marker private.

After both recovery checks and cleanup succeed, the runner prints `PostgreSQL alarm controls verified.` for an ordinary run or `PostgreSQL timing controls verified.` for either timing choice. Look for that line on standard error, followed by `PostgreSQL alarm comparison passed.` and `executed=1 passed=1`. The summary gives the count for each of the three durable `live.blood` runs. It excludes the three temporary tests and the rollback test. All seven invocations must have zero failures, skips, refusals and cache hits.

The [alarm test](../../tests/postgres/live.blood) can pass offline when the database profile is absent. The runner checks the exact direct native test name, a single uncached pass and the line produced by that database path. An ordinary fresh run ends with `PostgreSQL fresh alarms verified.` and both recovery runs end with `PostgreSQL recovered alarms verified.` in the private child output. A timed fresh run supplies its validated report and must also finish all database assertions.

Leave both timing options unset for an ordinary comparison. To collect timings, set exactly one of `OPENMSP_TEST_MEASURE` or `OPENMSP_TEST_CYCLES` to `1`. An empty value, any other spelling or setting both options stops the runner before it creates either directory. The controls and rollback tests use `--show-output` for their markers and receive neither timing option. Only the fresh installation receives the timing option and `--show-output` together. The runner prints the validated report after the fresh run, both recovery checks and cleanup all succeed. It discards child diagnostics.

## Check the record layout

The [dump option](https://www.postgresql.org/docs/18/app-pgdump.html) `--load-via-partition-root` directs loads of partitioned data through `work.records` or `work.members`. The target uses its own partition rules to place each row. Keep the entire archive, including every partition. Do not filter the dump by leaf or add the option to `pg_restore`.

A detached partition can make a populated table appear empty. Before accepting parent counts, the [preparer](prepare-stage.md) and each runner phase require one row with both flags true and `record_format` equal to `record-qualification/12` from the permanent [`work.record_layout` view](../../adapters/database/postgres/schema.sql). The view checks catalog metadata. Each [alarm inventory](../../.agents/skills/guide-setup/try_postgres.blood) checks all three fields again in the statement that counts the rows. The [stage and return checks](../../tests/postgres/private_owner.sql) verify them in the same transaction as their counts.

- `attached` checks the four owner tables. The source snapshot and transfer progress tables stand alone. Records and memberships each have 16 attached hash partitions on `tenant`, with the expected names and bounds. Both parents and all 32 leaves have row security enabled.
- `isolated` requires all 32 leaves to have no policies. Only the owner may hold direct table or column privileges on a leaf. The application role accesses rows through the parent policies.
- `record_format` identifies the membership rules. The view checks the validated `members_family_v12` constraint on the required `family` text column, including a digest of PostgreSQL’s rendering of its expression. The supported versions must return the same rendering. A missing column, empty result or different format stops the trial.

Use the [owner check](stage-lab.md#start-an-empty-cluster) again after a restore or restart. Keep earlier targets intact. If a new trial needs the current layout, install it in a fresh database. The format check cannot establish the contents of an import. [Reconcile the records and memberships](verify-stage.md) separately.

At `Stage.Grants` the runner also checks the exact [delegated privileges](https://www.postgresql.org/docs/18/functions-info.html) for `openmsp`. Only the owner may issue these grants.

| Object | Allowed grants |
| --- | --- |
| Database `qualification` and schema `work` | `CONNECT` on the database and `USAGE` on the schema |
| `work.record_layout` | `SELECT` on the view only |
| `work.source_snapshot`, `work.transfer_progress`, `work.records` and `work.members` | `SELECT` and `INSERT` |
| `work.records.revision` and `work.records.sealed` | Column-level `UPDATE` |

The runner stops before the restricted client runs if the view check fails or any grant is missing or extra. It also rejects grants to other roles or `PUBLIC`, grant options and membership of `openmsp` in another role. Preserve any retained files for investigation. The [manual lab](stage-lab.md#start-an-empty-cluster) uses `require_layout` to recheck both flags and `record_format` after a restart or logical restore. It does not repeat the full grant comparison.

## Compare fresh and reused reads

Start from the checkout root with both timing options unset. This example uses separate installations under `/opt` and selects the PostgreSQL 17 libraries for the source. Adjust the paths to match your installations.

```sh
LD_LIBRARY_PATH="/opt/pgsql17/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" \
LIBRARY_PATH="/opt/pgsql17/lib${LIBRARY_PATH:+:$LIBRARY_PATH}" \
OPENMSP_TEST_CYCLES=1 blood run .agents/skills/guide-setup/try_postgres.blood -- /opt/pgsql17/bin "$(id -un)" /opt/pgsql18/bin
```

The runner creates the empty source cluster and installs the schema before the live test loads its synthetic records. It times only the fresh PostgreSQL 17 fixture. Reopening the source and restoring into a new empty PostgreSQL 18 target check recovery. To time PostgreSQL 18, repeat in a shell with matching PostgreSQL 18 libraries and pass only the PostgreSQL 18 binary directory and your OS username.

Require one `OPENMSP_READ_CYCLES=` line with a canonical JSON report. The [serial comparison](record-read-cycles.md) visits four slots in order. Each slot has one fresh and one reused read. Keep the eight calls in round 0 as warmup and compare the 24 pairs in rounds 1 through 6. The fresh read goes first in even rounds and the reused read goes first in odd rounds. All 56 calls must have status 200, `matched` true and a positive `elapsed_ns`. Require `unchanged` and `valid` true and `failure` equal to `None`.

For each fresh call, add its positive `open_ns`, `elapsed_ns` and `close_ns`. For a reused call, only `elapsed_ns` advances. The per-call opening and closing times must both be zero. Account for the positive top-level opening and closing times of the shared connection once across the entire run. All intervals, including warmup, must sum to at most 18,446,744,073,709,551,614 nanoseconds because the first clock reading is positive. The sum excludes gaps. The line limit is 16,384 bytes including the prefix and excluding the line feed. A single serial run cannot establish throughput or behavior under contention.

## Collect paired and concurrent timings

To measure the fresh fixture with the paired and concurrent workloads, set `OPENMSP_TEST_MEASURE=1` on the runner.

```sh
OPENMSP_TEST_MEASURE=1 blood run .agents/skills/guide-setup/try_postgres.blood -- /usr/lib/postgresql/17/bin "$(id -un)"
```

The runner requires one passing test with both groups of readings. It prints one `OPENMSP_MEASURE=` line. Its canonical JSON object contains `paired` followed by `competition`.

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

`PostgresTimingOptions` requires exhaustive `Proved` across 16 states and 128 generated edges. Each switch can be absent, exactly `1`, empty or `01`. The [model](../../.agents/skills/guide-setup/read_cycles_model.blood) changes one switch at a time. It checks the option parser and the child arguments and environment at every qualification stage for each allowed choice.

`PostgresReadCycles` requires exhaustive `Proved` across 784 states and 11,760 generated edges. Each of 56 call positions can advance or select one of 14 cases. The [model](../../.agents/skills/guide-setup/read_cycles_model.blood) accepts the original fixture and the last possible clock tick. It rejects changes to the round, slot, mode, connection times, measured duration, result or count, including a one-tick overrun and unsigned overflow. The [wire examples](../../.agents/skills/guide-setup/read_cycles.blood) check exact encoding and reject extra fields, diagnostics and unsuccessful summaries. The runner cannot independently observe backend identity, reply contents, clock gaps or unchanged storage.

`PostgresPairedDuration` requires exhaustive `Proved` across three states and nine generated edges. The [model](../../.agents/skills/guide-setup/postgres_model.blood) changes each of the 98 readings in turn, keeping the others at 12 microseconds. The paired validator must accept zero and the largest representable reading and reject one microsecond more.

`PostgresCompetition` requires exhaustive `Proved` across 26 states and 676 generated edges. For each case the model exercises the combined report parser at four job positions with both overlap values and a fixed valid paired group. It accepts the largest representable batch total and rejects one nanosecond more. It checks a one-nanosecond transaction window, exact opening and closing boundaries, touching endpoints and the reported overlap. It rejects zero or excessive connection times, transactions outside the window, missing, extra, swapped, unmatched or unsuccessful jobs, zero durations and failed validity or unchanged-state checks. It cannot observe the live clock.

`PostgresQualification` requires a nonempty exhaustive `Proved` result across 375 states and 1,875 generated edges. It exercises eleven fresh stages, seven reopened stages and seven restored stages for an ordinary run and each timing choice. For a wrong live reply it also checks bare passing summaries, swapped markers, altered test names or counts, incompatible timing reports and extra output. Each action supplies a valid reply, nonzero exit, timeout, missing result or wrong reply for one stage. The two archive tools normally produce no output, so the missing case simulates an I/O failure for those commands.

- At `Stage.ReadControls`, `Stage.AssertionControls` and `Stage.CommandControls`, a passing summary with the wrong marker must stop the run at that group, with no saved totals or timing report.
- At `Stage.Empty`, a nonzero count in any one of the four tables, wrong peer or database, or incorrectly framed reply must stop the run before `Stage.Live` without saving totals or timings.
- At `Stage.Rollback`, a passing summary with the wrong marker must stop the run before inventory or dump. The fresh totals and any timing report must remain unchanged.

Each state checks the production command order, installed tool selection, role, database, forwarded paths, recovery and measurement flags, counted success and refusal at the first bad step. It also checks clean exit, uncertain exit and stale PID and socket markers with a simulated filesystem.

Separate [runner tests](../../.agents/skills/guide-setup/postgres_model.blood) require all three temporary test files for alarm trials. They replace one group’s output with another’s title, marker or entire response and try extra whitespace. Each attempt must stop at that group without saving totals or a timing report.

The [archive control](../../.agents/skills/guide-setup/postgres_model.blood) and the qualification model compare the exact dump and restore arguments. They require the target tools, a full custom archive, loading through the partition roots and a single restore transaction.

`PostgresCompletion` requires exhaustive `Proved` across 22 states and 484 generated edges. The [fixture model](../../.agents/skills/guide-setup/postgres_completion.blood) varies grants, scope count, ordered positions and fingerprint. Only the complete fixture may pass both recovery checks. Ten rejected grant replies also exercise preparation and all three alarm phases. They include empty output, a missing view grant, extra view or column rights and direct leaf grants. The model simulates process replies. It cannot verify SQL execution or authenticate the bindings with the application key.

`PostgresArchive` requires `Proved` across eight states and 64 generated edges. Each action supplies a file metadata report. The production check accepts only the populated private file with the original identity. It rejects an empty file, directory, wider permissions, another link, replacement file, changed device or missing identity. A simulated reservation also checks that an existing file survives a second attempt.

`PostgresCleanup` requires `Proved` across six states and 36 generated edges. For each directory observation it tries success, a failed comparison with confirmed shutdown and an uncertain shutdown. Removal requires a confirmed stop and the original private directory. A missing initial identity, replacement, wider permissions, unknown current identity or failed metadata read keeps the files. On POSIX the model checks actual removal or retention of a marker on a simulated disk. On Windows it checks the same decision with simulated metadata because Blood’s simulated paths use POSIX spelling.

The models exclude actual process startup and shutdown, SQL execution, elapsed time, host permissions and storage durability. A successful live run covers the chosen versions, an orderly restart and a logical restore of this fixture. It leaves crash recovery, remote databases, failover, arbitrary backups and production upgrades unverified.
