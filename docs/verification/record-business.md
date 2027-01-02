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

One native case covers the full phase, including rebuilding the v25 reference and its unrelated teams. Each case has 120 seconds inside the existing 480-second build and execution limit. Each database transaction still has a 30-second limit, each statement 15 seconds and each lock wait 5 seconds. The controller polls for the competing writer’s lock wait up to 200 times. It checks the two-second polling budget after each unsuccessful poll.

Do not pass a socket, database, store or credentials. Each run creates a new disposable cluster and encrypted fixtures. Follow the [interruption procedure](postgres-runner.md#if-the-runner-is-interrupted). Require exit 0 and removal of both announced private paths. On stdout check the four group counters, `BUSINESS_ORDER_READ`, `BUSINESS_FRESH` and `BUSINESS_REOPEN` for the requested team count. On stderr require the following success line exactly once. Merging the two streams can change their order.

```text
PostgreSQL business trial passed. Fresh and reopened native runs each executed=1 passed=1 failed=0 skipped=0 refused=0 cached=0
```

Look for `first_site=recovered missing_checkpoint=refused stale_directory=refused mixed_source=refused` on the fresh run and `first_site=replayed` on reopen. Require `rollback=5` and `unread=5` on the fresh run. Each count covers West’s first site and the four contested Acme commands. The [runner](../../.agents/skills/guide-setup/postgres_business.blood) separately checks the physical inventory as database owner, the three generations and the digest of the entire source row and all stored records across restart. The database owner is not an external witness.

## What actually changes

The [credit trial](record-credit.md) assigns stock and reserves funds. Loading an order, service link or commercial agreement as evidence for that decision does not test a change to it. This [second fixture](../../tests/postgres/business_fixture.blood) drives the following commands through both v25 and PostgreSQL:

| Domain | Change and evidence | Boundary |
| --- | --- | --- |
| Access and identity | Grant a requester site access, read the site, revoke the grant and check that access ends. West registers its first site after transfer, creates a sealed subject, resolves it and rejects a changed retry. | The caller supplies an authenticated principal. No sign-in, directory enrollment or provider edit. |
| Assets and inventory | Register an inventory source and create the initial expected inventory for an installed unit. Read the position and reject a stale manifest. | Purchase, receipt, installation and activation are v25 setup. Assignment from stock is in the credit trial. |
| Configuration and service links | Register two resources, one bound to the unit. Register a service, add the second resource as an alternative and check two topology links and a saved revision. Store service and resource assertions and their `REALIZED_BY` edge. Read back the subgraph. | Small graph, not arbitrary traversal or a discovery feed. |
| Orders and approval | A requester orders two cold-storage units. A manager sees NOK 23.00 per unit and approves. Reject the buyer's attempt and a stale decision. Check the resulting work item. | The offering, provider blueprint and plan already exist. Approval is not fulfillment. |
| Private evidence | Upload three bytes to the new work item, issue an owner download link and read the bytes. The requester gets 404 for a link. | No deletion or large-file trial. |
| Commercial and financial | Create a separate USD subscription, record three units of usage, propose a credit, refuse self-approval and approve independently. Preview and issue four bill lines. Prepare a transfer, confirm it and check both immutable receipt events. | Not a settlement, supplier agreement edit or amendment to the NOK order. |
| Incidents and jobs | The [incident trial](record-incident.md) and credit trial exercise resolution and pending delivery records. | Not part of this profile. The [ticket snapshot](https://github.com/martinthommesen/Bloody-OpenMSP/issues/628) and [queue page](https://github.com/martinthommesen/Bloody-OpenMSP/issues/629) are separate v25 paths. |

## What a command may read or write

The private `business-qualification/2` [selection](../../adapters/database/postgres/business_selection.blood) admits at most **64 selected company dependencies combined**. Unrelated teams, service revisions, asset events, purchases and purchase receipts stay in the store outside this selection. Every command opens sites, grants and subjects. Plant adds assets, inventory, resources, services and assertions. Charges adds plans, subscriptions, usage, adjustments, bills and transfer history. Orders also needs those commercial rows, plus the offering, catalog keys, orders, work items and at most eight read-only provider blueprints.

The encrypted checkpoint binds file metadata and blobs in a separate ordered selection under the same 64-record limit. `GetSiteOrder` skips that selection. Other order commands still open it, including writes and file requests. Full transfer and recovery verify both selections. During fresh and reopened readback the [refusal controls](../../tests/postgres/business_limits.blood) change copies of the selections in memory. A stale order digest, stale file digest or missing blob address must each produce 409 before dispatch.

The [adapter](../../adapters/database/postgres/business.blood) verifies the private layout and sealed source identity, selects company and provider scopes and checks current authority. Writes take the company checkpoint lock and repeat authorization before dispatch. Ordered keys and content digests in the encrypted checkpoint bind the selection. Each write checks its expected sequence of changes against the journal, then stores the records, order entries, journal, keyed reply and next checkpoint in one transaction. Oversized selections, missing dependencies and unsupported commands fail rather than returning a truncated graph.

West starts in the provider directory. Its first local write creates a v25 partition, so the sealed transfer header lists only `_provider` and `acme`. The [transfer](../../adapters/database/postgres/transfer.blood) creates an empty, authenticated checkpoint for West. The business command checks the directory and opens that checkpoint before registration. An unknown company returns 404. A [rollback probe](../../tests/postgres/business_limits.blood) stages the verified directory alone and requires a 409 for West’s missing checkpoint. Incident and credit commands still require a physical source partition.

The [business checkpoint](../../adapters/database/postgres/business_directory.blood) also binds the complete company settings, including their revision, to the source snapshot ID, provider journal position, provider row count and catalog selection. Transfer reads the current directory once more inside the verified v25 snapshot and retains one digest per company while streaming the owners. A numeric slug can precede `_provider` in that stream. The digest survives company writes. Use a fresh private trial for this checkpoint format.

Each command compares the company digest with the indexed provider and settings lookup before authorization. A writer repeats the comparison after taking the company lock, with a fresh clock in the same transaction snapshot. Observation and replay must pass the check before opening a receipt. Full readback checks the saved digest against the verified source during transfer and against the stored directory afterward.

The private `/2` trial requires a fresh database. The [transfer](../../adapters/database/postgres/business_source.blood) validates the complete physical owner list, including `_provider`. It seals a second, fixed-size identity with its own record binding and fresh randomness. The identity holds the layout, v25 format, snapshot ID, owner count and digest of the full sealed header. Both envelopes and the digest occupy one insert-only row. A database constraint checks the digest against the full header on insert.

`GetSiteOrder` reads the short identity and stored digest in one query. It checks the binding and uses the authenticated snapshot ID to verify the company checkpoint against the directory. Other business commands still read the full header. Install, repeated transfer and complete recovery must agree on both envelopes and the exact owner list. A [mixed-source control](../../tests/postgres/business_identity.blood) pairs an earlier transfer with the identity from a later inspection of the same owners. The order lookup, full header read and transfer retry must each refuse this pair with 409. The control disconnects without committing.

A [rollback probe](../../tests/postgres/business_directory.blood) suspends West and `3pl` in v25. West has no local partition, while `3pl` already has a site and a saved reply. Matching suspended settings return 403. The probe then stages both companies’ earlier authenticated active settings with the suspended copy’s checkpoints. The initial check, locked check and full readback must each return 409. The source stays unchanged and the target must be empty after each disconnect. This detects a mixed copy. Detecting rollback of a whole valid snapshot still requires an independent witness. The profile has no directory writer.

The [first registration](../../tests/postgres/business_live.blood) starts at West’s empty generation 1 checkpoint. Stage `RegisterSite`, force a SQL failure and require unchanged records across all three owners. Observation and locked replay must still report `commit_unknown` without creating the site. On a new attempt, send [the real `COMMIT` without reading its response](../../tests/postgres/incident_interrupt.blood). Require 503 `commit_unknown` and reconcile on fresh connections before submitting the original key again.

Observation, locked replay and an ordinary keyed retry must each return the v25 result. A changed request with that key returns 409. Verify generation 2 with one site, one journal entry and one receipt. Compare the stored site and first journal hash with v25 again after restart. Neither the successful retries nor the conflicting retry may change the stored records. The source header stays unchanged.

For each of **revocation, service revision, order approval and transfer confirmation**, the [race](../../tests/postgres/business_race.blood) first stages the changes, triggers a SQL failure and verifies rollback. Neither observation nor locked replay may submit a missing command. A second attempt holds the lock while a distinct key competes. Check the wait before and after West commits a new site. The rival must lose with `40001`. Send the winner's `COMMIT` without consuming its response, then recover the exact result by observation and locked replay.

[After restart](../../tests/postgres/business_live.blood), compare successful calls again under current authority. An ended grant cannot be reissued (409), the site is no longer visible (403), a closed month cannot be previewed (409), and the original preparation cannot supersede the confirmed receipt (409). These match v25. Verify Acme generation 20, West 7 and provider 1. West advances from generation 1 through its first site, four concurrent registrations and one subject. Reconcile rows, journal and keyed replies. West's separately encrypted subject has fresh randomness: compare the resolved identity, original journal prefix, retry fingerprint and actual stored audit tail, not ciphertext equality between two independent writes.

## Measured work

The retained measurements below cover the earlier `/1` layout. The `/2` identity changes returned field sizes. Rerun the comparison on the new layout before drawing performance conclusions.

On a fresh run, require one `BUSINESS_ORDER_READ` line after the four group counters. The [comparison](../../tests/postgres/business_live.blood) opens the same approved order as the provider owner immediately before and after the existing three-byte upload. Each read runs in a separate read-only transaction, checks its complete v25 reply at the corresponding journal position and verifies an unchanged company inventory. The upload runs once. These two additional reads are outside the group totals.

Require `extra_queries=0 extra_rows=0`. The line reports the shared query and result-row counts per read and the two returned byte counts (`before_bytes` and `after_bytes`). The checkpoint still contains the file addresses, so returned bytes can grow. In each of the six fresh runs, each read issued 19 queries and returned 19 rows, before and after the upload. Returned field bytes rose from 17,588 to 17,712 (+124). This comparison covers one upload and leaves other order, inventory and authority dependencies in place.

The counters cover 39 Acme calls: 19 committed changes, 10 successful reads and 10 expected refusals. They include in-transaction qualification, header, authority, checkpoint, selected rows and SQL results. They exclude connection setup, `BEGIN`, `COMMIT`, full import and readback, census queries, forced rollback attempts, rivals, West, subject checks and recovery calls. `rows` and `bytes` count returned rows and text field bytes. `scans` and `fetches` count transaction-local sequential and index tuples on the record leaves. `sealed` counts new encrypted values of changed rows, not wire, index, WAL or disk bytes.

The [measured tree](https://github.com/martinthommesen/Bloody-OpenMSP/commit/1053786593a3232c75c4e9c0f54305a89235f7a0) used Blood 0.0.23 native development builds on Linux x86-64. [Six observations](../../evidence/record-business/observations.txt) cover PostgreSQL 18.7 followed by 17.12, each with 0, 16 and 64 unrelated Acme teams in that order. Each case used a fresh private cluster and reopened it once. The network-disabled runner had limits of three CPUs and 10 GiB of memory on a shared four-CPU host. Another local rehearsal ran concurrently. There was no cache flush or warm-up.

West began with only a provider directory entry. All six cases passed first-site recovery, five rollbacks, four writer races and five lost commit replies, followed by replay and authority checks after restart. The counts below agree across both versions. The byte columns show **0 or 16 / 64** unrelated teams. The adapter observed no sequential record tuples or deletes.

An earlier 64-team reopen exceeded the native test runner’s 30-second limit. Each aggregate business case now allows 120 seconds. The 480-second stage budget and the database transaction, statement and lock deadlines did not change. A separate interrupted sweep ran out of local disk. Both incomplete runs are excluded from the table.

| Group | Calls / writes / refused | Queries | Rows | Index tuples | Inserts / updates | Returned bytes | Changed sealed bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Access | 6 / 2 / 3 | 84 | 81 | 52 | 8 / 3 | 48,301 / 48,301 | 10,197 / 10,197 |
| Plant | 12 / 7 / 2 | 275 | 266 | 185 | 42 / 8 | 172,426 / 172,426 | 44,242 / 44,242 |
| Orders | 10 / 3 / 3 | 229 | 224 | 170 | 19 / 4 | 185,970 / 185,970 | 24,573 / 24,577 |
| Charges | 11 / 7 / 2 | 255 | 246 | 174 | 37 / 9 | 192,478 / 192,498 | 56,774 / 56,814 |
| Total | 39 / 19 / 10 | 843 | 817 | 581 | 106 / 24 | 599,175 / 599,195 | 135,786 / 135,830 |

`blocked_ns` measures only West's connection and command between two observations of the rival's lock wait. The companies occupy distinct hash partitions. These single observations do not establish total wait times, percentiles or fairness for companies sharing a partition.

| PostgreSQL | Extra teams | Access (ms) | Plant (ms) | Orders (ms) | Charges (ms) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 17.12 | 0 | 55.0 | 35.4 | 32.4 | 31.2 |
| 17.12 | 16 | 35.0 | 35.0 | 48.6 | 59.6 |
| 17.12 | 64 | 25.3 | 39.2 | 409.0 | 32.8 |
| 18.7 | 0 | 71.2 | 80.7 | 57.4 | 34.3 |
| 18.7 | 16 | 280.1 | 40.9 | 65.3 | 47.3 |
| 18.7 | 64 | 67.0 | 46.0 | 50.5 | 65.2 |

## Vary the number of stored companies

[Compare the two lookups](order-companies.md) for 0, 16, 64 and 300 other companies. On both PostgreSQL versions the original lookup inspected more entries at each step. The replacement returned 599 bytes of source metadata throughout. The local v25 call remained quicker in all 192 measured pairs against the replacement.

Use the [same private runner and clean environment](#run-the-comparison). In the loop above replace the three team selectors with `companies-0 companies-16 companies-64 companies-300`. Each selector creates a separate disposable business database. Record the selector, database version and exit status. Retain stdout and stderr separately. Keep the existing 120-second case, 480-second stage and database deadlines. Record a timeout or refusal with its phase and stage as an incomplete trial. Do not compute timings from it.

For the fresh and reopened company trials, `pgcheck` runs the timed native test with `--release` and `BLOOD_NO_VERDICT_CACHE=1`. The other trial modes and setup checks keep their existing build settings. The company selector must run alone.

The [fixture](../../tests/postgres/company_fixture.blood) completes the same Acme order and private upload first. There are no additional teams. Each extra company stores one site, one journal entry and one keyed reply. The provider directory grows by one active company per peer. Fixed-width numeric slugs sort before `_provider` and `acme`, placing Acme last. The application still uses v25.

Require exit 0, removal of both private directories and exactly one stderr line reading `PostgreSQL company trial passed. Fresh and reopened native runs each executed=1 passed=1 failed=0 skipped=0 refused=0 cached=0`. Inspect the [report](../../.agents/skills/guide-setup/postgres_companies.blood) on stdout in each phase.

- Compare both `COMPANY_CONTROL` digests across all counts and versions before comparing timings. The first binds the caller, query, directory epoch, Acme settings, provider catalog and Acme’s records, journal and receipts. The second covers the complete v25 reply. Each phase rebuilds the reference. Random database seals can change between independent copies.
- `COMPANY_READ` gives per-command work. Require `provider_visits=0 acme_visits=0 header_queries=1 settings_queries=1` and `header_bytes=599` for every count in both phases. The [order lookup](../../adapters/database/postgres/business_source.blood) returns the 535-byte sealed identity and 64-byte header digest. The authenticated count must equal the number of physical owners. The settings query returns a separate row. Require at least two queries, two result rows and enough total returned bytes to cover both lookups. Other provider fields and the total byte count can vary. These totals exclude session setup, transaction boundaries and independent verification. The v25 byte fields measure the encrypted directory and Acme partition values separately in the verified source. Neither measure includes physical disk traffic.
- Keep the two `COMPANY_WARMUP` pairs separate from the twelve `COMPANY_SAMPLE` pairs. The [paired reads](../../tests/postgres/company_measure.blood) alternate which store goes first. Compare `v25_ns` with `pg_ns` for the complete command including fresh open and close. The latter includes `pg_open_ns` for connection and identity and `pg_command_ns` for the command inside the read-only transaction. Each call executes again. Database and operating system caches can remain warm.
- Require `COMPANY_DONE` with `matched=14 unchanged=true` after fresh transfer and after restart. Every pair checks both full replies. The trial compares physical inventory before and after the reads, verifies the unchanged v25 snapshot and reads back every owner. The runner also compares the stored digest across restart.

This checks one fixed order under a single reader. The full inspection and transfer still visit every owner. The comparison cannot establish fairness, concurrent capacity, large order histories, enterprise-scale storage or a deployment recommendation.

## What still blocks a wider rollout

The business layout also refuses a completed order with two `ClaimOrderStep` lock deletions. The [held evidence drill](record-held.md) can retain those deletions, one enrolled responder and a pending notification together. It cannot make that copy writable. The [credit drill](record-credit.md) checks the completed order's published steps and paired lock releases before using the order as evidence.

The [copy probes](../../tests/postgres/business_limits.blood) stage and authenticate the populated three-owner v25 fixture, including a subject, attachment, order, closed bill and accepted receipt, then roll back. Adding a TMF621 subscription with a pending job causes the business profile to refuse the copy. The alarm job index accepts only active TMF642 hubs. Company sign-in enrollment also prevents importing this directory. Each probe verifies an unchanged source and empty target after disconnect. A successful test of an admitted copy is **not** a [complete installation transfer](https://github.com/martinthommesen/Bloody-OpenMSP/issues/648). Mixed dependencies, writer fencing, outstanding effects, activation, reverse reconciliation and safe rollback remain required.

For [stored workload selection](https://github.com/martinthommesen/Bloody-OpenMSP/issues/654), the small fixture exercises real encrypted rows and representative operations. A separate 64-node assertion fixture stages and reads back; adding node 65 refuses import. The index bounds growth in unrelated teams here, not every other family. Full transfer and reconciliation still walk the store. Larger indexed selections, mixed jobs, load accounting and capacity evidence remain outstanding. Keep [production selection closed](../adr/0006-record-storage.md#conditions-for-cutover).

## Offline checks

```sh
blood test tests/state/record_owners.blood tests/state/record_business.blood tests/postgres/business_fixture.blood tests/postgres/business_live.blood --engine native
blood test tests/state/business_source.blood tests/postgres/business_identity.blood --engine native
blood test tests/postgres/company_fixture.blood tests/postgres/company_reads.blood --engine native
(cd .agents/skills && blood test guide-setup/postgres_company_model.blood --engine native)
(cd .agents/skills && blood test guide-setup/postgres_model.blood --engine native)
```

The [source model](../../tests/state/business_source.blood) requires exhaustive `Proved` over eight states and 24 edges. Two transfers share the same owner list. The model independently switches the header, compact identity and company checkpoint. Only the two consistent combinations may pass the order lookup and directory check together.

The [ownership model](../../tests/state/record_owners.blood) requires exhaustive `Proved` over 20 states and 140 edges. It varies directory membership and partition presence independently, checks which profiles require a partition, and exercises first-site registration, replay and suspension. An additional offline check varies the setting revision, status, company, source, provider history, catalog, generation and presence of the business checkpoint before and after a generation advance. The [site authority model](../../tests/state/record_business.blood) requires exhaustive `Proved` for three states and 12 generated edges over grant, withdrawal, view and foreign scope. It does not prove SQL isolation, cryptography or durability. Offline tests validate the model, bounds, reference commands and runner controls; they do not exercise a live server.
