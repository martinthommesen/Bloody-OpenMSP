# Encrypted records

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

Run the synthetic record checks from the checkout root.

```sh
blood test tests/record_encryption.blood
blood test tests/state/record_encryption.blood --engine native
blood test tests/postgres/records.blood tests/state/record_alarm.blood --engine native
blood test tests/postgres/command_rollback.blood tests/state/record_command_rollback.blood --engine native
```

The [record envelope](../../kernel/encryption.blood) encrypts the entire JSON payload.
The caller supplies the expected tenant, schema, collection, canonical row key and
revision independently of the envelope. Use `encode_parts` for compound keys.
Revision zero can identify an initial head or an unversioned record. Each write
requires 44 fresh random bytes for the salt and nonce.

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Acknowledgement transaction](../../tests/state/record_alarm.blood) | 7 states and 30 edges. One responder, alarm and matching hub. An unchanged acknowledgement saves only the requested receipt. A change commits the alarm, delivery and saved result together. Rollback, loss of a reply, reuse of a key, stale or malformed input and withdrawal of access cannot duplicate an effect or bypass current authority. | SQL loading, server failures, ticket-backed elevation, competing writers and other hub counts |
| [Command completion](../../tests/state/record_command_rollback.blood) | 12 states and 144 edges. Replay one saved acknowledgement with a confirmed, failed, conflicting or uncertain commit. Pair each of four refusals with successful or failed rollback. Every outcome can follow every other, including an exact retry. The request, company and directory must stay unchanged. | SQL execution, real timeouts, new writes and concurrent sessions |
| [Record binding](../../tests/state/record_encryption.blood) | 32 states and 256 edges. A tenant and the provider, each at revisions zero and `u64.MAX`, try the original read or change one of tenant, schema, collection, row key, revision, encryption key or format. Only the original returns the payload. Every read preserves its input and a retry with the original envelope and binding succeeds. | Multiple simultaneous changes, database transactions, entropy quality, key custody and cryptographic security |

The [companion tests](../../tests/record_encryption.blood) check incomplete identities,
compound keys, adjacent large revisions and the four existing v25 store contexts.
The record format is separate from v25. Detecting a rollback of both the envelope
and its expected revision requires independent evidence of the current revision.

## Wait for transaction completion

The [alarm command](../../adapters/database/postgres/transactions.blood) and [importer](../../adapters/database/postgres/bootstrap.blood) keep the attempted result until the session closes. A successful command, including replay, needs a confirmed commit. A refusal inside the transaction needs a confirmed rollback before the caller can rely on it.

The [native controls](../../tests/postgres/command_rollback.blood) exercise a suspended company (403) and changed input under a saved key (409). The model also requests an unavailable sequence (409) and supplies a query conflict (503 `store_busy`). A confirmed rollback preserves the complete original fault. A failed rollback returns 503 `store_unavailable`, even when the original fault would have permitted a retry.

The wrappers translate the [commit result](../../adapters/database/postgres/client/protocol.blood) into 503 `store_busy` for a confirmed database conflict, 503 `store_unavailable` for another known failure or 503 `commit_unknown` for an uncertain outcome. Reconcile an uncertain outcome before repeating an effect. Never send a delivery on an unconfirmed claim.

Require a nonempty exhaustive `Proved` result for each model. Use the [idle timeout check](postgres-runner.md#check-rollback-after-restart) for a real rollback failure and the [client rules](postgres.md#qualify-each-linux-pair-independently) for conflicts and uncertain commits. The private exercise also checks assignment expiry, ticket evidence and rejected writes. The [record storage decision](../adr/0006-record-storage.md) describes the remaining deployment gates.
