# Check the inventory after a late receipt

Use this check only after the [interrupted transfer exercise](record-stream.md#live-interruption-exercise) on a disposable PostgreSQL target. Stay in the same private shell with the [owner connection](stage-lab.md#start-an-empty-cluster). Keep writers stopped and other sessions disconnected.

A new receipt can change the database without changing the audit head or initial transfer fingerprint. The [native test](../../tests/postgres/stage_resume.blood) records which company advanced. The database owner can check **all** companies, including any that row security hides from the application.

## Compare the two observations

Require the success marker and exactly one `PostgreSQL return inventory` line in the test output. Retain its 64 lowercase hexadecimal characters separately from the database. Paste just those characters at the prompt. This synthetic fingerprint can appear in the local command line.

```sh
check_return_owner() {
    local expected
    IFS= read -r -s -p 'Return inventory: ' expected || return 1
    printf '\n'
    [[ $expected =~ ^[0-9a-f]{64}$ ]] || return 1
    owner_psql qualification -v expected="$expected" <<'SQL'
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
SQL
}
check_return_owner
```

Require exit 0, both `private_owner` and `return_matches` equal to 1, and a final `COMMIT`. Any other result leaves the exercise unconfirmed. Keep both observations and [stop the private cluster](stage-lab.md#stop-the-cluster).

The [application](../../tests/postgres/stage_resume/owner.blood) and owner hash the transfer fingerprint followed by five checkpoint pairs sorted by opaque company ID. Each pair is the 64-character ID and its one-digit generation. Acme must be at generation 4. The other four scopes must still be at generation 1. A different company at generation 4 fails even when all counts agree.

For a separate trial that stops at the original import, use the [initial inventory check](stage-owner.md) before any application writes. Neither check can rule out future writes or authorize a production cutover. The owner cannot authenticate encrypted payloads with this query. The native test reopens and compares those records.

## Verify the comparison

```sh
blood test tests/state/return_owner.blood --engine native
```

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Return inventory](../../tests/state/return_owner.blood) | 20 states and 180 edges cross five generations with two progress fingerprints and two malformed strings. Only generation 4 with a well-formed input returns the corresponding SQL result for the five fixed owners. | Other keys, owner sets, fingerprints, live sessions and the SQL engine |
