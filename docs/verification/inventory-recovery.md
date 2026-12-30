# Recover a 3,000-item inventory

Use this trial to check that a collector can post a site's observations, retry a lost reply and recover the same inventory after a restart or a logical restore. The [exercise](../../tests/postgres/inventory.blood) runs against an isolated Linux PostgreSQL database. It never opens your working store.

The [fixture](../../tests/postgres/inventory/fixture.blood) gives one company 30 sites of 100 resources. Each resource depends on its next neighbor, wrapping within the site, and one of two shared resources at the next site. Site 29 points back to site 0. The 3,000 distinct configuration items and 6,000 directed relationships exclude the seed observation. The groups describe topology. For registered sites and purchased equipment, use the [regional recovery trial](inventory-region.md) on a separate database.

## Check the fixture offline

Use the [pinned compiler](../toolchain.md) in a clean shell without database test settings. Run from the checkout root.

```sh
blood test tests/postgres/inventory.blood tests/postgres/inventory tests/state/inventory_fixture.blood tests/state/inventory_install.blood tests/state/inventory_answers.blood tests/state/inventory_report.blood tests/state/record_read_admission.blood --engine native
```

Require nonempty exhaustive `Proved` results in each declared scope.

| Model | Checks | Limits |
| --- | --- | --- |
| [Topology](../../tests/state/inventory_fixture.blood) | 32 states and 1,024 edges. All 30 batches must preserve the ordered node and edge triples. Batch 30 and the largest unsigned index fail. | One fixed topology and connector. |
| [Write evidence](../../tests/state/inventory_install.blood) | Require 60 states and 1,380 edges **per fixture**. Cross commit, replay and changed input with 20 versions of the evidence. Only a fresh commit advances the checkpoint. | One 300-fact batch after a seed and one 380-fact regional batch without prior assertions. In-memory commands and selected substitutions. |
| [Read answers](../../tests/state/inventory_answers.blood) | 37 states and 1,369 edges. Check the projection, three ordered facts and common position for five resource indices, including both wraps and sequence arithmetic at the upper bound. | Constructed responses. The live check compares opaque IDs across runs. |
| [Timings](../../tests/state/inventory_report.blood) | 7 states and 49 edges. Check uniform and split samples, the largest representable sum and overflow. Reject short, extra or zero observations. | Synthetic durations. A clock failure on a real host still invalidates the run. |
| [Checkpoint](../../tests/state/inventory_report.blood) | 8 states and 64 edges. Require the seed, a generation and receipt count of 31 and room for all 9,000 facts. | Selected counters. Only live reads check every returned fact. |

The two write models use the same [checkpoint and receipt checks](../../tests/postgres/inventory/install.blood). The regional model registers a connector for customer 299, then posts the 80 nodes and 300 relationships generated for site 295 of the Reference workload. It needs no earlier assertion reply. The recovery trial below still uses 300 facts per site.

For each model, compare the command result with the independently retrieved receipt. A commit must add exactly the expected number of rows and journal entries, one generation and one receipt. Check the new head against the audit seal, preserve the first hash, jobs and zones, and require the original epoch. Reject extra or missing evidence even when the returned and stored replies agree on an incorrect count. The models check unchanged company and directory data on both retries. They exclude concurrent writes, SQL and physical recovery.

The [profile check](record-read-cycles.md) selects one exercise. Without a profile the live test checks fingerprint binding only. Passing it offline supplies no database or timing evidence.

## Install once

Follow the [private target setup](stage-lab.md) on Linux x86-64 through the preflight and `require_layout` after restart. Stay in that Bash shell. Use an empty database dedicated to this trial and matching PostgreSQL 17 or 18 tools, including `pg_dump` and `pg_restore`. Allow space for the original, dump, restored database and transaction log. Keep any failed trial intact for diagnosis.

```sh
inventory_trial() (
    case "$1" in install|read) ;; *) return 2 ;; esac
    unset OPENMSP_TEST_RECOVERY OPENMSP_TEST_MEASURE OPENMSP_TEST_CYCLES OPENMSP_TEST_STREAM OPENMSP_TEST_CHECKED_ALARM
    export OPENMSP_TEST_INVENTORY="$1" OPENMSP_TEST_SOCKET="$SOCKET" OPENMSP_TEST_USER="$ACCOUNT"
    export BLOOD_NO_VERDICT_CACHE=1 BLOOD_TOOLCHAIN_AUTO=0 LD_LIBRARY_PATH="$CLIENT_LIB"
    timeout 2700s blood test tests/postgres/inventory.blood --engine native --timeout 1200 --show-output
)
inventory_counts() {
    owner_psql qualification -At -c "
        SELECT
            (SELECT count(*) FROM work.source_snapshot),
            (SELECT count(*) FROM work.transfer_progress),
            count(*) FILTER (WHERE family='position'),
            count(*) FILTER (WHERE family='assertion'),
            count(*) FILTER (WHERE family='fact_count'),
            count(*) FILTER (WHERE family='reply'),
            (SELECT count(*) FROM work.members WHERE family='assertion')
        FROM work.records"
}
inventory_trial install
inventory_counts
```

