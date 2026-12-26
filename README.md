# OpenMSP in Blood

OpenMSP is a service management workspace for providers and enterprise teams. Request help, triage incidents, route approvals and verify changes from the same local Blood application. The [greenfield decision](docs/adr/0002-greenfield.md) describes its direction as a modern alternative to ServiceNow. This project is experimental. Use synthetic data.

Start with the [product guide](PRODUCT.md) and [company overview](docs/overview.md). Use the [runtime guide](docs/runtime.md) to choose a process, [company metrics](docs/operations-metrics.md) to observe service health, [glossary](GLOSSARY.md) to distinguish the main records and [architecture guide](docs/architecture.md) to follow a transaction. Read [AGENTS.md](AGENTS.md) before changing or reviewing the repository.

## Build

Start with the [Linux, macOS and Windows contributor guide](docs/development.md). Install [Blood](https://github.com/anomalyco/blood) 0.0.23, Clang 16 or newer and a threaded OpenSSL 3.5+ build in the 3.x series with development libraries and CLI. The [manifest](package.blood) and [lockfile](package.lock) pin the language and Blood packages. On Linux [select a private toolchain](docs/toolchain.md) before building. The host provides OpenSSL for [post-quantum connections](docs/transport.md).

```sh
blood run .agents/skills/check.blood
```

Run the command from the checkout root. It checks, tests and builds both packages. See [shorter checks and outputs](docs/development.md#build-and-test) to test the host or just one package. In PowerShell, start the demo with `.\openmsp.exe demo 3000`. The [Windows example](docs/development.md#try-a-private-store-in-powershell) also shows how to pass JSON and select a database.

## Explore the demo

Run `./openmsp demo 3000` and open [127.0.0.1:3000](http://127.0.0.1:3000/). Try the [four sample accounts](docs/workspace.md#compare-two-companies). See a branch stay connected on backup radio and a cold store open a case when the temperature rises. All four accounts share a disposable workspace that resets on restart.

[Find a runbook or prepare a service request](docs/knowledge.md) from a question. Search results cite the exact revision and passage used.

## Try a private local database

Run these commands from the repository root in a new shell. They create a disposable encrypted store, add one tenant and open a ticket. For examples that expect an empty tenant, stop just after `CreateTenant`.

```sh
umask 077
export OPENMSP_SECRET="$(./openmsp generate-key)"
export OPENMSP_DB="$(mktemp -d)/openmsp.db"
./openmsp call CreateTenant '{"slug":"acme","display_name":"Acme"}'
./openmsp call CreateWorkItem '{"tenant_id":"acme","kind":"TROUBLE_TICKET","title":"Lost access","idempotency_key":"first"}'
./openmsp call ListWorkItems '{"tenant_id":"acme"}'
./openmsp call VerifyAuditChain '{"tenant_id":"acme"}'
```

Check for `INC-1` in `work_items` and `chain_intact` set to `true`. Running the same `CreateWorkItem` again replays its receipt. Local `call` has owner authority. Keep the random 32-byte key separate from the database. Losing it makes encrypted content unreadable. Use a fresh path for an [unsupported store format](docs/architecture.md#storage-protection). [Check a backup](docs/store-recovery.md) with `./openmsp verify-store` before resuming work.

To use the same ticket in the browser, stop the demo first. Start the server from this shell.

```sh
export TOKEN="$(./openmsp generate-key)"
export OPENMSP_KEYS="{\"$TOKEN\":{\"actor\":\"ada\",\"role\":\"admin\",\"tenant\":\"acme\"}}"
./openmsp serve 3000
```

Enter the value of `TOKEN` in the [workspace sign-in form](http://127.0.0.1:3000/). This example signs in as the Acme administrator. Keep the key out of URLs, logs and screenshots. API clients can POST `{}` to `/rpc/ListWorkItems` with `Authorization: Bearer <token>`. The development server binds to loopback. Use the [command guide](docs/commands.md) for access, retry behavior and field naming.

Read the [work lifecycle guide](docs/work.md) for status changes, holds and reopening, or [process an order](docs/orders.md). [Reconcile usage](docs/usage.md) for a current or closed UTC month. [Find a command by task](docs/reference.md) or [inspect the registry](docs/commands.md) with `./openmsp methods --json`. To make a change, [trace the ticket and its retry](docs/commands.md#trace-a-request) from the route to the database, then run the focused tests. See [verification](docs/verification.md) for state models, full checks and counterexamples.

## Run background work

[Manage sites](docs/sites.md#in-the-workspace) across departments, grant temporary access and review [equipment health](docs/monitoring.md).

[Run a worker](docs/worker.md) for [service deadlines](docs/deadlines.md), [on-call response](docs/on-call.md), [approved tool calls](docs/tool-workers.md), order fulfillment and subscription delivery. See [agent actions](docs/actions.md) for independent votes, tool dispatch and temporary support access. [Verify incident recovery](docs/recovery.md) before resolving alarms. Start with `./openmsp worker worker.json --once`. Without approved peers it runs only local work. Run a [zone worker](docs/edge.md) to pull reviewed actions from the gateway without a local database.

## Connect remotely

Use the [mutual TLS guide](docs/transport.md) to provision a gateway and client. The remote path requires ML-KEM-1024, ML-DSA-87 and AES-256-GCM. Use `./openmsp request client.json ListWorkItems` with `OPENMSP_TOKEN` on a provisioned client. Keep the local HTTP listener on trusted loopback.

See the [service integration guide](docs/protocols.md) for SCIM 2.0 provisioning, CloudEvents alarm ingestion and TM Forum API projections.
