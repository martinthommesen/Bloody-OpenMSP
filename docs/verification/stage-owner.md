# Check every staged company and the completion record as the database owner

Keep all writers stopped. Run this check only on a private, disposable [qualification database](postgres-preflight.md). Use the exact [schema](../../adapters/database/postgres/schema.sql), fresh test data and a trusted cluster. Never point a test at a customer store.

Row security lets the application verify each expected scope while hiding unrelated companies. The database owner can see every company. A count alone can match another import. Compare the count and the transfer fingerprint from one successful [read-only comparison](verify-stage.md) against the same isolated target. The owner needs no application key.

1. Retain the comparison receipt privately. On a restore, first compare it with the receipt you kept outside the original cluster. Require identical snapshot ID, count and fingerprint.
2. Disconnect other sessions. Return to the [private trial shell](stage-lab.md#start-an-empty-cluster) with its `owner_psql` function. Run from the checkout root. Keep the same socket directory throughout.
3. Enter `verified_scopes` in decimal and the 64 lowercase hexadecimal characters of `transfer_fingerprint` at the prompts. The values appear briefly in the local client arguments. Use only the dedicated account and keep tracing off.

```sh
check_stage_owner() {
    local scopes fingerprint
    IFS= read -r -p 'Verified scopes: ' scopes || return 1
    IFS= read -r -s -p 'Transfer fingerprint: ' fingerprint || return 1
    printf '\n'
    owner_psql qualification -v expected="$scopes" -v fingerprint="$fingerprint" \
        -f tests/postgres/stage_inventory.sql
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

The [owner check](../../tests/postgres/private_owner.sql) verifies the unfiltered session and the [partition layout](postgres-runner.md#check-the-record-layout) before the [stage query](../../tests/postgres/stage_inventory.sql) counts any companies. Both run in the same read-only transaction. A detached membership partition can hide rows without changing the number of companies.

The query requires one source header and one initial checkpoint per scope. Count the provider directory and every company, including those with no v25 partition. Every membership must belong to a counted scope. This catches an extra company even if the application cannot see it.

For four scopes, require exactly five transfer records. Ordinals 1 through 4 cover the scopes. Ordinal 0 marks completion after the application verified the end of the source. Every record must carry the same token, the lowercase [SHA-256 digest of the exact UTF-8 bytes](https://www.postgresql.org/docs/17/functions-binarystring.html) of the sealed header. Bindings must be distinct 64-character lowercase hexadecimal strings. The query prints none of these values.

The [comparison](verify-stage-protocol.md) and the owner hash the same sequence of 128-byte token and binding pairs in numeric ordinal order, starting at 0. The owner counts all progress rows separately. A maximum of 65,535 scopes plus the completion row bounds the digest input at 8 MiB.

The fingerprint identifies the transfer. A byte-for-byte copy has the same fingerprint. Only authenticated readback can verify the contents, each owner's binding and the end of the source. The two sessions cannot rule out intervening writes. Keep both stores isolated throughout. **No result here authorizes cutover.**
