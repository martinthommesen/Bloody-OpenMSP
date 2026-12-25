# OpenMSP in Blood

OpenMSP is a service management workspace for providers and enterprise teams. Request help, triage incidents, route approvals and verify changes from the same local Blood application. The [greenfield decision](docs/adr/0002-greenfield.md) describes its direction as a modern alternative to ServiceNow. This project is experimental. Use synthetic data.

## Build

Use 64-bit Linux, [Blood](https://github.com/anomalyco/blood) 0.0.23, Clang 16 or newer and a threaded OpenSSL 3.5+ build in the 3.x series with development libraries and CLI. The Blood manifest and lockfile pin the language and Blood packages. The host provides OpenSSL for [post-quantum connections](docs/transport.md).

```sh
blood pkg fetch
blood check
blood lint
blood test tests/state --engine native
blood test
blood build --dev -o openmsp
```

## Explore the demo

Run `./openmsp demo 3000` and open [127.0.0.1:3000](http://127.0.0.1:3000/). Start with the [two-role walkthrough](docs/workspace.md). The demo has no external accounts and discards changes on restart.

[Find a runbook or prepare a service request](docs/knowledge.md) from a question. Search results cite the exact revision and passage used.

## Try a private local database

```sh
umask 077
export OPENMSP_SECRET="$(./openmsp generate-key)"
export OPENMSP_DB="$(mktemp -d)/openmsp.db"
./openmsp call CreateTenant '{"slug":"acme","display_name":"Acme"}'
./openmsp call CreateWorkItem '{"tenant_id":"acme","kind":"TROUBLE_TICKET","title":"Lost access","idempotency_key":"first"}'
./openmsp call ListWorkItems '{"tenant_id":"acme"}'
./openmsp call VerifyAuditChain '{"tenant_id":"acme"}'
```

Keep the generated 32-byte key in a secret store separate from the database. Losing it makes encrypted content unreadable. Use a new private path for this greenfield format. The current v7 format rejects plaintext and earlier databases. It requires historical usage evidence, resolved alarm identities, stable retry keys, typed fulfillment plans, connector ownership history and revision-bound agent actions. The shell example creates a disposable instance. The CLI assumes direct administrative access to that file.

```sh
export TOKEN="$(./openmsp generate-key)"
export OPENMSP_KEYS="{\"$TOKEN\":{\"actor\":\"ada\",\"role\":\"admin\",\"tenant\":\"acme\"}}"
./openmsp serve 3000
```

Enter the token in the workspace sign-in form. API clients can POST a JSON object to `/rpc/ListWorkItems` with `Authorization: Bearer <token>`. The socket binds to loopback. Each command uses snake_case fields, short uppercase enum names and a single tenant scope. Read the [architecture](docs/architecture.md) for transaction boundaries and operational limits.

Read the [work lifecycle guide](docs/work.md) for status changes, holds and reopening, or [process an order](docs/orders.md). [Reconcile usage](docs/usage.md) for a current or closed UTC month. Use `./openmsp methods --json` to [find a command](docs/commands.md), its access requirement and whether it writes. See [verification](docs/verification.md) for state models, full checks and counterexamples. Only an owner can bind to `*`. Other roles require a concrete tenant slug. Malformed bindings prevent startup.

## Run background work

[Run a worker](docs/worker.md) for [service deadlines](docs/deadlines.md), [on-call response](docs/on-call.md), [approved tool calls](docs/tool-workers.md), order fulfillment and subscription delivery. See [agent actions](docs/actions.md) for independent votes, tool dispatch and temporary support access. [Verify incident recovery](docs/recovery.md) before resolving alarms. Start with `./openmsp worker worker.json --once`. Without approved peers it runs only local work. Run a [zone worker](docs/edge.md) to pull reviewed actions from the gateway without a local database.

## Connect remotely

Use the [mutual TLS guide](docs/transport.md) to provision a gateway and client. The remote path requires ML-KEM-1024, ML-DSA-87 and AES-256-GCM. Use `./openmsp request client.json ListWorkItems` with `OPENMSP_TOKEN` on a provisioned client. Keep the local HTTP listener on trusted loopback.

See the [service integration guide](docs/protocols.md) for SCIM 2.0 provisioning, CloudEvents alarm ingestion and TM Forum API projections.
