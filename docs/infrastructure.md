# Replace an infrastructure provider

If the work index disappears, **discard it and read the tickets**. If the ticket, its access decision or its retry receipt disappears, **stop and verify a backup**. A hash can identify missing evidence but cannot recreate it. These rules apply to a private evaluation with synthetic data, not a supported production deployment.

## Decision and acceptance boundary

Keep one [application transaction](architecture.md#from-caller-to-commit) and one writer authority. Use the matching executable, locked dependencies and v25 layout for every process. A provider name, protocol match or version label is not a qualification. No plug-in discovery, arbitrary service URL, new deployment switch, alternate writer or remote fallback is part of this decision. A replacement must preserve the same authorized result, refusals and retry effects. Keep the old provider fenced and intact until readback succeeds. After accepting new writes, reconcile them before any return.

| Capability | Owner and source of truth | Replace or restore |
| --- | --- | --- |
| Transactions | Installation owner: company and `_provider` partitions, journal segments, anchors, receipts, trace records and pending effects | Restore the complete database with its key and independent checkpoint. |
| Caches | Serving process: no independent business facts | Drop and fetch again under current authority. Never recover a grant from a cached reply. |
| Keys | Installation custodian: protected root and separately provisioned credentials | Recover from independent custody, never from database contents. |
| Files and objects | Company: declarations, uploader bindings, verified bytes and deletion history | Restore with the transaction. Reissue eligible links; do not restore a link as permission. |
| Jobs and messaging | Company workflow: intents, leases, attempts, receipts and outbox. Recipient: whether an effect happened | Restore the queue, then reconcile against recipient evidence before sending. |
| Search | Company owns work rows and visibility; provider directory owns current company and grant decisions | Discard the separate posting lists. A required authenticated lookup inside v25 is **not** a file to remove. |
| Telemetry and analytics | Company: accepted observations, counters, summaries surviving eviction, decision and execution evidence | Restore retained inputs and durable aggregates; recompute views only where all inputs survive. |
| Observability | Process counters are disposable; company gauges are derived. Operator owns retained scrape history | Recreate listeners and gauges. Restore required historic samples from the collector, not the application. |
| Identity | Issuer supplies evidence; company administrator owns enrollment and review. Current directory, assignment and company policy govern access | Restore decisions, reconcile later withdrawals, invalidate sessions and reauthenticate. |

## What each provider must preserve

The following defaults apply to **every** row. Discover providers only through the [selected process, absolute paths and private startup settings](runtime.md#settings). Use matching [build and store layouts](store-formats.md); a matching `v25` string is not enough. Read directory and company from one snapshot. Actor, role and permitted company come from authenticated configuration or a verified session, not the payload. Recheck grants, elevation and object visibility on each new operation, including retries. Never treat "unreachable" as "empty" or a timeout as proof of rollback.

Persistent application data uses [AES-256-GCM with bound contexts](architecture.md#storage-protection). Protect the host, process memory, profiles and backups independently. Use only trusted private loopback for plain development HTTP. A network adapter requires the [pinned mutual TLS 1.3 profile](transport.md#enforced-profile-and-limits), including ML-KEM-1024 and ML-DSA-87, plus its application identity. No protocol downgrade. Bound setup, queues, per-client work and deadlines; only an explicit [pre-dispatch refusal](transport.md#recover-from-capacity-limits) warrants that gateway retry. Report status, limits, latency and counts privately, never keys, search terms, customer data or raw responses.

### Transactional storage

`OPENMSP_DB` selects local SQLite. One writer takes the lock before reading. The journal, outbox and retry receipt commit with the change. A keyed replay returns the original eligible result, not an extra effect. Interactive open waits up to one second; a worker defaults to five. On `store_busy` reduce contention and retry the same request. A [commit of unknown outcome](verification/command-commit.md) stops writers until the receipt, effects and independent record agree. Budget for the active company, selected receipt pages and any complete histories; there is no receipt eviction. A partition can reach the [60 MiB seal budget](attachments.md#space-for-uploads) before disk fills.

Check `status`, readiness and the full [closed-store restore](store-recovery.md) with `verify-store --expect` against an independently retained snapshot ID. Preserve all partitions, segments, traces and retry pages, including evidence of withdrawals or erasure after an older backup. Restore to a fresh location. Do not repair by dropping an index, reinitializing a store or running two writers. [ADR 0006](adr/0006-record-storage.md) and the [private PostgreSQL checks](verification/record-linux.md) describe a separate comparison, not a runtime backend switch.

### Caches

There is no shared response cache. [Workspace responses](../workspace/http/request.blood) default to `no-store`; a session handle names process memory, not a reusable result. Keep private projections within the authorized request. The [session pool](../workspace/core/sessions.blood) defaults to 512 total and eight per principal. A full device allowance returns 429; global exhaustion returns 503. Sign out or wait for expiry; never evict another principal to make space. On loss, clear local pages, sign in again with fresh evidence and fetch from the source. Do not back up transient session state. A saved command receipt is **durable**, not an evictable cache entry.

### Key custody

The local owner supplies one root through `OPENMSP_SECRET` (32 random bytes as 64 lowercase hex digits). Never share it with a peer, metrics collector or client. Derivation separates purposes, not custodians. Check the protected mount, permissions, build, key identity and authenticated store on startup. Missing, malformed or wrong material stops access; do not loop, auto-generate or try another tenant's key. One matching key is required even for inspection. Recover from a separately controlled copy, verify on a disposable restore, and test credential rotation and retirement without deleting evidence. There is **no** writable rekey, KMS failover or independent company custody on v25.

### Attachments and object storage

Use the built-in [object handler](../adapters/objects.blood) and [file contract](attachments.md); there is no bucket endpoint. One file is at most 1 MiB. A pending declaration reserves its full charge for five minutes. Limits are 32 files / 8 MiB per work item and 512 / 24 MiB per company. A 409 quota refusal changes nothing; release capacity before resubmitting the same keyed request. A raw PUT is not a keyed command. Check declaration, byte count and digest before confirmation. Only the full uploader principal may use pending bytes. Read at most eight eligible entries per page; recheck current access before signing or using links. Verify restored bodies and reservations against their declarations, not a cached listing. A mismatch on a verified object requires a [verified restore](verification/attachment-evidence.md#rejections-and-remediation), not another PUT.

### Jobs and messaging

One [worker profile](worker.md) selects one company, at most 128 pinned peers, binding versions, paths, deadlines and separate credential references. Close the transaction before I/O. Claim only eligible work, then record completion under the original lease. Default eight attempts per queue per cycle, configurable from 1 to 128; limit a webhook body to 4 MiB. Reject an oversized required event with the entire originating write. Watch due age, `deferred`, dead letters and review status; slow or stop claims rather than multiplying consumers without a bound. Delivery retries preserve the ID and use bounded backoff; a consumer must deduplicate. A lost supplier reply needs readback, not blind redispatch. Stop workers before replacement, reconcile [pending and uncertain effects](verification/recovery-direction.md) against the original destination, then revalidate the binding, peer identity and credentials. No independent broker is selected.

### Telemetry and analytics

Bind the [collector](monitoring.md) to the company, monitor, site and profile version. A push frame covers 1 to 128 distinct monitors; one invalid member aborts the whole frame. Repeating the exact retained frame adds no samples. A failed poll leaves measurements alone and backs off; mark old data stale, never healthy by default. Inspect quality, observation time, poll lease and retry deadline. Retain 1 to 256 points per [series](telemetry.md). Older detail cannot be reconstructed from a summary. Verify the profile revision, retained windows, thresholds and counters on a restore before collecting again.

Keep chargeable [trace records](architecture.md#execution-trace-records) and totals with the transaction. A worker may append 128 frames per batch and 1,024 frames / 1 MiB per execution. Reserve two additional frames / 2 KiB for recovery. On 409 stop the batch; do not truncate history. Read up to 16 frames per page under current work access. Restore bodies with their indexes and reconcile totals before regenerating reports. No analytics warehouse is required.

### Observability

[Runtime counters](runtime-metrics.md) belong to the paired `serve` or `gateway` process. The separate [company reader](operations-metrics.md) fixes one company and a 1 to 604800 second window at launch. It checks suspension and required elevation on each read. Use separate listener ports, trust roots, TLS identities and dedicated bearers. Reject detectable reuse before serving; operators must compare material across processes. Use the listener's own admission budget. A failed scrape is a gap, not a zero or a command retry. Back off, check sample age and the bind or authentication fault, then rotate profiles and credentials together. Confirm the new collector succeeds and the old identity fails. Process counters reset on restart. No audit fact may exist solely in a metric.

### Identity

`OPENMSP_KEYS` binds local credentials. The optional [fixture provider](company-sign-in.md) admits 1 to 64 codes / 64 KiB on `serve` only. Check the exact issuer, subject, company audience, second factor, expiry and current directory grant. Provisioning and matching email do not confer access. Untrusted, expired or revoked evidence denies access, including retries. Do not fall back to static credentials for an enrolled operator. Enforce the [sign-in limits](runtime.md#settings) and wait out throttling; do not replay a spent code. Keep review evidence durable. After a restart use new codes, not the previous fixture. A local authorized owner can inspect and recover policy if sign-in fails. Verify refresh, saved replies and another company before accepting a replacement. No remote issuer is selected.

## Search replacement contract

Compare **only** a tenant-scoped text search with the ordinary `ListWorkItems` read. The comparison is internal, not a new command. No queue, sort, keyboard path or provider setting changes. An authorized build may collect only visible tickets. It must publish a whole generation or none. A peer gets sealed postings, not search strings, grants or row bodies. A peer cannot grant access.

The [local adapter](../adapters/database/work_index.blood) takes a fresh SQLite snapshot for each build and each read. It checks [ListWorkItems authority](../application/authorization.blood) before using an image. The [posting lists](../domains/work/work_index.blood) map adjacent lowercase UTF-8 byte pairs to positions in the visible work IDs, in source order. The first pair finds candidates; a canonical lookup rechecks visibility and the full substring against the display key, title and tokenized description. Project live results and count only those matches. Terms shorter than two bytes use the ordinary command.

`work-search/1` seals the whole index through the record envelope, bound to tenant, epoch, work sequence and journal head, directory head, principal and company grant. This catches different histories even at the same sequence. A missing, oversized, corrupt, stale or foreign image selects the direct read in the same snapshot. A source failure, invalid consistency guard or revoked grant stops the read. No partial generation: 64 visible rows, 16,384 normalized text bytes, 512 KiB sealed. On overflow keep using direct reads. These are comparison limits, **not** limits on the full partition read or the number of work items. The `indexed` diagnostic is internal, not part of a user's response.

The alternative [peer adapter](../adapters/work_index_peer.blood) accepts only a pinned `127.0.0.1` endpoint over mutual TLS with a deadline of at most five seconds. The fixture exercises one client identity and one slot at `/work-index/v1`. Never share a slot: another client could detect a publication or consume its capacity. The peer sees timing and size and can deny availability. It has no application key and receives no search requests.

Before reserving the slot, both ends check the record format, encoded salt and nonce, and base64 data long enough for a payload and tag. Only the application can authenticate the contents. PUT accepts an identical repeat, refuses a different object at capacity (429), and reports an unconfirmed outcome on transport failure or unexpected status. Read the slot back and compare bytes before considering the same PUT again. Only a 404 means missing. An unavailable or malformed readback leaves publication unconfirmed. Both cases permit authorized direct search. No automatic retry, eviction or persisted peer backup. Replace the peer with an empty slot or a fresh local generation, not with another company's slot.

### Reproduce the replacement

Run from the checkout root with the [pinned native tools](development.md#build-and-test). The tests create their own stores, listener and disposable identities.

```sh
blood test tests/work_index tests/state/work_index.blood --engine native
```

| [Two-company exercise](../tests/work_index/replacement.blood) | Authorized requester results in Acme |
| --- | --- |
| Stage an index rebuild with two visible tickets | `Copper`: 2; one per page. West has its own unrelated `Copper` ticket. |
| After capturing the snapshot, rename `INC-1` and discard the command reply | Direct during outage: `Copper` 1. Old index: `Fiber` 1 via fallback. One new journal entry and one receipt. Exact retry recovers version 2; changed retry is refused. |
| Make `INC-2` provider-only before finishing the staged build | Absent, late and newly rebuilt images all give `Copper` 0, `Fiber` 1 and `INC-` 1. Only the fresh generation is used. Staff still see two records. West's sealed partition is unchanged. |
| Revoke a responder in the directory only | Source, warm and cold reads and another build deny access. Work bytes do not change. |

The checks compare complete ordered pages, metadata and authorized detail reads, inspect the source before and after recovery, and reject cross-company selectors. The [peer test](../tests/work_index/peer.blood) uses real loopback TLS between tasks in one native process. The test receiver deliberately returns 503 **after storing** an object, then answers readback, exact repeat and competing PUT. Closing the listener forces a real unavailable read; local rebuilding recovers indexed results. This is not an independent remote service, a dropped network packet, a power failure or a throughput test. The [finite model](verification/core.md#retry-recover-and-verify-the-store) excludes those conditions too.

## What the other checks establish

These are separate, scoped observations. A linked candidate is not evidence of a merged configuration or an instruction to enable it.

| Work | Observed behavior and limit |
| --- | --- |
| [#550](https://github.com/martinthommesen/Bloody-OpenMSP/issues/550), [#646](https://github.com/martinthommesen/Bloody-OpenMSP/issues/646) | The [incident comparison](https://github.com/martinthommesen/Bloody-OpenMSP/pull/714) reports unread commit reconciliation on private PostgreSQL 17.12 and 18.7 servers. Not a database migration or evidence for broader transactions. |
| [#546](https://github.com/martinthommesen/Bloody-OpenMSP/issues/546) | [Company export rehearsal](https://github.com/martinthommesen/Bloody-OpenMSP/pull/721): isolated encrypted readback checked withdrawal and a shared supply. Test-only, not separate production custody, verified erasure or a writable migration. |
| [#552](https://github.com/martinthommesen/Bloody-OpenMSP/issues/552) | [Synthetic sign-in](company-sign-in.md#tested-combinations) rejected stale sessions and retries. Not verification of an actual external factor. |
| [#573](https://github.com/martinthommesen/Bloody-OpenMSP/issues/573) | [Versioned desk trial](https://github.com/martinthommesen/Bloody-OpenMSP/pull/723) reconciled pending work after withdrawal and refused reuse of another revision's evidence. In-process simulated desk, not a remote connector. |
| [#612](https://github.com/martinthommesen/Bloody-OpenMSP/issues/612) | [File capacity and pages](verification/attachment-evidence.md#file-capacity-and-pages): last-slot contention and bounded link creation, not a separate blob store. |
| [#613](https://github.com/martinthommesen/Bloody-OpenMSP/issues/613) | [Trace pages](verification/actions.md#trace-activity-and-control-usage): capacity refusal and ordered resumption across reopen, not bounded active partition size. |
| [#614](https://github.com/martinthommesen/Bloody-OpenMSP/issues/614) | [Listener checks](verification/setup.md#connect-and-observe-the-service): independent scrapes and bind cleanup, not proof of separation across independently configured hosts. |
| [#615](https://github.com/martinthommesen/Bloody-OpenMSP/issues/615) | [Dependency and restart evidence](verification/dependencies.md): test-only verification library, separate real process restart and simulated polling. A supplier reference is not independent readback. HTTP still declares process authority on the tested pin. |

## Before splitting a service

Require a contractual boundary (for instance residency or independent custody) or repeatable workload measurements before adding a shard, regional cell or separate service. Record bottleneck, tenant skew, latency and recovery targets, failure isolation, cost and operator effort against a single installation. Prove ownership transfer, cross-boundary consistency, replay, fencing, restore and rollback on the proposed topology. A faster selector alone does not establish a need or qualify the split.
