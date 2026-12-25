# OpenMSP in Blood

A native Blood implementation of the OpenMSP control plane under active development. The deployment runs locally and uses Blood's HTTP, SQLite and Merkle packages. Build toward a modern alternative to ServiceNow for service providers and enterprise teams. Start with the outcomes in the [greenfield decision](docs/adr/0002-greenfield.md). This branch is experimental. Do not put production data in it.

## Build

Use [Blood](https://github.com/anomalyco/blood) 0.0.23 with Clang 16 or newer. The package and lockfile pin the toolchain and dependencies.

```sh
blood test
blood check
blood lint
blood build --dev -o openmsp
```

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

Keep the generated 32-byte key in a secret store separate from the database. Losing it makes encrypted content unreadable. Use a new private path for this greenfield format. Existing plaintext databases are rejected. The shell example creates a disposable instance. The CLI assumes direct administrative access to that file.

```sh
export TOKEN="$(./openmsp generate-key)"
export OPENMSP_KEYS="{\"$TOKEN\":{\"actor\":\"ada\",\"role\":\"admin\",\"tenant\":\"acme\"}}"
./openmsp serve 8080
```

With the same token, POST a JSON object to `/rpc/ListWorkItems` with `Authorization: Bearer <token>`. The socket binds to loopback. Each command uses snake_case fields, short uppercase enum names and a single tenant scope. Read the [architecture](docs/architecture.md) for transaction boundaries and operational limits.

See [verification](docs/verification.md) for state models, full checks and counterexamples. Only an owner can bind to `*`. Other roles require a concrete tenant slug. Malformed bindings prevent startup.

See the [service integration guide](docs/protocols.md) for SCIM 2.0 provisioning, CloudEvents alarm ingestion and TM Forum API projections.
