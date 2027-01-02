# What to keep when changing hosts

Use synthetic data and a [private local store](private-install.md) to rehearse a move. Keep processes that open the local database, including `worker`, on its host. [Zone workers](edge.md) and remote `request` clients use the gateway without database credentials. If a host fails after a worker sends a request, OpenMSP can tell what it recorded; only the receiver knows whether it acted.

Before moving a workspace, [stop writers and record a trusted checkpoint](store-recovery.md#record-a-checkpoint). Keep the original copy, its [matching build](store-formats.md#check-an-existing-installation) and independently pinned snapshot ID under the local database owner's control. Keep access to receiver records to reconcile outstanding work.

## Restore the records and recover access

| What you need | Where it lives | How to check it |
| --- | --- | --- |
| Company data, provider directory, journals and retry receipts | One [SQLite store](architecture.md#which-records-move-together) on a private local volume selected by `OPENMSP_DB`. Shared operations can update more than one partition. | Restore the whole snapshot. Compare its [snapshot ID](store-recovery.md) with the one you kept independently. A pathname fingerprint cannot identify the contents. |
| Key for stored data | Supply the same key separately to each local database process through [one configured source](runtime.md#select-the-store-key). | Use [the existing store settings](runtime.md#select-a-database). Stop if the key or format is wrong. Generating a new key cannot recover the data. |
| Attachments | The [file metadata and bytes](attachments.md#send-a-file) live in the tenant partition. There is no external bucket to copy. | Open a work item with the intended identity. Obtain a fresh download link and check the expected audience and content. |
| Pending jobs, leases and delivery outcomes | The store holds the work, including pending deliveries. A [worker profile](worker.md#try-a-single-cycle) supplies the company, worker identity and connection settings. | Keep workers stopped until you have [checked for work after the backup](store-recovery.md#preserve-work-since-the-backup) and compared outstanding requests with the receivers. |
| Monitor history | [Collectors](monitoring.md) send readings. The store holds [retained measurements](telemetry.md#how-history-is-stored) for each monitor revision. | Check the monitor revision and the latest observation time. A recent scrape of process counters cannot restore a missing sample. |

## Reconnect only the services you use

- **Access.** Restore `OPENMSP_KEYS` [principal bindings](runtime.md#bind-an-identity) and [gateway and client profiles](transport.md#start-the-gateway) (`gateway.json`, `client.json`) with certificates separately. Restart the relevant process after changing its settings. Check one permitted company and one expected denial. [SCIM provisioning](protocols.md#provision-people-and-groups) changes directory records; update login keys separately when access changes. Browser sessions end when the process stops.
- **Deliveries.** Keep the [worker](worker.md#approve-a-destination) and [zone-worker](edge.md#deploy-one-zone) profiles (`worker.json`, `edge.json`), their certificates and injected `OPENMSP_WORKER_KEY_*` credentials outside the store; recreate or restore them separately. Match each approved destination to the company and receiver before resuming a worker. Inspect [cycle counters](worker.md#read-cycle-counters) even after a successful exit; a claim spends an attempt. After a lease expires, check retries, dead letters and cancellations. Even an active route can cancel a service notice if the next lease would reach its age limit. Check [event subscriptions](integrations.md#subscribe-to-events) and [failed service notices](notice-delivery.md#resolve-a-failed-delivery) separately. A saved reply proves neither receipt nor processing.
- **Monitoring.** Keep the [metrics profile](operations-metrics.md#serve-a-private-endpoint) (`metrics.json`) with `OPENMSP_METRICS_TOKEN`, and the [runtime metrics profile](runtime-metrics.md#connect-a-collector) (`runtime.json`, selected by `OPENMSP_RUNTIME_PROFILE`) with `OPENMSP_RUNTIME_TOKEN`, plus their certificates outside the store; recreate or restore them separately. [Company gauges](operations-metrics.md) report one company's current service state. [HTTP counters](runtime-metrics.md) cover one running process across companies and restart with it. Preserve old scrapes at the collector if you need continuity. Check that the collector can read the intended endpoint after the move.

## Refresh derived views

OpenMSP maintains [secondary indexes](architecture.md#read-a-collection) in the store as records change. [Store verification](../application/store_audit.blood) compares them with a fresh reconstruction; if they disagree, stop and investigate the copy. Do not delete index data to force a rebuild.

[Knowledge search](knowledge.md#tune-the-ranking) ranks visible articles for a nonempty query; an empty query returns recent articles. Check both with the caller's current access. There is no separate search cluster or shared cache to restore.

For clients that [resume a tenant cache](sync.md), keep rows and cursors together in memory for one principal and company. Discard the cached view on loss of access. For a reset, obtain a fresh authorized snapshot. Preserve [retry receipts](architecture.md#retry-receipts) with the database even if you discard all client caches.

## Decide when to reopen

1. Check the target host clock and [verify the runtime](deployment/verify-runtime.md). That rehearsal uses a disposable store and `Europe/Oslo`. Supply the system time zone files on Linux and macOS, or `resources/zoneinfo.zip` on Windows.
2. With writers still stopped, as the local database owner, select the restored path and matching key in the verification shell. [Check readiness](runtime.md#check-readiness) and [verify the snapshot](store-recovery.md#interpret-the-result) against its trusted ID. If two copies accepted writes, account for both histories before selecting one.
3. As authorized staff, run [ListBusinessCalendars](reference/coverage.md#listbusinesscalendars) for each affected active company before reopening writes. This tenant command loads the [time zones](../adapters/clock/inputs.blood) used by its current calendars and schedules, including zones the Oslo check never loaded. Peer calendar and agreement zones load only for Swarm transactions; a detail lookup returns before that load and cannot replace this check.
4. Keep the old copy offline. [Set the selected path](store-recovery.md#before-resuming-work) for every local database process and confirm the snapshot ID before the first write. Reconnect remote clients through the gateway. Resume reconciled work and check the first cycle and the receiver's record.

The [runtime settings](runtime.md#settings) select a local store. There is no setting for a managed database, object bucket, remote signing service or queue broker. A custodian may supply the inline key or materialize a private file on Linux. In both cases the local process receives the key. Keep the original key recoverable outside the data backup.
