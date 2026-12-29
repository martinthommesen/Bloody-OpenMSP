# Commands, access and encrypted storage

Follow a change from role checks to the restored journal.

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

Check which commands permit or require an idempotency key. Run this command from the checkout root.

```sh
blood test tests/state/receipt_modes.blood --engine native
```

## Decide who can run a command

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Command reference](../../tests/state/reference.blood) | Checks that every operation has one [entry](../reference.md) with current mode, access, scope and retry policy. The [role matrix](../../tests/state/reference_roles.blood) compares all published capabilities with every role before record and assignment checks. The [model](../../tests/state/reference_examples.blood) checks 16 cases and 144 edges covering read and write examples and seven malformed variants. | Meaning of the contract text, external links and runtime examples |
| [Command scope](../../tests/state/access.blood) | Each registered command, every declared role and five scope situations. Checks the real resolver against a capability matrix including missing actors, wildcard bindings, tenant disagreement and conflicting selectors. The test requires 55 states and 44 transitions per command. | Per-record visibility, token expiry, JIT requirements and correctness of the route's declared access class |
| [Command retry keys](../../tests/state/receipt_modes.blood) | Eight states and seven transitions per operation check key omission, one byte, 200 and 201 UTF-8 bytes, surrounding whitespace, a control character, the empty string and a number. Compare the declared policy with admission and receipt identity creation. | Business choice of retry policy, authorization and replay of a persisted result |

## Retry, recover and verify the store

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Command retries](../../tests/state/retry.blood) | Three access states and 16 edges. Submit, reorder or change a request, hide or restore the ticket, send a bad key or suspend the tenant. Only a matching, still visible request can replay. | Full range of records, external side effects and concurrent writers |
| [Store contention](../../tests/state/store_wait.blood) | 91 states and 721 edges cover seven clock conditions and up to twelve pauses. The [database tests](../../tests/database/contention.blood) release one writer during a pause and hold another until interactive and worker calls exhaust their respective budgets. [Worker settings](../../tests/state/worker_budget.blood) cover 40 states and 480 edges across ten inputs, frozen clocks and slow opens. | Operating system scheduling and sustained overload |
| [Command snapshots](../../tests/database_snapshot.blood) | A second connection commits between reads of three encrypted rows under shared WAL or waits for the exclusive lease and retries after close. The [read model](../../tests/state/database_snapshot.blood) covers 20 states and 140 transitions across two read orders, five commit positions and rollback. | Separate HTTP requests and real-world contention rates |
| [Selecting records](../../tests/state/row_selection.blood) | 32 states and 128 edges cover both insertion orders, revisions, removals, partial matches, empty results and the first failure. Check membership after removal. Compare borrowed keys and rows, including an ID that contains a slash. A [copy budget](../../tests/selection.blood) guards scans that reject every record. | Database I/O and payload size of accepted records |
| [Record fields](../../tests/state/document.blood) | 64 states and 1,152 transitions check 16 input shapes in both key orders, with and without a reload. Check strict quantities, display defaults, ownership and canonical bytes. [Boundary tests](../../tests/document.blood) cover duplicate keys and the scalar copy budget. | Arbitrary JSON shapes and peak memory for accepted payloads |
| [Choice membership](../../tests/state/choices.blood) | 125 states and 625 transitions slide five possible values through three fields. Ten queries per state check exact matches, including empty fields, tabs, Unicode and prefixes. [Regression tests](../../tests/choices.blood) cover work visibility, generated text and the allocation and copy budget. | Arbitrary field counts, all Unicode strings and native timing |
| [Restore checks](../store-recovery.md) | [48 states and 432 edges](../../tests/state/store_audit.blood) compare the latest journal revisions with their live records across deletion, retry and storage boundaries. [Recovery scenarios](../../tests/store_audit/) exercise interrupted copies, independent checkpoints and profile ownership. | Off-host custody of checkpoints and reconciliation with supplier actions require operator review. |
| [Receipt pages](../../tests/state/receipt_pages.blood) | 40 states and 480 edges cover page identity and current revision checks. [Database tests](../../tests/receipts/pages.blood) exercise two keys sharing a page, replay after restart and loss or replacement of a committed page. | Recovery after rollback of the entire database and load at high receipt counts |
| [Journal rollover](../../tests/state/journal/segment.blood) | 44 states and 572 edges. Two segment positions, reload and 11 continuation or refusal cases. [Storage tests](../../tests/journal/) cover transaction rollback, signed cursors, responder deletion, retry, missing pages, Merkle proofs and a 391-entry restart. |
| [Encryption context](../../tests/state/encryption.blood) | Two tenants, two keys, two use contexts and nineteen read attempts, including explicit rejection of versions 10 through 23. The production seal and open paths accept only matching contexts in 152 states and 2,888 edges. | Statistical strength, primitive correctness or production key custody |
| [Stored depth](../../tests/state/record_depth.blood) | Five depths and 25 transitions exercise the decoder boundary after wrapping one record in a partition. Every accepted seal opens. | Other record shapes and exhaustion of memory |
| [Audit forms](../../tests/state/evidence.blood) | 84 states and 1,260 edges. Seven actors, six journal conditions and two batch limits check exact replay, access loss, late appends, changed boundaries, rejection and signed inclusion. | Arbitrarily long journals and independent witnesses |
| [Audit sealing](../../tests/state/audit.blood) | 67 states and 212 edges interleave up to three incidents with fresh polls covering one, two or all pending entries. Checks contiguous ranges, boundary proofs, chain integrity and unchanged idle snapshots. | Unbounded journals, simultaneous writers and external witnesses. A [database test](../../tests/database.blood) reopens the store and confirms idle polls leave the file byte-for-byte unchanged. |
| [Durability](../../tests/state/storage.blood) | Two states and 10 transitions cover two committed snapshots and five actions. Reopen the SQLite adapter on Blood's simulated filesystem after a full disk, a retry or use of the wrong key. | Kernel failures, arbitrary crash timing and physical media |

