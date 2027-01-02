\set openmsp_incident true
\ir schema.sql

BEGIN;
SELECT pg_catalog.format('CREATE TABLE work.incident_%s PARTITION OF work.records FOR VALUES WITH (MODULUS 16, REMAINDER %s)', n, n)
FROM pg_catalog.generate_series(0, 15) n
\gexec
\if :{?openmsp_held}
DROP POLICY revise_records ON work.records;
\set profile 'held-evidence/1'
\elif :{?openmsp_business}
ALTER POLICY revise_records ON work.records
    USING (tenant = current_setting('openmsp.tenant', true) AND family IN ('position','site_grant','site_order','service_delivery','billing_adjustment','bill_delivery','subject'))
    WITH CHECK (tenant = current_setting('openmsp.tenant', true) AND family IN ('position','site_grant','site_order','service_delivery','billing_adjustment','bill_delivery','subject'));
-- Capture both values in the original insert. No owner-list work is
-- needed to select the short identity on a later order read.
ALTER TABLE work.source_snapshot
    ADD COLUMN business_identity text NOT NULL CHECK (octet_length(business_identity) BETWEEN 1 AND 1024),
    ADD COLUMN transfer_digest text NOT NULL,
    ADD CONSTRAINT business_transfer_digest CHECK (transfer_digest = encode(sha256(convert_to(sealed,'UTF8')),'hex'));
\set profile 'business-qualification/2'
\elif :{?openmsp_credit}
ALTER POLICY revise_records ON work.records
    USING (tenant = current_setting('openmsp.tenant', true) AND family IN ('work_item','position','service_decision','asset'))
    WITH CHECK (tenant = current_setting('openmsp.tenant', true) AND family IN ('work_item','position','service_decision','asset'));
\set profile 'credit-qualification/1'
\else
ALTER POLICY revise_records ON work.records
    USING (tenant = current_setting('openmsp.tenant', true) AND family IN ('work_item','position','delivery'))
    WITH CHECK (tenant = current_setting('openmsp.tenant', true) AND family IN ('work_item','position','delivery'));
\set profile 'incident-qualification/1'
\endif

CREATE VIEW work.incident_catalog AS
WITH relations AS (
    SELECT oid, relname, relowner, relkind, relacl, relrowsecurity, relforcerowsecurity, relpartbound
    FROM pg_catalog.pg_class
    WHERE relnamespace = 'work'::regnamespace AND relkind IN ('r','p','f')
)
SELECT pg_catalog.jsonb_build_array(
    (SELECT jsonb_agg(r ORDER BY oid) FROM relations r),
    (SELECT jsonb_agg(a ORDER BY attrelid, attnum) FROM pg_catalog.pg_attribute a
        WHERE attrelid IN (SELECT oid FROM relations) AND attnum > 0),
    (SELECT jsonb_agg(c ORDER BY oid) FROM pg_catalog.pg_constraint c
        WHERE conrelid IN (SELECT oid FROM relations)),
    (SELECT jsonb_agg(p ORDER BY oid) FROM pg_catalog.pg_policy p
        WHERE polrelid IN (SELECT oid FROM relations)),
    (SELECT jsonb_agg(t ORDER BY oid) FROM pg_catalog.pg_trigger t
        WHERE tgrelid IN (SELECT oid FROM relations)),
    (SELECT jsonb_agg(i ORDER BY indexrelid) FROM pg_catalog.pg_index i
        WHERE indrelid IN (SELECT oid FROM relations)),
    (SELECT jsonb_agg(d ORDER BY oid) FROM pg_catalog.pg_attrdef d
        WHERE adrelid IN (SELECT oid FROM relations)),
    (SELECT jsonb_agg(p ORDER BY partrelid) FROM pg_catalog.pg_partitioned_table p
        WHERE partrelid IN (SELECT oid FROM relations))
) AS layout;

CREATE TABLE work.incident_install (
    singleton boolean PRIMARY KEY DEFAULT true CHECK (singleton),
    layout jsonb NOT NULL
);
INSERT INTO work.incident_install(layout) SELECT layout FROM work.incident_catalog;
CREATE VIEW work.incident_layout AS
    SELECT :'profile'::text AS profile
    FROM work.incident_install JOIN work.incident_catalog USING (layout);
GRANT SELECT ON work.incident_layout TO openmsp;
COMMIT;
