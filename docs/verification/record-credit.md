# Reconcile a service credit after a lost reply

A finance owner approves a £100 customer credit against a £2,000 April bill. **The original line remains £2,000.** An authorized decision reserves £100 and leaves £1,900 available. A second submission cannot spend the same reviewed balance again. Nothing is posted to an accounting system. The CLI, HTTP service and workers still use v25.

## Run on disposable stores

Use the [private runner build](record-linux.md#exercise-the-private-database), including both locked package fetches and an exported private `BLOOD_PKG_CACHE`. Use sealed local PostgreSQL 17.12 and 18.7 prefixes, an unprivileged Linux x86-64 account and the repository compiler. After other tests in this checkout finish, run from the checkout root, replacing only the example binary directories:

```sh
for bin in /opt/pgsql17/bin /opt/pgsql18/bin; do
  for trial in credit credit-16 credit-64; do
    env -i PATH="$(dirname "$(command -v blood)"):/usr/bin:/bin" HOME="$HOME" \
      TMPDIR="${TMPDIR:-/tmp}" LC_ALL=C TZ=UTC BLOOD_TOOLCHAIN_AUTO=0 \
      BLOOD_NO_VERDICT_CACHE=1 BLOOD_PKG_CACHE="$BLOOD_PKG_CACHE" \
      timeout --kill-after=15s 1350s .agents/skills/bin/pgcheck "$bin" "$(id -un)" "$trial" || exit 1
  done
done
```

Do not supply a socket, database, store, credentials or measurement flag. Each run creates a new cluster and a synthetic encrypted fixture. Keep the [ownership and interruption checks](postgres-runner.md#if-the-runner-is-interrupted). Require exit 0, exactly one `PostgreSQL credit trial passed.` marker, one uncached native execution in each phase and removal of both announced private paths. The [runner](../../.agents/skills/guide-setup/postgres_credit.blood) checks the native receipts and a separate owner census. It requires the same digest of the sealed source and records before and after restarting PostgreSQL. This is not a logical restore, a failover or a capacity test.

## What the commands read

The [fixture](../../tests/postgres/credit_fixture.blood) includes a completed site order, a signed handover, two service deliveries and two resources, service activation, a commercial subscription, agreement and supplier evidence, an independently reviewed period and two received assets. Approval starts with decision revision 7. The other company, West, has an open ticket, a running resolution clock and one pending creation delivery.

The [adapter](../../adapters/database/postgres/credit.blood) checks the private peer and layout, authenticates the source header and selects one company plus the provider directory. The input is an already authenticated principal, not a login. This trial admits the provider owner for credit and stock operations, and a direct operator for West. Only tenant settings are supported in the provider directory. A write prechecks scope, settings and consistency, locks the encrypted company checkpoint and runs authorization again at the new clock. The snapshot does not absorb concurrent directory writes. There is no directory writer in this trial.

The [encrypted index](../../adapters/database/postgres/credit_projection.blood) retains ordered keys and a digest for each bounded selection. Missing members and stale contents fail before dispatch. The selected documents use the existing authenticated tenant, family, opaque key and revision. Changing a revision, swapping a sealed asset and decision, presenting a foreign owner or changing the checkpoint generation must not open a valid record. An external trusted checkpoint would still be required to detect rollback of the entire database.

| Selection in the comparison | Records loaded |
| --- | --- |
| Identity, both paths | Two sites and six site grants. Admission also accounts for subjects and users and rejects deleted identities. |
| Credit terms | 29 rows: the current decision and two bills; subscription, order, offering, two plans, two blueprints and work item; two deliveries, two resources, two monitors, two series, activation and its index; team, knowledge, onboarding, readiness, two parties, agreement and revision. This is a bounded superset, not a claim that every command needs all 29. |
| Stock | Two units, purchase and receiving evidence. The supported mutation assigns a unit from stock; it does not install or relocate it. At import, seal whether a resource binds equipment or the decision site has an installed unit. Either condition requires the stock group with terms. |
| Additional lookups | A write looks up its keyed reply. A history read loads only the requested event revisions, newest first, at most 12. A balance read derives the reservation from the decision and frozen bill line, not a copy of the balance. |

The whole dependency set is limited to 64 selected current records, one service period and one customer credit. The fixture selects 41. Only the team named by the signed topology can establish this period's reviewer. Unknown dependencies, unsupported routes and oversized selections stop qualification rather than truncating the result. The initial import and complete readback still walk **all** records. This is not a general index for arbitrary service graphs.

The owner can list assets and service resources across the company or filter by site. Compare both lists to v25 in full and in two one-item pages, including continuation tokens. A nonexistent site yields no assets. A missing site on a decision read or a stock assignment still fails with 400. The domain applies its own scope rules to each list.

Two rollback-only sources check why stock matters. A live, monitored device must report `UNAFFECTED`, not `UNKNOWN`. Separately, install the second unit at the decision site without binding it to a resource. The handover no longer covers the installation. The decision must show `current=false` and the original approval must return 409 without a receipt, journal entry or reservation. Both checks compare with v25 and require an unchanged source and empty target after disconnect.

## Compare the outcomes

1. Import and reconcile the verified v25 source. Assign one stocked unit, save its movement event and retry receipt, and compare its response with v25. Give the customer reviewer and witness the same owner role as the financier. Even with their own current review tokens both must receive 403 and neither may see the approved export after restart. Advancing the clock beyond the review window must also refuse approval without changing the store.
2. Supply a reviewed remaining balance of 199,999 rather than 200,000 minor units. Require the same 409 as v25 with no changed records. On a separate connection, stage the correct approval and make a SQL statement fail. Commit must fail. Fresh observation and locked replay both report `commit_unknown` for the missing receipt; neither can submit it.
3. Keep the first four history revisions open in a read-only serializable transaction. [Race two approvals](../../tests/postgres/credit_race.blood) of revision 7 with different keys. Confirm a lock wait before and after West commits its resolution. The losing writer receives SQLSTATE `40001`. Send the winner's `COMMIT` without consuming its result. The original reader must still see the old final three entries. A new reader sees revisions 8 through 1 in two pages.
4. The winning approval updates the decision and checkpoint. It inserts the immutable decision event, its row-order slot, two journal entries, reply and reply-order slot. The returned audit seal matches the new tail. Checkpoint generation advances from 1 to 2 for assignment and to 3 for approval. The financial command must not create an accounting receipt or delivery. West retains the original creation job plus one resolution job; no worker sends either.
5. After restart [observe and then replay](../../tests/postgres/credit_live.blood) both original receipts on separate connections. Match the exact v25 responses. Changed input with the same key, a new key for revision 7, a stale stock assignment, another role, the wrong key and the alarm path must fail without secondary effects. Compare the full journal, lookup keys, current rows and every receipt with v25. v25 enumerates receipt pages, not append order; check PostgreSQL's original imported order followed by the two new keys separately. Compare the bill, purchase, stock, order, service dependencies, decision and paged history with the local handlers.

## Measurement boundary

Whole-session counters include the successful connection identity query, its one row and the text bytes of all eight verified fields. The byte count depends on the client name. A two-row query returning eight text bytes checks the difference from the post-connect baseline separately.

`CREDIT_STALE` and `CREDIT_APPROVE` count actual in-transaction queries, returned rows and text field bytes, including qualification, authority, the source header, checkpoint and SQL `RETURNING` fields. They exclude connection identity, `BEGIN`, `COMMIT`, measurement queries, tenant setup and full inventory checks. `scans` and `fetches` are PostgreSQL's transaction-local `seq_tup_read` and `idx_tup_fetch` for the record leaves only. `sealed` sums the new encrypted values for changed rows, not index, wire, WAL or disk bytes. `blocked_ns` times the independent connection and West command between two observations of the lock wait. It is not total wait time. The two companies must occupy distinct hash partitions. No fairness or same-partition progress claim follows.

One Linux x86-64 sweep with Blood 0.0.23 gave the following counts on **both** sealed versions. Values separated by a slash are **stale / approved**. Each added team contributes a current record, row-order slot and journal entry. The owner counted 339, 387 and 531 records after both companies committed. All six runs restarted the server and reconciled the same two receipts.

| Extra Acme teams | Queries | Returned rows | Returned bytes | Sequential / index tuples, stale | Sequential / index tuples, approved | Changed sealed bytes |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 47 / 55 | 46 / 54 | 59,626 / 60,138 | 0 / 43 | 0 / 45 | 0 / 24,396 |
| 16 | 47 / 55 | 46 / 54 | 59,630 / 60,142 | 0 / 43 | 0 / 45 | 0 / 24,404 |
| 64 | 47 / 55 | 46 / 54 | 59,638 / 60,150 | 0 / 43 | 0 / 45 | 0 / 24,408 |

Approval changed eight records: six inserts and two updates, with no deletes. The stale command changed none. Adding 64 teams cost no extra query, tuple or write. Both commands returned 12 more bytes and approval wrote 12 more sealed bytes. The observed West intervals while the rival waited were 62.6, 73.9 and 22.3 ms on 17.12 and 36.7, 29.5 and 43.0 ms on 18.7, in table order. These single observations on a shared development host are not latency percentiles or a growth trend.

## Evidence and limits

The [finite model](../../tests/state/record_credit.blood) requires exhaustive `Proved` over three states and 16 generated edges. It uses the actual decision rules and effects for approval, discarded effects, expired authority, suspended company, changed input, stale version, observation and replay. It excludes SQL isolation, durability, clock arithmetic, cryptography and arbitrary histories. Run the model and offline selection checks separately:

```sh
blood test tests/state/record_credit.blood tests/postgres/credit_live.blood --engine native
(cd .agents/skills && blood test guide-setup/postgres_model.blood --engine native)
```

The [comparison ADR](https://github.com/martinthommesen/Bloody-OpenMSP/blob/659dff4f1f6d4e90e32bf64d2c8e55d8102d4919/docs/adr/0006-record-storage.md) describes `/12`. The archived `/13` owner and live-case changes share a record base; they are not the current adapter. The [alarm recovery](https://github.com/martinthommesen/Bloody-OpenMSP/issues/643) and [directory](https://github.com/martinthommesen/Bloody-OpenMSP/issues/644) exercises supply the sealed readback, checkpoint and transaction rules. The [incident trial](record-incident.md) supplies the partitioned layout, private restart and interrupted commit checks. The new `credit-qualification/1` header and update policy are separate. No archived layout is installed.

For the [historical comparison](https://github.com/martinthommesen/Bloody-OpenMSP/issues/646), each of `record-base`, `record-owner` and `record-cases` starts from `0b30c95b`. Applying only the base-to-cases delta to the owner tree reproduced `c0d283e0f61915efa7c4048441278ca1ea6348ed`. That join needed runner and test corrections; the incident qualification handoff recorded the resulting tree `4da021a5435834eaa4e6d1e4559e60b28e91be21` passing transfer positive, reconcile, wrong-pair, corrupt and rollback, resolution positive and refusals, and incident observation on 17.12 and 18.7. Those 16 historical observations are **not** executions of this credit adapter.

[Ticket snapshots](https://github.com/martinthommesen/Bloody-OpenMSP/issues/628) and the [25-ticket queue](https://github.com/martinthommesen/Bloody-OpenMSP/issues/629) are separate v25 paths, not PostgreSQL evidence. A bounded page selection does not establish a bounded company open. Other grants, workflows, changes to service relationships, account mutations, multi-period contention, operational migration, rollback and acceptance remain outside this sample. Keep [production selection closed](../adr/0006-record-storage.md#conditions-for-cutover).
