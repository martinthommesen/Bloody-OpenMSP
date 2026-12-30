\ir private_owner.sql

WITH header AS (
    SELECT token FROM work.source_snapshot
    WHERE singleton AND token = encode(sha256(convert_to(sealed, 'UTF8')), 'hex')
), scopes AS (
    SELECT tenant,
           count(*) FILTER (WHERE family = 'position') AS checkpoints,
           count(*) FILTER (WHERE family = 'position' AND revision = 1) AS initial
    FROM work.records GROUP BY tenant
)
SELECT 1 / ((
    (SELECT count(*) FROM work.source_snapshot) = 1
    AND count(*) BETWEEN 1 AND 65535 AND count(*)::text = :'expected'
    AND bool_and(checkpoints = 1 AND initial = 1)
    AND (SELECT count(*) FROM work.transfer_progress) = count(*) + 1
    AND (SELECT min(ordinal) = 0 AND max(ordinal)::text = :'expected'
                AND count(*) - 1 = max(ordinal)
                AND count(DISTINCT ordinal) = count(*)
                AND count(DISTINCT binding) = count(*)
                AND bool_and((token = (SELECT token FROM header)
                              AND binding ~ '^[0-9a-f]{64}$') IS TRUE)
                AND encode(sha256(convert_to(
                        string_agg(token || binding, '' ORDER BY ordinal), 'UTF8'
                    )), 'hex') = :'fingerprint'
         FROM (SELECT ordinal, token, binding
               FROM work.transfer_progress ORDER BY ordinal LIMIT 65536) AS entries)
    AND NOT EXISTS (SELECT FROM work.members AS m
                    WHERE NOT EXISTS (SELECT FROM scopes AS s WHERE s.tenant = m.tenant))
) IS TRUE)::int AS scopes_match
FROM scopes;
COMMIT;
