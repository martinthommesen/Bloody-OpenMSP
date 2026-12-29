# Inspect a late alarm page in PostgreSQL

Use this optional [SQL fixture](../../tests/postgres/plan.sql) to see how many records PostgreSQL examines to return 25 alarm memberships. A query can use both primary indexes and still scan most of a tenant's alarms for each member. Compare the first and last pages of the [adapter query](../../adapters/database/postgres/membership.blood) with a plain join in the same snapshot.

## Start with an empty database

Use a fresh, disposable Linux cluster for each run. Follow the [private peer requirements](postgres-preflight.md#prepare-the-connection) and verify the session. Run the server and client as the same unprivileged OS user. The database owner must have that user's name. The restricted database login is `openmsp`. Require the current [schema](../../adapters/database/postgres/schema.sql) already installed in `qualification`, with no other user tables. Keep the [restart exercise](postgres-runner.md) separate.

Never run this against a working store. The fixture inserts synthetic placeholders, uses disk and generates WAL even though the transaction rolls back. Keep personal data and credentials out of the cluster and environment.

As the owner, verify all four counts are zero before and after the trial. Disconnect before starting the fixture. It refuses other sessions.

```sql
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

Use a new process each time. A failed guard raises a division error. Any SQL error stops the file and disconnects, abandoning the transaction. To check refusal, substitute `application_name=wrong` on a fresh setup. Require a nonzero exit before the first insert and unchanged counts.

On success require exit 0, `private_peer`, `empty_store`, `one_visible` and `separated` all equal to 1, then `ROLLBACK` and `rolled_back` equal to 1. The unscoped source header anchors records and progress through foreign keys. Memberships require a matching record. The fixture uses a placeholder header and never admits application commands. Row security alone can hide an occupied store. After interruption, confirm the session has ended before checking the counts. Discard the trial on any discrepancy.

## Compare the eight plans

Each tenant has 30,000 alarm records and 30,000 members. Both use the same row IDs, positions and selection ID. Every payload is 2,156 bytes of compressible text. The fixture leaves planner statistics untouched between insertion and measurement. The first seven plans leave the directory unset to isolate the effect of setting it in plan 8.

| Plans | Lookup | Zero-based positions |
| --- | --- | --- |
| 1 and 5 | Plain join with the same inline size check | 29,975–29,999 |
| 2 | Current correlated lookup | 0–24 |
| 3 and 4 | Current correlated lookup | 29,975–29,999 |
| 6 and 7 | Plain join returning the entire field | First and last pages |
| 8 | Current lookup with the [directory scope](../../adapters/database/postgres/records.blood) also set, no provider records | 29,975–29,999 |

Require 25 output rows in each plan. Inspect the membership range, record index condition, actual rows **per loop**, loop count, rows discarded by the join and buffer hits and reads. Look for a lookup by tenant, family and row ID that returns one record per member even on the final page. Keep all plans, execution times, server settings and the checkout revision together. An unexpected scan warrants investigation even if the elapsed time is short.

## Earlier results

These results date from `record-qualification/4`, before the addition of `work.transfer_progress`. Independent counts before and after rollback found all three tables in that schema empty. Use the [four counts](#start-with-an-empty-database) for the current schema.

Two runs per server on fresh Linux clusters returned 25 rows for each of the eight plans. PostgreSQL 18.7 discarded 749,675 candidates on each plain-join tail run. PostgreSQL 17.12 already used the full record key. Both versions read one record per member with the correlated lookup, including the directory case. Plan choices can change with schema, statistics and server settings.

Use the [membership](record-members.md) and [scope](record-scope.md) checks for the Blood invariants. Their models exclude SQL execution. This exercise skips envelope authentication, large-record fallback and command authorization. Use the [paired command comparison](record-measure.md) for application timings.
