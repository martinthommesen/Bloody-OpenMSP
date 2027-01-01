# Recover an approved order and a closed bill

An order approver loses the reply. After a database restart, the order must still point to **one** work item. Its private attachment must remain private. A separate billing approval closes a USD 28.01 bill, and a synthetic accounting receipt advances from pending to accepted exactly once. Nothing leaves the machine. The application and workers still use v25.

## Run the comparison

Follow the [private runner build](record-linux.md#exercise-the-private-database) with the two locked package fetches and an exported private `BLOOD_PKG_CACHE`. Use the repository compiler, an unprivileged Linux x86-64 account and sealed local PostgreSQL 17.12 and 18.7 prefixes. Finish other tests in the checkout first. Run serially from the root, replacing the example binary directories:

```sh
for bin in /opt/pgsql17/bin /opt/pgsql18/bin; do
  for trial in business business-16 business-64; do
    env -i PATH="$(dirname "$(command -v blood)"):/usr/bin:/bin" HOME="$HOME" \
      TMPDIR="${TMPDIR:-/tmp}" LC_ALL=C TZ=UTC BLOOD_TOOLCHAIN_AUTO=0 \
      BLOOD_NO_VERDICT_CACHE=1 BLOOD_PKG_CACHE="$BLOOD_PKG_CACHE" \
      timeout --kill-after=15s 1350s .agents/skills/bin/pgcheck "$bin" "$(id -un)" "$trial" || exit 1
  done
done
```

Do not pass a socket, database, store or credentials. Each run creates a new disposable cluster and encrypted fixtures. Follow the [interruption procedure](postgres-runner.md#if-the-runner-is-interrupted). Require exit 0, removal of both announced private paths, four group counters, `BUSINESS_FRESH` and `BUSINESS_REOPEN` for the requested team count, and exactly one final line:

```text
PostgreSQL business trial passed. Fresh and reopened native runs each executed=1 passed=1 failed=0 skipped=0 refused=0 cached=0
```

The [runner](../../.agents/skills/guide-setup/postgres_business.blood) separately checks the physical inventory as database owner, the three generations and the digest of the sealed source and all stored rows across restart. The database owner is not an external witness.

## What actually changes

The [credit trial](record-credit.md) assigns stock and reserves funds. Loading an order, service link or commercial agreement as evidence for that decision does not test a change to it. This [second fixture](../../tests/postgres/business_fixture.blood) drives the following commands through both v25 and PostgreSQL:

| Domain | Change and evidence | Boundary |
| --- | --- | --- |
| Access and identity | Grant a requester site access, read the site, revoke the grant and check that access ends. West creates a sealed subject, resolves it and rejects a changed retry. | The caller supplies an authenticated principal. No sign-in, directory enrollment or provider edit. |
| Assets and inventory | Register an inventory source and create the initial expected inventory for an installed unit. Read the position and reject a stale manifest. | Purchase, receipt, installation and activation are v25 setup. Assignment from stock is in the credit trial. |
| Configuration and service links | Register two resources, one bound to the unit. Register a service, add the second resource as an alternative and check two topology links and a saved revision. Store service and resource assertions and their `REALIZED_BY` edge. Read back the subgraph. | Small graph, not arbitrary traversal or a discovery feed. |
| Orders and approval | A requester orders two cold-storage units. A manager sees NOK 23.00 per unit and approves. Reject the buyer's attempt and a stale decision. Check the resulting work item. | The offering, provider blueprint and plan already exist. Approval is not fulfillment. |
| Private evidence | Upload three bytes to the new work item, issue an owner download link and read the bytes. The requester gets 404 for a link. | No deletion or large-file trial. |
| Commercial and financial | Create a separate USD subscription, record three units of usage, propose a credit, refuse self-approval and approve independently. Preview and issue four bill lines. Prepare a transfer, confirm it and check both immutable receipt events. | Not a settlement, supplier agreement edit or amendment to the NOK order. |
| Incidents and jobs | The [incident trial](record-incident.md) and credit trial exercise resolution and pending delivery records. | Not part of this profile. The [ticket snapshot](https://github.com/martinthommesen/Bloody-OpenMSP/issues/628) and [queue page](https://github.com/martinthommesen/Bloody-OpenMSP/issues/629) are separate v25 paths. |

## What a command may read or write

The private `business-qualification/1` [selection](../../adapters/database/postgres/business_selection.blood) admits at most **64 current company records combined**, not 64 per group. Every command opens sites, grants and subjects. Plant adds assets, inventory, resources, services and assertions. Charges adds plans, subscriptions, usage, adjustments, bills and transfer history. Orders also needs those commercial rows, plus the offering, catalog keys, orders, work items, attachments, blobs and at most eight provider blueprints. A storefront row alone does not authorize an order. The provider catalog is read-only.

The [adapter](../../adapters/database/postgres/business.blood) verifies the private layout and encrypted source header, selects company and provider scopes and checks current authority. Writes take the company checkpoint lock and repeat authorization before dispatch. Ordered keys and content digests in the encrypted checkpoint bind the selection. Each write checks its expected sequence of changes against the journal, then stores the records, order entries, journal, keyed reply and next checkpoint in one transaction. Oversized selections, missing dependencies and unsupported commands fail rather than returning a truncated graph.

For each of **revocation, service revision, order approval and transfer confirmation**, the [race](../../tests/postgres/business_race.blood) first stages the changes, triggers a SQL failure and verifies rollback. Neither observation nor locked replay may submit a missing command. A second attempt holds the lock while a distinct key competes. Check the wait before and after West commits a new site. The rival must lose with `40001`. Send the winner's `COMMIT` without consuming its response, then recover the exact result by observation and locked replay.

[After restart](../../tests/postgres/business_live.blood), compare successful calls again under current authority. An ended grant cannot be reissued (409), the site is no longer visible (403), a closed month cannot be previewed (409), and the original preparation cannot supersede the confirmed receipt (409). These match v25. Verify Acme generation 20, West 6 and provider 1. Reconcile rows, journal and keyed replies. West's separately encrypted subject has fresh randomness: compare the resolved identity, original journal prefix, retry fingerprint and actual stored audit tail, not ciphertext equality between two independent writes.

## Measured work

The counters cover 39 Acme calls: 19 committed changes, 10 successful reads and 10 expected refusals. They include in-transaction qualification, header, authority, checkpoint, selected rows and SQL results. They exclude connection setup, `BEGIN`, `COMMIT`, full import and readback, census queries, forced rollback attempts, rivals, West, subject checks and recovery calls. `rows` and `bytes` count returned rows and text field bytes. `scans` and `fetches` count transaction-local sequential and index tuples on the record leaves. `sealed` counts new encrypted values of changed rows, not wire, index, WAL or disk bytes.

One Blood 0.0.23 Linux x86-64 sweep gave these results on **both** versions. Byte columns show **0 or 16 / 64** extra unrelated Acme teams. All other counts were unchanged. No sequential record tuples or deletes were observed.

| Group | Calls / writes / refused | Queries | Rows | Index tuples | Inserts / updates | Returned bytes | Changed sealed bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Access | 6 / 2 / 3 | 84 | 81 | 52 | 8 / 3 | 46,117 / 46,117 | 9,693 / 9,693 |
| Plant | 12 / 7 / 2 | 275 | 266 | 185 | 42 / 8 | 167,306 / 167,306 | 42,494 / 42,494 |
| Orders | 10 / 3 / 3 | 229 | 224 | 170 | 19 / 4 | 182,350 / 182,350 | 23,825 / 23,829 |
| Charges | 11 / 7 / 2 | 255 | 246 | 174 | 37 / 9 | 187,650 / 187,670 | 55,038 / 55,078 |
| Total | 39 / 19 / 10 | 843 | 817 | 581 | 106 / 24 | 583,423 / 583,443 | 131,050 / 131,094 |

`blocked_ns` measures only West's connection and command between two observations of the rival's lock wait. The companies occupy distinct hash partitions. These are single observations on a shared host, not total wait times, percentiles or evidence of fairness for companies sharing a partition.

| PostgreSQL | Extra teams | Access (ms) | Plant (ms) | Orders (ms) | Charges (ms) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 17.12 | 0 | 19.7 | 28.4 | 25.9 | 20.0 |
| 17.12 | 16 | 27.7 | 25.0 | 22.6 | 24.3 |
| 17.12 | 64 | 31.6 | 20.6 | 20.4 | 21.9 |
| 18.7 | 0 | 63.3 | 25.3 | 42.6 | 55.2 |
| 18.7 | 16 | 57.4 | 29.6 | 31.7 | 55.7 |
| 18.7 | 64 | 60.7 | 24.2 | 88.3 | 27.0 |

## What still blocks a wider rollout

The business layout also refuses a completed order with two `ClaimOrderStep` lock deletions. The [held evidence drill](record-held.md) can retain those deletions, one enrolled responder and a pending notification together. It cannot make that copy writable. The [credit drill](record-credit.md) checks the completed order's published steps and paired lock releases before using the order as evidence.

The [copy probes](../../tests/postgres/business_limits.blood) stage and authenticate the populated three-owner v25 fixture, including a subject, attachment, order, closed bill and accepted receipt, then roll back. Adding a TMF621 subscription with a pending job causes the business profile to refuse the copy. The alarm job index accepts only active TMF642 hubs. Company sign-in enrollment also prevents importing this directory. Each probe verifies an unchanged source and empty target after disconnect. A successful test of an admitted copy is **not** a [complete installation transfer](https://github.com/martinthommesen/Bloody-OpenMSP/issues/648). Mixed dependencies, writer fencing, outstanding effects, activation, reverse reconciliation and safe rollback remain required.

For [stored workload selection](https://github.com/martinthommesen/Bloody-OpenMSP/issues/654), the small fixture exercises real encrypted rows and representative operations. A separate 64-node assertion fixture stages and reads back; adding node 65 refuses import. The index bounds growth in unrelated teams here, not every other family. Full transfer and reconciliation still walk the store. Larger indexed selections, mixed jobs, load accounting and capacity evidence remain outstanding. Keep [production selection closed](../adr/0006-record-storage.md#conditions-for-cutover).

## Offline checks

```sh
blood test tests/state/record_business.blood tests/postgres/business_fixture.blood tests/postgres/business_live.blood --engine native
(cd .agents/skills && blood test guide-setup/postgres_model.blood --engine native)
```

The [finite model](../../tests/state/record_business.blood) requires exhaustive `Proved` for three states and 12 generated edges over grant, withdrawal, view and foreign scope. It does not prove SQL isolation, cryptography or durability. Offline tests validate the model, bounds, reference commands and runner controls; they do not exercise a live server.
