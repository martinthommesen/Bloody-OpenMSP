# Recover an incident after a lost PostgreSQL commit reply

Use this drill to answer one question: can the responder recover the exact result, without resolving the incident twice or queuing a second resolution delivery? It exercises the [record adapter](../../adapters/database/postgres/incidents.blood) and the same authorization, command, journal, outbox and receipt rules as the [v25 comparison](../../tests/incident_storage/v25.blood). The CLI, listener and workers still use v25. Nothing is sent to a webhook.

## Run the drill

Use an unprivileged Linux x86-64 account, the [pinned compiler](../toolchain.md) and sealed PostgreSQL 17.12 and 18.7 installations. Follow the [private runner build](record-linux.md#exercise-the-private-database) through both locked package fetches and the `pgcheck` build. Keep the same exported `BLOOD_PKG_CACHE` outside the checkout. From the checkout root, replace the example binary directories below. Do not supply a socket, data directory, source file, database credentials, restore target or measurement flag.

Run the trials in sequence, after other Blood tests in that checkout finish. The full suite can hold the workspace test lock long enough for the runner's 480-second `Live` stage to expire before the incident test starts. A timeout is not a pass. Check shutdown and rerun in a fresh private cluster; do not bypass the limit or remove a lock.

```sh
for bin in /opt/pgsql17/bin /opt/pgsql18/bin; do
  for trial in incident incident-16 incident-64; do
    env -i PATH="$(dirname "$(command -v blood)"):/usr/bin:/bin" HOME="$HOME" \
      TMPDIR="${TMPDIR:-/tmp}" LC_ALL=C TZ=UTC BLOOD_TOOLCHAIN_AUTO=0 \
      BLOOD_NO_VERDICT_CACHE=1 BLOOD_PKG_CACHE="$BLOOD_PKG_CACHE" \
      timeout --kill-after=15s 1350s .agents/skills/bin/pgcheck "$bin" "$(id -un)" "$trial" || exit 1
  done
done
```

Each selection creates a new private cluster and a synthetic encrypted v25 store. The runner verifies the peer, restricted role, grants and empty tables. Only its selected native child gets `OPENMSP_TEST_INCIDENT=0`, `16` or `64`; the second child also gets `OPENMSP_TEST_RECOVERY=reopen`. Each native stage has at most 480 seconds within a 1,140-second trial budget. Follow the [interruption and cleanup rules](postgres-runner.md#if-the-runner-is-interrupted) for both printed paths. Never reuse a retained cluster.

Require exit 0 and exactly one `PostgreSQL incident trial passed.` line with one uncached, executed, passing test in **each** phase and no failures, refusals or skips. A successful offline run of the test file does not count. The [runner](../../.agents/skills/guide-setup/postgres_incident.blood) checks the complete native receipts and the owner's inventory before publishing the following evidence:

| Output | What must have happened |
| --- | --- |
| `INCIDENT_FRESH` | An incompatible layout refused import and command execution. A real SQL failure after staging every effect left no committed change. Reconciliation found no receipt and returned `commit_unknown`, not a new submission. |
| `INCIDENT_RESOLVE` | Acme's responder resolved revision 1 with a public comment. Revision 2 stopped the resolution clock at seven active seconds. The creation delivery kept its ID. Exactly one new pending delivery describes the resolution. |
| `INCIDENT_REPLY` | West posted a keyed public reply. It added one timeline entry, journal entry and receipt, with no ticket revision or delivery change. |
| `INCIDENT_RACE` | A second Acme edit at revision 1 waited on the winner before and after West committed. It lost with SQLSTATE `40001`. The winner's client flushed `COMMIT` and disconnected without reading the result. |
| `INCIDENT_REOPEN` | After a confirmed server stop, a new server and native process recovered both original replies and replayed them. All three owners' records, journal, lookup indexes and receipts matched v25. Rejections and replay left ciphertext unchanged. |

## How the comparison works

The [fixture](../../tests/incident_storage/fixtures.blood) starts at Unix second 1,800,000,000. Each company has one open trouble ticket, a 20-second resolution policy and one TMF621 subscription registered before creation. The drill adds 0, 16 or 64 unrelated teams to **Acme** with `UpsertTeam` after ticket creation. West stays fixed. The verified source and all its owners are imported together. Application time advances seven seconds before the commands and another sixty before replay. The host supplies encryption randomness; the comparison checks decrypted values, not identical encryption across stores.

The [incident layout](../../adapters/database/postgres/incident.sql) is installed only for disposable incident trials. It retains the [shared authenticated record envelopes](record-encryption.md) and binds the incident profile in the encrypted transfer header. An owner-only catalog snapshot detects changes to the installed tables, indexes, policies, constraints, columns, partitions and triggers. The [checkpoint](../../adapters/database/postgres/incident_projection.blood) binds the ticket, policy, route and ordered delivery identities. Import requires fresh pending jobs. Linked workflows, calendars and additional routing dependencies are outside this profile. A company may update only its work item, checkpoint and deliveries; new rows, journal entries, order slots and replies are inserts. Only the separate [failover drill](incident-failover.md) exercises worker writes. The provider directory supplies current tenant authority, not the saved response.

This profile accepts direct operators and a provider directory containing only tenant rows. It cannot verify a [company sign-in](../company-sign-in.md) session. A separate fixture enrolls the responder, checks that v25 refuses a direct resolution, then verifies that PostgreSQL rejects the import and rolls back the staged header. The target must still be empty before the supported fixture runs.

The [race](../../tests/postgres/incident_race.blood) uses three real serializable application sessions and a separate owner observer. An unpartitioned trial also aborted the supposed winner at commit. This profile instead hashes opaque tenant scopes across 16 partitions. The owner requires two distinct physical partitions for the two tickets. The result does not establish progress for arbitrary tenants sharing a partition.

The [interruption](../../tests/postgres/incident_interrupt.blood) uses asynchronous libpq in the Linux test only. Readability does not establish a commit. The runner independently checks the committed row counts, revisions, envelope format and a digest of the sealed header and records. The digest must match after reopening. The [recovery check](../../tests/postgres/incident_live.blood) first observes the authorized receipt in a fresh read-only transaction, then repeats authorization and replays under the company lock on a different connection. Neither step can dispatch a command when the receipt is absent. Reused keys with changed input, the stale losing edit, a foreign tenant, a different actor, an unsatisfied consistency requirement, a wrong key and the alarm profile cannot change the result.

## Changed records

These were the observed results per command on **both** PostgreSQL versions. The [measurement](../../tests/postgres/incident_evidence.blood) compares each record's identity, revision, encrypted size and digest with the pre-command inventory. It cross-checks insert, update and delete counts against `pg_stat_xact_user_tables` in the writing session. The post-restart comparison checks the committed effects independently.

| Acme teams | Command | Inserts | Updates | Deletes | SQL queries | Changed sealed bytes |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 0 | Resolve | 9 | 2 | 0 | 25 | 10,665 |
| 16 | Resolve | 9 | 2 | 0 | 25 | 10,677 |
| 64 | Resolve | 9 | 2 | 0 | 25 | 10,677 |
| 0, 16, 64 | West reply | 5 | 1 | 0 | 20 | 4,146 |

Resolution inserts a timeline entry, delivery, two row-order slots, three audit entries, a saved reply and its order slot. It updates the ticket and checkpoint. The public reply inserts a timeline entry, a row-order slot, one audit entry, the saved reply and its order slot, and updates the checkpoint. No unrelated team or pre-existing delivery is rewritten.

Bytes are `octet_length(sealed)` for the new values, not disk, index, WAL or network bytes. The query counter spans in-transaction qualification, scope and authority checks, projected reads and writes. It excludes connection identity, `BEGIN`, `COMMIT`, backend identification, test probes and full inventory comparisons. Results do not measure latency, unlimited data growth, physical I/O, failure recovery time or availability.

## Check without PostgreSQL

Leave all test selectors unset. From the checkout root:

```sh
blood test tests/incident_storage/v25.blood tests/state/incident_storage.blood tests/state/record_incident.blood tests/postgres/incident_live.blood --engine native
blood test tests/state/postgres_incident_workflow.blood tests/state/postgres_recovery_workflow.blood --engine native
(
  cd .agents/skills
  blood test guide-setup/postgres_model.blood --engine native
)
```

Require exhaustive `Proved` with **6 states and 26 generated edges** for the [incident model](../../tests/state/record_incident.blood). Each of two commands starts without a receipt, can commit with a lost reply or discard provisional effects, and can reach an observed receipt. The model checks unchanged refusals, replay, actor scope and rebuilt pending work. It does not run SQL, race sessions, test encryption or simulate a process crash. The [Linux workflow control](../../tests/state/postgres_incident_workflow.blood) tests the actual shell fragment with synthetic receipts. The recovery matrix runs `incident-64` on each source before the separate [alarm restart and restore](postgres-runner.md).

## Historical comparison and limits

The [archived record prototypes](https://github.com/martinthommesen/Bloody-OpenMSP/issues/550#issuecomment-8259296695) are a separate experiment, not this adapter. Each source matched the [published tree](https://github.com/martinthommesen/Bloody-OpenMSP/blob/31d47268f2337404c417e00129bc8c33152cbc79/handoff/sources.tsv). Applying only the `record-base` to `record-cases` delta over `record-owner` yielded tree `c0d283e0f61915efa7c4048441278ca1ea6348ed`. **It did not compile unchanged.** Local runner and test corrections for type inference, ownership, helper names, missing fixture arguments, source-string escaping and test service wiring produced tree `4da021a5435834eaa4e6d1e4559e60b28e91be21`. No archived application or adapter code was changed or adopted.

On the corrected tree, `transfer positive`, `transfer reconcile`, `transfer wrong-pair`, `transfer corrupt`, `transfer rollback`, `resolution positive`, `resolution refusals` and `incident observation` each passed separately on both sealed versions. These 16 local passes are not a hosted CI result or proof of the current adapter. The current drill does not qualify a migration, arbitrary schemas, a hostile owner, rollback of a complete database, worker sends, replication, failover or a production cutover. See [ADR 0006](../adr/0006-record-storage.md#conditions-for-cutover).
