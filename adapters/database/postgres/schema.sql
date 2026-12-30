-- Install in an empty qualification database as its administrator.
-- The application role never owns the schema or its tables.
BEGIN;

CREATE SCHEMA work;
REVOKE ALL ON SCHEMA work FROM PUBLIC;
GRANT USAGE ON SCHEMA work TO openmsp;

-- Commit the header with the first owner. Both atomic and streamed
-- imports must bind every position to this one source.
CREATE TABLE work.source_snapshot (
    singleton boolean PRIMARY KEY DEFAULT true CHECK (singleton),
    token text NOT NULL UNIQUE CHECK (token ~ '^[0-9a-f]{64}$'),
    sealed text NOT NULL CHECK (octet_length(sealed) BETWEEN 1 AND 4194304)
);
GRANT SELECT, INSERT ON work.source_snapshot TO openmsp;

-- Positive ordinals follow the expanded owner order. Only a verified
-- end of stream permits the separate completion binding at ordinal zero.
CREATE TABLE work.transfer_progress (
    ordinal bigint PRIMARY KEY CHECK (ordinal >= 0),
    token text NOT NULL REFERENCES work.source_snapshot (token),
    binding text NOT NULL CHECK (binding ~ '^[0-9a-f]{64}$')
);
GRANT SELECT, INSERT ON work.transfer_progress TO openmsp;

CREATE TABLE work.records (
    tenant text NOT NULL CHECK (tenant ~ '^[0-9a-f]{64}$'),
    family text NOT NULL CHECK (octet_length(family) BETWEEN 1 AND 80),
    row_id text NOT NULL CHECK (row_id ~ '^[0-9a-f]{64}$'),
    revision numeric(20,0) NOT NULL CHECK (revision BETWEEN 0 AND 18446744073709551615),
    sealed text NOT NULL CHECK (octet_length(sealed) BETWEEN 1 AND 4194304),
    source boolean NOT NULL DEFAULT true REFERENCES work.source_snapshot (singleton),
    PRIMARY KEY (tenant, family, row_id),
    CHECK (family <> 'selection' OR revision = 0),
    CHECK (family <> 'fact_count' OR revision BETWEEN 1 AND 500),
    CHECK (family <> 'timeline_count' OR revision <= 9223372036854775807)
) PARTITION BY HASH (tenant);

-- Acknowledgements preserve alarm order. Detail selections keep ticket
-- references, subject candidates and grant histories in source order.
-- Each site's asset selections follow asset ID order for their audience.
CREATE TABLE work.members (
    tenant text NOT NULL,
    selection text NOT NULL CHECK (selection ~ '^[0-9a-f]{64}$'),
    position bigint NOT NULL CHECK (position >= 0),
    family text NOT NULL CONSTRAINT members_family_v12 CHECK (
        family = ANY ('{alarm,subscription,work_item,node,assertion,site_grant,subject,asset,timeline,binding,role,sla_policy,calendar,agreement_party,override}'::text[])
    ),
    row_id text NOT NULL,
    binding text NOT NULL CHECK (binding ~ '^[0-9a-f]{64}$'),
    PRIMARY KEY (tenant, selection, position),
    UNIQUE (tenant, selection, row_id),
    FOREIGN KEY (tenant, family, row_id)
        REFERENCES work.records (tenant, family, row_id)
) PARTITION BY HASH (tenant);

-- Keep the shared record and selection indexes small for concurrent owners.
-- Only the parents expose a policy. Application traffic must never address
-- a leaf directly, including after a logical restore.
DO $leaves$
DECLARE
    parent text;
    child text;
    slot integer;
BEGIN
    FOREACH parent IN ARRAY ARRAY['records', 'members'] LOOP
        FOR slot IN 0..15 LOOP
            child := parent || '_p' || slot;
            EXECUTE format(
                'CREATE TABLE work.%I PARTITION OF work.%I FOR VALUES WITH (modulus 16, remainder %s)',
                child, parent, slot);
            EXECUTE format('REVOKE ALL ON work.%I FROM PUBLIC, openmsp', child);
            EXECUTE format('ALTER TABLE work.%I ENABLE ROW LEVEL SECURITY', child);
        END LOOP;
    END LOOP;
END
$leaves$;

ALTER TABLE work.records ENABLE ROW LEVEL SECURITY;
ALTER TABLE work.members ENABLE ROW LEVEL SECURITY;

-- The adapter supplies opaque identifiers with transaction-local settings.
-- An unset scope grants nothing. Provider facts belong to a separate scope.
CREATE POLICY read_records ON work.records FOR SELECT TO openmsp
    USING (tenant = current_setting('openmsp.tenant', true)
        OR tenant = current_setting('openmsp.directory', true));
CREATE POLICY insert_records ON work.records FOR INSERT TO openmsp
    WITH CHECK (tenant = current_setting('openmsp.tenant', true));
