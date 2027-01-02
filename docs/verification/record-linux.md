# Exercise encrypted records on Linux with the staged runner

Use the [pinned toolchain](../toolchain.md) and the [staged PostgreSQL runner](postgres-runner.md) as the canonical Linux qualification procedure. The earlier hand-written Bash procedure is retired: do not run an unbounded manual cluster or a second, weaker setup. The runner validates sealed source-built prefixes with the shared [toolchain validator](../toolchain.md#validate-a-sealed-postgresql-toolchain), uses a private locked package cache, bounds every stage and the whole trial, watches cancellation signals, preserves both private directories on uncertain shutdown or identity, and runs only the synthetic fixture.

## Exercise the private database

The runner covers fresh creation, restart and logical restore for the approved pairs `17.12→17.12`, `17.12→18.7` and `18.7→18.7` (the CI recovery matrix qualifies `17.12→18.7` and `18.7→18.7`), plus the fresh temporary and qualification controls and the reopened rollback check. Follow [the runner procedure](postgres-runner.md#exercise-the-private-database) for the complete requirements and use cases.

Build and run the runner from the checkout root on Linux x86-64 with an unprivileged account, sealed prefixes owned by that account, a clean environment and one private `0700` `BLOOD_PKG_CACHE` outside the checkout. Fetch the locked packages in both the checkout root and `.agents/skills`, verify both `package.lock` files remain unchanged, build `pgcheck.main`, and run the built executable with two or three positional arguments directly; never insert `--`.

```sh
cache=$(mktemp -d "${TMPDIR:-/tmp}/openmsp-pkgs.XXXXXXXX")
chmod 700 "$cache"
export BLOOD_PKG_CACHE="$cache"
blood pkg fetch
git diff --exit-code -- package.lock
(
  cd .agents/skills
  blood pkg fetch
  git diff --exit-code -- package.lock
  env -i PATH="$(dirname "$(command -v blood)"):/usr/bin:/bin" HOME="$HOME" \
    TMPDIR="${TMPDIR:-/tmp}" LC_ALL=C TZ=UTC BLOOD_TOOLCHAIN_AUTO=0 \
    BLOOD_PKG_CACHE="$BLOOD_PKG_CACHE" \
    blood build pgcheck.main --dev -o bin/pgcheck
)
env -i PATH="$(dirname "$(command -v blood)"):/usr/bin:/bin" HOME="$HOME" \
  TMPDIR="${TMPDIR:-/tmp}" LC_ALL=C TZ=UTC BLOOD_TOOLCHAIN_AUTO=0 \
  BLOOD_NO_VERDICT_CACHE=1 BLOOD_PKG_CACHE="$BLOOD_PKG_CACHE" \
  .agents/skills/bin/pgcheck /opt/pgsql17/bin "$(id -un)"
```

For a separate target installation, append its absolute binary directory to the same built executable under the same clean environment:

```sh
env -i PATH="$(dirname "$(command -v blood)"):/usr/bin:/bin" HOME="$HOME" \
  TMPDIR="${TMPDIR:-/tmp}" LC_ALL=C TZ=UTC BLOOD_TOOLCHAIN_AUTO=0 \
  BLOOD_NO_VERDICT_CACHE=1 BLOOD_PKG_CACHE="$BLOOD_PKG_CACHE" \
  .agents/skills/bin/pgcheck /opt/pgsql17/bin "$(id -un)" /opt/pgsql18/bin
```

Keep unsupported measurement paths closed. Ordinary qualification runs must not set `OPENMSP_TEST_MEASURE`; the only supported measurement path is the fresh-only runner invocation in [Collect paired timings](#collect-paired-timings). Do not combine measurement with recovery or qualification selectors, and do not use any other measurement value.

### Reopen, rollback and restore

The runner stops the source after a confirmed shutdown, reopens the same data directory for the recovered alarm and rollback checks, dumps the still-running source with the target tools, and independently initializes and restores the target for the final recovered comparison. It checks the source and target identities, role attributes, memberships, grants, record counts and sealed source header across fresh, reopened and restored phases; role-setting GUCs are checked and reset only by the fresh qualification control. Follow the runner's phase sequence and markers; do not substitute a manual restart, dump or restore command.

## Run the fresh gates

Use the runner's fresh phase as described in [the private database procedure](postgres-runner.md#exercise-the-private-database). The runner runs the temporary comparisons, checks the owner-visible empty tables, runs the fresh-entry qualification control with `OPENMSP_TEST_QUALIFICATION=1` only on that confirmed empty database, and then runs the fresh alarm comparison. It requires the exact markers and counts documented there, including `PostgreSQL temporary checks verified.`, `PostgreSQL alarm entry qualification verified.`, `picked=2 executed=2 passed=2 failed=0 skipped=0 refused=0`, and `PostgreSQL alarm comparison passed.` with zero failures, skips, refusals and cache hits. Do not replace these gates with a manual command sequence.

## Check rollback after restart

Use the runner's reopened-source rollback stage documented in [Check rollback after restart](postgres-runner.md#check-rollback-after-restart). It invokes the [timeout test](../../tests/postgres/rollback_timeout.blood) with the source socket, OS account and `OPENMSP_TEST_RECOVERY=reopen`, and omits the measurement flag. The test checks the [read-only session](postgres-preflight.md#check-the-current-transaction), `idle_in_transaction_session_timeout=10s` and `transaction_timeout=30s`, then requires a 409 `aborted` reply, a real 503 `store_unavailable` after the idle timeout rather than a second 409, and the exact marker `PostgreSQL command rollback timeout verified.`. The runner bounds this `Rollback` stage at 120 seconds, shortens it to the remaining trial budget, and stops before inventory or dump on a missing marker, failed test or timeout. It excludes lost commit replies and normal service latency.

## Check the test profile

Use the runner's [test-profile rules](postgres-runner.md#check-the-test-profile). The runner supplies the private socket and OS account to its child tests; direct offline runs must unset all selectors. The supported child settings are `OPENMSP_TEST_SOCKET` with `OPENMSP_TEST_USER`, `OPENMSP_TEST_RECOVERY=reopen`, the fresh-only `OPENMSP_TEST_MEASURE=1`, and the fresh-only `OPENMSP_TEST_QUALIFICATION=1`. Incomplete, empty, invalid UTF-8 or unknown selectors fail with status 400; measurement combined with recovery or qualification is invalid. An explicit `OPENMSP_TEST_QUALIFICATION` is accepted only as `1` with the valid fresh connection pair by the qualification control; ordinary live, temporary and rollback profiles reject any explicit qualification selector, and an absent qualification selector preserves the control's offline `.None` opt-out. Check the profile model from the checkout root without a database:

```sh
blood test tests/state/record_read_admission.blood --engine native
```

Require exhaustive `Proved` with 1024 states and 20480 generated edges.

## Recover an incident

Use the [incident drill](record-incident.md) for a keyed resolution, independent public reply and receipt reconciliation after losing the commit response. The dedicated `incident`, `incident-16` and `incident-64` arguments select new disposable databases. They do not run an alarm import, paired timing or logical restore.

Use [incident-failover](incident-failover.md) separately to kill two application processes and two workers at controlled points. Allow a real delivery lease to expire. A normal incident restart run does not count as this exercise.

## Recover a service credit

The [credit comparison](record-credit.md) uses `credit`, `credit-16` or `credit-64` in place of the target argument. Each selection installs a new disposable layout. Run separately from the incident and alarm trials. It performs a restart, not a logical restore.

## Reconcile an order and a closed bill

Use `business`, `business-16` or `business-64` for the separate [business transaction comparison](record-business.md). This includes a provider catalog, four concurrent-write checks and an explicit refusal of mixed installations. It never starts a worker or contacts an accounting service.

## Hold a notification without sending it

Use `held` in place of the target argument for the [held evidence comparison](record-held.md). The private database has no update policy. This is a copy and restart check, not an activation or worker exercise.

## Check provider directory reads

Use the separate [directory trial](record-directory.md) to check populated query plans, the exact settings size boundary, concurrent edits and restart. The `directory` argument selects a fresh disposable database and excludes alarms, paired timing and logical restore.

## Collect paired timings

Only the staged runner's fresh measurement path is supported. After building the runner as above with the same exported private `BLOOD_PKG_CACHE`, set `OPENMSP_TEST_MEASURE=1` on the built runner and leave it unset for every ordinary qualification run:

```sh
env -i PATH="$(dirname "$(command -v blood)"):/usr/bin:/bin" HOME="$HOME" \
  TMPDIR="${TMPDIR:-/tmp}" LC_ALL=C TZ=UTC BLOOD_TOOLCHAIN_AUTO=0 \
  BLOOD_NO_VERDICT_CACHE=1 BLOOD_PKG_CACHE="$BLOOD_PKG_CACHE" \
  OPENMSP_TEST_MEASURE=1 .agents/skills/bin/pgcheck /opt/pgsql17/bin "$(id -un)"
```

The runner passes the measurement option only to the fresh alarm test, requires one passing test, six warmup pairs and 36 measured pairs, checks matching results, valid clocks, unchanged data and 14 expected refusals, and prints one `OPENMSP_MEASURE=` line only after both recovery checks and cleanup pass. Any other measurement value fails before setup. The [paired-timing section](postgres-runner.md#collect-paired-timings) records the exact report limits; a measurement run does not establish that PostgreSQL is faster.

## Run the offline checks

Run the portable record, adapter and model checks without a database from the checkout root with the pinned compiler. Use these exact test-file selectors rather than directory helper files. `tests/record_encryption.blood` has two native cases (`the record format stays separate from all four v25 store contexts` and `both sealing and opening require a canonical tenant and complete record identity`) and one `std.Tape` case (`compound record keys and adjacent large revisions remain distinct`, 8 seed cases `0..7`). Blood runs a `std.Tape` case only on the VM (`--engine native` refuses Tape/search/trace), so run the mixed companion file with Blood's automatic engine as in [sealed record envelope](record-encryption.md); the `tests/state/record_encryption.blood` model remains in the all-state `--engine native` selector below.

```sh
blood test tests/record_encryption.blood
blood test tests/postgres/command_rollback.blood tests/postgres/deliveries.blood \
  tests/postgres/finance.blood tests/postgres/lease_recovery.blood \
  tests/postgres/live.blood tests/postgres/measure.blood tests/postgres/owners.blood \
  tests/postgres/qualification.blood tests/postgres/readback.blood \
  tests/postgres/record_capacity.blood tests/postgres/record_effect_exhaustion.blood \
  tests/postgres/records.blood \
  tests/postgres/rollback_timeout.blood tests/postgres/rows.blood \
  tests/postgres/service_transfer.blood tests/postgres/temporary.blood \
  tests/postgres/transfer.blood tests/postgres/verify_members.blood \
  tests/postgres/zones.blood --engine native
blood test tests/state/record_alarm.blood tests/state/record_capacity.blood \
  tests/state/record_command_rollback.blood tests/state/record_deliveries.blood \
  tests/state/record_effect_exhaustion.blood \
  tests/state/record_encryption.blood tests/state/record_finance.blood \
  tests/state/record_generation.blood tests/state/record_lease_recovery.blood \
  tests/state/record_measure.blood tests/state/record_members.blood \
  tests/state/record_order.blood tests/state/record_owners.blood \
  tests/state/record_qualification.blood tests/state/record_read_admission.blood \
  tests/state/record_scope.blood tests/state/record_service_transfer.blood \
  tests/state/record_transfer.blood tests/state/record_zones.blood --engine native
blood test adapters/database/postgres/client tests/state/postgres --engine native
```

Require a nonempty exhaustive `Proved` result for each model listed in [encrypted records](records.md), [sealed record envelope](record-encryption.md), [tenant progress](progress.md), [sealed field capacity](record-capacity.md), [delivery leases](record-deliveries.md), [issued bills](record-finance.md), [lease recovery](record-lease-recovery.md), [paired command measurements](record-measure.md), [selection reconciliation](record-members.md), [ordered transfer](record-order.md), [database row visibility](record-scope.md), [service links](record-services.md) and [projected time zones](record-zones.md). In particular, the role-evidence models are 1,152 states/28,800 edges and 96 states/960 edges, the authorization-gate model is 500/9,500, with `RecordQualificationModel` 160/2,080, `EntryGuardModel` 128/896 and `EntryIdentityModel` 8/40; the profile model is 1024/20480; the record effect exhaustion model is 27 states/729 edges and the record delay boundary model is 48 states/288 edges; the preserved client models include `PostgresIdentity` 300/6,600 and `PostgresPreflight` 240/5,520. These finite models exclude SQL execution, real server timeouts, concurrent sessions, OS identity and actual process or storage failures; only the staged Linux runner gates exercise those live paths.

Run the runner models and the source/validator guards without a database. Run the first block from the contributor package and return to the checkout root before the second:

```sh
cd .agents/skills
blood test guide-setup/postgres_model.blood --engine native
blood test guide-setup/postgres_toolchain_model.blood --engine native --all-errors
blood test guide-setup/postgres_toolchain_probe.blood --engine native --all-errors
cd ../..
```

```sh
blood test tests/state/postgres_build_workflow.blood --engine native
blood test tests/state/postgres_recovery_workflow.blood --engine native
```

Require nonempty exhaustive `Proved` results for the documented model bounds, including the runner's bounded preflight probes and the validator's ordered probe oracle and native probe controls. The offline checks do not start PostgreSQL and do not replace the live runner gates.

## If the runner is interrupted

Follow [If the runner is interrupted](postgres-runner.md#if-the-runner-is-interrupted). The runner has a 2,400-second absolute trial budget, reserves 60 seconds for owned server stop, 120 seconds for cleanup and the outer 15-second kill margin below the 2,700-second command cap, and preserves both printed private source and target directories whenever shutdown or identity is uncertain. It watches `SIGINT`, `SIGTERM` and `SIGHUP`, aborts only its owned child/process group, and never signals a PID read from `postmaster.pid` or touches another server. An interruption can leave a postmaster running after the launcher exits; do not restart a retained cluster or reuse its archive. Use the runner's recorded-path identity, status and fast-stop checks, and remove only verified unused directories. The outer timeout, `SIGKILL` and hosted-runner VM disposal remain irrecoverable last resorts.
