# Sealed record envelope

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

Run the synthetic record-envelope checks from the checkout root.

```sh
blood test tests/record_encryption.blood
blood test tests/state/record_encryption.blood --engine native
```

The [record envelope](../../kernel/encryption.blood) encrypts the entire JSON payload with the existing AES-256-GCM library. The caller supplies the expected tenant, schema, collection, canonical row key and revision independently of the envelope. Use `encode_parts` for compound keys. Revision zero can identify an initial head or an unversioned record. Each write requires 44 fresh random bytes for the salt and nonce.

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Record binding](../../tests/state/record_encryption.blood) | For a tenant and the provider at revisions zero and `u64.MAX`, changing tenant, schema, collection, row key, revision, encryption key or format fails; only the original returns the payload, every read preserves its input and a retry with the original envelope and binding succeeds. | Multiple simultaneous changes, database transactions, entropy quality, key custody and cryptographic security |

The [companion tests](../../tests/record_encryption.blood) check incomplete identities, compound keys, adjacent large revisions and separation from all four v25 store contexts. The [indexed trace layout](../architecture.md#execution-trace-records) uses this distinct record format for the provider directory, execution indexes and immutable frames. Company partition, journal, receipt and profile bindings remain unchanged. Detecting rollback of the envelope and its expected revision together requires an [independent checkpoint](../store-recovery.md#record-a-checkpoint).

Alarm, transaction, qualification and runner checks built on this envelope are documented in [encrypted records](records.md).
