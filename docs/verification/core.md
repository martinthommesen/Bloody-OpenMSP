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
| [Command reference](../../tests/state/reference.blood) | Every operation has one [entry](../reference.md) with current mode, access, scope and retry policy. The [role matrix](../../tests/state/reference_roles.blood) compares all published capabilities with every role before record and assignment checks. The [model](../../tests/state/reference_examples.blood) checks read and write examples and malformed variants. | Meaning of the contract text, external links and runtime examples |
| [Command scope](../../tests/state/access.blood) | For every command and role, check the resolver against a capability matrix. Try the same and a different company, wildcard access, missing actor, missing selector, conflicting and matching aliases, and the provider partition as primary selector and alias. | Per-record visibility, token expiry, JIT requirements and correctness of the route's declared access class |
| [Command controls](../../tests/state/command_controls.blood) | Two states (fresh and saved), 29 transitions. Check tenant selectors, revision, page, consistency and audit controls against command results, unchanged partitions and retry behavior. [HTTP and batch cases](../../tests/command_controls.blood) include the reserved provider partition and identical copies with two pending audit entries. | Other command-specific fields, simultaneous writers and a full 100,000-entry audit batch |
| [Command retry keys](../../tests/state/receipt_modes.blood) | Key admission covers omission, one byte, 200 and 201 UTF-8 bytes, surrounding whitespace, a control character, the empty string and a number; compare declared policy with admission and receipt identity creation. | Business choice of retry policy, authorization and replay of a persisted result |

