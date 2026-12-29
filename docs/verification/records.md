# Encrypted records

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

Run the synthetic record checks from the checkout root.

```sh
blood test tests/record_encryption.blood
blood test tests/state/record_encryption.blood --engine native
blood test tests/postgres/records.blood tests/state/record_alarm.blood --engine native
```

The [record envelope](../../kernel/encryption.blood) encrypts the entire JSON payload.
The caller supplies the expected tenant, schema, collection, canonical row key and
revision independently of the envelope. Use `encode_parts` for compound keys.
Revision zero can identify an initial head or an unversioned record. Each write
requires 44 fresh random bytes for the salt and nonce.

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Acknowledgement transaction](../../tests/state/record_alarm.blood) | 7 states and 30 edges. One responder, alarm and matching hub. An unchanged acknowledgement saves only the requested receipt. A change commits the alarm, delivery and saved result together. Rollback, loss of a reply, reuse of a key, stale or malformed input and withdrawal of access cannot duplicate an effect or bypass current authority. | SQL loading, server failures, ticket-backed elevation, competing writers and other hub counts |
| [Record binding](../../tests/state/record_encryption.blood) | 32 states and 256 edges. A tenant and the provider, each at revisions zero and `u64.MAX`, try the original read or change one of tenant, schema, collection, row key, revision, encryption key or format. Only the original returns the payload. Every read preserves its input and a retry with the original envelope and binding succeeds. | Multiple simultaneous changes, database transactions, entropy quality, key custody and cryptographic security |

The [companion tests](../../tests/record_encryption.blood) check incomplete identities,
compound keys, adjacent large revisions and the four existing v25 store contexts.
The record format is separate from v25. Detecting a rollback of both the envelope
and its expected revision requires independent evidence of the current revision.

Use the [private database exercise](postgres-runner.md) for the real transaction, assignment expiry, ticket evidence, restart and rejected writes. The [record storage decision](../adr/0006-record-storage.md) describes the remaining deployment gates.
