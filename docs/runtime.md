# Run OpenMSP

Use the [build instructions](../README.md#build) from the repository root. For a first look, run `./openmsp demo` and open [the local workspace](http://127.0.0.1:3000/). Choose Alex to work the queue or Casey to request help. The demo keeps its own data in memory. Stop it before reusing the port.

For a persistent store, start with [a private directory and key](../README.md#try-a-private-local-database). Use synthetic data. The [security policy](../SECURITY.md) explains the limits of this experimental build.

## Choose a process

Run `./openmsp --help` for the forms the executable recognizes. In the table, omit the brackets around optional arguments. A profile is a path to a private JSON file.

| Arguments after `./openmsp` | Access and result |
| --- | --- |
| `help`, `-h` or `--help` | Print usage. With no arguments the CLI prints the same help. |
| `methods [--json]` | Print exact names, one per line. Add `--json` for [access, scope, domain and retry metadata](commands.md). |
| `generate-key` | Print 32 random bytes as 64 lowercase hex digits. Capture the output privately. Use a different value for each purpose. |
| `verify-runtime` | [Check the installed runtime](deployment/verify-runtime.md) with a disposable encrypted store and the Oslo time zone. This leaves your selected store unopened. |
| `verify-release --expect SHA` | [Check the installed Linux executable and files](deployment/verify-release.md) against the separately recorded SHA-256 of `SHA256SUMS`, then check the disposable runtime. |
| `rehearse-repair [FILE [simulate\|JSON\|-]]` | [Preview one disabled repair](repair.md) offline. Use `simulate` with a new absolute `.repair` filename, then pass one JSON step directly or via `-` for standard input. Use the filename alone to inspect status without resending. |
| `demo [PORT]` | Start the [sample workspace](workspace.md) on loopback with no external accounts or database credentials. |
| `rehearse-supplier [JSON\|-]` | [Preview two synthetic sites](supplier-rollout.md) without credentials or a database. Pass a JSON list of steps directly or via `-` for standard input. Omit the list to preview without taking any steps. |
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

For `call` and `request`, use `-` in the body position to pass a JSON object on standard input. Omission supplies `{}`. For local commands, the CLI checks the [store key](#select-the-store-key) before resolving the method or reading the body. Missing or invalid inline keys return 400. An unreadable or invalid mounted key returns 409, even for an unknown method. With a valid secret, local `call` resolves the method before reading the body and applies the [shared command body limits](commands.md#check-command-bodies) before decoding. `request` resolves the method, profile and `OPENMSP_TOKEN` before reading the body, applies the same default preflight to the body it sends, and keeps gateway reply and error decoding unchanged. The CLI reads up to 4 MiB from standard input. An individual transport or domain can impose a smaller limit. For example, with the private sample tenant configured, read the queue with the following command.

```sh
printf '%s\n' '{"tenant_id":"acme"}' | ./openmsp call ListWorkItems -
```

Look under `work_items` for the authorized page. For a single ticket use `GetWorkItem` with `id_or_display_key`. Keep credentials and sensitive content out of process arguments.

## Select a database

Set `OPENMSP_DB` to an absolute filename on a private local volume. For example, use `/srv/openmsp/data/openmsp.db` on Linux or `D:\OpenMSP\data\openmsp.db` on Windows. On Windows include the drive. Use the same path and matching [store key](#select-the-store-key) for every local service, worker and command. Changing the working directory must leave the selection unchanged.

- **New installation.** Confirm that the intended volume is mounted, prepare the private directory and select an unused filename. Generate a new key and keep it separate from the store. Follow the [private store walkthrough](../README.md#try-a-private-local-database). Run `./openmsp init-store` once before creating the first organization. An existing file, even an empty one, or a leftover SQLite journal, WAL or shared memory file blocks initialization. Check `./openmsp status` after any interrupted attempt. If `init-store` returns `503 commit_unknown`, stop writers, preserve the selected file and check read-only `status` with the original key; do not delete the file or automatically repeat `init-store`.
- **Existing installation.** Choose the build that matches the [store format](store-formats.md). Find the file used by the old process. If it used a relative name or the old default `openmsp.db`, resolve that name against its original working directory. Configure the original absolute path and original key before starting or rolling back any process. If the build supports it, run `./openmsp status` directly. Skip initialization. To try v25 alongside v24, select a separate store and a new key.
- **Missing installation.** Stop traffic and workers. Check the configured path, mounted volume, permissions and key. Never initialize a replacement to pass a probe. If needed, [restore a complete copy](store-recovery.md) and compare it with a trusted snapshot ID before resuming.

For an [offline blueprint preview](blueprint-releases.md), local `call ValidateBlueprintManifest` and `call PlanBlueprintRelease` can use an empty catalog when `OPENMSP_DB` is unset or the selected file is missing. Both still require the key. A selected existing store must authenticate. Previewing creates no files. Publication requires an initialized store.

## Select the store key

Every local database process reads exactly one source at startup. Supply `OPENMSP_SECRET` as 64 lowercase hexadecimal digits. On Linux, you can instead set `OPENMSP_SECRET_FILE` to a private file. Unset the unused variable; an empty value still selects that source. If both are set, startup stops before reading the key file or opening the store.

On a trusted Linux host, provision the file for the unprivileged service account outside the data and release directories. A local custodian may materialize the file from its own protected storage. Check ownership and control of the parent directories.

- Use a canonical absolute UTF-8 path.
- Use a dedicated directory with mode `0700`.
- Use a regular file with one link and mode `0400` or `0600`.
- Keep ancestors free of group and other writes, apart from sticky `/tmp` for a private rehearsal.
- Do not use links, including projected secret symlinks.

Supply exactly 64 lowercase hex digits, optionally followed by one LF as printed by `generate-key`. The process reads at most 66 bytes and checks the file and directory again before proceeding. It never asks another provider for a missing key.

For a first installation, keep a separate recoverable copy of the new key. For an existing installation, use the original key. To change how the key is delivered, stop writers, record a [trusted checkpoint](store-recovery.md#record-a-checkpoint) and provision the matching key at a fresh private path. In a clean shell, select that path and the existing store before reopening traffic.

```sh
unset OPENMSP_SECRET
export OPENMSP_SECRET_FILE=/run/openmsp-private/database
./openmsp status
./openmsp verify-store --expect "$TRUSTED_ID"
```

Check the location fingerprint and snapshot. Restart each service and worker with the same key. A running process retains its startup key. On any refusal, preserve the store, restore the prior key source and repeat both checks.

Replacing a file does not rotate the store key or revoke live processes. The adapter receives plaintext key material in process memory. It provides no remote KMS session, non-exportable key operations or backup service.

## Settings

| Setting | Used by | Contract |
| --- | --- | --- |
| Port argument | `demo`, `serve` | 1 to 65,535. Defaults to 3000 on `127.0.0.1`. Open the printed origin for browser forms. Both commands print `http://127.0.0.1` on port 80. Every other port stays explicit, including `:3000`. A different hostname, scheme or port fails the origin check. |
| `OPENMSP_DB` | `init-store`, `status`, `call`, `verify-store`, `serve`, `gateway`, `worker`, `metrics`, `metrics-gateway` | [Absolute SQLite filename](#select-a-database) required for persistent use. No default. |
| `OPENMSP_SECRET` | Local database processes | Inline key from `generate-key`. Omit when using the Linux file option. |
| `OPENMSP_SECRET_FILE` | Local database processes on Linux | Absolute path to a [private file](#select-the-store-key) containing the same key. Omit when using the inline option. |
| `OPENMSP_RUNTIME_PROFILE`, `OPENMSP_RUNTIME_TOKEN` | `serve`, `gateway` | Optional [HTTP process metrics](runtime-metrics.md). Configure both to turn on a separate, authenticated metrics listener. |
| `OPENMSP_KEYS` | `serve`, `gateway` | Required nonempty JSON object mapping each access key to one principal. Restart to change bindings. |
| `OPENMSP_FIXTURE_IDP` | `serve` only | Optional [offline identity evidence](company-sign-in.md). Use a disposable loopback installation and fresh synthetic codes for every start. `gateway` rejects this setting; `demo` ignores it. |
| `OPENMSP_SESSION_SECONDS` | `serve`, `gateway` | Fixed browser lifetime of 60 to 86,400 seconds. Defaults to 28,800. |
| `OPENMSP_LOGIN_POLICY` | `serve`, `gateway` | Optional JSON object. Set `failures` (1 to 50, default 5), `wait_seconds` (1 to 3,600, default 30), `idle_seconds` (1 to 86,400, default 300) and `capacity` (1 to 100,000 tracked browsers, default 4,096). See [retry behavior](workspace.md#retry-a-private-sign-in). |
| `OPENMSP_MAX_SESSIONS` | `serve`, `gateway` | 1 to 100,000 live sessions per process. Defaults to 512. |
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

The probe creates no files or directories. After initialization or recovery the next successful probe returns 200 without a restart. Changing process settings requires a restart. Readiness does not reserve disk space, test future write access or verify every tenant.

## Stop a private Linux listener

For a configured Linux `serve` process with no `OPENMSP_RUNTIME_PROFILE`, stop routing new traffic before sending `SIGTERM` or pressing Ctrl+C. The listener uses the HTTP package's signal-aware polling loop. When it observes the signal, it stops accepting connections and releases idle keep-alives. It allows up to five seconds for pending network activity, including a first request on a connection it already accepted. A client can still connect to the listening socket's backlog until shutdown.

Give the process enough time to finish any synchronous handler and close the store. The five seconds cover the network drain and cannot interrupt a running database call. A clean exit does not prove that every client received a reply.

Reconcile any uncertain command using [its retry policy](commands.md#retry-a-command). Check the original key and [checkpoint](store-recovery.md#record-a-checkpoint) before restarting. This procedure excludes `demo`, paired runtime metrics, `gateway`, workers and other operating systems.

### Verify shutdown on a disposable installation

Use a new isolated [Linux lab](deployment/single-server.md#1-receive-two-selected-builds) with one separately [staged build](deployment/native.md#stage-on-the-build-host), a private memory-backed `/dev/shm`, an unused loopback port 3000 and no inherited OpenMSP settings. Set `volume` to a canonical absolute directory with at least 64 MiB free. Use the independently recorded build selection. Keep the [exercise](../evidence/private-install/drain.py) beside its [installation helper](../evidence/private-install/rehearse.py).

```bash
set -euo pipefail
umask 077
lab=$(mktemp -d "${volume:?select the lab volume}/drain.XXXXXXXX")
printf 'Private lab %s\n' "$lab"
python3 -I -B evidence/private-install/drain.py "$lab" \
  --stage "${STAGE:?}" "${REVISION:?}" "${EXE_SHA:?}" "${MANIFEST_SHA:?}"
```

The exercise signals only its own child. It starts a readiness request and waits for a response on another connection before each signal. Require the idle connection to close and the pending request to return 200 and close for both signals. The final trial times the unfinished connection from signal to end of stream. It allows 4.9 to 5.5 seconds for the five-second drain, including local scheduling delay. After each connection closes, the exercise waits up to ten more seconds for exit zero. Require three matching checkpoints and unchanged database bytes. On failure, retain the lab and keys privately and investigate before returning to service.

## Read the result

- `call` and `request` print a JSON object on success. A command fault normally exits with status 1 and writes a JSON error to standard error. Inspect `code` and `message`. A version conflict needs a fresh read before editing. A [gateway error](transport.md#recover-from-capacity-limits) with `unexpected gateway response` can leave a write's outcome uncertain.
- `rehearse-supplier` exits 1 for a refused step but prints `refused_step`, `reason` and `unchanged` on **standard output**. Inspect the last accepted state before revising the list. A malformed document can fail before replay, with a fault on standard error instead.
- `rehearse-repair` prints its JSON report on standard output. A refused step, invalid file or failed write exits 1 with a fault on standard error. A `503 repair_held` or `503 commit_unknown` fault leaves the file outcome uncertain; read status with the filename before any other step. Do not resend.
- After a lost or ambiguous reply, or a `503 commit_unknown` fault, check the command's [retry policy](commands.md#retry-a-command). For a replayable write sent with an `idempotency_key`, use the same principal, tenant, command, body and key only after confirming the outcome. For an unkeyed write (including `replay`/`omit_secret` sent without an `idempotency_key`) or a `no_receipt` command, check the record, action or lease before acting again. Never automatically retry an uncertain write and never generate or change a key to resolve an uncertain outcome; do not resend a committed command with a fresh key. For `init-store`, a `503 commit_unknown` means the creation outcome is unknown: stop writers, preserve the selected file and check read-only `status` with the original key; do not delete the file or automatically repeat initialization.
- `worker` and `edge` repeat until stopped unless `--once` is present. With `--once`, status 2 means the cycle returned a summary with conditions requiring attention. See [worker counters](worker.md) and [edge results](edge.md). A zero exit can still leave pending work. Inspect the counters and the affected record.
- A session table at capacity refuses new logins with HTTP 503. Expired sessions free space. Restarting the process ends all browser sessions. Restart also reloads static credentials and profile settings.

Start in [main.blood](../main.blood) for CLI dispatch. [Server startup](../gateway/start.blood) selects the demo, local listener or TLS profile. [Session options](../gateway/settings.blood) apply the [server defaults](../adapters/server.blood) and reject invalid overrides before a listener opens. [The HTTP router](../gateway/http.blood) connects browser sessions and [API calls](../gateway/bearer.blood) to the same [command registry](../kernel/operation.blood).

Blood declarations used across application modules are internal implementation interfaces. The [greenfield decision](adr/0002-greenfield.md) permits breaking changes.
