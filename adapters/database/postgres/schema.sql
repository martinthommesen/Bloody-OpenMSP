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
);

-- Acknowledgements preserve alarm order. Detail selections keep ticket
-- references, subject candidates and grant histories in source order.
-- Each site's asset selections follow asset ID order for their audience.
CREATE TABLE work.members (
    tenant text NOT NULL,
    selection text NOT NULL CHECK (selection ~ '^[0-9a-f]{64}$'),
    position bigint NOT NULL CHECK (position >= 0),
    family text NOT NULL CHECK (family IN ('alarm', 'subscription', 'work_item', 'node', 'assertion', 'site_grant', 'subject', 'asset', 'timeline')),
    row_id text NOT NULL,
    binding text NOT NULL CHECK (binding ~ '^[0-9a-f]{64}$'),
    PRIMARY KEY (tenant, selection, position),
    UNIQUE (tenant, selection, row_id),
    FOREIGN KEY (tenant, family, row_id)
        REFERENCES work.records (tenant, family, row_id)
);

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
COMMIT;
