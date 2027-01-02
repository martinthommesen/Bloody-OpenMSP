# Local execution model

A requester can send a ticket twice if the first reply never arrives. The server must recognize that retry, check whether the requester can still see the ticket and avoid creating another incident. The same [command boundary](../application/command.blood) makes these decisions for the CLI, web forms and workers.

[Why the application coordinates commands](adr/0004-command-orchestration.md) · [Service scenarios](service-platform.md)

The [record storage decision](adr/0006-record-storage.md) explains the separate PostgreSQL comparison, the commands it exercises and what still prevents switching an installation. The [database profile decision](database-profiles.md) records the selected v25 store and the qualification status of each deployment profile.

## From caller to commit

1. **Identify the caller.** Local `call` runs as owner with direct database access. HTTP uses a bearer or workspace session, and a [remote request](transport.md) authenticates both peers. The principal supplies actor, role and tenant. A command body cannot select them.
2. **Check scope and current authority.** The [route](../kernel/routes.blood) declares capability, primary partition and [retry policy](commands.md#retry-a-command). The [scope resolver](../kernel/access.blood) rejects contradictory tenant selectors. Writes acquire a SQLite writer transaction before reading. Reads use one snapshot and may see a different commit next time. [Authorization](../application/authorization.blood) and current access checks, including revocation, run before a [retry receipt](commands.md#retry-a-command) can replay in the current context. New work enters [one domain handler](../application/dispatch.blood).
3. **Record and commit once.** Entity writes advance their partition journal. The outbox adds subscribed deliveries, and a keyed command can save a receipt outside it. The [database adapter](../adapters/database/transactions.blood) encrypts changed partitions and commits them with secondary writes together. Failed work discards provisional writes; read-only calls cannot publish changes.

When another connection holds the store, the [database adapter](../adapters/database/open.blood) closes the refused connection and backs off before loading company data. Interactive commands and [local workers](worker.md#wait-for-other-writers) have separate bounded budgets, including time opening the store. Isolated `verify-store` has separate [verification behavior](../adapters/database/verification.blood). The adapter never repeats execution or commit. A busy error goes back to the caller.

[Provider operator access](administration.md#assign-a-provider-operator) uses two checks. After opening the transaction, the adapter rejects a missing or expired assignment before company data. The [assignment check](../domains/operator_assignments/access.blood) matches the period to the original approval and binds the [retry fingerprint](../kernel/receipts.blood). A directory entry alone cannot authorize work. Approval or revocation commits the company decision and directory projection together.

After a write reaches `COMMIT`, only a successful rollback on a usable connection establishes refusal. Otherwise an error returns `503 commit_unknown`. Stop writers and [reconcile the result](verification/command-commit.md#reconcile-an-uncertain-outcome) before considering another write.

## Workspace commands

The [request handler](../workspace/http/request.blood) binds browser sessions to [WorkspaceQueries](../workspace/core/commands.blood) and [ReviewSeals](../workspace/core/form_review.blood) to the server key. Queries include a company and refuse writes before opening the store. Only the [screen handler](../workspace/http/screens.blood) for a submission or attachment change provides `FormActions`. The [command layer](../workspace/core/commands.blood) rechecks company, action key and current permissions, including across [companies](workspace.md#compare-two-companies). Shared-article withdrawal goes to the provider.

One ticket render, including recovery from an unsaved edit, uses a [read-only snapshot](../adapters/database/ticket_snapshot.blood) instead of reopening the store for each section. The [ticket read snapshot decision](adr/0009-ticket-read-snapshot.md) explains the choice. The adapter reads the clock after acquiring the transaction, loads the directory and company partition together, and closes the database before rendering. `TicketQueries` runs only the detail page's read commands against those records. Each command still checks the signed-in principal, scope and company sign-in evidence, and applies its own visibility rules. The page cannot hold a writer open or carry authority into a later request. [Refreshing, paging, submitting and downloading](workspace.md#work-an-incident-from-both-sides) each check current access. Edits compare the submitted revision inside the writer transaction.

[Company sign-in](adr/0008-company-sign-in.md) keeps provider evidence in the session, separate from the operator's identity and directory membership. Each command checks the current grant before looking up a saved reply.

## Module boundaries

The [transport policy](../transport/policy/payload.blood) owns the webhook body limit. The [queue](../domains/deliveries/queue.blood) can refuse a ticket before commit without depending on sockets. The [worker](../worker/delivery.blood) and [sender](../transport/socket.blood) check again after commit. [Trace the rule, callers and rollback tests](rule-ownership.md) before changing a delivery policy.

The [layer check](../.agents/skills/review-architecture/layers.blood) checks dependencies, declared effects and resolved boundary calls during the [build](development.md#build-and-test) and reports violations. The [model](verification/setup.md) describes its limits.

## Which records move together?

Each tenant has a separate active SQLite row and [sealed journal segments](#journal-segments). The reserved `_provider` row holds tenant directory, shared catalog, shared knowledge and resource signals. The route selects the primary partition. Tenant transactions also load the directory, so one command can touch more than one partition.

| Operation | Transaction boundary |
| --- | --- |
| Connect [shared infrastructure](sharing.md) | Write consent with the local connection. Publish expiring readings alongside source changes. Receivers use their own resource and the authorized projection. |
| Publish shared knowledge | Write the provider copy and the source tenant's promotion record together. A later edit to the source leaves the published copy unchanged. |
| Coordinate a [major incident](work.md#coordinate-a-major-incident) | The owner can load a master ticket's participating tenants. The adapter checks each child tenant before committing membership and affected peer changes. |
| Review a [blueprint upgrade](blueprint-upgrades.md) | The directory transaction reads affected company overrides and order pins in the same snapshot. Publication rechecks the review and writes only to the directory. Moving pending lines requires a separate company transaction. |

A failed local transaction can discard provisional writes, but cannot undo a request already sent to a provider. The [worker](worker.md) closes the transaction before making a network call and records the result in a separate command. Uncertain changes need [reconciliation](orders.md).

## Read a collection

[Secondary indexes](../kernel/lookups.blood) narrow a search to candidate records. Each read still depends on the current caller’s visibility. A [selection](../kernel/selection.blood) belongs to one snapshot. A later request can see different data and a different order.

The [provider contracts and work index exercise](infrastructure.md) distinguish disposable search data from authenticated records that must be restored together.

## Storage protection

[Encryption](../kernel/encryption.blood) seals current state, retry pages and completed journal segments before SQLite receives them. It covers receipts, attachments, private rows and profiles. AES-256-GCM authenticates format, tenant and purpose and binds each object to its subject, slot or offset. Reads authenticate before decoding; derived keys are wiped on ordinary exits.

The CLI validates borrowed key text before transferring it to a long-running owner. The [listener](../gateway/listeners.blood) keeps that owner until its sockets stop. The HTTP layer borrows it. Each transaction, including a preflight, verification or child transaction, clears its own key on return or error. Staged edits swap the accepted transaction into the caller, so the same cleanup clears either a rejected candidate or the previous transaction. [Ownership tests](../tests/journal/root_key.blood) exercise normal and early exits.

Choose a [private database and key](../README.md#try-a-private-local-database) for a new installation. Use one build for all readers, writers and workers; do not mix v25 with v24. The [current format](../kernel/encryption.blood) is v25, which preserves the [scoped onboarding decision](readiness.md) and installation evidence from v24. A v24 process would allow a second [service credit](reference/decision-finance.md#authorizedecisionexport) correction against the same frozen charge.

A restored database needs its original key. [Verify the copy](store-recovery.md) against a trusted checkpoint before resuming work. If the build rejects the format, preserve the file and follow the [store format guide](store-formats.md). There is no migration command.

[Secondary keys](../kernel/lookups.blood) support [TM Forum detail requests](protocols.md#integrate-a-service-client). The [application](../application/details.blood) validates reads against their command and result key; the [store audit](../application/store_audit.blood) rebuilds keys from live rows.

## Journal segments

Frequent measurements can create many changes to the same equipment. The [journal](../kernel/journal.blood) keeps the next sequence number independent of how history is stored.

- The active row holds recent records, a checkpoint and deleted directory user IDs; a responder who lost their managed account stays unavailable. The [database adapter](../adapters/database/segments.blood) seals immutable segments; checkpoint and segment commit with records, outbox and retries.
- Each open checks the checkpoint shape and every active entry's company, absolute sequence, predecessor and change hash. A disagreement returns 409 before a command can extend the journal. Preserve the store for diagnosis and [check a copy](store-recovery.md) with the original key. At most 127 entries follow a checkpoint.
- Operational commands use the active row; retries, notifications and cursors keep the same absolute sequence across boundaries. Audit, sync, usage and [service exercise](service-exercises.md) commands read complete history in one snapshot and authenticate every segment. A missing segment stops them; ordinary operations do not check archived pages. Run [VerifyAuditChain](reference/evidence.md#verifyauditchain) to check the whole journal, and restore the whole database from a [verified backup](store-recovery.md) if a page is missing.

## Retry receipts

A retry can return the original result even after the record changes. Restore the whole database from one snapshot with its original key; keep the key separate. See the [recovery guide](store-recovery.md).

Retained [receipts](../kernel/receipts.blood) use [receipt pages](../adapters/database/receipts.blood) that grow as needed with no eviction. The authenticated partition checks each required page against its stored [revision](../kernel/receipt_pages.blood); a missing, stale or misplaced page fails before domain work, while unrelated pages remain unchecked until accessed. Restoring an older snapshot rolls back both records and checks. Keep an independent trusted backup and compare the audit head before resuming external work.

## Execution trace records

The active company row holds [per-execution balances](../kernel/trace_index.blood), one reference per nonempty trace and token totals by UTC month. The [local adapter](../adapters/database/traces.blood) stores the ordered index for each execution and its immutable frames separately in `trace_records`. Each reference pins a SQLite integer key, sealed content digest and revision. Record envelopes authenticate the tenant, schema, collection, logical key and revision. The provider directory uses a distinct record context so a reader expecting inline traces cannot silently discard the index. Use a [fresh store](store-formats.md) for this layout.

An append checks canonical frame identity, sequence, the [two allowances](reference/automation.md#appendagenttraceframes) and affected monthly counters before saving any frame. New rows, the replacement index, balances, journal and retry receipt commit together. A [page read](reference/automation.md#streamagenttrace) authorizes the caller and linked work in the same snapshot, opens only that execution's bounded index and seeks only the selected frame bodies. It still reads the active directory, tenant and journal tail. The amount of active state depends on the company, not just the page size.

Complete-history operations open all referenced bodies and reconstruct insertion order from the journal. Billing recomputes the requested month from the recorded frames. `verify-store` checks every monthly balance, rebuilds the execution indexes and charges, checks the live rows against history and accounts for every physical trace record. A successful page read does not check unselected bodies. Restore the complete snapshot, never an index or frame in isolation.

## Trade-offs

- **Capacity.** The local deployment serializes writes. Time and memory depend on the live records and the size of any selected receipt page. Commands requiring all history also grow with the journal. Replaying an unchanged receipt avoids a second encryption and write. Keep the database private to one installation.
- **Confidentiality.** Database metadata still exposes tenant slugs, sizes and timing. The running process can access the root key. The Blood crypto package is pre-alpha. Follow [the security policy](../SECURITY.md) and use synthetic data.
- **Audit.** The journal records change hashes and metadata. A local key authenticates the Merkle anchors. A valid older snapshot, deletion of an entire partition or compromise of the running process can escape local verification. Record a [snapshot ID](store-recovery.md) independently and compare it with `verify-store --expect` when restoring a backup.