## Connect clients and control access

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Gateway progress](../../tests/state/gateway_progress.blood) | 56 states and 560 edges check one or three workers with a paused setup, repeated arrivals, tenant and role separation, full queues, expiry, withdrawal, a racing grant, shutdown and reuse. [Gate requests](../../tests/transport/admission_gate.blood) cover retry headers and a native waiter. | OS task scheduling, peer latency and time to commit an in-flight transaction |
| [Gateway deadlines](../../tests/state/gateway.blood) | Three budgets and five delays give 15 states and 12 edges across gateway queueing, endpoint setup and the remaining connect time. Check the last live nanosecond, expiry and overflow. [Native probes](../../tests/transport/endpoint_time.blood) inspect the connect timeout after credential reads. | OS scheduling and duration of an application transaction |
| [Credential configuration](../../tests/state/credentials.blood) | Five principal bindings and six credential shapes give 30 states and 25 edges through the configuration decoder and bearer checks. | Actual randomness and custody of keys |
| [Cursor scope](../../tests/state/sync_cursor.blood) | 56 states and 896 edges. Two roles, continued or lost visibility, and fourteen cursor and access conditions cover duplicate input, actor, role, epoch, journal divergence and suspension. | External identity providers and arbitrary database restoration |
| [Grant receipts](../../tests/state/grant_observation.blood) | 96 states and 1,440 edges cover worker reports, independent review, requester identity and twelve expiry spellings. Disabling the offering after dispatch must preserve the pinned plan through publication and the next claim. | External grant enforcement |
| [Tenant overrides](../../tests/state/catalog_overrides.blood) | 72 states and 864 edges compare new and replacement overrides, inherited requirements, malformed patches, key and major selection, effective schemas and order intake. | Multiple providers or conflicting schema revisions |
| [Role grants](../../tests/state/role_duration.blood) | 208 states and 1,248 edges combine 0–25 hours, four numeric spellings and two schemas. Verify rejection or the pinned value, requester and expiry on claim. | External provider behavior and clock changes during a claim |
