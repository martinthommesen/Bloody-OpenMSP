# Inspect alarm pages and point reads in PostgreSQL

Use this optional [SQL fixture](../../tests/postgres/plan.sql) to see how many records PostgreSQL examines to return 25 alarm memberships. A query can use both primary indexes and still scan most of a tenant's alarms for each member. Compare the first and last pages of the [adapter query](../../adapters/database/postgres/membership.blood) with a plain join in the same snapshot.

Then check whether [single-record reads](../../adapters/database/postgres/records.blood) use the full key when both the company and directory contain 30,000 records.

## Start with an empty database

Use a fresh, disposable Linux cluster for each run. Follow the [private peer requirements](postgres-preflight.md#prepare-the-connection) and verify the session. Run the server and client as the same unprivileged OS user. The database owner must have that user's name. The restricted database login is `openmsp`. Require the current [schema](../../adapters/database/postgres/schema.sql) already installed in `qualification`, with no other user tables. Keep the [restart exercise](postgres-runner.md) separate.

Never run this against a working store. The fixture inserts synthetic placeholders, uses disk and generates WAL even though the transaction rolls back. Keep personal data and credentials out of the cluster and environment.

As the owner, check the [record layout](postgres-runner.md#check-the-record-layout) before and after each plan run. Require exactly one row with `attached` and `isolated` true and `record_format` equal to `record-qualification/12`. Stop on a missing column or mismatch, even if the counts are zero.

Require four zero counts. Count through the parents so each row is counted once. Disconnect before starting the fixture. It refuses other sessions.

```sql
SELECT attached, isolated, record_format FROM work.record_layout;
SELECT (SELECT count(*) FROM work.source_snapshot) AS headers,
       (SELECT count(*) FROM work.transfer_progress) AS progress,
       (SELECT count(*) FROM work.records) AS records,
       (SELECT count(*) FROM work.members) AS members;
```

## Run the fixture

From the checkout root, replace the example paths with trusted paths. Use a simple account name and an absolute private socket path without spaces or quotes. Keep the password file absent. Run separately on PostgreSQL 17 and 18 with matching server, client and libpq releases.

```sh
PREFIX=/opt/pgsql17
SOCKET=/run/qualification
env -i PATH=/usr/bin:/bin LD_LIBRARY_PATH="$PREFIX/lib" \
  "$PREFIX/bin/psql" -X -w -e -P pager=off -v ON_ERROR_STOP=1 \
  -h "$SOCKET" -p 57543 -U openmsp \
  -d "dbname=qualification application_name=openmsp_plan requirepeer=$(id -un) require_auth=none passfile=$SOCKET/.openmsp-no-password connect_timeout=5" \
  -f tests/postgres/plan.sql
```

Use a new process each time. A false guard raises a division error. A missing column can stop the query earlier. Any SQL error stops the file and disconnects, abandoning the transaction.

Both SQL files check the layout again as `openmsp`. The `empty_store` guard also rules out extra tables, foreign tables and materialized views in every user schema.

For a valid `plan.sql` run, require exit 0 and a result of 1 for all eight guards. Check `private_peer`, `empty_store`, `one_visible` and `separated` before the plans. After all eleven plans check `company_hit`, `directory_hit` and `directory_miss`, then `ROLLBACK` and `rolled_back`.

Test each refusal on a separate disposable setup. First confirm the layout and four zero counts. Then make only the indicated change, disconnect the owner and run the fixture. Require a nonzero exit before the first insert and unchanged counts in each case. Never reuse a modified target.

| Change | Expected refusal |
| --- | --- |
| Substitute `application_name=wrong` | `private_peer` fails. |
| As owner, run `ALTER TABLE work.members RENAME CONSTRAINT members_family_v12 TO other_marker` | Both flags stay true but `record_format` is empty. The `empty_store` guard fails. |
| Grant `openmsp` direct read access to one leaf | `attached` stays true, `isolated` becomes false and `empty_store` fails. |
| Create an extra table in another user schema | Both layout flags stay true and `empty_store` still fails. |

The unscoped source header anchors records and progress through foreign keys. Memberships require a matching record. The fixture uses a placeholder header and never admits application commands. Row security alone can hide an occupied store. After interruption, confirm the session has ended before checking the counts. Discard the trial on any discrepancy.

For both fixtures, record planning and execution times separately. Inspect the actual leaf scans, their index conditions, loop counts and buffers. A plan can list several leaves and execute only one. Distinguish pruned or never-executed branches from scans that ran but returned no rows. Two tenant keys can share a leaf.

## Inspect ordered restore reads

Use a separate empty database and the same [connection command](#run-the-fixture) with `-f tests/postgres/order_window.sql` in place of `-f tests/postgres/plan.sql`. The [restore fixture](../../tests/postgres/order_window.sql) rolls back its synthetic records. Repeat the [owner checks](#start-with-an-empty-database).

Require exit 0, five plans and all 14 guard results equal to 1, including eight `exact_window` results. The plans cover a shuffled page of 64 keys, seven keys from each of two visible scopes, a missing middle key and an audit entry. Inspect the index conditions for `tenant`, `family` and `row_id`. A key present only in another family or company must leave a gap. The [restore reader](record-order.md) rejects the incomplete page. `fallback_body` checks the separately fetched value above the inline limit.

## Compare the eight page plans

Each tenant has 30,000 alarm records and 30,000 members. Both use the same row IDs, positions and selection ID. Every payload is 2,156 bytes of compressible text. The fixture leaves planner statistics untouched between insertion and measurement. The first seven plans leave the directory unset to isolate the effect of setting it in plan 8.

| Plans | Lookup | Zero-based positions |
| --- | --- | --- |
| 1 and 5 | Plain join with the same inline size check | 29,975–29,999 |
| 2 | Current correlated lookup | 0–24 |
| 3 and 4 | Current correlated lookup | 29,975–29,999 |
| 6 and 7 | Plain join returning the entire field | First and last pages |
| 8 | Current lookup with the [directory scope](../../adapters/database/postgres/records.blood) also set, no provider records | 29,975–29,999 |

Require 25 output rows in each plan. Inspect the membership range, record index condition, actual rows **per loop**, loop count, rows discarded by the join and buffer hits and reads. Look for a lookup by tenant, family and row ID that returns one record per member even on the final page. Keep all plans, execution times, server settings and the checkout revision together. An unexpected scan warrants investigation even if the elapsed time is short.

## Check point reads with a populated directory

The company setting stays on scope `a`. The fixture switches the directory setting from empty scope `d` to populated scope `b`. Each scope ID repeats its letter 64 times. The same family and row ID now exist in both visible scopes. The fixture runs the exact unlocked `lookup_record` query used for individual records, including operator schedules and deferred settings. These plans exclude the [paired provider query](record-commands.md#check-the-provider-directory).

| Plan | Scope | Row ID input | Expected rows |
| --- | --- | --- | --- |
| 9 | Company | 29,999 | 1 |
| 10 | Directory | 29,999 | 1 |
| 11 | Directory | 30,000, just beyond the end | 0 |

The fixture converts each input to hexadecimal and pads it to 64 digits. Inspect the actual rows, loops, buffer hits and reads, and rows removed by filters. Look for all three columns (`tenant`, `family`, `row_id`) in the index condition, including for the miss. The fixture repeats each query outside `EXPLAIN` and checks the result count with psql's `ROW_COUNT`. A passing count can still hide a scan.

The two scopes reuse synthetic alarm rows. These plans cannot establish behavior under concurrent policy changes or across hundreds of companies. The [live exercise](postgres-runner.md) covers [assigned access](../../tests/postgres/access.blood) and [missing records](../../tests/postgres/owners.blood). The [record identity](record-order.md) and [envelope](records.md) models check exact ownership and binding.

## Observed plans

The observations below predate `record-qualification/12`. On PostgreSQL 17.12 and 18.7, separate SQL checks on empty databases confirmed the new layout after restart and a same-version logical restore. Renaming the membership constraint left both flags true and the format empty. Those checks did not run the plan fixtures.

### Earlier partitioned plans

On fresh Linux x86-64 clusters with the partitioned `record-qualification/11` layout, PostgreSQL 17.12 and 18.7 each returned 25 rows for all eight pages. In plans 2, 3, 4 and 8 the current lookup used all three record key columns on a leaf index, with one row per loop for 25 loops. The plain joins discarded 749,675 candidates on each final page and 300 on the first page. Keep the correlated lookup when changing page queries.

Both servers used all three key columns and one loop for each point read. The company and directory hits each touched five shared buffers and the miss touched four. The five restore plans used the full key for 64, 7, 7, 3 and 1 probes respectively. The three-probe window returned two records. The eight guards in `plan.sql` and all 14 in `order_window.sql` passed. The owner found all four tables empty after each rollback. These are observations from newly populated fixtures without concurrent writers. Repeat them after changing the layout, statistics or server settings.

### Earlier point reads

On Linux x86-64 with `record-qualification/10`, PostgreSQL 17.12 and 18.7 each returned 25 rows for every page. Each point read used `records_pkey` with all three key columns and one loop. Both hits touched four shared buffers each. The miss touched three. These were buffer hits in a newly populated fixture. Cold storage can behave differently.

The owner counted zero rows in all four tables before and after the trial on each server. A separate run on each version substituted key 29,999 for the intended directory miss in both statements. The last count guard stopped the script. The owner again found all four tables empty after disconnect.

### Earlier page comparisons

These results date from `record-qualification/4`, before the addition of `work.transfer_progress`. Independent counts before and after rollback found all three tables in that schema empty. Use the [four counts](#start-with-an-empty-database) for the current schema.

Two runs per server on fresh Linux clusters returned 25 rows for each of the eight page plans. PostgreSQL 18.7 discarded 749,675 candidates on each plain-join tail run. PostgreSQL 17.12 already used the full record key. Both versions read one record per member with the correlated lookup, including the empty directory case. Those runs excluded the three point reads. Plan choices can change with schema, statistics and server settings.

Use the [membership](record-members.md) and [scope](record-scope.md) checks for the Blood invariants. Their models exclude SQL execution. This exercise skips envelope authentication, large-record fallback and command authorization. Use the [paired command comparison](record-measure.md) for application timings.
