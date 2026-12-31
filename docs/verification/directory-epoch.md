# Provider directory epoch checks

This is the provider directory consistency half of #597. It does not cover the separate local commit uncertainty/finish semantics work.

## Identity rule

`Tx.epoch()` derives `store_epoch_id` by signing the provider directory's immutable first journal hash with `Tx.sign("epoch", seed)`. `Tx.sign` binds `t.tenant` into the signed input, so provider-scoped and tenant-scoped epochs are deliberately distinct namespaces even when they read the same provider first hash. A provider-scoped command (`tenant == "_provider"`) carries the provider partition in `t.data`; a tenant-scoped command carries it in `t.directory`. `provider_directory_seed` selects the matching partition for each scope. A staged directory write through `directory_tx` runs with tenant `_provider` and `t.data` cloned from the caller's provider directory, so its epoch uses the provider namespace and is distinct from the caller's tenant epoch. Copy a guard only from a prior reply in the same scope; there is no cross-scope epoch equality.

`Partition.first_hash()` is the archived prefix's first hash when a prefix exists, otherwise the first active journal entry's hash, otherwise empty. Normal tenant activity does not change the provider partition. Operator assignment publication stages an `operator_schedule` row in the provider directory without changing its first hash. Later provider changes append to the provider journal without changing its first hash, and archival or journal replay preserves that first hash. Existing tenant-scoped epochs keep their tenant namespace and value; provider-scoped epochs now derive from the provider first hash instead of always reading the empty provider directory.

## Guaranteed behavior

- Provider-scoped and tenant-scoped replies are distinct for the same provider first hash, and each scope uses the provider directory's immutable first hash. A guard from one scope or tenant is refused with `409 aborted` `store epoch changed` by another scope or tenant.
- A fresh store replacement with a different provider first hash conflicts with `409 aborted` `store epoch changed` for both provider-scoped and tenant-scoped reads, writes and keyed replay, before receipt lookup or mutation.
- A current guard succeeds in its own scope; fresh keyed replay returns the fresh store's saved reply without writing. Reusing the same key with a passing guard but a changed request body conflicts with `409 aborted` `idempotency key reused with different input` without mutation.
- Normal tenant activity, operator assignment publication, later provider activity, archival/replay and reopening the store keep each scope's epoch.
- Read-only provider and tenant checks do not write the store.
- Existing v25 stores are not migrated, reset or reinterpreted. No persistent field or store format was added, and no identity is invented on read. Tenant-scoped epochs are unchanged; provider-scoped replies now report the provider first-entry epoch under the `_provider` namespace instead of the old empty-provider epoch. A client holding an older provider-scoped reply epoch must refresh it; this is a computed reply change, not a store reset.

## First guarded keyed provider write from an empty directory

An empty provider directory has `first_hash == ""`, while its provider-scoped epoch is the nonempty HMAC of that empty seed under `_provider`. The first keyed provider write, such as `CreateTenant`, appends the first provider journal entry and therefore changes the provider first hash and provider epoch in the same transaction. Its reply reports the new epoch. The consistency check runs before receipt lookup, keyed replay and mutation.

- If the first keyed write carried the old empty-provider epoch as `expected_store_epoch_id`, replaying the same request or any request with that old guard fails `409 aborted` `store epoch changed` before the saved receipt is read, even though the write and its receipt committed. Refreshing the epoch and replaying the same key with the new guard fails `409 aborted` `idempotency key reused with different input` because the receipt fingerprint binds the request body including the guard; it does not replay or mutate.
- The operator action is to inspect current provider state and epoch (for example `GetProvider` and `GetTenant`) to confirm the committed write, then use a fresh idempotency key with the fresh guard for a subsequent change. The old guarded request cannot be replayed after the first write; consistency-before-receipt is not bypassed and no persistent identity or schema field is added to work around it.
- An omitted guard (no `consistency`, an empty `consistency` object, or consistency without `expected_store_epoch_id`) is not the same as an explicit blank guard. With an omitted guard, the first keyed write commits, its epoch changes, and replaying the identical request after the change succeeds from the saved receipt without mutation because the consistency check passes and the body fingerprint matches.
- An explicit blank guard `expected_store_epoch_id: ""` is compared with the nonempty empty-provider epoch and fails `409 aborted` `store epoch changed` before receipt lookup or mutation. The failed request stores no receipt, so the key remains available for a corrected first request. After a corrected first write commits, the old guard fails before receipt lookup and a changed guard with the same key conflicts as reused input.

