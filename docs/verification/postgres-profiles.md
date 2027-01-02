# Reproduce PostgreSQL profile trials

**Keep [v25](../store-formats.md) for the application. No replacement is qualified for production.** The [database profile decision](../database-profiles.md) records the selected store, one row per deployment profile and version, tested limits, security requirements, unavailable environments and the owner decisions still needed. This guide reproduces the disposable local PostgreSQL trials and failover drill with the private Linux runner; use no database URL. Neither the CLI, listener nor a worker can select this PostgreSQL experiment. The [client preflight](postgres-preflight.md) alone proves no business outcome.

## Rehearse database failover

Use a trusted Linux x86-64 checkout and the [staged runner build](record-linux.md#exercise-the-private-database), including both locked package fetches, the exported private `BLOOD_PKG_CACHE` and two sealed installations. The `standby` selector additionally requires each installation's own `pg_basebackup`. Substitute the absolute binary directories. Run serially after other tests in that checkout finish.

Only `standby` reserves `openmsp_replica` for replication. If you pass it as the OS username, `pgcheck` explains the conflict and exits 2 before creating either private directory. Run the trial under a different unprivileged account and pass that account's actual name. Other modes keep their existing account checks.

```sh
for bin in /opt/pgsql17/bin /opt/pgsql18/bin; do
  env -i PATH="$(dirname "$(command -v blood)"):/usr/bin:/bin" HOME="$HOME" \
    TMPDIR="${TMPDIR:-/tmp}" LC_ALL=C TZ=UTC BLOOD_TOOLCHAIN_AUTO=0 \
    BLOOD_NO_VERDICT_CACHE=1 BLOOD_PKG_CACHE="$BLOOD_PKG_CACHE" \
    timeout --kill-after=15s 1500s .agents/skills/bin/pgcheck "$bin" "$(id -un)" standby || exit 1
done
```

1. The [runner](../../.agents/skills/guide-setup/postgres_standby.blood) starts an empty checksummed primary, makes a physical base backup into its second new private directory and starts a hot standby. The same-version pair uses a private Unix socket. One sender must report synchronous streaming. `STANDBY_SETUP ready_ns` measures initialization through that check, excluding prefix validation. `database_bytes` measures the populated primary database, not the entire cluster, WAL, replica or backup capacity.
2. Pause **replay**, not receipt of WAL. Run the [64-team incident comparison](record-incident.md) against the primary with `synchronous_commit=on`. The standby must have received and flushed through the primary's recorded flush position **but not replayed it**. Resume replay and wait for both positions to reach that barrier. Receipt alone cannot authorize promotion.
3. Request immediate shutdown (`SIGQUIT`) of the runner's owned primary. Require confirmed exit and absent socket and PID file. Check the standby is still in recovery, unpaused and caught up. Match its owner-visible inventory including the ciphertext digest against the primary. Only then request promotion. Write a marker in the administrative database, read it on another connection and check the roles. This is the `writable_ns` point, **not** application recovery.
4. A new native process on the promoted server must reconcile both original replies, authorize and replay them without changing the records, and pass the [negative controls](record-incident.md). Require matching independent inventory again. `verified_ns` includes this step. Both intervals start just before stopping the primary and exclude setup, lag clearance, failure detection by an operator, client rerouting and cleanup. The old primary never rejoins.

Require exit 0, `STANDBY sync=flush lag=observed primary=immediate` with both times, and `PostgreSQL standby trial passed.` with exactly one uncached, executed and passing case in **each** phase. An offline test alone cannot produce this evidence. Each native stage has 480 seconds, the exercise 1,140 seconds. Allow time for **both** owned servers to stop. On uncertainty, [preserve both paths](postgres-runner.md#if-the-runner-is-interrupted); never point the runner at either one.

If startup fails, check stderr for the failed stage. The runner distinguishes initialization, server launch and readiness failures without forwarding child output. If a server exits before readiness, check which server failed. The runner requires both directories to be clear of shutdown markers before cleanup, even when the follower never starts.

Check the command guard independently from the checkout root:

```sh
cd .agents/skills
blood test guide-setup/postgres_standby_model.blood --engine native
cd ../..
```

The [promotion model](../../.agents/skills/guide-setup/postgres_standby_model.blood) requires exhaustive `Proved`, 256 states and 2,048 edges. It varies confirmed stop, recovery, pause, receipt and replay position, path, expected digest presence and inventory match. It checks whether a promotion command can be constructed. Separate offline controls exercise the account refusal and startup diagnostics with simulated files and processes. Actual process shutdown and replication require the full trial.

## Local results

Synthetic data only, one Ubuntu 24.04 Linux x86-64 VM, four logical CPUs, 16,017 MiB RAM, ext4, no swap. Blood 0.0.23, locked packages, OpenSSL 3.5.10 linked at runtime. Built the [checksum-pinned source releases](../../.github/workflows/blood.yml) with GCC 13.3, Bison 3.8.2, Flex 2.6.4, `--without-readline --without-icu --with-ssl=openssl`, `make -j4` and `make install`. Above times cover configure, build and install only, not prerequisites, downloads, package preparation or human work. Private prefixes occupied 31,885,823 and 32,831,108 apparent bytes respectively. No infrastructure purchase; operator time, storage, standby capacity and future support are not free or priced here.

Each server used 32 MiB shared buffers, 20 maximum connections, `fsync`, full-page writes and synchronous commit on, JIT off. These are settings, not demonstrated throughput or resident memory limits.

On 1 January 2027, the following runs used this runner on [the merged incident exercise](https://github.com/martinthommesen/Bloody-OpenMSP/commit/b6c04e8d1dead161d92517438eb70b567b915d5d), tree `5fcfd931ca796be6e8f4852b71376973e4e10e1f` before adding the measurements to this guide. Each cell is one observation. A separate test checkout shared the host; compiler cache warmth varied. Times include process launch and native test compilation where applicable. They are not comparable command latencies or service guarantees.

| Server and libpq | Initialize to synchronous sender | Populated database | Immediate stop to verified write | Stop to application reconciliation | Missing committed results |
| --- | ---: | ---: | ---: | ---: | ---: |
| 17.12 | 1.171 s | 8,795,827 B | 0.168 s | 25.726 s | 0 of 2 |
| 18.7 | 1.198 s | 9,074,367 B | 0.216 s | 26.395 s | 0 of 2 |

Both promoted databases retained 242 records, the sealed source header, three deliveries and two replies. The 64 extra teams were in the company making the change. The tickets occupied distinct hash partitions. Neither result establishes progress for arbitrary tenants sharing a partition. This was a deliberately caught-up primary interruption, not a power cut, independent fault domains, automatic fencing or recovery with an unavailable synchronous sender.

| Separate exercise on that tree | 17.12 | 18.7 |
| --- | --- | --- |
| [Incident restart](record-incident.md), 0 / 16 / 64 extra teams | Resolution 25 queries, 9 inserts, 2 updates; 10,665 / 10,677 / 10,677 changed sealed bytes. Reply 20 queries, 5 inserts, 1 update; 4,146 B throughout | Same counts and bytes. Both versions rolled back an injected SQL failure, rejected the losing writer with `40001`, allowed the other company to commit and recovered the unread commit reply |
| [Provider directory](record-directory.md), 0 / 1,024 / 30,000 unrelated records per scope | 16,384 / 16,385 B needed 1 / 2 queries; 0.933 / 0.966 ms at largest. Transaction through probes 1.427 s | Same queries; 0.738 / 0.768 ms at largest. Transaction 1.512 s. Both below 30 s; no mixed revision; zero committed filler |
| [Alarm restart, rollback and clean logical restore](record-linux.md#reopen-rollback-and-restore) | 17.12 → 17.12 passed in 144.23 s; 17.12 → 18.7 in 172.33 s | 18.7 → 18.7 passed in 150.86 s |

Restore times are for the **whole runner**, including native tests, not upgrade downtime. Target-version dump and restore tools recreated only the alarm fixture in an independently initialized cluster. Physical standby recovery did not cross major versions. All 13 exercises removed both private directories per run.

### Cross-checks with the other trials

A disposable integration of the [application and worker interruption candidate](https://github.com/martinthommesen/Bloody-OpenMSP/commit/47b4c4f4f735edd102228876d7280d45c6378741) and this runner on `20572585` produced tree `070090adcb2fb7fb25b36d49b3d7c521db74a9c8`. These are **separate failures** on one host. Rerun the trials on the integrated delivery revision.

| Stop to verified recovery, seconds | Application before / after commit | Worker before send / after peer accepted | Database primary |
| --- | ---: | ---: | ---: |
| 17.12 | 0.184 / 0.274 | 59.934 / 59.762 | 7.304 |
| 18.7 | 0.221 / 0.248 | 59.648 / 60.086 | 8.346 |

The process exercise recovered both receipts and four distinct synthetic receiver entries on each version, with zero observed lost commits or duplicates. Both late worker results were rejected; one possible send stayed held after restart. This measures safe review handoff, not human resolution. No database was promoted during the worker exercise.

On an earlier [wider transaction](https://github.com/martinthommesen/Bloody-OpenMSP/issues/646) combination (`9de4d039aa77adea00292c2bcf81ca18df771619`), the 64-extra-team credit trial preserved the £100 reservation and £1,900 available balance on both versions. The separate business trial ran 39 Acme calls (19 writes, 10 successful reads and 10 expected refusals), retained access withdrawal and recovered a USD 28.01 bill. A selection bound of 64 current company dependencies plus eight read-only blueprints does not bound full import or open. The business copy refused a subscription with a pending job and a directory with company sign-in. A [separate held copy](https://github.com/martinthommesen/Bloody-OpenMSP/blob/e0939ca3396796fa8faf49ece5b83917f2b890b4/docs/verification/record-held.md) is not a writable destination.

### Matched alarm writes

The [controlled alarm series](https://github.com/martinthommesen/Bloody-OpenMSP/blob/f454e54f7de2022457c4bbc9cebdab050cb8ec01/docs/verification/alarm-updates.md) compared new durable acknowledgements on v25 and PostgreSQL **18.7 only**, on a different build and host from the standby trial. Each run reconciled six warm-ups and 36 measured pairs through restart and restore with no timed refusals, timeouts or failures. Recalculating PostgreSQL minus v25 from the [original rows](https://github.com/martinthommesen/Bloody-OpenMSP/blob/f454e54f7de2022457c4bbc9cebdab050cb8ec01/evidence/alarm-updates/pairs.csv), excluding warm-ups:

| WAL initialization | PostgreSQL slower | Median difference | v25 first (18 pairs) | PostgreSQL first (18 pairs) |
| --- | ---: | ---: | ---: | ---: |
| Normal zero-fill | 21/36 | +1.562 ms | +3.021 ms | −0.526 ms |
| Sparse | 16/36 | −0.821 ms | −2.119 ms | +0.168 ms |

Reported WAL initialization write and sync time fell from 78.052 to 0.682 ms per measured batch. Sparse allocation can defer a full-disk failure. Neither run supports a deployment change: the median difference reverses with order, and neither trial covers concurrency, a busy neighbor, replica cost or an installed service. Require a repeat on the integrated build. Do not substitute the old contended sample or runner wall time for matched writes.

### Expected refusals

For the dependency controls, the runner rejected a missing, group-writable or wrong-version `pg_basebackup`, a database URI in place of a prefix, ambient host or port, an extra target argument, simultaneous measurement, the reserved replication username and a reverse 18.7 → 17.12 restore. None published a pass. Restoring the correct binary and permissions on the same disposable 18.7 prefix allowed the full standby trial to pass.

Those are expected safety refusals. A separate **coverage gap** was observed on both versions: the [incident adapter](record-incident.md) explicitly refuses a v25 directory with company sign-in enrollment, leaving the target empty. That limits the adapter, not the engine.

## Decision and security requirements

The [database profile decision](../database-profiles.md) applies these results to each deployment profile and records the [qualification thresholds](../database-profiles.md#qualification-thresholds), [tested limits and exclusions](../database-profiles.md#tested-limits-and-exclusions), [security requirements](../database-profiles.md#security-requirements), [comparison coverage](../database-profiles.md#comparison-coverage) and [external owner decisions](../database-profiles.md#external-environment-and-owner-decisions). Keep every PostgreSQL profile closed for production.
