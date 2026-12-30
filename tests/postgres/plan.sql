-- Run once through a fresh psql -X -v ON_ERROR_STOP=1 process as documented
-- in docs/verification/record-plan.md. A failed check aborts the transaction.
BEGIN ISOLATION LEVEL SERIALIZABLE;
SET LOCAL search_path = pg_catalog;
SET LOCAL lock_timeout = '5s';
SET LOCAL statement_timeout = '120s';
SET LOCAL idle_in_transaction_session_timeout = '30s';
SET LOCAL transaction_timeout = '5min';

-- Each guard must return 1. Treat an unknown identity as a refusal too.
SELECT 1 / (EXISTS (
    SELECT FROM pg_database d, pg_roles r
    WHERE d.datname = current_database() AND d.datname = 'qualification'
      AND r.rolname = current_user AND current_user = 'openmsp' AND session_user = current_user
      AND d.datdba <> r.oid AND system_user = ('peer:' || pg_get_userbyid(d.datdba))
      AND r.rolcanlogin AND NOT (r.rolsuper OR r.rolcreatedb OR r.rolcreaterole
          OR r.rolinherit OR r.rolreplication OR r.rolbypassrls)
      AND NOT EXISTS (SELECT FROM pg_auth_members WHERE member = r.oid)
      AND NOT has_database_privilege(r.oid, d.oid, 'CREATE')
      AND NOT has_database_privilege(r.oid, d.oid, 'TEMPORARY')
      AND current_setting('application_name') = 'openmsp_plan'
      AND current_setting('server_version_num')::int / 10000 IN (17, 18)
      AND current_setting('port') = '57543' AND current_setting('listen_addresses') = ''
      AND inet_client_addr() IS NULL AND inet_server_addr() IS NULL
      AND current_setting('row_security') = 'on'
      AND current_setting('openmsp.tenant', true) IS NULL
      AND current_setting('openmsp.directory', true) IS NULL
))::int AS private_peer;

-- An unscoped read of the two protected tables alone cannot prove emptiness.
-- Both require a source header through the installed foreign keys. Inserting
-- that same singleton also conflicts with a concurrent import.
SELECT 1 / (
    NOT EXISTS (SELECT FROM pg_stat_activity WHERE datname = current_database() AND pid <> pg_backend_pid())
    AND (SELECT attached AND isolated AND record_format = 'record-qualification/12' FROM work.record_layout) IS TRUE
    -- The view checks the work schema. Keep the database-wide exclusion too.
    AND NOT EXISTS (
        SELECT FROM pg_class c
        WHERE relkind IN ('r', 'p', 'm', 'f')
          AND relnamespace NOT IN ('pg_catalog'::regnamespace, 'information_schema'::regnamespace)
          AND oid NOT IN ('work.records'::regclass, 'work.members'::regclass,
                          'work.source_snapshot'::regclass, 'work.transfer_progress'::regclass)
          AND NOT (relnamespace = 'work'::regnamespace AND relkind = 'r' AND relispartition
                   AND EXISTS (
                       SELECT FROM pg_inherits i
                       WHERE i.inhrelid = c.oid AND NOT i.inhdetachpending
                         AND i.inhparent IN ('work.records'::regclass, 'work.members'::regclass)
                   ))
    )
    AND row_security_active('work.records'::regclass)
    AND row_security_active('work.members'::regclass)
    AND NOT row_security_active('work.source_snapshot'::regclass)
    AND NOT row_security_active('work.transfer_progress'::regclass)
    AND has_table_privilege('work.transfer_progress', 'SELECT')
    AND has_table_privilege('work.transfer_progress', 'INSERT')
    AND NOT has_any_column_privilege('work.transfer_progress', 'UPDATE,REFERENCES')
    AND NOT has_table_privilege('work.transfer_progress', 'DELETE,TRUNCATE,TRIGGER')
    AND EXISTS (SELECT FROM pg_constraint WHERE contype = 'f' AND convalidated
                AND conrelid = 'work.records'::regclass AND confrelid = 'work.source_snapshot'::regclass)
    AND EXISTS (SELECT FROM pg_constraint WHERE contype = 'f' AND convalidated
                AND conrelid = 'work.members'::regclass AND confrelid = 'work.records'::regclass)
    AND EXISTS (SELECT FROM pg_constraint WHERE contype = 'f' AND convalidated
                AND conrelid = 'work.transfer_progress'::regclass AND confrelid = 'work.source_snapshot'::regclass
                AND conkey = ARRAY(SELECT attnum FROM pg_attribute WHERE attrelid = conrelid AND attname = 'token')
                AND confkey = ARRAY(SELECT attnum FROM pg_attribute WHERE attrelid = confrelid AND attname = 'token'))
    AND NOT EXISTS (SELECT FROM work.source_snapshot)
    AND NOT EXISTS (SELECT FROM work.transfer_progress)
)::int AS empty_store;

SELECT version(), current_setting('shared_buffers'), current_setting('jit'), current_setting('plan_cache_mode');
INSERT INTO work.source_snapshot (singleton, sealed, token)
VALUES (true, 'placeholder', encode(sha256(convert_to('placeholder', 'UTF8')), 'hex'));

SELECT set_config('openmsp.tenant', repeat('a', 64), true);
INSERT INTO work.records (tenant, family, row_id, revision, sealed)
SELECT repeat('a', 64), 'alarm', lpad(to_hex(i), 64, '0'), 1, repeat('placeholder', 196)
FROM generate_series(0, 29999) i;
INSERT INTO work.members (tenant, selection, position, family, row_id, binding)
SELECT repeat('a', 64), repeat('c', 64), i, 'alarm', lpad(to_hex(i), 64, '0'), repeat('e', 64)
FROM generate_series(0, 29999) i;

