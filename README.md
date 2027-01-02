# OpenMSP in Blood

OpenMSP is a service management workspace for providers and enterprise teams. Request help, triage incidents, route approvals and verify changes from the same local Blood application. The [greenfield decision](docs/adr/0002-greenfield.md) describes its direction as a modern alternative to ServiceNow. This project is experimental. Use synthetic data.

- **See what changed.** Read the [changelog](CHANGELOG.md) for features, fixes, security changes and breaking changes since the first commit. [Identify your build and rehearse a patch](docs/release-continuity.md).
- **Assess the platform.** Read the [repository-side assessment](docs/assessment.md) of delivered main-branch outcomes, bounded evidence, open issues and remaining human and external checks.
- **Explore the product.** Start with the [company overview](docs/overview.md), [service scenarios](docs/service-platform.md) and [glossary](GLOSSARY.md). [Review an accepted service](docs/service-decisions.md) with a customer, compare a change or renewal, rehearse an exit and check an outcome fee.
- **Track MSP qualification.** Follow the [managed service provider map](docs/msp-qualification.md) for the carrier-outage trial, six decisions and 34 delivery tickets, separating merged evidence, simulations and pending human steps.
- **Run a workspace.** [Choose a process](docs/runtime.md), [identify what to back up or reconnect](docs/dependencies.md) and [monitor a company](docs/operations-metrics.md). See [which duties stay with the MSP](docs/adr/0007-support-boundary.md) when evaluating advisory support.
- **Evaluate an MSP partner.** Compare [partner certification options](docs/partner-certification.md) for onboarding, shared outages, failed upgrades and escalation. No partner program or credential exists yet; owner decisions require human authorization.
- **Plan a private server.** [Compare measured queue latency, upgrade and recovery times with a dated monthly budget](docs/deployment/single-server-reference.md), check the tested host, topology and synthetic workload, and record two independent operator repetitions.
- **Make a change.** [Propose work without repository access](CONTRIBUTING.md#propose-a-change-without-repository-access) and [rehearse the synthetic exercise](docs/verification/contributor-route.md#controlled-synthetic-exercise), [follow a transaction](docs/architecture.md) or [start a contributor branch](CONTRIBUTING.md#start-a-change).
- **Review a release change.** [Classify a consequential change](docs/release-review.md), record checks, independent approval and operator acceptance, and [rehearse the rule on a disposable change](docs/verification/review-rehearsal.md).

## Build

Reviewing an external change? [Inspect it and isolate checks](CONTRIBUTING.md#review-external-changes-safely) before setup or commands.

Start with the [Linux, macOS and Windows contributor guide](docs/development.md). Install [Blood](https://github.com/anomalyco/blood) 0.0.30, Clang 16+ on x64 or Apple Clang 17+ (upstream Clang 18+) on Apple Silicon, and a threaded OpenSSL 3.5+ build in the 3.x series with development libraries and CLI. The [manifest](package.blood) and [lockfile](package.lock) pin the language and Blood packages. On Linux install the [libpq development files and private toolchain](docs/toolchain.md) before building. The host provides OpenSSL for [post-quantum connections](docs/transport.md).

```sh
blood run .agents/skills/check.blood
```

Run the command from the checkout root in Bash or PowerShell. It checks, tests and builds both packages. See [shorter checks and outputs](docs/development.md#build-and-test) to check your computer or one package at a time.

## Explore the demo

| Terminal | Start the demo | Try a private store |
| --- | --- | --- |
| Bash on Linux or macOS | `./openmsp demo 3000` | [Bash walkthrough](#try-a-private-local-database) |
| PowerShell 7.4+ on Windows | `.\openmsp.exe demo 3000` | [PowerShell walkthrough](docs/development.md#try-a-private-store-in-powershell) |

Open [127.0.0.1:3000](http://127.0.0.1:3000/) and try the [four sample accounts](docs/workspace.md#compare-two-companies). See a branch stay connected on backup radio and a cold store open a case when the temperature rises. The accounts share a disposable workspace that resets on restart. Stop the demo with Ctrl+C.

[Find a runbook or prepare a service request](docs/knowledge.md) from a question. **Knowledge** search, **Get help** and **Related reading** show the revision they cite. If the article has changed, review the latest instructions before acting.

[Rehearse an incident queue migration](docs/incident-queue.md) with a synthetic export. Check one company's mappings, missing records and file coverage without creating tickets or starting a worker.

## Try a private local database

To check a build before selecting a store, run the [disposable runtime check](docs/deployment/verify-runtime.md). The [database profile decision](docs/database-profiles.md) records the selected v25 store, tested PostgreSQL limits and unavailable profiles. You can [stage a Linux release](docs/deployment/native.md) for a host without a compiler, [build a disconnected container](docs/deployment/oci.md) and [check it on Kubernetes](docs/deployment/kubernetes.md).

On Linux, [keep a private workspace across restarts](docs/private-install.md) or [time a single-server installation, compatible upgrade and rollback](docs/deployment/single-server.md) with two staged builds.

In Bash, start in the checkout root with a fresh shell. On Windows, follow the [same exercise in PowerShell](docs/development.md#try-a-private-store-in-powershell). Both examples create a disposable encrypted database for Acme and submit the same ticket twice. For a guide that needs an empty tenant, stop after `CreateTenant`.

**Existing installation?** Use the [matching build](docs/store-formats.md#check-an-existing-installation) with the original absolute `OPENMSP_DB` filename and the original [store key](docs/runtime.md#select-the-store-key). If the file is missing, check the mount and path before resuming traffic. Never initialize a replacement to clear a failed check.

This build uses **v25** with [indexed execution traces](docs/architecture.md#execution-trace-records). There is no migration from v24 or from earlier v25 layouts. Keep the original database and matching executable together and protect the key separately. To try this build, use a new path and key as shown below.

```sh
set -e
umask 077
unset OPENMSP_SECRET_FILE
store=$(mktemp -d)
[[ $store == /* ]] || store="$PWD/$store"
OPENMSP_SECRET=$(./openmsp generate-key)
export OPENMSP_SECRET
export OPENMSP_DB="$store/openmsp.db"
./openmsp init-store
./openmsp status
./openmsp call CreateTenant '{"slug":"acme","display_name":"Acme"}'
ticket='{"tenant_id":"acme","kind":"TROUBLE_TICKET","title":"Lost access","idempotency_key":"first"}'
./openmsp call CreateWorkItem "$ticket"
./openmsp call CreateWorkItem "$ticket"
./openmsp call ListWorkItems '{"tenant_id":"acme"}'
./openmsp call VerifyAuditChain '{"tenant_id":"acme"}'
```

Both calls return `INC-1`. The second call replays the first receipt. Check for one ticket in `work_items` and `chain_intact` set to `true`. Local `call` has owner authority. Keep the random 32-byte key separate from the database. Losing it makes encrypted content unreadable. If the [store format is unsupported](docs/store-formats.md#when-the-format-check-fails), preserve the original and [verify a copy](docs/store-recovery.md) with its matching build and key. Use an unused path for a new installation.

To open the ticket in your browser, stop the demo and keep this shell open. Generate a separate sign-in key for the Acme administrator. Have `TOKEN` ready to enter before starting the server. Keep it out of URLs, logs and screenshots.

```sh
TOKEN=$(./openmsp generate-key)
export OPENMSP_KEYS="{\"$TOKEN\":{\"actor\":\"ada\",\"role\":\"admin\",\"tenant\":\"acme\"}}"
```

Run `./openmsp serve 3000` in the same terminal. Enter the key in the [local sign-in form](http://127.0.0.1:3000/) and find `INC-1`. API clients can POST `{}` to `/rpc/ListWorkItems` with `Authorization: Bearer <token>`. Use the exact loopback address shown by the server. [Check sign-in and browser settings](docs/workspace.md#retry-a-private-sign-in) if the page returns to sign-in. Stop the server with Ctrl+C. Closing the shell clears its variables and leaves the disposable database on disk.

Read the [work lifecycle guide](docs/work.md) for status changes, holds and reopening, [record an operational decision](docs/operational-reviews.md) or [process an order](docs/orders.md). [Reconcile usage](docs/usage.md) for a current or closed UTC month. [Find a command by task](docs/reference.md) or [inspect the registry](docs/commands.md) with `./openmsp methods --json`. To make a change, [trace the ticket and its retry](docs/commands.md#trace-a-request) from the route to the database, then run the focused tests. See [verification](docs/verification.md) for state models, full checks and counterexamples.

## Run background work

[Manage sites](docs/sites.md#in-the-workspace) across departments, grant temporary access and review [equipment health](docs/monitoring.md). [Hand a site to support](docs/readiness.md) with lead approval and customer sign-off.

[Run a worker](docs/worker.md) for [service deadlines](docs/deadlines.md), [on-call response](docs/on-call.md), [approved tool calls](docs/tool-workers.md), order fulfillment and subscription delivery. See [agent actions](docs/actions.md) for independent votes, tool dispatch and temporary support access. [Verify incident recovery](docs/recovery.md) before resolving alarms. Start with `./openmsp worker worker.json --once`. Without approved peers it runs only local work. Run a [zone worker](docs/edge.md) to pull reviewed actions from the gateway without a local database.

## Connect remotely

Use the [mutual TLS guide](docs/transport.md) to provision a gateway and client. The remote path requires ML-KEM-1024, ML-DSA-87 and AES-256-GCM. Use `./openmsp request client.json ListWorkItems` with `OPENMSP_TOKEN` on a provisioned client. Keep the local HTTP listener on trusted loopback.

See the [service integration guide](docs/protocols.md) for SCIM 2.0 provisioning, CloudEvents alarm ingestion and TM Forum API projections.

[Check the four connections](docs/interoperability.md) before planning a trial. Trace a synthetic carrier outage through Chrome to one simulated desk update, then check the reproducible compatibility record that keeps end-to-end support open until real installations pass.
