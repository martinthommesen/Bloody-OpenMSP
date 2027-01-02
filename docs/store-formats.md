# Choose the right store for a build

The [current build](../kernel/encryption.blood) reads and writes `openmsp/v25/aes-256-gcm`. Keep a live comparison, open approval or unfinished order on its original build until review is complete.

| What you need | Safe next step |
| --- | --- |
| A disposable store for development | Select an unused absolute filename in a private directory, generate a fresh key and run `init-store` once. Follow the [Bash](../README.md#try-a-private-local-database) or [PowerShell](development.md#try-a-private-store-in-powershell) example. |
| An existing installation | Use the build that created the store. Supply its original absolute path and key to each process. If your build supports it, run [`status`](runtime.md#check-readiness) before starting work. Skip initialization. |
| A copy of an existing store | Keep the matching executable and original key. [Check the copy](store-recovery.md) against the snapshot ID recorded at backup. |
| A store that reports an unsupported format | Stop. Preserve the file, record the build that created it and keep its key separately. Open the preserved copy only with its matching build. Use a separate store for the new build. |

The [greenfield policy](adr/0002-greenfield.md) permits breaking changes. OpenMSP rejects an incompatible format. Never edit the format label or replace an unreadable store at the same path.

## When the format check fails

If `status` or `verify-store` reports `409 aborted` with `unsupported store format`, stop writers. The selected file may belong to a different build or its contents may be damaged. Preserve the file and any sidecars together. Keep the original key separate. Do not run `init-store`.

Confirm the original installation path, mount and build from independent records. Use the matching build and key to [verify a separate, consistent copy](store-recovery.md) against its recorded snapshot ID. Check the expected company, first incident and latest accepted revision before resuming. If verification fails or later writes are unaccounted for, keep both copies and investigate. A new store starts empty.

## Check an existing installation

Current v25 partitions require the [work item file index](attachments.md#store-compatibility), trace heads and monthly token balances. The [indexed trace layout](architecture.md#execution-trace-records) also uses a distinct authenticated provider directory and a `trace_records` table. Earlier builds can report the same v25 label without these structures. The new and earlier directory readers reject one another's seals. Keep the matching executable and key with each existing store. Choose a new private path and key for this build; do not mix readers or copy individual tables.

The [incident and service credit rehearsal](verification/store-format.md) uses two pinned builds and disposable data. It tests an explicit logical handoff, not a way to open an incompatible database. A return to the older copy would lose a later edit.

Early v24 builds predate `status`. If your matching build lacks this command, follow its own recovery instructions.

`status` checks the provider directory. A newly initialized store and a populated one can both report `initialized: true` and `ready: true`. As the local owner, use the original `OPENMSP_DB` and keep the [selected key source](runtime.md#select-the-store-key) for this read-only Bash check. Replace `acme` with the expected company ID and keep the company settings private.

```sh
./openmsp status &&
  ./openmsp call GetTenant '{"tenant_id":"acme"}'
```

A matching `tenant.id` in the [company result](reference/organization.md#gettenant) confirms only that the directory contains the company. A suspended company or one with no sites can still match. If either command fails or the company is missing, stop and check the mount, path and key. Never initialize a replacement to clear the error.

A matching company ID cannot identify a backup. [Verify the restored copy](store-recovery.md#record-a-checkpoint) against the trusted snapshot ID before any writes. Store readiness cannot tell you whether workers are making progress. After [reconciliation](store-recovery.md#before-resuming-work), check [worker cycle counters](worker.md#read-cycle-counters) separately. Running a worker even once can change records and contact configured peers.

## Keyed TMF PATCH receipt upgrade

The store format remains `openmsp/v25/aes-256-gcm`, but the keyed TM Forum PATCH receipt fingerprint changed from the old command document (including internal adapter fields and the derived revision) to the stable external request binding. An existing v25 receipt written by an older build under the same key therefore does not match this build's fingerprint and may return 409 instead of replaying. This is a closed fingerprint conflict, not store corruption; no old-fingerprint compatibility shim, historical-version guess or automatic migration is provided. Reconcile the original request against the matching build/store before taking further action. Never repeat an old keyed TMF PATCH under a new key without reconciliation, because doing so can create a second revision or event. Keep the matching build and store available to read the original saved result.

## What changed in each format

This history explains why each change required a fresh store. There is no migration command.

| Version | Evidence the format preserves |
| ---: | --- |
| 25 | [Service decisions](service-decisions.md) reserve approved credits against a specific issued line. A v24 reader would omit that reservation from the remaining balance. |
| 24 | [Site onboarding](readiness.md) records the designated lead's decision over the precise installation and support scope before customer sign-off. |
| 23 | [Action roles](actions.md#worker-contract) distinguish who proposed and dispatched an action, including after a lost reply. |
| 22 | [Secondary keys](../kernel/lookups.blood) connect work, catalog and inventory lookups to the current records. The audit compares both representations. |
| 21 | [Sparse observation blocks](shadow.md#how-evidence-is-stored) distinguish recorded comparisons from missing intervals. |
| 20 | An [active alarm](protocols.md#report-an-alarm) follows the resolved resource through an alias change. Its receipt still binds the submitted name. |
| 19 | [Custody changes](assets.md) track room and rack occupancy through transfers, storage and disposal. |
| 18 | [Temporary access decisions](actions.md) bind the acting role, policy revision and operator assignment. |
| 17 | [Operator assignments](administration.md#assign-a-provider-operator) account for suspension even after a company becomes active again. |
| 16 | [Measurement history](telemetry.md#how-history-is-stored) uses columns inside the encrypted partition. |
| 15 | [Reversals](subscriptions.md#reverse-an-issued-line) identify the original charge and service term so the remaining amount can be checked. |
| 14 | [Retry pages](architecture.md#retry-receipts) hold saved replies in separate authenticated pages. |
| 13 | [Sealed journal segments](architecture.md#journal-segments) retain their checkpoint in the active partition. |
| 12 | Purchased plans retain the original duration and [included entitlements](entitlements.md) even when the offer changes. |
| 11 | [Parallel monitoring](shadow.md) records which lane each monitor supplies and the reference mode used for each report. |
| 10 | [Orders](site-orders.md) pin the field titles the buyer saw. The signed [handover](readiness.md) includes shared resource connections. |

When changing a stored record, review its authentication context, [restore checks](../tests/store_audit/recovery.blood) and readers that depend on it. Check both directions with disposable stores. An incompatible reader or writer should fail without changing the original bytes.
