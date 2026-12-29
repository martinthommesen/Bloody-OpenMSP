BEGIN ISOLATION LEVEL SERIALIZABLE READ ONLY;
SET LOCAL search_path = pg_catalog;
SET LOCAL lock_timeout = '5s';
SET LOCAL statement_timeout = '120s';
SET LOCAL idle_in_transaction_session_timeout = '30s';

SELECT 1 / (EXISTS (
    SELECT FROM pg_database
    WHERE datname = current_database() AND datname = 'qualification'
      AND pg_get_userbyid(datdba) = current_user AND current_user = session_user
      AND system_user = ('peer:' || current_user)
      AND current_setting('listen_addresses') = ''
      AND current_setting('port') = '57543'
      AND inet_server_addr() IS NULL AND inet_client_addr() IS NULL
      AND current_setting('row_security') = 'on'
      AND NOT row_security_active('work.records'::regclass)
      AND NOT row_security_active('work.members'::regclass)
      AND NOT row_security_active('work.source_snapshot'::regclass)
      AND NOT row_security_active('work.transfer_progress'::regclass)
      AND NOT EXISTS (SELECT FROM pg_stat_activity
                      WHERE datname = current_database() AND pid <> pg_backend_pid())
))::int AS private_owner;

WITH header AS (
    SELECT token FROM work.source_snapshot
    WHERE singleton AND token = encode(sha256(convert_to(sealed, 'UTF8')), 'hex')
), progress AS (
    SELECT encode(sha256(convert_to(
               string_agg(token || binding, '' ORDER BY ordinal), 'UTF8'
           )), 'hex') AS fingerprint
    FROM (SELECT ordinal, token, binding
          FROM work.transfer_progress ORDER BY ordinal LIMIT 7) AS entries
    HAVING count(*) = 6 AND count(DISTINCT binding) = 6
       AND count(DISTINCT ordinal) = 6 AND min(ordinal) = 0 AND max(ordinal) = 5
       AND bool_and((token = (SELECT token FROM header)
                     AND binding ~ '^[0-9a-f]{64}$') IS TRUE)
), scopes AS (
    SELECT tenant, count(*) FILTER (WHERE family = 'position') AS checkpoints,
           max(revision) FILTER (WHERE family = 'position') AS generation
    FROM work.records GROUP BY tenant
), inventory AS (
    SELECT string_agg(tenant || generation::text, '' ORDER BY tenant COLLATE "C") AS positions
    FROM scopes
    HAVING count(*) = 5 AND bool_and(checkpoints = 1)
       AND count(*) FILTER (WHERE generation = 1) = 4
       AND count(*) FILTER (WHERE generation = 4) = 1
)
SELECT 1 / ((
    (SELECT count(*) FROM work.source_snapshot) = 1
    AND NOT EXISTS (SELECT FROM work.members AS m
                    WHERE NOT EXISTS (SELECT FROM scopes AS s WHERE s.tenant = m.tenant))
    AND EXISTS (
        SELECT FROM progress, inventory
        WHERE encode(sha256(convert_to(fingerprint || positions, 'UTF8')), 'hex') = :'expected'
    )
) IS TRUE)::int AS return_matches;
COMMIT;
