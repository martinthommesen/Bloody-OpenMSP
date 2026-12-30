# Recover one region of a Reference inventory

Exercise a handoff from the local store to private PostgreSQL. Start with an approved company, purchased stock and enabled inventory feeds. Then add observations **only on the staged copy**. This keeps the largest part of the inventory out of the local company's encrypted row.

The [exercise](../../tests/postgres/region.blood) takes the last five sites, 295 through 299, of customer 299 in the [Reference plan](inventory-workloads.md). They form a complete region. Each site has 20 purchased assets, 80 configuration items and 300 directed links. Every tenth link crosses a site boundary. All five sites together have 100 assets, 400 items, 1,500 links and 150 cross-site links. Both managed connectivity and cold storage are represented.

Use a fresh, disposable database. This is a serial check of one region with simulated time. It does not exercise all 300 customers, a full company, live cutover or concurrent demand. The [3,000-item recovery trial](inventory-recovery.md) uses a different inventory fixture and a separate database.

## Check the inputs and evidence

From the checkout root, with the [pinned compiler](../toolchain.md) and no database trial settings, run the following checks.

```sh
blood test tests/qualification/site_prefix.blood tests/state/qualification/site_prefix.blood tests/postgres/inventory/install.blood tests/state/inventory_install.blood --engine native
blood test tests/postgres/region.blood tests/postgres/region tests/state/record_region_answers.blood tests/state/record_region_extent.blood tests/state/record_region_stock.blood tests/state/record_read_admission.blood --engine native
```

Require no failures, skips or refusals and nonempty exhaustive `Proved` for each finite check.

| Model | States | Edges | Evidence and limits |
| --- | ---: | ---: | --- |
| [Site preparation](workload-sites.md) | 15 | 90 | A site needs the accepted count before the workload can use the binding. |
| [Worker attempts](inventory-recovery.md) | 60 | 1,380 | Each of the two batch sizes has its own proof. Commit, exact retry and conflicting input must match the checkpoint and reply. |
| [Region extent](../../tests/state/record_region_extent.blood) | 72 | 5,184 | Cross zero through six batches and the largest unsigned count with intact evidence or eight changes to counts, jobs, zones and journal hashes. Only the first six intact checkpoints qualify. |
| [Stock page](../../tests/state/record_region_stock.blood) | 22 | 484 | Compare page and unit evidence with two reviewed purchases. |
| [Observation layout](../../tests/state/record_region_answers.blood) | 400 | 800 | Independently reconstruct each subject's fact positions and contents in its generated batch. |
| [Trial selection](record-read-cycles.md) | 224 | 50,176 | Only the requested database exercise may run. |

Native tests also check altered replies through the [answer checker](../../tests/postgres/region/answers.blood). Only the live run exercises PostgreSQL, connection renewal and recovery.

## Install once

Follow the [private lab procedure](stage-lab.md) through restart, peer preflight and `require_layout` on Linux x86-64. Use matching PostgreSQL 17 or 18 client and server tools including `pg_dump` and `pg_restore`. Allow space for the original, backup, restored database and transaction log. Keep that Bash shell open with error checking enabled. Define the two functions below for this trial only.

```sh
inventory_trial() (
    case "$1" in install|read) ;; *) return 2 ;; esac
    unset OPENMSP_TEST_RECOVERY OPENMSP_TEST_MEASURE OPENMSP_TEST_CYCLES OPENMSP_TEST_STREAM OPENMSP_TEST_CHECKED_ALARM
    export OPENMSP_TEST_INVENTORY="region-$1" OPENMSP_TEST_SOCKET="$SOCKET" OPENMSP_TEST_USER="$ACCOUNT"
    export BLOOD_NO_VERDICT_CACHE=1 BLOOD_TOOLCHAIN_AUTO=0 LD_LIBRARY_PATH="$CLIENT_LIB"
    timeout 2700s blood test tests/postgres/region.blood --engine native --timeout 1200 --show-output
)
inventory_counts() {
    owner_psql qualification -At -c "
        SELECT
            (SELECT count(*) FROM work.source_snapshot),
            (SELECT count(*) FROM work.transfer_progress),
            string_agg(revision::text, ',' ORDER BY revision) FILTER (WHERE family='position'),
            count(*),
            count(*) FILTER (WHERE family='assertion'),
            count(*) FILTER (WHERE family='fact_count'),
            (SELECT count(*) FROM work.members WHERE family='asset'),
            (SELECT count(*) FROM work.members WHERE family='assertion')
        FROM work.records"
}
inventory_trial install
inventory_counts
```

Use the extended test deadline only for the live trial. Keep the database timeouts unchanged. Require exit 0, one executed and passed test, no cached verdict, skip or refusal, and one `OPENMSP_REGION=` line with a 64-character lowercase hexadecimal digest. Save the digest privately outside the cluster. The owner query must return `1|3|1,6|7242|1900|800|100|1900`. The record total includes six [company list counts](record-company-lists.md) each for the provider and the company. The three progress rows cover the provider directory, the company and the completion marker at ordinal zero.

The [installer](../../tests/postgres/region/install.blood) uses the distributed one-hour plan, schedule seed 42 and dataset seed 20261229. It registers the company, checks an approved shift and verifies five purchases and feeds. The frozen local snapshot and [stage comparison](verify-stage.md) must agree on both owners before the first batch. Each worker call adds 380 observations at simulated second 1800000000. Repeating the call must recover the saved answer. Changing one lifetime under the same key must return 409 without advancing the company.

| Company checkpoint | Changes | Current rows | Saved replies | Generation |
| --- | ---: | ---: | ---: | ---: |
| After transfer | 222 | 221 | 17 | 1 |
| After five batches | 2,122 | 2,121 | 22 | 6 |

## Restart and restore

Use the [restart and restore commands](inventory-recovery.md#reopen-and-restore) in the same Bash shell. **Keep the two regional functions above.** Start at the server stop command. Do not run the other guide's installation step. Keep the full dump and load through the partition roots.

Run `require_layout` after restart and again after restore. Stop on failure. A detached partition can hide records or memberships from the owner counts. After each read require the original regional digest and counts. The read mode never posts another batch.

At simulated second 1800000060 the [stock reader](../../tests/postgres/region/stock.blood) checks saved registrations and the Operator's complete site page. A requester without a grant and an operator from another company must each receive 403. Every node and its ordered history must match the generated inventory. The final digest includes both checkpoints, all five site bindings and asset pages, and all 400 node and history pairs. It excludes server process IDs and timings.

Stop on any discrepancy. Keep the failed target, notices, saved evidence and any archive for diagnosis. Each site commits separately. Never repeat the install on a partial or populated target. A fresh install needs a fresh lab. The original staged image is expected to differ after the first committed batch.
