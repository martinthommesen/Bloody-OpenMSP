# Local execution model

A requester can send a ticket twice if the first reply never arrives. The server must recognize that retry, check whether the requester can still see the ticket and avoid creating another incident. The same [command boundary](../application/command.blood) makes these decisions for the CLI, web forms and workers.

Read the [command orchestration decision](adr/0004-command-orchestration.md) to trace dependencies. Use the [service platform plan](service-platform.md) to place a new rule in its domain and identify which customers may see the result.

The [record storage decision](adr/0006-record-storage.md) explains the separate PostgreSQL comparison, the commands it exercises and what still prevents switching an installation.

## From caller to commit

1. **Identify the caller.** Local `call` runs as the owner with direct access to the database. HTTP uses a configured bearer or workspace session. A [remote request](transport.md) also authenticates both peers. The principal supplies the actor, role and tenant binding. Those fields cannot be selected in a command body.
2. **Choose the scope.** The [route](../kernel/routes.blood) declares the capability, primary partition and [retry policy](commands.md#retry-a-command). The policy determines whether the command writes. A lease claim needs a write transaction even though the result cannot be replayed. The [scope resolver](../kernel/access.blood) rejects contradictory tenant selectors. A write acquires a SQLite writer transaction before reading records. A read pins one snapshot while loading the company, directory and any incident peers. It releases the snapshot before evaluating the command against those records. Separate commands may see different commits.
3. **Check the current state.** The [application](../application/authorization.blood) checks authority and consistency before looking up a [retry receipt](commands.md#retry-a-command). [Replay](../application/receipts.blood) can still fail when access to a record has changed. A new request goes to [one domain handler](../application/dispatch.blood).
4. **Record the changes.** Each entity write advances its partition's journal. The outbox adds deliveries for subscribed events. A keyed command can also save a receipt outside the journal. Read-only calls cannot publish changes.
5. **Commit once.** The [database adapter](../adapters/database/transactions.blood) encrypts the changed partitions and commits them together. A failed command can leave provisional writes in memory. Discard the entire transaction, including secondary writes. [Command tests](../tests/commands.blood) follow the same rule.

When another connection holds the store, the [database adapter](../adapters/database/open.blood) closes the refused connection and backs off before loading any company data. The first pause is 4 ms. Pauses double up to 128 ms. An interactive command has a one-second budget. A [local worker](worker.md#wait-for-other-writers) defaults to five seconds per command. Time spent trying to open the store counts toward that budget. An isolated `verify-store` run has separate [verification behavior](../adapters/database/verification.blood). The adapter never repeats command execution or commit. A busy error during either step goes back to the caller.

[Provider operator access](administration.md#assign-a-provider-operator) uses two checks. After opening the transaction, the adapter reads the clock and the directory. It rejects a missing or expired assignment before opening company data. The [assignment check](../domains/operator_assignments/access.blood) matches that period to the original company approval before loading time zones or retry pages. The same assignment binds the [retry fingerprint](../kernel/receipts.blood). A directory entry alone cannot authorize work. Approval or revocation commits the company decision and directory projection together.

## Workspace commands

The [request handler](../workspace/http.blood) checks the browser session. It binds [WorkspaceQueries](../workspace/commands.blood) to that person and [ReviewSeals](../workspace/form_review.blood) to the server key. The [page renderer](../workspace/layout.blood) can read data and prepare reviews. Each query includes a company. The query layer rejects a write before opening the store. The normal command path still checks the actor, company and current permissions, including on [comparisons across companies](workspace.md#compare-two-companies).

Only the [screen handler](../workspace/http/screens.blood) for a submission or attachment change provides `FormActions`. A form chooses the operation and constructs its fields. The [command layer](../workspace/commands.blood) applies the current company and submitted action key and refuses a read. Withdrawal of a shared article goes to the provider. Its company is only the return link.

Run `blood test tests/state/workspace_commands.blood tests/state/review_protocol.blood --engine native` when changing these capabilities.

## Module boundaries

When an event exceeds the webhook size limit, the command must fail before the ticket commits. Both the [queue](../domains/deliveries/queue.blood) and the [sender](../transport/socket.blood) need the limit. Keeping it in [transport policy](../transport/policy/payload.blood) lets the queue validate a delivery without depending on sockets.

Use the same approach for other changes. Put the decision where both callers can use it and keep effects with the adapter that performs them.

| Change | Where to start |
| --- | --- |
| Connect the executable, listeners or browser | [CLI](../main.blood) and [gateway](../gateway/). Adapters never call the workspace or executable. |
| Call OpenMSP as a user or scheduled worker | [Workspace](../workspace/) and [worker](../worker/) call [adapters](../adapters/). Neither imports the other. |
| Connect a worker to a peer | The [scheduler](../worker/runner.blood) owns leases and [local commands](../worker/local/commands.blood). [Peer configuration and credentials](../worker/peers/) and the [MCP client](../worker/mcp/) cannot call the scheduler or database directly. |
| Open a store, load a snapshot or commit | [Database](../adapters/database/transactions.blood) owns [opening and contention](../adapters/database/open.blood) and [partition reads and writes](../adapters/database/partitions.blood). It passes the caller and snapshot to the application for authorization. Keep HTTP resource definitions in the integration code. |
| Read the wall clock or named time zones | [Clock inputs](../adapters/clock/inputs.blood) supply the snapshot time and calendar data. [Windows](../adapters/clock/portable.blood) reads the packaged archive. |
| Coordinate several domains or replay a command | [Application](../application/) orchestrates [domains](../domains/) on the transaction supplied by the adapter. Domains use the [kernel](../kernel/) and pure [transport policy](../transport/policy/). |
| Accept a connection or budget a request | [Transport](../transport/) uses [admission](../transport/admission/) and policy. Admission only needs policy. |
| Share primitives, settings or counters | Keep the kernel, transport policy and [observability](../observability/) independent of other project layers. |

Run the [layer check](../.agents/skills/review-architecture/layers.blood) at the checkout root after [setup](development.md).

```sh
blood run .agents/skills/review-architecture/layers.blood
```

The check reads `blood map --deps --limit 40000 --json`. A failure such as `domains/deliveries -> transport (2)` identifies the caller directory, the dependency and the number of references. Follow the symbols with `blood show --callers`. A new top-level directory needs a layer decision. Nested directories normally inherit their parent's rules. A missing, truncated or unrecognized map fails the check.

The [model](../.agents/skills/review-architecture/layers_model.blood) checks 512 states and 16,896 transitions across 16 caller and target groups, including package dependencies, with both path separators. It rejects upward and cyclic calls between groups. The map cannot tell who owns a JSON field, whether two modules within a group belong together or which implementation an effect will use. Review these separately.

## Which records move together?

Each tenant has a separate active SQLite row and [sealed journal segments](#journal-segments). The reserved `_provider` row holds the tenant directory, shared catalog, shared knowledge and resource signals. The route selects the primary partition. Tenant transactions also load the directory. A command can touch more than one partition.

| Operation | Transaction boundary |
| --- | --- |
| Connect [shared infrastructure](sharing.md) | Write consent with the local connection. Publish expiring readings alongside source changes. Receivers use their own resource and the authorized projection. |
| Publish shared knowledge | Write the provider copy and the source tenant's promotion record together. A later edit to the source leaves the published copy unchanged. |
| Coordinate a [major incident](work.md#coordinate-a-major-incident) | The owner can load a master ticket's participating tenants. The adapter checks each child tenant before committing membership and affected peer changes. |

A failed local transaction can discard its provisional writes. It cannot undo a request already sent to a provider. The [worker](worker.md) closes the transaction before making a network call, then records the result in a separate command. Uncertain changes need [reconciliation](orders.md).

## Read a collection

Use the [partition methods](../kernel/selection.blood) after checking the caller's scope. Check membership with `t.data.has(kind,id)` or require a record with `require_row(t,kind,id)?` to return a 404 when it is missing. Use `t.data.lookup(kind,id)` to borrow one record, as when [checking a statement against the journal](../domains/usage/revisions.blood). Use `t.get(kind,id)` for an owned copy you can edit.

`t.data.find_text(kind,key,value)` borrows the first match in map order. `t.find(kind,key,value)` returns an editable copy or a 404. Both compare strings exactly. As with `Doc.text`, an empty string also matches missing and non-string fields. Validate request fields before searching.

`t.select(kind) { row => … }` visits the collection in map order and copies only matches. Its predicate borrows each record and can propagate a failure. Use `t.all(kind)` when the caller needs the whole snapshot, such as a sweep that changes the collection.

`t.data.count(kind)` counts every row of that kind in the partition, including hidden records. Use `t.data.visit(kind) { row => … }` to apply visibility rules while computing a total or a projection without copying source records. Use `t.data.scan { kind,id,row => … }` when order across collections matters or a record must [match its stored ID](../domains/finance/credits/history.blood). The ID can itself contain a slash. A failed visitor stops the scan. Discard any partial results it produced.

Use [indexed reads](../kernel/indexed_reads.blood) for work references, published editions, overrides and inventory candidates. Keep the [index maintenance rules](../kernel/lookups.blood) together with the key format. Index hits identify candidates. Callers still check tenant scope, role and current visibility.

A selection is independent of the stored records. Removing a key can move the last entry into its slot. Sort before paging when a command promises a specific order. Editing a selected document alone leaves the partition unchanged. Use the domain's write path to check the revision, maintain indexes and journal the change.

## Storage protection

[Encryption](../kernel/encryption.blood) seals the current state, each retry page and each completed journal segment before SQLite receives them. This covers receipts, attachments and private rows. A profile has a second envelope inside the tenant partition.

Each seal uses a 32-byte random salt and a 12-byte nonce. HKDF-SHA-256 derives a 32-byte key from the root, salt and context. AES-256-GCM authenticates the format, tenant and purpose. It binds a profile to its subject, a receipt page to its slot and a journal segment to its absolute offset. Reads authenticate before decoding the contents. Blood's linear secret wrapper and deferred cleanup wipe derived keys on ordinary exits.

Choose a [private database and key](../README.md#try-a-private-local-database) for a new installation. Use the same build for all readers, writers and workers. The [current format](../kernel/encryption.blood) is `openmsp/v25/aes-256-gcm`. It retains the [scoped onboarding decision](readiness.md) and installation evidence introduced in v24. A [service credit](reference/decision-finance.md#authorizedecisionexport) now reserves part of a frozen charge. A v24 process would allow a second correction against the same amount.

A restored database needs its original key. [Verify the copy](store-recovery.md) against a trusted checkpoint before resuming work. If the build rejects the format, preserve the file and follow the [store format guide](store-formats.md). There is no migration command.

The authenticated partition includes [secondary keys](../kernel/lookups.blood) for work references, catalog editions, tenant overrides and inventory subjects. [TM Forum detail requests](protocols.md#integrate-a-service-client) use those keys after authorization.

The [application](../application/details.blood) pairs each collection with its command and result key. For one item the adapter supplies the collection and ID. The lookup rejects writes, a different command or an empty ID before reading a row. The HTTP adapter builds the representation and validator after the read.

The [store audit](../application/store_audit.blood) rebuilds the keys from the live rows and checks that both agree. The store retains [usage evidence](usage.md), ordered retry fingerprints, approved order terms, connector ownership history and revision-bound actions.

## Journal segments

A company with frequent measurements can have many changes to the same equipment. The [journal](../kernel/journal.blood) keeps the next sequence number independent of how that history is stored.

- The active row holds the latest records, fewer than 128 recent changes and a checkpoint. The checkpoint records the number of archived entries, the first and last hashes of that prefix and the IDs of deleted directory users. A responder who lost their managed account stays unavailable.
- On reaching 128 changes, the [database adapter](../adapters/database/segments.blood) validates the sequence, tenant, hashes and links before inserting a new immutable segment. One command can fill several segments. The checkpoint and new segments commit together with the affected records, outbox and retries.
- Operational commands use the active row. A new change links to the previous entry even when the last segment ended exactly at the checkpoint. A retry, resource notification or cursor still refers to the same absolute sequence.
- Audit, sync, usage and [service exercise](service-exercises.md) commands read the complete history within a single snapshot. They authenticate each segment and reconstruct the checkpoint before using the history. A missing segment stops these commands. Ordinary operational reads and writes do not check archived pages. Run `VerifyAuditChain` to check a company's whole journal. Restore the entire database from a verified backup if a page is missing.

## Retry receipts

A retry can return the original result even after the record changes. Restore all three SQLite tables from one snapshot. Recover the matching key from separate secure storage.

Once [authorization](../application/authorization.blood) succeeds, the [kernel](../kernel/receipts.blood) signs the replay identity. The first byte of that 32-byte identifier selects one of 256 possible [receipt pages](../adapters/database/receipts.blood). The full identifier selects the result within the page. Two commands that land on the same page retain distinct receipts. Each page grows as needed. There is no eviction.

The authenticated partition tracks the exact [encrypted revision](../kernel/receipt_pages.blood) of each occupied slot. A missing, stale or misplaced page fails the matching command before any domain work. A command that needs no receipt opens no page. Unrelated pages remain unchecked until accessed. Changing one page and its partition metadata shares the same transaction as the domain writes. Restoring the entire database to an older snapshot rolls back both the records and those checks. Keep an independent trusted backup and compare the audit head before resuming external work.

## Trade-offs

- **Capacity.** The local deployment serializes writes. Time and memory depend on the live records and the size of any selected receipt page. Commands requiring all history also grow with the journal. Replaying an unchanged receipt avoids a second encryption and write. Keep the database private to one installation.
- **Confidentiality.** Database metadata still exposes tenant slugs, sizes and timing. The running process can access the root key. The Blood crypto package is pre-alpha. Follow [the security policy](../SECURITY.md) and use synthetic data.
- **Audit.** The journal records change hashes and metadata. A local key authenticates the Merkle anchors. A valid older snapshot, deletion of an entire partition or compromise of the running process can escape local verification. Record a [snapshot ID](store-recovery.md) independently and compare it with `verify-store --expect` when restoring a backup.
