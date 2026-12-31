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
| [Record binding](../../tests/state/record_encryption.blood) | 32 states and 256 edges. A tenant and the provider, each at revisions zero and `u64.MAX`, try the original read or change one of tenant, schema, collection, row key, revision, encryption key or format. Only the original returns the payload; every read preserves its input and a retry with the original envelope and binding succeeds. | Multiple simultaneous changes, database transactions, entropy quality, key custody and cryptographic security |

The [companion tests](../../tests/record_encryption.blood) check incomplete identities, compound keys, adjacent large revisions and separation from all four v25 store contexts. The record format is distinct from v25; existing v25 envelopes and read behavior are unchanged. Detecting a rollback of both the envelope and its expected revision requires independent evidence of the current revision. This slice adds no schema, migration, policy, activation or external I/O.

Alarm, transaction, qualification and runner checks built on this envelope are documented in [encrypted records](records.md).
