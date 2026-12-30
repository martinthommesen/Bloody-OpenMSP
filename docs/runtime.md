# Run OpenMSP

Use the [build instructions](../README.md#build) from the repository root. For a first look, run `./openmsp demo` and open [the local workspace](http://127.0.0.1:3000/). Choose Alex to work the queue or Casey to request help. The demo keeps its own data in memory. Stop it before reusing the port.

For a persistent store, start with [a private directory and key](../README.md#try-a-private-local-database). Use synthetic data. The [security policy](../SECURITY.md) explains the limits of this experimental build.

## Choose a process

Run `./openmsp --help` for the forms the executable recognizes. In the table, omit the brackets around optional arguments. A profile is a path to a private JSON file. For a PostgreSQL trial, use the [isolated transfer commands](#qualify-a-postgresql-transfer).

| Arguments after `./openmsp` | Access and result |
| --- | --- |
| `help`, `-h` or `--help` | Print usage. With no arguments the CLI prints the same help. |
| `methods [--json]` | Print exact names, one per line. Add `--json` for [access, scope, domain and retry metadata](commands.md). |
| `generate-key` | Print 32 random bytes as 64 lowercase hex digits. Capture the output privately. Use a different value for each purpose. |
| `verify-runtime` | [Check the installed runtime](deployment/verify-runtime.md) with a disposable encrypted store and the Oslo time zone. This leaves your selected store unopened. |
| `demo [PORT]` | Start the [sample workspace](workspace.md) on loopback with no external accounts or database credentials. |
| `init-store` | Create and check an encrypted provider directory at an unused filename. Run once for a [new installation](#select-a-database). |
| `status` | [Check readiness](#check-readiness) and print the store format and a fingerprint of the resolved pathname. |
| `verify-store [--expect ID]` | [Inspect the complete snapshot](store-recovery.md), optionally comparing it with a trusted checkpoint. |
| `call METHOD [JSON\|-]` | Run one command locally as the owner named `local`. Specify the tenant for a tenant-scoped command. |
| `serve [PORT]` | Start the [private workspace](workspace.md#use-a-private-local-store) and HTTP APIs on trusted loopback. Use `/readyz` for readiness. |
| `metrics COMPANY [SECONDS]` | Print [Prometheus gauges](operations-metrics.md) for one active company. Optional window sets the deadline horizon. |
| `metrics-gateway COMPANY PROFILE [SECONDS]` | Serve the same gauges on a dedicated, mutually authenticated listener. |
| `gateway PROFILE` | Start the [post-quantum gateway](transport.md). It checks client certificates and applies the same application permissions as `serve`. |
| `request PROFILE METHOD [JSON\|-]` | Call the gateway with its client profile and `OPENMSP_TOKEN`. This process needs no database key. |
| `worker PROFILE [--once]` | Process [one tenant](worker.md) on the database host and print a JSON summary each cycle. |
| `edge PROFILE [--once]` | Pull [reviewed actions for one zone](edge.md) through the gateway. This process needs no local store. |

To pass a JSON object on standard input, use `-` in the body position. Omission supplies `{}`. The CLI reads up to 4 MiB from standard input. An individual transport or domain can impose a smaller limit. For example, with the private sample tenant configured, read the queue with the following command.

```sh
printf '%s\n' '{"tenant_id":"acme"}' | ./openmsp call ListWorkItems -
```

Look under `work_items` for the authorized page. For a single ticket use `GetWorkItem` with `id_or_display_key`. Keep credentials and sensitive content out of process arguments.

### Qualify a PostgreSQL transfer

Use a separate private shell as an unprivileged user on Linux x86-64. Keep the active installation and its credentials out of the trial. Use a private, inactive PostgreSQL target and exclude other writers from both stores. A successful trial does not authorize cutover.

Set `OPENMSP_DB` to a frozen copy of a synthetic v25 SQLite store for staging, comparison and alarm preparation. The `--read` mode of `checked-alarm` uses PostgreSQL alone and needs no SQLite file. The linked procedures prompt privately for the synthetic store's original key and set `OPENMSP_SECRET` for each invocation. Pass the [independently retained snapshot ID](store-recovery.md#record-a-checkpoint) with `--expect` for `stage-records`, `stage-stream` and `verify-stage`. Both `checked-alarm` modes take the snapshot ID on private standard input. With `--synthetic` you confirm that the copy contains only test data. The CLI cannot verify that claim.

| Command | Procedure |
| --- | --- |
| `stage-records` | [Import all scopes in one transaction](verification/stage-cli.md). A retry can populate an empty target. |
| `stage-stream` | [Commit one scope at a time](verification/stage-stream.md). Keep the latest intact receipt so you can resume. |
| `verify-stage` | [Compare an existing completed transfer](verification/verify-stage.md) with the frozen copy in a read-only transaction. |
| `checked-alarm` | [Prepare a receipt and read one alarm](verification/checked-alarm-cli.md) on a frozen target after withdrawing write access. Keep the original receipt private. |

## Select a database

Set `OPENMSP_DB` to an absolute filename on a private local volume. For example, use `/srv/openmsp/data/openmsp.db` on Linux or `D:\OpenMSP\data\openmsp.db` on Windows. On Windows include the drive. Use the same path and `OPENMSP_SECRET` for services, workers and local commands that share an installation. Changing the working directory must leave the selection unchanged.

- **New installation.** Confirm that the intended volume is mounted, prepare the private directory and select an unused filename. Generate a new key and keep it separate from the store. Follow the [private store walkthrough](../README.md#try-a-private-local-database). Run `./openmsp init-store` once before creating the first organization. An existing file, even an empty one, or a leftover SQLite journal, WAL or shared memory file blocks initialization. Check `./openmsp status` after any interrupted attempt.
- **Existing installation.** Choose the build that matches the [store format](store-formats.md). Find the file used by the old process. If it used a relative name or the old default `openmsp.db`, resolve that name against its original working directory. Configure the original absolute path and original key before starting or rolling back any process. If the build supports it, run `./openmsp status` directly. Skip initialization. To try v25 alongside v24, select a separate store and a new key.
- **Missing installation.** Stop traffic and workers. Check the configured path, mounted volume, permissions and key. Never initialize a replacement to pass a probe. If needed, [restore a complete copy](store-recovery.md) and compare it with a trusted snapshot ID before resuming.

For an [offline blueprint preview](blueprint-releases.md), local `call ValidateBlueprintManifest` and `call PlanBlueprintRelease` can use an empty catalog when `OPENMSP_DB` is unset or the selected file is missing. Both still require the key. A selected existing store must authenticate. Previewing creates no files. Publication requires an initialized store.

## Settings

| Setting | Used by | Contract |
| --- | --- | --- |
| Port argument | `demo`, `serve` | 1–65,535. Defaults to 3000 on `127.0.0.1`. Open the printed origin for browser forms. Both commands print `http://127.0.0.1` on port 80. Every other port stays explicit, including `:3000`. A different hostname, scheme or port fails the origin check. |
| `OPENMSP_DB` | `init-store`, `status`, `call`, `verify-store`, `serve`, `gateway`, `worker`, `metrics`, `metrics-gateway`, `stage-records`, `stage-stream`, `verify-stage`, `checked-alarm` with `--prepare` | [Absolute SQLite filename](#select-a-database) required for persistent use. No default. For [transfer commands](#qualify-a-postgresql-transfer), select only the frozen synthetic copy. |
| `OPENMSP_SECRET` | All local database processes | Required. Use `generate-key` for a new store. An existing store or its copy requires the original key. Losing that key makes the encrypted store unreadable. |
| `OPENMSP_RUNTIME_PROFILE`, `OPENMSP_RUNTIME_TOKEN` | `serve`, `gateway` | Optional [HTTP process metrics](runtime-metrics.md). Configure both to turn on a separate, authenticated metrics listener. |
| `OPENMSP_KEYS` | `serve`, `gateway` | Required nonempty JSON object mapping each access key to one principal. Restart to change bindings. |
| `OPENMSP_SESSION_SECONDS` | `serve`, `gateway` | Fixed browser lifetime of 60–86,400 seconds. Defaults to 28,800. |
| `OPENMSP_LOGIN_POLICY` | `serve`, `gateway` | Optional JSON object. Set `failures` (1–50, default 5), `wait_seconds` (1–3,600, default 30), `idle_seconds` (1–86,400, default 300) and `capacity` (1–100,000 tracked browsers, default 4,096). See [retry behavior](workspace.md#retry-a-private-sign-in). |
| `OPENMSP_MAX_SESSIONS` | `serve`, `gateway` | 1–100,000 live sessions per process. Defaults to 512. |
| `OPENMSP_SESSIONS_PER_PRINCIPAL` | `serve`, `gateway` | Live sessions for one tenant, actor and role across devices. Defaults to half the global ceiling rounded down, at least 1 and at most 8. Set 1 through the ceiling minus 1. A one-slot process accepts only 1. See [workspace sign-in](workspace.md#use-a-private-local-store). |
| `OPENMSP_METRICS_TOKEN` | `metrics-gateway` | Separate collector bearer from `generate-key`. Use a dedicated peer, port and credential for each company. |
| `OPENMSP_TOKEN` | `request` | Required bearer credential provisioned on the gateway. |
| `OPENMSP_WORKER_KEY_*` | `worker`, `edge` | Per-peer secrets selected by the deployment profile. Use a separate gateway credential for an edge process. See [destination approval](worker.md#approve-a-destination). |

## Bind an identity

Each entry in `OPENMSP_KEYS` maps a separate random bearer key to a [principal](../kernel/access.blood). Choose a stable, nonempty `actor` for the person or worker, then set `role` and `tenant` together.

| Role | Required `tenant` binding | Company selection |
| --- | --- | --- |
| `owner` | `*` | Select a company explicitly for each company command. |
| `provider_operator` | `_provider` | Obtain an [approved shift](administration.md#assign-a-provider-operator) and specify one of its companies as `tenant_id`. |
| `admin`, `operator`, `client`, `requester`, `auditor`, `worker`, `edge` | The company's lowercase slug | These identities can act only within the bound company. |

For example, a trusted shared responder's entry has the following value. Keep the generated key outside source control.

```json
{"actor":"responder-28","role":"provider_operator","tenant":"_provider"}
```

The binding alone grants no company access. After sign-in, check [ListAuthorizedTenants](reference/organization.md#listauthorizedtenants) for active shifts, then [GetSupportAccess](reference/organization.md#getsupportaccess) for the selected company. A shared responder can handle work during the shift. Administration, raw ingestion and billing require separately authorized roles.

Generate separate random keys. The [binding parser](../adapters/remote.blood) accepts bearer strings of 24 to 1,024 bytes using ASCII letters, digits and `_-.~+/=`. The `scim.` prefix and SCIM role are reserved for [directory provisioning](protocols.md). An invalid binding prevents startup.

## Check readiness

Run `./openmsp status` with the same settings as the service. A successful check exits zero and reports `ready` and `initialized` as `true`, the format `openmsp/v25/aes-256-gcm` and a `location_fingerprint`. Compare that fingerprint across processes to check the resolved pathname. A replacement at the same location has the same fingerprint. Use [snapshot verification](store-recovery.md) to compare contents. A failed check exits nonzero and writes a fault to standard error.

For the application workspace and gateway, `GET /livez` returns 200 while the process can respond. Each `GET /readyz` and `status` check opens the selected database and authenticates its current encrypted provider directory. Readiness returns 503 if the directory is missing, the key is wrong, the format is unsupported or the file cannot be read. Only a regular database file is supported. A parent can be a link to a directory.

The probe creates no files or directories. After initialization or recovery the next successful probe returns 200 without a restart. Changing process settings requires a restart. Readiness does not reserve disk space, test write access or verify every tenant. If a write returns `database transaction failed` while the store reports `ready`, [check storage and reconcile the command](store-recovery.md#when-reads-succeed-but-writes-fail) before retrying.

## Read the result

- `call` and `request` print a JSON object on success. A command fault normally exits with status 1 and writes a JSON error to standard error. Inspect `code` and `message`. A version conflict needs a fresh read before editing. A [gateway error](transport.md#recover-from-capacity-limits) with `unexpected gateway response` can leave a write’s outcome uncertain.
- After a lost or ambiguous reply, check the command’s [retry policy](commands.md#retry-a-command). For a replayable write sent with an `idempotency_key`, use the same principal, tenant, command, body and key. For an unkeyed write or a `no_receipt` command, check the record, action or lease before acting again. Never generate a new key to resolve an uncertain outcome.
- `worker` and `edge` repeat until stopped unless `--once` is present. With `--once`, status 2 means the cycle returned a summary with conditions requiring attention. See [worker counters](worker.md) and [edge results](edge.md). A zero exit can still leave pending work. Inspect the counters and the affected record.
- A session table at capacity refuses new logins with HTTP 503. Expired sessions free space. Restarting the process ends all browser sessions. Restart also reloads static credentials and profile settings.

Start in [main.blood](../main.blood) for CLI dispatch. [Server startup](../gateway/start.blood) selects the demo, local listener or TLS profile. [Session options](../gateway/settings.blood) apply the [server defaults](../adapters/server.blood) and reject invalid overrides before a listener opens. [The HTTP router](../gateway/http.blood) connects browser sessions and [API calls](../gateway/bearer.blood) to the same [command registry](../kernel/operation.blood).

Blood declarations used across application modules are internal implementation interfaces. The [greenfield decision](adr/0002-greenfield.md) permits breaking changes.
