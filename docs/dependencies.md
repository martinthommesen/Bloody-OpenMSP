# What to keep when changing hosts

Use synthetic data and a [private local store](private-install.md) to rehearse a move. Run the application and its workers on the same database host. If a host fails after a worker sends a request, the database can tell you what OpenMSP recorded. Only the receiving system may know whether it acted.

Before moving a workspace, [stop writers and record a trusted checkpoint](store-recovery.md#record-a-checkpoint). Keep the original copy and its [matching build](store-formats.md#check-an-existing-installation). Arrange access to the delivery records at each external destination so you can reconcile outstanding work.

## Restore the records and recover access

| What you need | Where it lives | How to check it |
| --- | --- | --- |
| Company data, provider directory, journals and retry receipts | One [SQLite store](architecture.md#which-records-move-together) on a private local volume selected by `OPENMSP_DB`. Shared operations can update more than one partition. | Restore the whole snapshot. Compare its [snapshot ID](store-recovery.md) with the one you kept independently. A pathname fingerprint cannot identify the contents. |
| Key for stored data | Supply the matching `OPENMSP_SECRET` separately to each local database process. | Use [the existing store settings](runtime.md#select-a-database). Stop if the key or format is wrong. Generating a new key cannot recover the data. |
| Attachments | The [file metadata and bytes](attachments.md#send-a-file) live in the tenant partition. There is no external bucket to copy. | Open a work item with the intended identity. Obtain a fresh download link and check the expected audience and content. |
| Pending jobs, leases and delivery outcomes | The store holds the work, including pending deliveries. A [worker profile](worker.md#try-a-single-cycle) supplies the company, worker identity and connection settings. | Keep workers stopped until you have [checked for work after the backup](store-recovery.md#preserve-work-since-the-backup) and compared outstanding requests with the receivers. |
| Monitor history | [Collectors](monitoring.md) send readings. The store holds [retained measurements](telemetry.md#how-history-is-stored) for each monitor revision. | Check the monitor revision and the latest observation time. A recent scrape of process counters cannot restore a missing sample. |

## Reconnect only the services you use

- **Access.** Restore the [principal bindings](runtime.md#bind-an-identity) and the [gateway profiles and certificates](transport.md) separately. Restart the relevant process after changing its settings. Check one permitted company and one expected denial. [SCIM provisioning](protocols.md#provision-people-and-groups) changes directory records. Manage login keys separately when granting or withdrawing access. Browser sessions end when the process stops.
- **Deliveries.** Match each approved destination to the company and the receiver before resuming a worker. Inspect the [cycle counters](worker.md#read-cycle-counters) even after a successful exit. A delivery claim spends an attempt. If its lease expires while the route stays active, another eligible claim must retry the delivery or mark it exhausted. Check [event subscriptions](integrations.md#subscribe-to-events) and [failed service notices](notice-delivery.md#resolve-a-failed-delivery) separately. A saved command reply proves neither receipt nor processing by the destination.
- **Monitoring.** [Company gauges](operations-metrics.md) report one company's current service state. [HTTP counters](runtime-metrics.md) cover one running process across companies and restart with it. Preserve old scrapes at the collector if you need continuity. Check that the collector can read the intended endpoint after the move.

## Refresh derived views

OpenMSP maintains [secondary indexes](architecture.md#read-a-collection) in the store as records change. [Store verification](../application/store_audit.blood) compares them with a fresh reconstruction. If they disagree, stop and investigate the copy. Do not delete index data to force a rebuild.

[Knowledge search](knowledge.md#tune-the-ranking) scores visible articles on each request. Test it with the caller's current access. There is no separate search cluster or shared cache to restore.

For clients that [resume a tenant cache](sync.md), keep rows and cursors together for one principal and company. Discard the cached view on loss of access. If a cursor requires a reset, obtain a fresh authorized snapshot. Preserve [retry receipts](architecture.md#retry-receipts) with the database even if you discard all client caches.

## Decide when to reopen

1. [Check readiness](runtime.md#check-readiness) with the service's actual settings. An HTTP process can answer a liveness probe even when it cannot read the directory.
2. [Verify the restored store](store-recovery.md#before-resuming-work) and resolve outstanding discrepancies. If two copies accepted writes, account for both histories before selecting one.
3. Keep the old copy offline. Point every process at the selected store and confirm an authorized read. Resume reconciled work and check the first cycle and the receiver's record.

The [runtime settings](runtime.md#settings) select a local store. There is no setting for a managed database, object bucket, remote signing service or queue broker. If a secret manager supplies `OPENMSP_SECRET`, the local process still receives the key.
