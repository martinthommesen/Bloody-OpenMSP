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

-- Same opaque IDs in both scopes, with distinguishable payloads.
PREPARE seed_window(text) AS
INSERT INTO work.records (tenant, family, row_id, revision, sealed)
SELECT repeat($1,64), 'row_order', lpad(to_hex(i),64,'0'), 0,
       rpad($1 || i, CASE i WHEN 29955 THEN 16384 WHEN 29974 THEN 16385 ELSE 2156 END, 'x')
FROM generate_series(0,29999) i;

SELECT set_config('openmsp.tenant',repeat('a',64),true);
EXECUTE seed_window('a');
SELECT set_config('openmsp.tenant',repeat('b',64),true);
EXECUTE seed_window('b');
SELECT 1 / (count(*) = 30000 AND min(tenant) = repeat('b',64) AND max(tenant) = repeat('b',64))::int
    AS one_visible FROM work.records;

-- Key 30000 exists only in the other scope or the other family.
INSERT INTO work.records (tenant, family, row_id, revision, sealed)
VALUES (repeat('b',64),'row_order',lpad(to_hex(30000),64,'0'),0,rpad('b30000',2156,'x'));
SELECT set_config('openmsp.tenant',repeat('a',64),true);
INSERT INTO work.records (tenant, family, row_id, revision, sealed)
VALUES (repeat('a',64),'audit',lpad(to_hex(30000),64,'0'),30000,rpad('a30000',2156,'x'));
SELECT 1 / (count(*) = 0)::int AS separated FROM work.records WHERE tenant = repeat('b',64);

-- A permuted final window, its first seven keys and a missing middle key.
WITH keys AS (
    SELECT n, 29936 + (19*n)%64 AS i FROM generate_series(0,63) n
)
SELECT string_agg(lpad(to_hex(i),64,'0'),',' ORDER BY n) AS full_ids,
       array_agg(i ORDER BY n) AS full_order,
       string_agg(lpad(to_hex(i),64,'0'),',' ORDER BY n) FILTER (WHERE n < 7) AS partial_ids,
       lpad(to_hex(30000),64,'0') AS miss,
       lpad(to_hex(29974),64,'0') || ',' || lpad(to_hex(30000),64,'0') || ',' || lpad(to_hex(29955),64,'0') AS gap
FROM keys \gset

-- Use the same SQL for the standalone plans and the exact result checks.
SELECT $probe$SELECT r.row_id,r.revision::text,CASE WHEN octet_length(r.sealed) <= 16384 THEN r.sealed ELSE '' END FROM unnest(string_to_array($3,',')) WITH ORDINALITY k(id,n) CROSS JOIN LATERAL (SELECT row_id,revision,sealed FROM work.records WHERE tenant=$1 AND family=$2 AND row_id=k.id LIMIT 1) r ORDER BY k.n$probe$ AS probe \gset
PREPARE read_window AS :probe;

-- Compare every tuple in emitted order. Only the expected side sorts the
-- supplied integer positions. The 16385-byte row needs a separate fetch.
PREPARE check_window(text,text,text,integer[]) AS
SELECT 1 / (ARRAY(
    SELECT jsonb_build_array(id,rev,body) FROM (:probe) AS actual(id,rev,body)
) = ARRAY(
    SELECT jsonb_build_array(lpad(to_hex(i),64,'0'), CASE WHEN $2 = 'audit' THEN i::text ELSE '0' END,
           CASE WHEN i = 29974 THEN '' ELSE rpad(left($1,1) || i, CASE WHEN i = 29955 THEN 16384 ELSE 2156 END, 'x') END)
    FROM unnest($4) WITH ORDINALITY expected(i,n) ORDER BY n
))::int AS exact_window;

EXECUTE check_window(repeat('b',64),'row_order',:'partial_ids','{}');
SELECT set_config('openmsp.directory',repeat('b',64),true);
EXPLAIN (ANALYZE, BUFFERS) EXECUTE read_window(repeat('a',64),'row_order',:'full_ids');
EXPLAIN (ANALYZE, BUFFERS) EXECUTE read_window(repeat('a',64),'row_order',:'partial_ids');
EXPLAIN (ANALYZE, BUFFERS) EXECUTE read_window(repeat('b',64),'row_order',:'partial_ids');
EXPLAIN (ANALYZE, BUFFERS) EXECUTE read_window(repeat('a',64),'row_order',:'gap');
EXPLAIN (ANALYZE, BUFFERS) EXECUTE read_window(repeat('a',64),'audit',:'miss');

EXECUTE check_window(repeat('a',64),'row_order',:'full_ids',:'full_order');
EXECUTE check_window(repeat('a',64),'row_order',:'partial_ids','{29936,29955,29974,29993,29948,29967,29986}');
EXECUTE check_window(repeat('b',64),'row_order',:'partial_ids','{29936,29955,29974,29993,29948,29967,29986}');
EXECUTE check_window(repeat('a',64),'row_order',:'gap','{29974,29955}');
EXECUTE check_window(repeat('a',64),'row_order',:'miss','{}');
EXECUTE check_window(repeat('b',64),'row_order',:'miss','{30000}');
EXECUTE check_window(repeat('a',64),'audit',:'miss','{30000}');

-- Confirm the omitted envelope is retrievable at the same revision.
SELECT 1 / (EXISTS (
    SELECT FROM work.records WHERE tenant = repeat('a',64) AND family = 'row_order'
       AND row_id = lpad(to_hex(29974),64,'0') AND revision = 0 AND sealed = rpad('a29974',16385,'x')
))::int AS fallback_body;

ROLLBACK;
SELECT 1 / (NOT EXISTS (SELECT FROM work.source_snapshot)
            AND NOT EXISTS (SELECT FROM work.transfer_progress))::int AS rolled_back;
