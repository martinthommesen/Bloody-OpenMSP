# Check every staged company and the completion record as the database owner

Keep all writers stopped. Run this check only on a private, disposable [qualification database](postgres-preflight.md). Use the exact [schema](../../adapters/database/postgres/schema.sql), fresh test data and a trusted cluster. Never point a test at a customer store.

The application can verify each expected scope but cannot see unrelated scopes through row security. The database owner can count them without new application privileges. The count includes the provider directory and each company, even one with no v25 partition. Use the replay count to check both the stored scopes and the transfer records. The owner needs no application key.

1. [Stage the copy twice](stage-cli.md#install-and-repeat) using the same frozen file, key, trusted snapshot ID and target. Check both [results](record-stage.md).
2. Disconnect other sessions. Return to the [private trial shell](stage-lab.md#start-an-empty-cluster) with its `owner_psql` function. The database owner must use the same socket directory throughout.
3. Set `SCOPES` to the replay's exact `verified_scopes` count. The example has three companies and the provider directory. The query reports only whether the session and inventory pass.

```sh
SCOPES=4
owner_psql qualification -v expected="$SCOPES" <<'SQL'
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
), scopes AS (
    SELECT tenant,
           count(*) FILTER (WHERE family = 'position') AS checkpoints,
           count(*) FILTER (WHERE family = 'position' AND revision = 1) AS initial
    FROM work.records GROUP BY tenant
)
SELECT 1 / ((
    (SELECT count(*) FROM work.source_snapshot) = 1
    AND count(*) > 0 AND count(*)::text = :'expected'
    AND bool_and(checkpoints = 1 AND initial = 1)
    AND (SELECT min(ordinal) = 0 AND max(ordinal)::text = :'expected'
                AND count(*) - 1 = max(ordinal)
                AND count(DISTINCT ordinal) = count(*)
                AND count(DISTINCT binding) = count(*)
                AND bool_and((token = (SELECT token FROM header)
                              AND binding ~ '^[0-9a-f]{64}$') IS TRUE)
         FROM work.transfer_progress)
    AND NOT EXISTS (SELECT FROM work.members AS m
                    WHERE NOT EXISTS (SELECT FROM scopes AS s WHERE s.tenant = m.tenant))
) IS TRUE)::int AS scopes_match
FROM scopes;
COMMIT;
SQL
```

Require exit 0, `private_owner` and `scopes_match` both equal to 1, and a final `COMMIT`. Any other result leaves the target unconfirmed. A failed condition causes a division error and disconnects the read-only transaction. As a control, repeat with an incorrect count inside an `if` condition to handle the expected nonzero exit without closing the shell. Recheck the correct count after confirming that no writes occurred. Then [stop the cluster](stage-lab.md#stop-the-cluster).

The query requires one source header and one initial checkpoint per scope. Every membership must belong to a counted scope. This catches an extra company even if the application cannot see it.

For four scopes, require exactly five transfer records. Ordinals 1 through 4 cover the scopes. Ordinal 0 marks completion after the application verified the end of the source. Every record must carry the same token, the lowercase [SHA-256 digest of the exact UTF-8 bytes](https://www.postgresql.org/docs/17/functions-binarystring.html) of the sealed header. Bindings must be distinct 64-character lowercase hexadecimal strings. The query prints none of these values.

These checks establish structure. Only the authenticated replay can verify the binding for each owner and ordinal, the encrypted contents and the end of the source. A different well-formed binding can pass the owner query. It cannot bind two different clusters or detect a change made between checks. Keep the source and target isolated throughout. **No result here authorizes cutover.**
