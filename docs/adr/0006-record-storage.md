# Compare indexed command transactions with the local store

A responder can list a page of alarms for one incident, inspect one alarm and acknowledge it. The acknowledgement may need a journal entry, one notification per active hub and a saved reply. If the response is lost, a retry must respect the responder's current access and must never queue those notifications twice.

## Decision

Use the [same application rules](0004-command-orchestration.md) to assess a record-level PostgreSQL adapter against a frozen local fixture. Keep [v25](../architecture.md#storage-protection) as the store for application commands, the listener and workers until a successor meets the cutover criteria below. The [Linux exercise](../verification/postgres-runner.md#exercise-the-private-database) creates a private cluster. It accepts no production database or input store.

The [comparison](../../tests/postgres/comparison.blood) passes equivalent authenticated principals, effective times and inputs to both paths. It checks replies, rejection status, journal positions, retries and [restored data](../verification/record-order.md). It starts at the command transaction. HTTP parsing, login and rendering retain their own tests.

```text
GetAlarm · ListAlarms · AcknowledgeAlarm
       ├─ local transaction ────── encrypted partition, journal segments and receipts
       └─ record transaction ───── tenant checkpoint, selected rows and effects

Compare replies and read back committed records from both stores.
```

## Place the transaction boundary

1. Resolve the tenant from the principal and command. The [adapter](../../adapters/database/postgres/transactions.blood) starts a serializable transaction and selects the tenant and directory scopes for its lifetime. A provider operator needs a current assignment before the adapter reads the company.
2. Lock the company's checkpoint for a write. Read the clock again after any wait. Check current authority, ticket requirements, consistency and retry identity before returning a stored reply. Never carry a previously authorized plan into a new transaction.
3. Use the [alarm selector](../verification/alarm-index.md) to identify the collection. Fetch only the requested ordinal range or the addressed row. Acknowledgement leaves alarm state, resource and work links intact. Changing any of those fields requires updating the index in the same transaction.
4. Keep the alarm revision, delivery records, journal and any reply in one commit. Advance the storage generation even when a command only saves a reply. A journal sequence alone cannot identify that change.
5. Return a result only after a confirmed commit. A failed statement closes the transaction to further work. If the commit outcome is uncertain, reconnect and reconcile using the original request and key. Never assume that a disconnected server rolled back.

The company checkpoint preserves journal order. It also serializes writers for a hot company. [Two-session checks](../verification/progress.md) distinguish that contention from an unrelated company's lock. They cannot establish throughput or fairness.

The same [transaction boundary](../verification/record-commands.md) serves ticket, asset and topology detail reads. A [bounded selection](../verification/record-detail-index.md) preserves source order for display keys, grants and facts. Candidate rows alone cannot establish visibility or current state. The application and domain handlers make those decisions. An oversized bucket stops the transfer before commit, since dropping a late grant or retirement could change the answer.

Published alarm, work and inventory details use the same [typed selector](../../application/details.blood) and list authority as the local path. Resolve the requested item in the selected company, then project one visible record. This comparison starts after transport parsing and leaves the public listener on v25.

The [note transaction](../verification/record-note.md) resolves one visible ticket, applies the audience policy and looks up just the distinct candidate email hashes. The saved result, note, [timeline memberships](../verification/record-timeline.md) and journal position commit together. Each reader sees pages in reverse posting order, even when timestamps tie. Recheck access to the original ticket on a retry. The [recovery exercise](../verification/record-note-recovery.md) reads the same note after restart and logical restore.

A [ticket file](../verification/record-files.md) uses one declaration and one encrypted body. Publish both in the same transaction as the two journal entries and any receipt. A retry checks the saved declaration and current ticket access. A download also checks the signed grant before loading bytes. This trial covers atomic uploads. The workspace and all staged uploads still use v25.

For [site inventory](../verification/record-asset-page.md), keep separate counts and asset ID order for staff and site viewers. A site viewer needs a current grant before seeing even an empty page. The supported writes never move an asset. A future movement must update both selections and counts in the same transaction.

Each imported assertion belongs to one selection. Check its position against the source journal so that an incomplete history fails admission. An [observation batch](../verification/record-assertion-writes.md) can append facts to an existing subject. Keep [separate counts](../verification/record-fact-counts.md) for node observations and outgoing relationships. Require the old revision and advance each affected count once in the batch transaction. Each selection holds at most 500 facts. Only assertion and timeline counts can change after import. This lets [history reads](../verification/record-assertion-history.md) include relationship changes without reducing space for nodes or loading edges for `GetNode`. The [staged comparison](../verification/record-assertion-ingest.md) exercises this write with no subscribers for topology events. A source with such subscribers still fails admission.

The logical schema `record-qualification/12` keeps three authenticated timeline counts per ticket and adds six [company list counts](../verification/record-company-lists.md) per owner. Store an explicit zero even when an owner has no rows. This distinguishes an empty collection from an incomplete import. The version enters both the opaque record addresses and the [transfer completion evidence](../verification/record-completion.md).

Without a completion check, a command could read an alarm from one company once its records and the provider directory were present, even if other owners were missing. The record adapter authenticates the completion row before selecting a company or replaying a saved reply. If the row is missing or invalid, even an otherwise valid command for an imported company returns 409. This check does not scan every owner. After a restore, [reconcile the full inventory separately](#stage-a-synthetic-copy).

The [worker comparison](../verification/record-deliveries.md) accepts up to 128 active TMF621 ticket and TMF642 alarm hubs per company in total. `ClaimDelivery` checks pinned destinations against the full list, including hubs with no jobs. `CompleteDelivery` checks the worker and lease. Keep up to 16 pending or sending jobs in source order in the encrypted checkpoint. Refuse a seventeenth job before commit. Preserve the original event payloads. Only an alarm hub requires the tighter [alarm byte limits](../verification/record-capacity.md#which-fixtures-qualify), even when the queue is empty.

A claim has no saved reply. A worker must never send on an unconfirmed claim. The alarm fixture [commits the first claim](../verification/record-lease-recovery.md) and checks the lease after restart. The mixed fixture rolls back the entire PostgreSQL trial. Neither contacts a receiver.

## Protect records

Use four logical tables in the [qualification schema](../../adapters/database/postgres/schema.sql). Keep `work.source_snapshot` and `work.transfer_progress` as standalone tables. Partition `work.records` and `work.members` by hash of the existing opaque tenant identifier, with 16 leaves each. This lets transactions for different companies use separate indexes when their hashes route to different leaves. Companies can share a leaf. Inspect the [actual query plans](../verification/record-plan.md) and measure contention separately.

The application role has no database ownership, schema creation rights or direct leaf grants. Row policies on the two parents restrict queries to the transaction's selected scopes. Keep row security enabled on every leaf without leaf policies. The adapter supplies the scopes, so the policies cannot authenticate an end user or protect against an untrusted application role with arbitrary SQL access.

Keep the physical layout fixed throughout a trial. A detached partition could hide records from a parent scan. Before accepting counts, require `attached` and `isolated` to be true and `record_format` to match `record-qualification/12` from [`work.record_layout`](../verification/postgres-runner.md#check-the-record-layout). Count each of the four logical tables once. For a logical restore, load partitioned rows through their parents. For a [physical standby](../verification/record-standby.md), verify the copied layout on the candidate before trusting its inventory.

[Authenticated envelopes](../verification/records.md) bind content to a tenant, schema, family, record key and revision. The adapter derives opaque addresses and verifies a keyed binding for each selection member. A database operator can still observe collection names, equality of repeated identifiers, counts, positions, revisions, encoded lengths and access patterns. For a timeline entry, the number of memberships also reveals the visibility class. Keep credentials, private values and query parameters out of logs. An independent trusted checkpoint is necessary to detect rollback of an entire valid snapshot.

Use the [local libpq client](../verification/postgres.md) on a trusted Linux host. It checks server identity on a private Unix socket, peer authentication, database, effective role, versions and transaction status. The [pinned Blood PostgreSQL package](https://github.com/anomalyco/blood/tree/f3fc22cb0beab5bef698feaf274a7d472deb61af/pkg/pg) has a wider SQL interface. This comparison uses libpq to enforce the server account during connection setup and to distinguish native command status from a lost commit. The server and client must use matching supported major versions. Remote connections remain closed under the [transport policy](../../SECURITY.md).

## Stage a synthetic copy

Start each new trial with a [fresh inactive target](../verification/stage-lab.md). Earlier layouts, including partitioned version 11, cannot represent the additional memberships or prove that the counts are complete. Preserve earlier fixtures and the original v25 store. Resume an interrupted transfer only on the same target with the matching tools and format. Never reset the target.

The [staging command](../verification/stage-cli.md) verifies a frozen synthetic copy against a separately supplied trusted checkpoint before importing it into the empty lab database. All owners, including companies known only to the directory, must pass readback in the same transaction. After a lost response, repeat the transfer with the same inputs. A saved header alone cannot confirm that the target still matches the source.

Use [one commit per scope](../verification/stage-stream.md) when the trial needs resumable progress. First verify the full inventory and run a rollback-only pass across every scope. A late unsupported company must fail before the first durable write. Compare the last externally retained receipt with the stored positions. A difference of one can be a lost reply. Require fresh readback before reporting or advancing it. Keep ordinary commands closed until the completion record commits with the final owner. The stream costs extra reads and connections, and requires a writer fence across transactions.

The [comparison budget](../verification/verify-stage-protocol.md) allows 65,535 scopes plus one completion record. This bounds the fingerprint input at 8 MiB. Include companies that exist only in the directory when planning a trial.

Keep the application role subject to row security. It can verify every expected owner but cannot establish the absence of an unrelated tenant. An atomic retry can install an empty target. For a restore, [compare the existing target read-only](../verification/verify-stage.md) and require the same transfer fingerprint and scope count as before the backup. The [database owner checks both values](../verification/stage-owner.md) while both stores remain offline to writers. This catches an unrelated transfer of the same size without granting the application a way to enumerate all tenants.

After verifying the owner inventory, withdraw mutation grants. Check the application role's effective table and column privileges on all four logical tables. Keep read access to the tables and the layout view. Then [prepare a receipt for one alarm](../verification/checked-alarm-cli.md). A fresh read checks the frozen transfer, current authority and selected records without opening v25. Keep the target inactive. The receipt covers one request and its original checkpoints. Another writer or an uncertain outcome requires a new reconciliation.

## Conditions for cutover

A whole-partition transaction is straightforward to restore and audit, but opening one alarm can require decoding unrelated records. The record path trades that work for more index entries, separate lookups and another database process. Measure the cost of both paths with the same data, authorization, durability and retry mix.

Keep the original installation intact until all of the following hold.

- Every supported command, receipt, relationship, audit anchor, private profile, financial balance and pending job has an equivalent tested path. The current comparison covers only its declared fixture.
- Ingress and all writers can be fenced. Operators can [pin the final source](../verification/source.md), account for in-flight actions and verify the target independently. A missing owner, extra record, different revision or unreconciled reply blocks activation.
- A clean restore, interrupted transfer, failed activation and rollback have been rehearsed. Once the new store accepts writes, switching back requires reconciling them first. Never restart an old copy as a second writer.
- Measured workloads, including hot tenants and quiet tenants, meet agreed correctness, latency, recovery and operating cost requirements on every proposed host. Key custody and remote authentication meet the security policy for each deployment.