## Retry, recover and verify the store

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Command retries](../../tests/state/retry.blood) | Submit, reorder or change a request, hide or restore the ticket, send a bad key or suspend the tenant; only a matching, still visible request can replay. | Full range of records, external side effects and concurrent writers |
| [Command consistency](../../tests/state/command_consistency.blood) | Reads, writes and replay before and after saving one ticket; access checks run first; malformed or unmet sequence and epoch requirements leave the journal and receipts unchanged. The [HTTP test](../../tests/command_consistency.blood) reopens the store after refusal, correction and replay. | Other commands, arbitrary JSON and concurrent commits |
| [Store contention](../../tests/state/store_wait.blood) | [Database tests](../../tests/database/contention.blood) release one writer during a pause and hold another until interactive and worker calls exhaust their budgets; [Worker settings](../../tests/state/worker_budget.blood) cover inputs, frozen clocks and slow opens. | Operating system scheduling and sustained overload |
| [Database selection](../../tests/state/store_selection.blood) | Local command path across methods and settings: only the two blueprint previews can use an absent or unset database; relative names and invalid leaves fail for every method. [Generated paths](../../tests/readiness_paths.blood) vary blocking files and POSIX and Windows filenames. | Mounted volume identity and host permission changes |
| [Store readiness](../../tests/state/readiness.blood) | Repeated probes across store conditions and path depths: only an authenticated provider is ready; after file loss, `CreateTenant` must fail without recreating the store; the probe must succeed once the original snapshot is back. [Host tests](../../tests/readiness.blood) cover competing initializers, path links, refusal without writes and recovery on a running listener. | Crash durability, free space and future write permissions |
| [Command snapshots](../../tests/database_snapshot.blood) | A second connection commits between reads of encrypted rows under shared WAL or waits for the exclusive lease and retries after close. The [read model](../../tests/state/database_snapshot.blood) covers read orders, commit positions and rollback. | Separate HTTP requests and real-world contention rates |
| [Selecting records](../../tests/state/row_selection.blood) | Both insertion orders, revisions, removals, partial matches, empty results and the first failure; check membership after removal and compare borrowed keys and rows, including an ID that contains a slash. A [copy budget](../../tests/selection.blood) guards scans that reject every record. | Database I/O and payload size of accepted records |
| [Timestamp fields](../../tests/state/document_time.blood) | Seconds or rejection, key presence and unchanged document for [timestamp inputs](../reference/timestamps.md), including omission, numeric zero, bounds, fractions and dates around the epoch. | Other date spellings and command-specific validation |
| [Record fields](../../tests/state/document.blood) | Input shapes in both key orders, with and without a reload; an optional quantity defaults only on absence; check strict quantities, display defaults, ownership and canonical bytes. [Boundary tests](../../tests/document.blood) cover duplicate keys and the scalar copy budget. | Arbitrary JSON shapes and peak memory for accepted payloads |
| [JSON object members](../../tests/state/document_members.blood) | Check order, number text, escaped keys, duplicates at either end or in an array, malformed syntax, the exact error and cursor, a cursor that stays within the current frame, and a corrected read. [Native tests](../../tests/document.blood) check ASCII, UTF-8 and escaped supplementary-plane duplicate keys, distinct Unicode normalization keys, shape and depth errors. At 17, 18 and 128 flat fields the budget allows at most five heap allocations beyond JSON parsing. When the first key repeats immediately, the extra heap bytes at 1,024 fields must stay within the 128-field budget. | Other shapes, widths, peak memory and elapsed time. The state model checks behavior, not heap allocation. The decoder requests room for up to 128 members initially and can grow beyond that. |
| [Standard pagination](../../tests/state/pagination.blood) | Page fields over totals of 0, 2 and 501 rows against the standard limit of 500 and the decision history limit of 12; check types, defaults, bounds and continuation tokens. The [command tests](../../tests/pagination.blood) check rejection, correction, smaller pages and token precedence. | Simultaneous edits, changing rows, custom cursors and arbitrary token text |
| [Choice membership](../../tests/state/choices.blood) | Sliding possible values through fields checks exact matches, including empty fields, tabs, Unicode and prefixes. [Regression tests](../../tests/choices.blood) cover work visibility, generated text and the allocation and copy budget. | Arbitrary field counts, all Unicode strings and native timing |
| [Restore checks](../store-recovery.md) | The [restore model](../../tests/state/store_audit.blood) compares the latest journal revisions with their live records across deletion, retry and storage boundaries. [Recovery scenarios](../../tests/store_audit/) exercise interrupted copies, independent checkpoints and profile ownership. | Off-host custody of checkpoints and reconciliation with supplier actions require operator review. |
| [v25 checkpoint identity](../../tests/state/store_cutover.blood) | Keyed idle seals in one company alongside a ticket in another: a new receipt changes the snapshot ID even at journal sequence zero; replay, a conflicting retry and an unkeyed idle seal preserve it. A [reopen test](../../tests/store_audit/cutover.blood) keeps a third company in the directory and rejects the earlier checkpoint. | Other commands, concurrent writers and migration to another format |
| [Receipt pages](../../tests/state/receipt_pages.blood) | Page identity and current revision checks. [Database tests](../../tests/receipts/pages.blood) exercise two keys sharing a page, replay after restart and loss or replacement of a committed page. | Recovery after rollback of the entire database and load at high receipt counts |
| [Journal rollover](../../tests/state/journal/segment.blood) | The wrong context must fail to open; an incomplete, oversized or inconsistent segment must return 409 and leave the prefix unchanged; after a valid segment and two more entries, the head, sequence and next ID must match the full journal. [Storage tests](../../tests/journal/) cover rollback, signed cursors, responder deletion, retry, missing pages, Merkle proofs and a 391-entry restart. | Later segment positions, concurrent writers and disk failures |
| [Encryption context](../../tests/state/encryption.blood) | The production seal and open paths accept only matching contexts, with explicit rejection of versions 10 through 24. | Statistical strength, primitive correctness or production key custody |
| [Stored depth](../../tests/state/record_depth.blood) | Exercise the decoder boundary after wrapping one record in a partition; every accepted seal opens. | Other record shapes and exhaustion of memory |
| [Audit forms](../../tests/state/evidence.blood) | Exact replay, access loss, late appends, changed boundaries, rejection and signed inclusion across actors, journal conditions and batch limits. | Arbitrarily long journals and independent witnesses |
| [Audit sealing](../../tests/state/audit.blood) | Interleaved incidents with fresh polls check contiguous ranges, boundary proofs, chain integrity and unchanged idle snapshots. | Unbounded journals, simultaneous writers and external witnesses. A [database test](../../tests/database.blood) reopens the store and confirms idle polls leave the file byte-for-byte unchanged. |
| [Durability](../../tests/state/storage.blood) | Reopen the SQLite adapter on Blood's simulated filesystem after a full disk, a retry or use of the wrong key. | Kernel failures, arbitrary crash timing and physical media |