The [installer](../../tests/postgres/inventory/install.blood) imports a verified synthetic source. Each site uses one keyed `IngestAssertions` command for 300 facts. A repeat must return the saved result. A different observation under the same key must fail with 409 for key reuse. After import and each attempt, a fresh connection checks the company checkpoint, the last receipt key, the original request fingerprint and the stored reply. Neither retry may change that checkpoint or reply. Committed batches survive a later failure. Never run `install` again on a populated or interrupted target.

Require exit 0, exactly one executed and passed test without cached results, skips or refusals, and one `OPENMSP_INVENTORY=` line. Keep its `fingerprint` outside the cluster. Expect `1|3|2|9001|6001|31|9001` for the header, progress rows, owner checkpoints, observations, selection counts, saved replies and observation memberships. The seed contributes one observation, selection count, reply and membership. Equal counts alone cannot establish identity.

## Reopen and restore

Keep the `inventory_trial` and `inventory_counts` functions from the installation you just ran, including when you follow this procedure for the [regional fixture](inventory-region.md#restart-and-restore). Stop all other clients. After restart and again after restore, run the lab's `require_layout` before reading or counting inventory. A detached partition can hide observations from a parent table scan.

```sh
clean_pg "$BIN/pg_ctl" -D "$DATA" -m fast -w stop
clean_pg "$BIN/pg_ctl" -D "$DATA" -l "$SOCKET/server.log" -w start
require_layout
inventory_trial read
inventory_counts
```

Require the original fingerprint and counts. Stop on any discrepancy. In this disposable cluster only, save a full logical backup, retain the installed database under another name and restore to an empty database. [Load through the partition roots](postgres-runner.md#check-the-record-layout) so the target routes each record and membership. Do not substitute a shared service or any other dump.

```sh
archive=$(mktemp "$SOCKET/inventory.XXXXXXXX")
connection="dbname=qualification requirepeer=$ACCOUNT require_auth=none passfile=$SOCKET/unused connect_timeout=5"
flags=(-w -h "$SOCKET" -p 57543 -U "$ACCOUNT" -d "$connection")
clean_pg "$BIN/pg_dump" "${flags[@]}" -Fc --quote-all-identifiers --load-via-partition-root --file "$archive"
owner_psql postgres \
    -c 'ALTER DATABASE qualification RENAME TO installed_inventory' \
    -c 'CREATE DATABASE qualification TEMPLATE template0' \
    -c 'REVOKE ALL ON DATABASE qualification FROM PUBLIC' \
    -c 'GRANT CONNECT ON DATABASE qualification TO openmsp'
clean_pg "$BIN/pg_restore" "${flags[@]}" --single-transaction --exit-on-error "$archive"
require_layout
inventory_trial read
inventory_counts
```

Compare the result with the **first** run again, then [stop the cluster](stage-lab.md#stop-the-cluster). A failed restore can leave the original under `installed_inventory`. Preserve both databases and the archive. Do not rerun the rename or direct writes at either copy.

## Interpret the results

Each scan runs `GetNode` and `ListNodeAssertions` for every resource. The [answer checker](../../tests/postgres/inventory/answers.blood) verifies the item, both targets and the source facts in reverse posting order. Both replies must carry the epoch derived from the sealed provider checkpoint. Installation also compares that epoch with the original receipt. The fingerprint binds the starting checkpoint and every ordered reply. Compare generated row IDs through this fingerprint. The checker validates their shape and uniqueness within a history, without independently predicting each ID. The final checkpoint must be unchanged. Keep the original fingerprint even when all other checks pass.

`node_ns` and `history_ns` each report nearest-rank p50, p95, p99, maximum and total time in nanoseconds for 3,000 serial reads. They include authorization, transaction setup, query, commit and session reset on one reused connection. They exclude opening the connection, preparing the request and comparing the answer. The host timer measures elapsed time while the domain clock stays fixed. The 1,200-second case budget covers the entire live exercise. The outer deadline includes compilation. Neither changes the database transaction limits.

Add `node_ns.total` and `history_ns.total` to get the elapsed nanoseconds inside the 6,000 successful calls. Use integers that preserve every digit. Record the elapsed time of the entire run separately, including compilation, retries and untimed checks. Percentiles alone cannot tell you how long all the reads took.

These measurements cover one caller at a time and small synthetic payloads. They cannot establish tenant fairness, sustained capacity, mixed traffic, a complete migration, failover or recovery of unqueried records.

## Compare alias and count lookups

Use two builds that differ only in [how they look up aliases and counts](record-node-detail.md#check-alias-and-count-lookup). Keep the record schema, partition layout, checkpoint encoding and fixture identical. Results for `record-qualification/10` apply only to the layout tested then. Preserve older targets and install a fresh fixture for the partitioned tables, even if a retained header has the same schema identifier.

Alternate read-only runs on the same retained fixture and server version. Check the original fingerprint and counts after each run. Record cache conditions and failures. Compare each command's timing distribution separately.

Count statement submissions separately from elapsed time. The fixture has direct subjects and small counts. For each of the 6,000 timed calls, expect three separate alias and count lookups on the scalar path and one combined query on the new path. Exclude connection setup, checkpoint comparisons and monitoring queries.
