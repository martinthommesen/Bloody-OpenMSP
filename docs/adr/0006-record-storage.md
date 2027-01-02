# Compare an indexed alarm transaction with the local store

A responder can list a page of alarms for one incident, inspect one alarm and acknowledge it. The acknowledgement may need a journal entry, one notification per active hub and a saved reply. If the response is lost, a retry must respect the responder's current access and must never queue those notifications twice.

## Decision

Use the [same application rules](0004-command-orchestration.md) to assess a record-level PostgreSQL adapter against a frozen local fixture. Keep [v25](../architecture.md#storage-protection) as the store for the CLI, listener and workers until a successor meets the cutover criteria below. The [Linux exercise](../verification/record-linux.md#exercise-the-private-database) creates a private cluster. It accepts no production database or input store.

The [comparison](../../tests/postgres/comparison.blood) passes equivalent authenticated principals, effective times and inputs to both paths. It checks replies, rejection status, journal positions, retries and [restored data](../verification/record-order.md). It starts at the command transaction. HTTP parsing, login and rendering retain their own tests.

```text
GetAlarm · ListAlarms · AcknowledgeAlarm
       ├─ local transaction ────── encrypted partition, journal segments and receipts
       └─ record transaction ───── tenant checkpoint, selected rows and effects

Compare replies and read back committed records from both stores.
```

## Place the transaction boundary

1. Resolve the tenant from the principal and command. The [adapter](../../adapters/database/postgres/transactions.blood) runs `start`, `check_qualification` and `process_record_alarm` literally in that order on the same serializable transaction in the mode chosen from the route: `READ ONLY` for `GetAlarm` and `ListAlarms`, read-write for acknowledgements and delivery changes. No capability witness sits between those calls. Before selecting any tenant or directory scope, run the [qualification check](../verification/postgres-preflight.md#check-the-current-transaction) in that transaction. A pre-existing scope or unsupported session is refused as 503 `store_unavailable`; that status maps both a preserved refusal after rollback and a failed rollback, so it does not itself establish rollback. The check runs before the adapter selects the tenant and directory scopes for the transaction's lifetime. A provider operator needs a current assignment before the adapter reads the company.
2. For a write, precheck current ordinary authorization, ticket requirements and consistency before taking the company checkpoint `FOR UPDATE`; a refusal there must not wait on a held row. After acquiring the lock, read the clock again and reload directory, assignment and JIT authority from the same SERIALIZABLE snapshot, then authorize again through the common application helper before any domain write. Current-clock evaluation can expire an assignment or JIT lease in that snapshot. Reloading does not acquire directory, assignment or JIT rows committed after the snapshot began, and PostgreSQL SERIALIZABLE does not guarantee `40001` for every concurrent authority change. The current five record operations have no PostgreSQL directory or authority writer, so that concurrent-change race is unsupported. Serialize authority mutations with the company or directory checkpoint, or validate an authority revision under the lock before widening the record adapter to any authority writer. Never carry the precheck plan across the lock. Reads use the serializable snapshot, never write records or issue `SELECT FOR UPDATE`, and keep their single authorization path. A missing checkpoint remains 409 `aborted`; database serialization conflicts remain 503 `store_busy` and roll back.
3. Use the [alarm selector](../verification/alarm-index.md) to identify the collection. Fetch only the requested ordinal range or the addressed row. Acknowledgement leaves alarm state, resource and work links intact. Changing any of those fields requires updating the index in the same transaction.
4. Keep the alarm revision, delivery records, journal and any reply in one commit. Advance the storage generation even when a command only saves a reply. A journal sequence alone cannot identify that change.
5. Return a result only after a confirmed commit. A failed statement closes the transaction to further work. If the commit outcome is uncertain, reconnect and reconcile the result first; retry with the original key only when the command accepts one. Never assume that a disconnected server rolled back or send on an unconfirmed claim.

The company checkpoint preserves journal order. It also serializes writers for a hot company. [Two-session checks](../verification/progress.md) distinguish that contention from an unrelated company's lock. They cannot establish throughput or fairness.

The [worker comparison](../verification/record-deliveries.md) uses `ClaimDelivery` and `CompleteDelivery` with active TMF642 hubs and at most 16 pending or sending jobs. Check the [alarm and delivery byte limits](../verification/record-capacity.md#which-fixtures-qualify) even when the queue is empty. Keep that small ordered queue in the encrypted checkpoint. Refuse a seventeenth job before commit. A claim has no saved reply. A worker must never send on an unconfirmed claim. The test [commits the first claim](../verification/record-lease-recovery.md) and checks the lease after restart. It rolls back the later worker changes in PostgreSQL. It does not contact a receiver.

## Qualify a separate incident transaction

The [incident drill](../verification/record-incident.md) reuses the record envelopes, transfer and application rules, but only on its own newly created layout. Its authenticated checkpoint names one trouble ticket, its resolution policy, one TMF621 route and up to two pending deliveries. The complete source must exclude linked workflows that would require other records. At command time read only those dependencies, the current directory authority, the source header, the checkpoint and the keyed receipt. Reject any unexpected effect rather than persist a subset.

An unpartitioned trial saw a serialization abort at the supposed winner's commit while another company posted a reply. The incident profile splits the record heap and indexes by a hash of the opaque company scope. These two companies must occupy different partitions; that is not a guarantee for arbitrary companies. Keep serializable isolation, check committed inventory independently and require receipt reconciliation after shutdown and restart. Socket readiness alone establishes no outcome.

For [incident failover qualification](../verification/incident-failover.md), keep both delivery identities in order even after completion. Import only untouched jobs. A lease alone cannot tell a replacement whether an external request left the process. Before dispatch, lock the checkpoint, verify the live lease and commit its exact slot as the one possible send for that company. Do not send without confirmation. A known result updates the delivery, journal and checkpoint together. Keep the slot on ambiguity and refuse automatic takeover, including after restart. This can hold an unsent task for review, but avoids repeating a possibly accepted one. This restriction belongs to the incident trial, not to ordinary v25 webhook retry policy.

## Reserve a reviewed service credit

The [credit comparison](../verification/record-credit.md) adds a separate, opt-in layout. Freeze the admitted identity, commercial and stock selections in the encrypted checkpoint. Rebuild and compare them on full readback. Reject an unknown dependency or oversized selection rather than making a decision from an incomplete set. Authorization, the review token, service relationships and the exact remaining balance must still agree inside the transaction. A decision changes the reservation, not the issued statement.

Commit the current record, immutable event, both journal entries, append order, reply and next generation together. Observation and replay must not submit a missing command. Keep the incident and alarm layouts distinct. This is a bounded comparison with trusted synthetic inputs, not a general directory writer, settlement mechanism or migration route.

## Separate access, service, order and billing changes

The [business comparison](../verification/record-business.md) admits a small provider catalog and four groups of company records in a separate private layout. Bind each ordered selection and its content to the encrypted checkpoint. Read live authority with the command, check every resulting journal entry against the affected row, and reconstruct the selections on full readback. Enforce the combined record limit, not a separate allowance per group.

Preserve a receipt without promising that it will always be visible. Recheck current access on retry. An ended grant must not restore access and a confirmed accounting transfer must not expose the old preparation action. An active incident hub in this same company or an enrolled sign-in policy in the directory still prevents importing this profile. Refuse the copy rather than omit a job or bypass policy.

## Hold evidence without activating a writer

Use a [separate held profile](../verification/record-held.md) to compare the history of a completed local order with an enrolled responder's pending notification. The mutable business profile still refuses a source with deleted locks, a sign-in policy or event delivery. An order release is a journal fact even when no lock row remains. Bind both the selection of pending jobs and the entire imported owner content to generation one. Recheck released targets, ticket events and sign-in authorization on readback. A retained pending event is not permission to send it. Refuse a sending lease or an unsupported queue without committing the import.

## Protect records

The [schema](../../adapters/database/postgres/schema.sql) separates records from ordered membership. The application role has no database ownership or schema creation rights. Row policies restrict queries to the transaction's selected scopes. The adapter supplies those scopes, so the policies cannot authenticate an end user or protect against an untrusted application role with arbitrary SQL access.

[Authenticated envelopes](../verification/record-encryption.md) bind content to a tenant, schema, family, record key and revision. The adapter derives opaque addresses and verifies a keyed binding for each selection member. A database operator can still observe collection names, equality of repeated identifiers, counts, positions, revisions, encoded lengths and access patterns. Keep credentials, private values and query parameters out of logs. An independent trusted checkpoint is necessary to detect rollback of an entire valid snapshot.

Use the [local libpq client](../verification/postgres.md) on a trusted Linux host. It checks server identity on a private Unix socket, peer authentication, database, effective role, versions and transaction status. The [pinned Blood PostgreSQL package](https://github.com/anomalyco/blood/tree/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/pg) has a wider SQL interface. This comparison uses libpq to enforce the server account during connection setup and to distinguish native command status from a lost commit. The server and client must use matching supported major versions. Remote connections remain closed under the [transport policy](../../SECURITY.md).

## Conditions for cutover

**Keep v25 selected; no production PostgreSQL profile is qualified.** The [database profile decision](../database-profiles.md) records the selected store, one row per deployment profile and version, tested limits, unavailable environments, security requirements and the owner decisions still needed. The [private Linux trials](../verification/postgres-profiles.md) reproduce the bounded lab evidence. Use the local store for the application. A different permanent backend needs a demonstrated customer or operating need and the same qualification as the first.

A whole-partition transaction is straightforward to restore and audit, but opening one alarm can require decoding unrelated records. The record path trades that work for more index entries, separate lookups and another database process. Measure the cost of both paths with the same data, authorization, durability and retry mix.

Keep the original installation intact until all of the following hold.

- Every supported command, receipt, relationship, audit anchor, private profile, financial balance and pending job has an equivalent tested path. The current comparison covers only its declared fixture.
- Ingress and all writers can be fenced. Operators can [pin the final source](../verification/source.md), account for in-flight actions and verify the target independently. A missing owner, extra record, different revision or unreconciled reply blocks activation.
- A clean restore, interrupted transfer, failed activation and rollback have been rehearsed. Once the new store accepts writes, switching back requires reconciling them first. Never restart an old copy as a second writer.
- Measured workloads, including hot tenants and quiet tenants, meet agreed correctness, latency, recovery and operating cost requirements on every proposed host. Key custody and remote authentication meet the security policy for each deployment.