### Recheck saved results

Use `blood test tests/removed_retries.blood tests/state/removed_retries.blood tests/knowledge/replay.blood tests/knowledge/replay_public.blood tests/state/knowledge/replay.blood tests/assertion_source.blood tests/state/assertion_source.blood --engine native`. Each row assumes the original principal, tenant, command, request key and fingerprint. Access and consistency checks run before replay. Changed input under the same key conflicts.

| Command | What must still be true |
| --- | --- |
| `DeleteAttachment` | The original work and file audience are accessible. The original uploader or internal staff basis still holds, and the file and bytes are gone. |
| `UnlinkWorkItems` | The link is gone and both original work items are visible. |
| `UpsertKnowledgeEntry` | The current local article and any current source work are visible. |
| `DeleteKnowledgeEntry` | The article is gone and the retained audience and any original source work are accessible. |
| `PromoteKnowledgeEntry` | The shared publication still has the saved version. |
| `WithdrawSharedKnowledgeEntry` | The owner still has authority; withdrawal survives source deletion. |
| `IngestAssertions` | Manual authority or an enabled connector at the original company, ID and revision. |
| `StreamEdgeAssertions` | The enabled connector also matches the original execution plane and authenticated zone. |

Require exhaustive `Proved` verdicts. The [file and link model](../../tests/state/removed_retries.blood) covers 32 states and 320 transitions, including missing or wrong evidence, a foreign parent, recreation and a serialization round trip. The [article model](../../tests/state/knowledge/replay.blood) covers 34 states and 612 transitions. The [assertion models](../../tests/state/assertion_source.blood) cover source selection (300 states, 7,800 transitions) and saved replies (27 states, 729 transitions). The [SQLite trials](../../tests/removed_retries.blood) compare database bytes before and after replay, including after a support assignment ends. These checks exclude arbitrary concurrent writers, external identity synchronization and migration of prior receipt formats.

## Connect clients and control access

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Gateway progress](../../tests/state/gateway_progress.blood) | Workers with a paused setup, repeated arrivals, tenant and role separation, full queues, expiry, withdrawal, a racing grant, shutdown and reuse. [Gate requests](../../tests/transport/admission_gate.blood) cover retry headers and a native waiter. | OS task scheduling, peer latency and time to commit an in-flight transaction |
| [Gateway deadlines](../../tests/state/gateway.blood) | Gateway queueing, endpoint setup and remaining connect time across budgets and delays: the last live nanosecond, expiry and overflow. [Native probes](../../tests/transport/endpoint_time.blood) inspect the connect timeout after credential reads. | OS scheduling and duration of an application transaction |
| [Credential configuration](../../tests/state/credentials.blood) | Principal bindings and credential shapes exercise the configuration decoder and bearer checks. | Actual randomness and custody of keys |
| [Cursor scope](../../tests/state/sync_cursor.blood) | Roles and visibility changes cover duplicate input, actor, role, epoch, journal divergence and suspension. | External identity providers and arbitrary database restoration |
| [Grant receipts](../../tests/state/grant_observation.blood) | Worker reports, independent review, requester identity and expiry spellings; disabling the offering after dispatch must preserve the pinned plan through publication and the next claim. | External grant enforcement |
| [Tenant overrides](../../tests/state/catalog_overrides.blood) | 168 states and 4,032 transitions cover new and replacement overrides, inherited requirements, malformed patches, key and major selection, effective schemas and order intake. | Multiple providers or conflicting schema revisions |
| [Tenant guards](../../tests/state/catalog/guards.blood) | Five states and 79 transitions check the effective digest and orderability after accepted and rejected rule changes, including provider and tenant evaluation order. | Third-party rule engines and simultaneous edits |
| [Role grants](../../tests/state/role_duration.blood) | Role duration 0–25 hours across numeric spellings and schemas; verify rejection or the pinned value, requester and expiry on claim. | External provider behavior and clock changes during a claim |
