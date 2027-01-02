# What survived the interruption?

**No cluster is qualified.** The [disconnected Job](../deployment/kubernetes.md) runs `verify-runtime` on disposable data. Even a successful Pod would not open the configured database, accept an operator edit or process a task. There is no supported multi-host application store. Never mount [v25](../store-formats.md) on a shared network filesystem or turn the Job into a Deployment.

This is the qualification plan and results register for [#653](https://github.com/martinthommesen/Bloody-OpenMSP/issues/653). It separates the offline and disconnected Job checks from service failover. Every on-premises, EKS, AKS and GKE target remains **unqualified**: no authorized cluster, cloud account, management path, funding or real-cluster run was used. The local development lab below is labeled separately and cannot qualify a cluster.

## Published manifests and boundaries

| Layer | Published inputs | What it can establish | Current qualification |
| --- | --- | --- | --- |
| Offline image and Job bundle | [Namespace](../../deploy/kubernetes/namespace.json), [network policy](../../deploy/kubernetes/network-policy.json), [resource quota](../../deploy/kubernetes/resource-quota.json), [service account](../../deploy/kubernetes/service-account.json), [Job review copy](../../deploy/kubernetes/job.json.in), [renderer](../../.agents/skills/guide-setup/kubernetes.blood) and [input check](../../.agents/skills/guide-setup/check_job.blood) | Digest selection, fixed configuration, restricted manifest shape and offline refusal | Offline and model checks only; no API server or admission |
| Disconnected Job | Rendered five-file bundle and [admission and observation procedure](../deployment/kubernetes.md#admit-and-observe-the-job) | One `verify-runtime` Pod on a disposable store after a real cluster run | **Unqualified** — not run on any target |
| Service failover | No Deployment, StatefulSet, Service, Secret, PVC, Ingress or database failover manifests are published | Redundant applications, independent workers, database loss, upgrade and restore | **Unqualified** — blocked by prerequisites and absent real-cluster runs |

Do not derive service manifests from this Job or start replicas with its bundle. A supported multi-host application store, independent worker path, database fencing and restore, and [two-instance recovery](https://github.com/martinthommesen/Bloody-OpenMSP/issues/551) must exist and be tested on the exact build first. Keep the experimental [local record runner](record-linux.md) out of service selection. Publish service manifests only with their tested build and after the [security policy](../../SECURITY.md) requirements are met; until then, the absence of published service manifests is intentional.

## Target register

One row per target, 2 January 2027. No authorized cluster, management path, cloud account or funding was used. No Kubernetes server version, workload measurement or cloud cost was observed. `kubectl` client 1.37.1 on the build machine is **not** a server test. Every row is **unqualified**.

| Target | Versions and environment exercised | Disconnected Job | Application, worker and database loss | Required target checks before scheduling |
| --- | --- | --- | --- | --- |
| On premises | None; no server, node, CRI, CNI, admission or dependency version observed | **Unqualified** — not run | **Unqualified** — not run | Reserved Linux nodes, offline CRI, restricted admission, policy and node isolation |
| AWS EKS | None; no control plane, node, add-on, policy or dependency version observed | **Unqualified** — not run | **Unqualified** — not run | EC2 pool with policy enforcement from startup and independent metadata isolation; no Fargate |
| Azure AKS | None; no control plane, node, add-on, policy or dependency version observed | **Unqualified** — not run | **Unqualified** — not run | Linux pool with verified policy and metadata isolation; no identity injection |
| Google GKE | None; no control plane, node, add-on, policy or dependency version observed | **Unqualified** — not run | **Unqualified** — not run | Standard nodes with offline preload, policy enforcement and metadata blocked; no Autopilot |

For a new run, record authorization, approved access, funding or budget and stop conditions first. Record region or site, zones, control plane and node versions, node OS and kernel, CPU features including x86-64-v3, CRI and sandbox, admission versions and exemptions, CNI and isolation tests, dependency operators and versions, storage, replication and failure domains. [Security policy](../../SECURITY.md) applies to every hop including administration, logs and transfers. Conventional TLS or an unverified managed endpoint is not sufficient. Require protected key custody, authenticated post-quantum transport without fallback and the required content encryption. Stop if any path is unavailable.

### Dependency models

Evaluate **customer-managed and cloud-managed** dependencies separately under the same security requirements. No dependency model was exercised here.

| Dependency | Customer-managed | Cloud-managed | Required validation |
| --- | --- | --- | --- |
| Database and application store | **Unqualified** | **Unqualified** | Supported multi-host store; interrupt primary access independently; fence the old primary before promotion; verify writable endpoint, committed revisions, claims and receipts. |
| Backups and restore | **Unqualified** | **Unqualified** | Verify a closed backup and checkpoint; restore into a clean isolated target; keep the matching key and compatible build; compare later accepted work. |
| Secrets, key custody and rotation | **Unqualified** | **Unqualified** | Independently rotate client, worker and database credentials and require old identities to fail; rotate the store key and prove old-backup readability only under authorized custody. |
| Management, logging and transfer paths | **Unqualified** | **Unqualified** | Approved access and post-quantum authenticated transport without fallback on every hop; no conventional TLS or unverified managed endpoint. |
| Worker destinations and independent ledger | **Unqualified** | **Unqualified** | Authenticated transport; independent ledger outside the failure domain; hold uncertain effects for reconciliation before any repeat. |

## Qualification checks and current status

One row per required outcome. Offline and local evidence is repository preparation only; a real isolated Kubernetes run must record the target, exact build and observed result separately. No real-cluster cell has run.

| Required outcome | Offline or local evidence | Real isolated Kubernetes | What a passing run must show |
| --- | --- | --- | --- |
| Release Job, immutable artifacts and configuration | [Offline bundle check](../deployment/kubernetes.md#verify-the-layout-offline), renderer and model tests, and local container check in [What ran locally](#what-ran-locally) | **Unqualified** — not run | Approved platform manifest digest, unchanged five-file bundle, server validation, unmutated admitted Job, original Job and Pod UIDs and timings, one container run, exact `{"ready":true}` log and independent launch history. |
| Restricted permissions, resource quotas and admission | Restricted namespace, service account, deny-all policy and quota manifests; offline model and input checks | **Unqualified** — not run | Restricted admission with no exemptions, no token or cloud identity, UID and GID `10001:10001`, read-only root, dropped capabilities, all 11 quota keys reconciled with explicit zero usage, quota refusal and no extra containers or mounts. |
| Tenant and network boundaries | Deny-all policy manifest; local loopback tenant denial (403) and unchanged-data check | **Unqualified** — not run | Policy enforced from startup, metadata and node services isolated, cross-tenant denial without changed data, no mesh or identity injection and independent node or sandbox isolation. |
| Secrets and key rotation | Local bearer replacement on restart (old bearer 401); generated test credentials only | **Unqualified** — not run | Independent client, worker and database credential rotation with old identities failing; store key rotation with old-backup readability under authorized custody; no keys or lease material in logs. |
| Readiness, scaling and graceful shutdown | Local `/livez` 200 and `/readyz` 200 → 503 → 200; [local Linux listener drain](../runtime.md#stop-a-private-linux-listener) | **Unqualified** — not run | Readiness removed before shutdown, each tier scaled separately, busy instance drained with in-flight results and expired claims checked; no premature worker takeover. |
| One-application loss (#551) | [Single-server process exercise](private-install.md#measure-the-optional-process-exercise) and local loopback file unavailability | **Unqualified** — not run | Interrupt before commit and separately after commit before reply; fence the old writer; the same key retried through the survivor yields one transition, the original revision and delivery IDs, not a second edit. |
| Worker loss (#551) | Local worker cycles and order receipts in the [installed trial](../deployment/installed-trial.md#replace-local-order-workers); [offline ledger reconciliation](recovery-direction.md) | **Unqualified** — not run | Stop before dispatch and after destination acceptance; no premature takeover; reclaim only after expiry; reject late results unchanged; hold possible sends until reconciled even after restart. |
| Independent database outage and failover | Local [PostgreSQL promotion drill](postgres-profiles.md#rehearse-database-failover) on disposable databases | **Unqualified** — not run | Interrupt primary access independently of application and worker processes; failed readiness and no dispatch on uncertain grants; fence the old primary before promotion; verify revisions, claims and receipts before releasing clients. |
| Dependency recovery | Local file unavailability and return, and dependency checks | **Unqualified** — not run | Lose and return each dependency separately; no dispatch on uncertain grants; hold uncertain effects and verify recovery before reopening traffic. |
| Drained upgrade and failed upgrade | [Interrupted upgrade](interrupted-upgrade.md) and installed rehearsal on local files | **Unqualified** — not run | Stop new writes and claims, drain in-flight work, check a successful upgrade and a failed-upgrade refusal separately; return only with a compatible verified copy, key and all later work reconciled. |
| Backup restoration into a clean environment | Local closed-backup restore, checkpoint verification and old-bearer refusal | **Unqualified** — not run | Verify backup and checkpoint, restore into a clean isolated target, compare committed edit, receipt and destination IDs; never initialize over a missing store. |
| Measurements, cost and operator effort | Local lab timings only (see below); no cluster cost or hands-on measurement | **Unqualified** — not measured | Record failed and missing probes, interruption and recovery time, lost, duplicate, divergent and unresolved effects, resource hours, storage, transfer, actual spend, operator minutes, cleanup and untested limits. |

## What ran locally

This is a development lab, not a supported release. Evidence below is specific to the [installed candidate](https://github.com/martinthommesen/Bloody-OpenMSP/commit/d5a8619c96089906b048b831e0f37b40a8d8c4ef) and the offline checker from that trial. Rebuild and restage on a different revision. Ubuntu 24.04.5 Linux x86-64, kernel 6.1.158+, Blood 0.0.23 optimized, unprivileged Ubuntu 26.04 userland in disconnected containers, Docker 29.10.2. All data synthetic. No Kubernetes API, admission, Pod or provider test.

| Object | SHA-256 |
| --- | --- |
| Executable | `07aeae1718ea8b09dba3582d384af2168cad74fc4c6a67743112810b45b4b1bd` |
| Seven-file `SHA256SUMS` | `ce9416afc269566253ddd126faf1c201557cd488ace832d5ba4107027a21d483` |
| Docker image ID (OCI index) | `9d96c504286af12fa65fe0b53443be30d149b317fd757bce5d559e1c2ff61a4f` |
| Selected Linux amd64 manifest | `9869141373051c34417bd4116bbeb479cf7c9df9acb327e3f021021f2f98b886` |
| Image configuration | `327980ba9005a322c0ec07248f667560b2e1ae32e927ac60b2e72647559cabe2` |

1. **Installed files.** The [installed exercise](https://github.com/martinthommesen/Bloody-OpenMSP/blob/d5a8619c96089906b048b831e0f37b40a8d8c4ef/tests/installed_linux.sh) verified the executable and all six companions, refused 13 damaged copies with unchanged store, advanced a local order once and restored `ORD-1` revision 2. Elapsed 2.540 s including container startup. The first installation attempt on a non-executable destination stopped at the staging smoke check. The successful run used a fresh private executable installation directory, separate from non-executable runtime scratch.
2. **Disconnected containers.** The [image runner](https://github.com/martinthommesen/Bloody-OpenMSP/blob/d5a8619c96089906b048b831e0f37b40a8d8c4ef/docs/deployment/oci.md) passed limit readback, default `verify-runtime`, extra-argument refusal and `verify-release --expect`. One CPU, 512 MiB, 128 tasks, 64 MiB scratch, UID:GID 10001:10001, no network or capabilities, read-only root. Build with preloaded inputs 3.262 s; runner including compilation 3.651 s. Separately, masking zoneinfo gave 409 and no success line; a fresh intact container returned exactly `{"ready":true}` and LF. This is not a scheduled Job.
3. **Offline transfer.** The [input check](../../.agents/skills/guide-setup/check_job.blood) matched the saved index, selected child, configuration, five layer references and five JSON files in 0.099 s. Substituting the index or configuration for the child, mismatching the rendered image, changing each resource, adding a file and corrupting copies of the configuration, first or last layer all stopped with exit 1 and empty stdout. File hashes before and after each refusal agreed. Intact inputs passed again in 0.087 s. No server validation or quota enforcement inferred.
4. **Local service, separate from the Job.** Use the same verified image, a private loopback listener, one disposable local store, generated test credentials and a separate synthetic ledger. Create Acme and West, create `INC-1` in Acme, register a TMF621 test subscription **after** creation, then resolve the ticket at expected version 1 with a fixed idempotency key. Claim its sole [delivery](../reference/delivery.md#claimdelivery) once without sending. Record ID and payload hash separately; check tenant, ticket ID and revision in the event. Save a closed standalone backup and independent checkpoint. Confirm Acme's operator can read the exact ticket and cannot select West (403).

   With writers stopped and no open database handles, set aside only the lab copy. `/livez` stayed 200 while `/readyz` changed 200 → 503 → 200 after return. From before removal through the first matching authenticated read: **0.045 s**. Stop the listener, try a mismatched release pin (409, no output on stdout), restore the backup in a fresh directory, verify the checkpoint with the original store key, restart with a new application bearer and require the old bearer to fail (401). Through the next matching read: **0.101 s** from the previous read. This tests a rejected candidate before cutover and bearer replacement on restart, not a drained rollout, in-flight shutdown or encryption-key rotation.

   Total wall time from removal through final verification **0.329 s**. Ticket `aee7f106-5859-833e-ab60-2493bc2e0433`, revision 2, identical keyed replay, one receipt. Delivery `e5af93cf-50b8-8161-a8e5-adceee6aa111` remained `sending`, one attempt, no peer contact. No missing committed edit, no automatic replay. The checkpoint was `b0b1b21a7bb2330ff4363845aa6ff574520f5eb47a933ef5a78e43a540b7c7b1`; original, backup and restored database SHA-256 `b6ad462646108afff41cc81a804d33c29a93cfc3ddee4cb696c4aeb3d61f5bfa`. This is **file unavailability**, not primary loss. The ledger tracked the claim only. For acceptance with a lost acknowledgement, the separate native [reconciliation drill](recovery-direction.md) selected the later original with one accepted, one pending and one unknown in 14.185 ms; without ledger evidence it held all three in 7.466 ms. These are decision times, not settlement times.

5. **Offline Job observation.** The [Job and Pod observation procedure](../deployment/kubernetes.md#admit-and-observe-the-job) was exercised only with a local `kubectl` stub, `jq` 1.7, GNU `cmp` and synthetic JSON. It rejected changed Job and Pod UIDs, owner, restart count, settings, exit and log bytes. This is an offline fixture, not API, admission, kubelet, runtime or deletion evidence.

These were unattended runs. No paid resources, independent operator, measured hands-on effort or availability guarantee. Times exclude acquisition, provisioning, independent review, key custody and human reconciliation.

Related local exercises are separate from cluster qualification:

| Evidence | Scope | Limit for this issue |
| --- | --- | --- |
| [Installed release lab](../deployment/qualification.md) and [repeat](../deployment/installed-trial.md) | Staging, offline image, local service and worker cycles | No Kubernetes API or Pod, single host, no failover |
| [Interrupted upgrade](interrupted-upgrade.md) | Partial copy refusal and accepted edit return | Stopped writers, local files, no cluster or database failover |
| [Single-server process exercise](private-install.md#three-installed-runs-with-process-loss) | Local process loss, store path outage and worker restart | Shared host and filesystem; no external effect or primary database loss |
| [PostgreSQL failover drill](postgres-profiles.md#rehearse-database-failover) | Local primary stop and standby promotion | Disposable local PostgreSQL; not the application service or Kubernetes |
| [Recovery direction](recovery-direction.md) | Reconcile uncertain deliveries with an independent ledger | Offline synthetic drill; no cluster worker loss |
| [Job and Pod observation](../deployment/kubernetes.md#admit-and-observe-the-job) | Stub fixture for identity, timings and log bytes | No API server, admission, kubelet or deletion |

These are prerequisites or controls, not evidence for a cluster row. Keep every target unqualified until an authorized real-cluster run records the exact build, version matrix, observations and measurements.

## Service trial and return to service

Do **not** schedule service replicas with this bundle. First require a supported release, a multi-host application and independent worker path, tested database fencing and restore, and [two-instance recovery](https://github.com/martinthommesen/Bloody-OpenMSP/issues/551) on that exact build. The experimental [local record runner](record-linux.md) is not a service selector. The [installed check](https://github.com/martinthommesen/Bloody-OpenMSP/issues/652) and actual Job observation are separate prerequisites, not evidence for the following trials.

1. Use two isolated tenants, authenticated probes through the real client route and independent workers. Verify denial across tenants without changed data. Check effective roles, network isolation from startup, resource pressure and quota refusal. Independently rotate client, worker and database credentials; require the old identities to fail. Verify store key rotation and old-backup readability under authorized key custody. Scale each tier separately and drain at least one busy instance; check readiness removal before shutdown, in-flight results and expired claims.
2. Start each row below with new synthetic data. Save the release and image identities, exact tenant, ticket UUID, revision, keyed edit and receipt, checkpoint, claimed task ID, attempt and payload hash. Preserve an independent destination ledger outside the failure domain. Do not record keys, lease material or payloads. Keep one unrelated tenant active as a control. Record the last matching probe and the fault time on the same monotonic clock.

### Failure exercises

| Exercise | Fault and procedure | Reconcile and accept only when |
| --- | --- | --- |
| Lose one application before commit | Stop one application instance before commit while the survivor and database remain available; probe through the real client route. | The old writer is fenced; the edit rolled back; a retry with the same key produces one transition, the original revision and delivery IDs, not a second edit. |
| Lose one application after commit before reply | Stop the instance after the durable commit but before the reply; reconnect through the survivor with the same key. | The durable receipt is found through the survivor; one transition and one receipt exist; delivery IDs and revision match; no replay duplicates work. |
| Lose one worker before dispatch | Stop the worker after claiming work but before any destination send; let the lease expire. | No premature takeover before expiry; eligible unsent work is reclaimed once after expiry; a late worker result is rejected unchanged if it returns. |
| Lose one worker after destination acceptance | Stop the worker after the destination accepted but before recording the result; preserve the destination ledger. | A missing reply is treated as unknown; the uncertain send is held for reconciliation even after restart; the ledger matches one acceptance and no repeat send occurs. |
| Independent database outage or failover | Interrupt primary database access independently of application and worker processes; fence the old primary and promote the replacement. | Failed readiness and no dispatch occur on uncertain grants; the old primary is fenced before promotion; the writable endpoint, committed revisions, claims and receipts match the pre-fault record. |
| Dependency loss and recovery | Lose and restore each dependency separately: database endpoint, key service, policy or network path, and worker destination. | No dispatch occurs on uncertain grants; the affected route pauses; recovery is verified before traffic resumes; uncertain effects remain held until reconciled. |
| Drained upgrade | Stop new writes and claims; drain at least one busy instance; upgrade through the tested path. | Readiness removal precedes shutdown; in-flight results complete; claims expire or transfer safely; the successful upgrade preserves committed edits and receipts. |
| Failed upgrade | Attempt an incompatible or interrupted upgrade, then return only with the compatible verified copy and key. | The candidate refuses unsafe start or restore; no partial state is served; return preserves all later accepted work and receipts or remains held for reconciliation. |
| Backup restoration into a clean environment | Verify the backup and checkpoint, restore into a clean isolated target with the original key, and restart with fresh credentials. | The restored copy verifies; committed edit, receipt and destination IDs match; old credentials fail; no store is initialized over a missing path. |

### Reconcile before reopening traffic

For every run record failed and missing probes, time to the first matching client read, time to verified worker completion or safe hold, and time until independent reconciliation finishes. Compare every committed edit, receipt and destination ID with the pre-fault record. Count lost, duplicate, divergent and unresolved effects separately. A missing reply, expired lease or absent ledger is not proof that a send failed. Pause the affected route on uncertainty; do not issue a live write to investigate. Preserve both copies. Require explicit operator authorization before resuming. Record operator minutes separately from elapsed time, resource hours, storage, transfer, actual spend, cleanup and untested limits. Leave incomplete rows unqualified.

For each run also retain the target and version matrix row, authorization and budget, exact build and image digests, tenant, ticket UUID, revision, keyed edit and receipt, checkpoint, claimed task ID, attempt and payload hash, independent ledger result, fault time and last matching probe on one monotonic clock, the timing intervals, loss counts, cost, hands-on minutes, cleanup and operator decision. Do not record keys, lease material or payloads.

### Cluster results

No cluster run exists for any row. Every target result is unqualified and every measurement is missing. No cloud resource was created or billed, so actual spend is zero and cluster operator effort was not measured.

| Exercise | On premises | AWS EKS | Azure AKS | Google GKE | Interruption and recovery time | Data loss, duplicate, divergent and unresolved | Resource cost (hours, storage, transfer, spend) | Operator effort |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Disconnected Job | **Unqualified** — not run | **Unqualified** — not run | **Unqualified** — not run | **Unqualified** — not run | Not measured | Not measured | Not measured; no spend | Not measured |
| Application loss | **Unqualified** — not run | **Unqualified** — not run | **Unqualified** — not run | **Unqualified** — not run | Not measured | Not measured | Not measured; no spend | Not measured |
| Worker loss | **Unqualified** — not run | **Unqualified** — not run | **Unqualified** — not run | **Unqualified** — not run | Not measured | Not measured | Not measured; no spend | Not measured |
| Database outage and failover | **Unqualified** — not run | **Unqualified** — not run | **Unqualified** — not run | **Unqualified** — not run | Not measured | Not measured | Not measured; no spend | Not measured |
| Dependency recovery | **Unqualified** — not run | **Unqualified** — not run | **Unqualified** — not run | **Unqualified** — not run | Not measured | Not measured | Not measured; no spend | Not measured |
| Drained upgrade | **Unqualified** — not run | **Unqualified** — not run | **Unqualified** — not run | **Unqualified** — not run | Not measured | Not measured | Not measured; no spend | Not measured |
| Failed upgrade | **Unqualified** — not run | **Unqualified** — not run | **Unqualified** — not run | **Unqualified** — not run | Not measured | Not measured | Not measured; no spend | Not measured |
| Backup restore | **Unqualified** — not run | **Unqualified** — not run | **Unqualified** — not run | **Unqualified** — not run | Not measured | Not measured | Not measured; no spend | Not measured |

## What could not run here

No real-cluster test ran here. No authorized on-premises cluster, AWS EKS, Azure AKS or Google GKE account, management path, approved access or cloud budget was available. No cluster context, server API, admission controller, kubelet, CNI, storage provider or managed dependency was exercised. Repository-side documentation, static checks and offline fixtures do not substitute for real-cluster results. Cloud resources require approved access and funding, with authorization, budget and stop conditions recorded before provisioning. Leave every target and service trial unqualified until the missing runs are completed and independently reviewed.
