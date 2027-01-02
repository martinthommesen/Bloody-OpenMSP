# Monitor one company

Use these [Prometheus text gauges](https://prometheus.io/docs/instrumenting/exposition_formats/#prometheus-text-format) to check a company's service health and unresolved work. Each read uses the same snapshot and access checks as [GetCompanyOperations](reference/organization.md#getcompanyoperations). See [provider operations](provider-operations.md) to investigate a change.

## Read locally

Use a disposable store with an active company. Set [the local database path and key](runtime.md#settings) in a private environment. Both examples request `GetCompanyOperations` for the same company and deadline window. Their timestamps can differ. The `metrics` command runs as `local-metrics` and `call` runs as `local`. If the company requires [temporary support access](actions.md#temporary-support-access), access for one owner identity does not cover the other.

```sh
./openmsp metrics acme 900
./openmsp call GetCompanyOperations '{"tenant_id":"acme","window_seconds":900}'
```

Select one company slug and an optional deadline horizon in seconds from 1 through 604800. The default is 3600. The horizon only affects upcoming contractual deadlines. Local output goes to standard output. A failed read exits with status 1. Keep even aggregate business data private.

## Serve a private endpoint

1. Use a separate [gateway profile](transport.md#start-the-gateway) with its own address, pinned collector peer and keys. Use loopback and synthetic data for evaluation. Protect access to the process and store as you would an owner account.
2. Generate a separate token with `./openmsp generate-key`. Put it in `OPENMSP_METRICS_TOKEN` and supply it privately to the collector. Keep it separate from the database key and every application bearer. Restart the listener to rotate it.
3. Start `./openmsp metrics-gateway acme metrics.json 900`. The profile path after the company slug is required. Omit the final `900` to use the [default deadline window](#read-locally). The listener uses the [same mutual TLS requirements](transport.md#enforced-profile-and-limits) as the gateway. Its only route is `GET /metrics`. Send the token as an HTTP bearer, without a query or body. The normal application gateway and workspace do not expose this route.

The listener selects the company and window at startup. It never reads `OPENMSP_KEYS`. It runs a fixed read as the local owner identity `local-metrics`. Company suspension and required support elevation apply on every read. A collector with no compatible post-quantum TLS profile can consume local output in the protected environment. Keep the transport requirements intact.

| Response | Collector action |
| --- | --- |
| 200 | Parse `text/plain; version=0.0.4; charset=utf-8`. Keep the scrape time and target identity privately. |
| 400 | Remove the query and body. |
| 401 | Check the dedicated bearer and rotation time. |
| 503 | Treat the data as unavailable. Check the selected company, support policy and local store. Never substitute zero or combine a stale reading with a fresh one. |

Follow the [launch and rotation checklist](runtime-metrics.md#check-each-launch) for each process. Use separate company and runtime metrics ports, trust roots, names, keys and bearer values. Keep the application key map out of the company reader's environment. Compare those bindings privately in the deployment system before starting or rotating a collector.

## Interpret the gauges

All names begin with `openmsp_`. Label values come from fixed categories. The report omits company names, user identities, addresses, messages and resource IDs. Give each collector target a distinct identity in your monitoring configuration. Count a single snapshot once even if multiple collectors read it.

| Gauge suffix | Meaning |
| --- | --- |
| `snapshot_timestamp_seconds` | Unix time of this read. An old value can indicate a stalled collection process. |
| `services`, `sites`, `open_cases` | Current delivery assessments, handover status and open cases at active sites. A redundant service may stay healthy through a component failure. |
| `monitors`, `monitors_missing` | Enabled monitors at active sites and the subset with missing or stale data. Multiple gaps on one monitor count once. |
| `monitor_alerts` | Recorded firing alerts by acknowledgement. A gap in evidence cannot establish recovery. |
| `active_impacts`, `investigations` | Recorded ongoing impacts and open investigations by assignment. |
| `order_reviews`, `action_reviews` | Pending supplier order reviews and uncertain automation outcomes. Verify the external result before retrying. |
| `deadline_window_seconds`, `agreement_clocks`, `agreement_clocks_upcoming` | Horizon, active customer and supplier clocks by status, and running clocks due within the horizon. Upcoming clocks are already counted as running. |
| `oncall_pages` | Triggered, acknowledged and exhausted pages that remain unresolved. |
| `deliveries` | Pending events are ready at their due time and delayed before it. Sending events have a live lease until expiry. Expired leases and dead letters are separate categories. Delivered and cancelled events drop out. |
| `delivery_oldest_due_seconds` | Age of the oldest ready event or expired lease. Zero can mean nothing is due or an event just became due. Check the counts alongside the age. |
| `journal_sequence`, `journal_sealed_through` | Current journal position and highest recorded seal boundary. Zero means there is no recorded seal for a nonempty journal. Use [store verification](runtime.md#choose-a-process) to check integrity. |

A read never ticks a scheduler, reclaims a delivery, retries an action or creates a seal. A recorded queue state says nothing about downstream acceptance. The snapshot contains gauges only. Keep historical samples externally and monitor scrape failures separately.

## Rehearse a collection gap

Use the [two-company exercise](../evidence/private-install/metrics.py) and its [release and copy checks](../evidence/private-install/rehearse.py) together in a disposable, disconnected Linux x86-64 lab. The exercise creates synthetic companies and runs the local CLI. It starts no listener or worker and contacts no sensor.

1. As an unprivileged user, [stage one trusted build](deployment/native.md#stage-on-the-build-host) and [verify its files and runtime](deployment/native.md#verify-without-blood). Set `STAGE` to its absolute directory. Set `REVISION`, `EXE_SHA` and `MANIFEST_SHA` from the independently retained commit, executable digest and digest of `SHA256SUMS`.
2. Use Python 3.11 or later, procfs, private tmpfs at `/dev/shm` for the generated key and a stable clock. Set `volume` to a canonical absolute path on a private local filesystem with at least 64 MiB free. Keep the lab and stage under your exclusive control. Start with no `OPENMSP_*` settings.
3. From the checkout root, run the following in Bash.

```bash
set +x
set -euo pipefail
umask 077
lab=$(mktemp -d "${volume:?}/metrics.XXXXXXXX")
printf 'Private lab %s\n' "$lab"
python3 -I -B evidence/private-install/metrics.py "$lab" \
    --stage "${STAGE:?}" "${REVISION:?}" "${EXE_SHA:?}" "${MANIFEST_SHA:?}"
```

Require a zero exit and all three results.

| Step | Expected result |
| --- | --- |
| Compare | Acme has two enabled monitors without readings. West starts at zero and gains one without a reading. Both companies use the same site code. West's journal advances while Acme's counts and journal stay fixed. |
| Interrupt | With all readers stopped and a verified backup, the exercise moves only its own closed lab file into `held/`. Both reads of the empty live directory exit 1 with `503 store_missing`, empty standard output and no replacement database. Record a collection gap. Never substitute West's earlier zero or reuse a previous sample. |
| Restore | A fresh copy in `restored/` rejects the earlier checkpoint with `409 aborted` for the expected snapshot mismatch and accepts the latest one. A busy or unreadable database also returns 409 and stops the exercise. Both companies recover their latest counts and journal positions. The held file, backup and restored copy have identical bytes. |

Each comparison checks `GetSiteHealth` against the known monitor counts and releases `metrics acme 900` and `metrics west 1800` together. For each company it matches 39 samples against `GetCompanyOperations` at the same horizon. It checks the snapshot time separately between that report's timestamp and the host clock. The checkpoint and closed database bytes must stay unchanged across the reads.

Before copying or moving the database, the driver saves the post-change snapshot ID in the private file `$lab/checkpoint`. On failure preserve every copy and that file. The lab's `key-directory` records the private key directory path. With the matching build and key, [verify each closed copy](store-recovery.md) against the saved ID. If the file is missing, incomplete or untrusted, stop until you can obtain an independent reference. Never take the expected ID from the copy under test.

After reconciliation retire only this disposable lab and its matching key directory. Use a new directory for another run. This exercise leaves listener access, downstream collector behavior, live failover and portfolio-scale load untested.

### Observed on 1 January 2027

This run predates the saved checkpoint file and the stricter refusal check.

One disconnected, unprivileged Linux x86-64 container run passed on temporary memory-backed storage. Acme's 900-second and West's 1,800-second reads agreed before and after the West update. Both failed with `store_missing` and no samples during the gap. The restored copy rejected the pre-update checkpoint, accepted the latest one and reproduced both sets of gauges. All three closed copies matched.

| Input | Commit or SHA-256 |
| --- | --- |
| Optimized application | `0a0f04ec17e9c38dc6c845b3b16157765577e5d4` |
| Executable | `3204bd94e20e0c5befde458fc896a8ab14fa993cec0d4b26d0ecf6f6108af95d` |
| `SHA256SUMS` | `9439d3574b7fcd36ef2ed8632bdc03dfef8277ed70e0b09e52a06535f4e63c80` |
| `metrics.py` | `9867ce37bf6ad81e9d8c82889809c9b5dcec007923dbda193e815e0a8dd3af8b` |
| `rehearse.py` | `db0992b47ae997b504227b9df5111e4cf5101900e7538d72b3b0a79c11d4611f` |

GNU time reported 17.74 seconds elapsed and 28,588 KiB maximum resident set size for the driver invocation. This includes release verification, fixture creation, collection and recovery. It excludes building, staging, container startup and operator preparation. The run gives no service downtime or sustained throughput estimate.

## Verify

Run `blood test tests/provider tests/state/provider --engine native`.

The [provider operations proofs](verification/organization.md#delegate-support) cover the isolated metrics route, access policy, queue timing and read-only behavior. They exclude simultaneous reads across independent companies and large portfolios.