SELECT set_config('openmsp.tenant', repeat('b', 64), true);
INSERT INTO work.records (tenant, family, row_id, revision, sealed)
SELECT repeat('b', 64), 'alarm', lpad(to_hex(i), 64, '0'), 1, repeat('placeholder', 196)
FROM generate_series(0, 29999) i;
INSERT INTO work.members (tenant, selection, position, family, row_id, binding)
SELECT repeat('b', 64), repeat('c', 64), i, 'alarm', lpad(to_hex(i), 64, '0'), repeat('e', 64)
FROM generate_series(0, 29999) i;

SELECT 1 / (count(*) = 30000 AND min(tenant) = repeat('b', 64) AND max(tenant) = repeat('b', 64))::int
    AS one_visible FROM work.records;
SELECT 1 / (count(*) = 0)::int AS separated FROM work.members WHERE tenant = repeat('a', 64);
SELECT set_config('openmsp.tenant', repeat('a', 64), true);

-- Same projection and range. Only the record lookup differs.
PREPARE original_page AS
SELECT m.position::text,m.row_id,m.binding,r.revision::text,CASE WHEN octet_length(r.sealed) <= 16384 THEN r.sealed ELSE '' END FROM work.members m JOIN work.records r USING(tenant,family,row_id) WHERE m.tenant=$1 AND m.selection=$2 AND m.family=$3 AND m.position >= $4::bigint AND m.position < $5::bigint ORDER BY m.position LIMIT 500;
-- Keep this statement identical to read_members in adapters/database/postgres/membership.blood.
PREPARE read_page AS
SELECT m.position::text,m.row_id,m.binding,r.revision::text,CASE WHEN octet_length(r.sealed) <= 16384 THEN r.sealed ELSE '' END FROM work.members m CROSS JOIN LATERAL (SELECT revision,sealed FROM work.records WHERE tenant=m.tenant AND family=m.family AND row_id=m.row_id LIMIT 1) r WHERE m.tenant=$1 AND m.selection=$2 AND m.family=$3 AND m.position >= $4::bigint AND m.position < $5::bigint ORDER BY m.position LIMIT 500;

EXPLAIN (ANALYZE, BUFFERS) EXECUTE original_page(repeat('a',64),repeat('c',64),'alarm',29975,30000);
EXPLAIN (ANALYZE, BUFFERS) EXECUTE read_page(repeat('a',64),repeat('c',64),'alarm',0,25);
EXPLAIN (ANALYZE, BUFFERS) EXECUTE read_page(repeat('a',64),repeat('c',64),'alarm',29975,30000);
EXPLAIN (ANALYZE, BUFFERS) EXECUTE read_page(repeat('a',64),repeat('c',64),'alarm',29975,30000);
EXPLAIN (ANALYZE, BUFFERS) EXECUTE original_page(repeat('a',64),repeat('c',64),'alarm',29975,30000);

-- Separate controls for the earlier projection and the adapter's second scope.
PREPARE full_page AS
SELECT m.position::text,m.row_id,m.binding,r.revision::text,r.sealed FROM work.members m JOIN work.records r USING(tenant,family,row_id) WHERE m.tenant=$1 AND m.selection=$2 AND m.family=$3 AND m.position >= $4::bigint AND m.position < $5::bigint ORDER BY m.position LIMIT 500;
EXPLAIN (ANALYZE, BUFFERS) EXECUTE full_page(repeat('a',64),repeat('c',64),'alarm',0,25);
EXPLAIN (ANALYZE, BUFFERS) EXECUTE full_page(repeat('a',64),repeat('c',64),'alarm',29975,30000);
SELECT set_config('openmsp.directory', repeat('d', 64), true);
EXPLAIN (ANALYZE, BUFFERS) EXECUTE read_page(repeat('a',64),repeat('c',64),'alarm',29975,30000);

-- Both scopes now contain the same last key. Keep this SELECT identical
-- to the unlocked lookup_record in adapters/database/postgres/records.blood.
SELECT set_config('openmsp.directory', repeat('b', 64), true);
PREPARE read_record AS
SELECT revision::text,sealed FROM work.records WHERE tenant=$1 AND family=$2 AND row_id=$3;
EXPLAIN (ANALYZE, BUFFERS) EXECUTE read_record(repeat('a',64),'alarm',lpad(to_hex(29999),64,'0'));
EXPLAIN (ANALYZE, BUFFERS) EXECUTE read_record(repeat('b',64),'alarm',lpad(to_hex(29999),64,'0'));
EXPLAIN (ANALYZE, BUFFERS) EXECUTE read_record(repeat('b',64),'alarm',lpad(to_hex(30000),64,'0'));

-- Count actual results separately from EXPLAIN's text rows.
EXECUTE read_record(repeat('a',64),'alarm',lpad(to_hex(29999),64,'0')) \g /dev/null
SELECT 1 / (:ROW_COUNT = 1)::int AS company_hit;
EXECUTE read_record(repeat('b',64),'alarm',lpad(to_hex(29999),64,'0')) \g /dev/null
SELECT 1 / (:ROW_COUNT = 1)::int AS directory_hit;
EXECUTE read_record(repeat('b',64),'alarm',lpad(to_hex(30000),64,'0')) \g /dev/null
SELECT 1 / (:ROW_COUNT = 0)::int AS directory_miss;

ROLLBACK;
SELECT 1 / (NOT EXISTS (SELECT FROM work.source_snapshot)
            AND NOT EXISTS (SELECT FROM work.transfer_progress))::int AS rolled_back;
