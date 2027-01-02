# Local execution model

A requester can send a ticket twice if the first reply never arrives. The server must recognize that retry, check whether the requester can still see the ticket and avoid creating another incident. The same [command boundary](../application/command.blood) makes these decisions for the CLI, web forms and workers.

[Why the application coordinates commands](adr/0004-command-orchestration.md) · [Service scenarios](service-platform.md)

The [record storage decision](adr/0006-record-storage.md) explains the separate PostgreSQL comparison and what still prevents switching an installation. The [database profile decision](database-profiles.md) records the selected v25 store and qualification status.

## From caller to commit

1. **Identify the caller.** Local `call` runs as owner with direct database access. HTTP uses a bearer or workspace session, and a [remote request](transport.md) authenticates both peers. The principal supplies actor, role and tenant; a command body cannot select them.
2. **Check scope and current authority.** The [route](../kernel/routes.blood) declares capability, primary partition and [retry policy](commands.md#retry-a-command). [Authorization](../application/authorization.blood) and current access checks, including revocation, run before a [retry receipt](commands.md#retry-a-command) can replay. New work enters [one domain handler](../application/dispatch.blood).
3. **Record and commit once.** The [database adapter](../adapters/database/transactions.blood) commits changed partitions and secondary writes together. Failed work discards provisional writes; read-only calls cannot publish changes.

When another connection holds the store, the [database adapter](../adapters/database/open.blood) closes the refused connection and backs off. It never repeats execution or commit; a busy error returns to the caller. Interactive commands and [local workers](worker.md#wait-for-other-writers) have separate bounded budgets.

[Provider operator access](administration.md#assign-a-provider-operator) requires an assignment check bound to the original approval and [retry fingerprint](../kernel/receipts.blood); a directory entry alone cannot authorize work.

After a write reaches `COMMIT`, only a successful rollback on a usable connection establishes refusal. Otherwise an error returns `503 commit_unknown`. Stop writers and [reconcile the result](verification/command-commit.md#reconcile-an-uncertain-outcome) before considering another write.

## Workspace commands

The [request handler](../workspace/http/request.blood) binds browser sessions to [WorkspaceQueries](../workspace/core/commands.blood) and [ReviewSeals](../workspace/core/form_review.blood) to the server key. Queries include a company and refuse writes before opening the store. Only the [screen handler](../workspace/http/screens.blood) for a submission or attachment change provides `FormActions`. The [command layer](../workspace/core/commands.blood) rechecks company, action key and current permissions, including across [companies](workspace.md#compare-two-companies).

One ticket render uses a [read-only snapshot](../adapters/database/ticket_snapshot.blood) instead of reopening the store for each section; the [decision](adr/0009-ticket-read-snapshot.md) explains the choice. The page cannot hold a writer open or carry authority into a later request. [Refreshing, paging, submitting and downloading](workspace.md#work-an-incident-from-both-sides) each check current access, and edits compare the submitted revision inside the writer transaction.

[Company sign-in](adr/0008-company-sign-in.md) keeps provider evidence in the session, separate from operator identity and directory membership.

## Module boundaries

The [transport policy](../transport/policy/payload.blood) owns the webhook body limit. The [queue](../domains/deliveries_queue.blood) can refuse a ticket before commit without depending on sockets. The [worker](../worker/delivery.blood) and [sender](../transport/socket.blood) check again after commit. [Trace the rule, callers and rollback tests](rule-ownership.md) before changing a delivery policy.

The [layer check](../.agents/skills/review-architecture/layers.blood) checks dependencies, declared effects, resolved boundary calls and folder-module (directory) dependency cycles in the root `openmsp` package and the `.agents/skills` package during the [build](development.md#build-and-test), and reports violations. The [model](verification/setup.md) describes its limits, including calls within a group.

Folder-module cycles follow directory boundaries in `blood map --deps`; files inside one directory module keep their own namespaces, and `priv` free items resolve only across files in the same package and namespace.

## Which records move together?

Each tenant has a separate active SQLite row and [sealed journal segments](#journal-segments). The reserved `_provider` row holds tenant directory, shared catalog, shared knowledge and resource signals. Tenant transactions also load the directory, so one command can touch more than one partition.

| Operation | Transaction boundary |
| --- | --- |
| Connect [shared infrastructure](sharing.md) | Write consent with the local connection. Publish expiring readings alongside source changes. Receivers use their own resource and the authorized projection. |
| Publish shared knowledge | Write the provider copy and the source tenant's promotion record together. A later edit to the source leaves the published copy unchanged. |
| Coordinate a [major incident](work.md#coordinate-a-major-incident) | Load the master ticket's participating tenants and check each child tenant before committing membership and affected peer changes. |
| Review a [blueprint upgrade](blueprint-upgrades.md) | Read affected company overrides and order pins in the same snapshot; publication writes only to the directory. Moving pending lines requires a separate company transaction. |

A failed local transaction cannot undo a request already sent to a provider. The [worker](worker.md) closes the transaction before a network call and records the result in a separate command. Uncertain changes need [reconciliation](orders.md).

## Read a collection

[Secondary indexes](../kernel/lookups.blood) narrow a search to candidate records, but each read still depends on the caller's visibility. A [selection](../kernel/selection.blood) belongs to one snapshot; a later request can see different data and order.

## Storage protection

[Encryption](../kernel/encryption.blood) seals state, retry pages and completed journal segments before SQLite receives them. Reads authenticate before decoding, and derived keys are wiped on ordinary exits. Each transaction clears its own key on return or error.

Choose a [private database and key](../README.md#try-a-private-local-database) for a new installation. Use one build for all readers, writers and workers; do not mix v25 with v24. The [current format](../kernel/encryption.blood) is v25, which preserves the [scoped onboarding decision](readiness.md) and installation evidence from v24. A v24 process would allow a second [service credit](reference/decision-finance.md#authorizedecisionexport) correction against the same frozen charge.

A restored database needs its original key. [Verify the copy](store-recovery.md) against a trusted checkpoint before resuming work. If the build rejects the format, preserve the file and follow the [store format guide](store-formats.md). There is no migration command.

## Journal segments

The [journal](../kernel/journal.blood) keeps the next sequence number independent of how history is stored. The active row holds recent records, a checkpoint and deleted directory user IDs; a responder who lost their managed account stays unavailable. The [database adapter](../adapters/database/segments.blood) seals immutable segments, and checkpoint and segment commit with records, outbox and retries.

Each open checks the checkpoint shape and every active entry's company, absolute sequence, predecessor and change hash. A disagreement returns 409 before a command can extend the journal. Preserve the store for diagnosis and [check a copy](store-recovery.md) with the original key. Operational commands use the active row; audit, sync, usage and [service exercise](service-exercises.md) commands read complete history in one snapshot and authenticate every segment. A missing segment stops them; ordinary operations do not check archived pages. Run [VerifyAuditChain](reference/evidence.md#verifyauditchain) to check the whole journal, and restore the whole database from a [verified backup](store-recovery.md) if a page is missing.

## Retry receipts

A retry can return the original result even after the record changes. Restore the whole database from one snapshot with its original key; keep the key separate. See the [recovery guide](store-recovery.md).

Retained [receipts](../kernel/receipts.blood) use [receipt pages](../adapters/database/receipts.blood) that grow as needed with no eviction. A missing, stale or misplaced required page fails before domain work; unrelated pages remain unchecked until accessed. Restoring an older snapshot rolls back both records and checks. Keep an independent trusted backup and compare the audit head before resuming external work.

## Execution trace records

The active company row holds [per-execution balances](../kernel/trace_index.blood), one reference per nonempty trace and token totals by UTC month. The [local adapter](../adapters/database/traces.blood) stores each execution's ordered index and immutable frames in `trace_records`. Use a [fresh store](store-formats.md) for this layout.

An append checks canonical frame identity, sequence, the [two allowances](reference/automation.md#appendagenttraceframes) and affected monthly counters before saving any frame. A [page read](reference/automation.md#streamagenttrace) authorizes the caller and linked work in the same snapshot and seeks only the selected frame bodies. Complete-history operations open all referenced bodies and reconstruct insertion order from the journal. `verify-store` checks every monthly balance, rebuilds the execution indexes and charges, checks live rows against history and accounts for every physical trace record. Restore the complete snapshot, never an index or frame in isolation.

## Trade-offs

- **Capacity.** The local deployment serializes writes. Time and memory depend on live records and the size of any selected receipt page. Commands requiring all history grow with the journal. Replaying an unchanged receipt avoids a second encryption and write. Keep the database private to one installation.
- **Confidentiality.** Database metadata still exposes tenant slugs, sizes and timing. The running process can access the root key. The Blood crypto package is pre-alpha. Follow [the security policy](../SECURITY.md) and use synthetic data.
- **Audit.** The journal records change hashes and metadata. A local key authenticates the Merkle anchors. A valid older snapshot, deletion of an entire partition or compromise of the running process can escape local verification. Record a [snapshot ID](store-recovery.md) independently and compare it with `verify-store --expect` when restoring a backup.
