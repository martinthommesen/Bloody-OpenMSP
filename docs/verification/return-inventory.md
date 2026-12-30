# Check the inventory after a late receipt

Use this check only after the [interrupted transfer exercise](record-stream.md#live-interruption-exercise) on a disposable PostgreSQL target. Stay in the same private shell with the [owner connection](stage-lab.md#start-an-empty-cluster). Keep writers stopped and other sessions disconnected.

A new receipt can change the database without changing the audit head or initial transfer fingerprint. The [native test](../../tests/postgres/stage_resume.blood) records which company advanced. The database owner can check **all** companies, including any that row security hides from the application.

## Compare the two observations

Require the success marker and exactly one `PostgreSQL return inventory` line in the test output. Retain its 64 lowercase hexadecimal characters separately from the database. From the checkout root, run the [read-only owner query](../../tests/postgres/return_inventory.sql) with the function below. Keep the [shared owner check](../../tests/postgres/private_owner.sql) beside the query. It confirms the session and the [partition layout](postgres-runner.md#check-the-record-layout) in the same transaction as the inventory. Paste just the 64 characters at the prompt. The [records fingerprint](return-records.md) measures a different property and must stay separate. This synthetic fingerprint can appear in the local command line.

```sh
check_return_owner() {
    local expected
    IFS= read -r -s -p 'Return inventory: ' expected || return 1
    printf '\n'
    [[ $expected =~ ^[0-9a-f]{64}$ ]] || return 1
    owner_psql qualification -v expected="$expected" -f tests/postgres/return_inventory.sql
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
