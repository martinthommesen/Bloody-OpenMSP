\ir private_owner.sql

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
