# Check every staged company and the completion record as the database owner

Keep all writers stopped. Run this check only on a private, disposable [qualification database](postgres-preflight.md). Use the exact [schema](../../adapters/database/postgres/schema.sql), fresh test data and a trusted cluster. Never point a test at a customer store.

Row security lets the application verify each expected scope while hiding unrelated companies. The database owner can see every company. A count alone can match another import. Compare the count and the transfer fingerprint from one successful [read-only comparison](verify-stage.md) against the same isolated target. The owner needs no application key.

1. Retain the comparison receipt privately. On a restore, first compare it with the receipt you kept outside the original cluster. Require identical snapshot ID, count and fingerprint.
2. Disconnect other sessions. Return to the [private trial shell](stage-lab.md#start-an-empty-cluster) with its `owner_psql` function. Keep the same socket directory throughout.
3. Enter `verified_scopes` in decimal and the 64 lowercase hexadecimal characters of `transfer_fingerprint` at the prompts. The values appear briefly in the local client arguments. Use only the dedicated account and keep tracing off.

```sh
check_stage_owner() {
    local scopes fingerprint
    IFS= read -r -p 'Verified scopes: ' scopes || return 1
    IFS= read -r -s -p 'Transfer fingerprint: ' fingerprint || return 1
    printf '\n'
    owner_psql qualification -v expected="$scopes" -v fingerprint="$fingerprint" <<'SQL'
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
SQL
}
check_stage_owner
```

Require exit 0, `private_owner` and `scopes_match` both equal to 1, and a final `COMMIT`. Any other result leaves the target unconfirmed. A failed condition causes a division error and disconnects the read-only transaction.

As a control, change one character of the fingerprint while keeping it valid and the count unchanged. Run the following in the same shell. Enter the altered value on the first call and the original on the second.

```sh
if check_stage_owner; then
    printf 'A different fingerprint passed. Keep the target isolated.\n' >&2
    exit 1
fi
check_stage_owner
```

The first call must print 1 for `private_owner` and fail with division by zero before `COMMIT`. A session failure does not exercise the fingerprint check. Require both checks to pass on the second call. Then [stop the cluster](stage-lab.md#stop-the-cluster).

The query requires one source header and one initial checkpoint per scope. Count the provider directory and every company, including those with no v25 partition. Every membership must belong to a counted scope. This catches an extra company even if the application cannot see it.

For four scopes, require exactly five transfer records. Ordinals 1 through 4 cover the scopes. Ordinal 0 marks completion after the application verified the end of the source. Every record must carry the same token, the lowercase [SHA-256 digest of the exact UTF-8 bytes](https://www.postgresql.org/docs/17/functions-binarystring.html) of the sealed header. Bindings must be distinct 64-character lowercase hexadecimal strings. The query prints none of these values.

The [comparison](verify-stage-protocol.md) and the owner hash the same sequence of 128-byte token and binding pairs in numeric ordinal order, starting at 0. The owner counts all progress rows separately. A maximum of 65,535 scopes plus the completion row bounds the digest input at 8 MiB.

The fingerprint identifies the transfer. A byte-for-byte copy has the same fingerprint. Only authenticated readback can verify the contents, each owner's binding and the end of the source. The two sessions cannot rule out intervening writes. Keep both stores isolated throughout. **No result here authorizes cutover.**