CREATE POLICY revise_records ON work.records FOR UPDATE TO openmsp
    USING (tenant = current_setting('openmsp.tenant', true)
        AND family IN ('alarm', 'position', 'delivery', 'fact_count', 'timeline_count'))
    WITH CHECK (tenant = current_setting('openmsp.tenant', true)
        AND family IN ('alarm', 'position', 'delivery', 'fact_count', 'timeline_count'));
CREATE POLICY read_members ON work.members FOR SELECT TO openmsp
    USING (tenant = current_setting('openmsp.tenant', true));
CREATE POLICY insert_members ON work.members FOR INSERT TO openmsp
    WITH CHECK (tenant = current_setting('openmsp.tenant', true));

GRANT SELECT, INSERT, UPDATE (revision, sealed) ON work.records TO openmsp;
GRANT SELECT, INSERT ON work.members TO openmsp;

-- Share the physical admission check across the owner, importer and
-- frozen reader. Inspect the catalogs without reading application rows.
CREATE VIEW work.record_layout WITH (security_invoker = true) AS
WITH relations AS (
    SELECT c.*, n.nspowner
    FROM pg_catalog.pg_class c JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
    WHERE n.nspname = 'work' AND c.relkind IN ('r', 'p', 'f', 'm')
), roots AS (
    SELECT c.oid, c.relname
    FROM relations c
    WHERE c.relpersistence = 'p' AND c.relowner = c.nspowner
      AND c.nspowner = (SELECT datdba FROM pg_catalog.pg_database WHERE datname = current_database())
      AND NOT c.relispartition
      AND ((c.relname IN ('source_snapshot', 'transfer_progress') AND c.relkind = 'r'
            AND NOT c.relrowsecurity AND NOT c.relhassubclass)
        OR (c.relname IN ('records', 'members') AND c.relkind = 'p'
            AND c.relrowsecurity AND pg_get_partkeydef(c.oid) = 'HASH (tenant)'))
), leaves AS (
    SELECT c.oid, c.relacl, c.relowner
    FROM roots r
    JOIN pg_catalog.pg_inherits i ON i.inhparent = r.oid
    JOIN relations c ON c.oid = i.inhrelid
    JOIN generate_series(0, 15) slot ON c.relname = r.relname || '_p' || slot
    WHERE r.relname IN ('records', 'members')
      AND NOT i.inhdetachpending AND c.relispartition AND c.relkind = 'r'
      AND c.relpersistence = 'p' AND c.relowner = c.nspowner AND c.relrowsecurity
      AND pg_get_expr(c.relpartbound, c.oid) = format('FOR VALUES WITH (modulus 16, remainder %s)', slot)
)
SELECT (SELECT count(*) FROM roots) = 4 AND (SELECT count(*) FROM relations) = 36
       AND count(*) = 32 AS attached,
       count(*) FILTER (WHERE
           NOT has_any_column_privilege('openmsp', l.oid, 'SELECT,INSERT,UPDATE,REFERENCES')
           AND NOT has_table_privilege('openmsp', l.oid, 'DELETE,TRUNCATE,TRIGGER,MAINTAIN')
           AND NOT EXISTS (SELECT FROM pg_catalog.pg_policy WHERE polrelid = l.oid)
           AND NOT EXISTS (SELECT FROM aclexplode(l.relacl) WHERE grantee <> l.relowner)
           AND NOT EXISTS (SELECT FROM pg_catalog.pg_attribute, LATERAL aclexplode(attacl)
                           WHERE attrelid = l.oid AND grantee <> l.relowner)
       ) = 32 AS isolated,
       -- Pin the deparsed CHECK as well as its name. A weaker replacement
       -- on the same column must not identify a fresh target as this format.
       CASE WHEN EXISTS (
           SELECT FROM roots r
           JOIN pg_catalog.pg_constraint k ON k.conrelid = r.oid
           JOIN pg_catalog.pg_attribute a ON a.attrelid = r.oid AND a.attname = 'family'
           WHERE r.relname = 'members' AND k.conname = 'members_family_v12'
             AND k.contype = 'c' AND k.convalidated AND k.conislocal AND NOT k.connoinherit
             AND k.conkey = ARRAY[a.attnum] AND a.attnotnull AND a.atttypid = 'pg_catalog.text'::regtype
             AND encode(sha256(convert_to(pg_get_expr(k.conbin, k.conrelid), 'UTF8')), 'hex')
                 = 'aec4b5f2ce088b8aefeffd533cdb57fa18b52cf9fb14ff59e1a449f76d90319a'
       ) THEN 'record-qualification/12' ELSE '' END AS record_format
FROM leaves l;

GRANT SELECT ON work.record_layout TO openmsp;
COMMIT;