## Limits and format decision

The epoch is a first-entry hash, not a random persistent store identifier. Two replacements cannot be detected when their provider directories have the same first hash:

- an empty provider directory (`first_hash == ""`), including a freshly initialized store before its first provider write;
- two independently initialized provider directories created with the same key, same clock time and identical first provider change;
- a restore or copy whose provider directory retains the same first entry.

Those cases share the same scope-specific epoch, so a stale guard in that scope can be accepted after replacement. Detecting them requires a deliberate new store format or persistent epoch generated at store creation (or an explicit provider initialization identity) with an explicit compatibility/migration policy. That decision is intentionally not implemented here: it would change stored format, require refusing or migrating existing v25 stores rather than silently reinterpreting them, and must be chosen before any such format change. The safe slice keeps first-entry detection and documents these limits.

## Blood checks

Native regression tests in [tests/directory_epoch.blood](../../tests/directory_epoch.blood) use real local SQLite stores under `TempDir` with the host filesystem and a simulated clock. They cover:

- distinct provider/tenant/tenant-specific epochs for the same provider first hash, cross-scope guard refusal, current guards, tenant activity, later provider activity, operator assignment publication (native-only), read-only byte stability and reopen;
- actual fresh-store replacement by copying a distinct fresh store's bytes over the original path;
- same-scope stale provider read, write and keyed replay, tenant read, write and keyed replay refusal with exact `409 store epoch changed` and unchanged bytes;
- fresh provider and tenant keyed replay, fresh provider read/write, fresh tenant write, and same-key changed-body conflict;
- the first keyed provider write from an empty directory with an old guard: epoch change, stale replay refusal before receipt lookup, changed-guard same-key conflict, current provider read and fresh-key reconciliation;
- omitted, empty-object, min-only and blank guards for the first keyed provider write, including replay behavior and unchanged state on refusal;
- provider journal archive, an explicit `.Complete` restored provider read proving the preserved first hash, archived journal contents and subsequent append, the tenant `VerifyAuditChain` check, and later provider activity preserving the first hash;
- empty and identically initialized same-key/same-time provider collision limits with accepted stale guards after replacement.

The [finite model](../../tests/state/directory_epoch.blood) is a production-bound state model with **24 states and 576 edges**. Its cases bind `Tx.epoch`, `provider_directory_seed` through `Tx.epoch`, `directory_tx`, `Partition.first_hash`, `execute`, `request_identity`, `Receipt`, and `Tx.record`/`Tx.save` to distinct provider/tenant/staged scope epochs, cross-scope guard refusal, tenant/provider activity and staged directory scope (operator assignment publication is native-only), archived-prefix and journal-replay stability, distinct provider and tenant replacement, same-scope stale provider/tenant mutation and tenant keyed-replay refusal, fresh provider/tenant success, first keyed provider write epoch change and omitted/empty/blank guard characterization, consistency-before-receipt stale refusal, changed-guard same-key conflict, fresh-key reconciliation, empty/identical collision limits and read purity. Require a nonempty exhaustive `Proved` result and the explicit case assertions.

Future focused commands (not run for this static change):

```sh
blood test tests/directory_epoch.blood --engine native
blood test tests/state/directory_epoch.blood --engine native
```

The finite model excludes SQLite file replacement, real filesystem durability, concurrent writers, process restart, SQL/PostgreSQL, and any future persistent-identity format. The native tests exercise the local adapter and real temporary store files but do not claim PostgreSQL or host-crash evidence.
