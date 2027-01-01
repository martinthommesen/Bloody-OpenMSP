# Rehearse an incident transfer between two v25 builds

**Go only for one synthetic edit on the reconciled target. No-go for a direct open, a return to the original or a live migration.** The [original build](https://github.com/martinthommesen/Bloody-OpenMSP/commit/21f839d1887d3c1d2049cb6d7461ca1b609e9511) predates the required file index in the [target build](https://github.com/martinthommesen/Bloody-OpenMSP/commit/9801cbb2e5e90f58b2ff38e750cfec8e00a55003). Both say `openmsp/v25/aes-256-gcm`. The target refuses a direct check of a disposable source copy with 409, `invalid sealed data schema`. Keep each [store with its own tools](../store-formats.md).

## What the operator approves

The [test-only contract](../../tests/store_format/contract.blood) is `openmsp/test/incident-credit/1`. The operator selects both exact revisions and the source checkpoint, verifies the package digest and authorizes this run only. The rehearsal uses a synthetic owner and a shared, public test key, **never** a real installation, credential or partner. This is not key rotation, human sign-off or permission to use a test key outside the fixture.

1. The source owner exports the `_provider` directory and `acme` fixture through the [verified reader](source.md), including the incident's service, agreement and billing dependencies. The sealed package binds the build pair and snapshot ID. It carries the incident, file, decision and bill identifiers, review request and reply, ordered records, full journal and open retry receipts. It does not carry SQLite pages or secondary indexes.
2. With the source locked, interrupt the import after writing the directory. The uncommitted work must disappear. Keep that incomplete database closed and retry the same package at **another unused path**. The target builds its own indexes, journal storage and receipt pages and seals them using its own writer. No command replay populates the store.
3. Compare all restored records, journals and receipts with the export. Check the incident and decision versions, shared site and service, one-hour response deadline, file parent and downloaded `abc` bytes. Independently calculate 100 seats × £20 = £2,000; reserve 5% once. `GetSiteBillLine` must show £100 reserved, £0 reversed and **£1,900 remaining**. Both a verified store with £2,000 remaining and one missing a retry receipt fail reconciliation.
4. Under SQLite writer locks, compare both observed seal heads with the authenticated source and reconciled target checkpoints. Competing edits must return `503 store_busy` on both copies. Release only the target for the edit. Replaying the credit authorization must return the saved result without a new reservation.
5. **Hold return.** The original accepted “Source identified the circuit” (version 2); the target alone accepted “Destination confirmed the circuit is stable” (version 3). The new checkpoint no longer matches the approved stage. Block both writers during the return check. Preserve the two copies, both receipts and all pending notices. Reconcile the later work and any effects before considering another switch. Do not restart either copy from this exercise.

## Repeat on disposable data

From a trusted checkout run the [native rehearsal](../../tests/store_format/rehearsal.blood), [refusals](../../tests/store_format/refusals.blood) and [decision model](../../tests/state/store_format.blood):

```sh
BLOOD_NO_VERDICT_CACHE=1 blood test tests/store_format tests/state/store_format.blood --engine native --show-output
```

This runs both ends on the **current checkout**. It tests missing content, unmatched identities, unknown formats, unauthorized imports, stale checkpoints, a changed package, an occupied target, the balance discrepancy and a lost receipt. It does not reproduce the historical format change by itself.

For the exact pair, use Bash on Linux, Blood 0.0.23, `jq`, the two trusted local Git objects and their locked packages. Review the [pair driver](../../tests/store_format/pair.blood.in) first. It is deliberately outside normal test discovery. Work only in new private directories; leave all listeners and workers off. Stop on any failure or if a phase does not execute exactly one native test.

```sh
set -euo pipefail
umask 077
export BLOOD_NO_VERDICT_CACHE=1
from=21f839d1887d3c1d2049cb6d7461ca1b609e9511
to=9801cbb2e5e90f58b2ff38e750cfec8e00a55003
run=$(mktemp -d)
printf '%s\n' "$run"
for rev in "$from" "$to"; do
  mkdir "$run/$rev"
  git archive "$rev" | tar -x -C "$run/$rev"
  cp -R tests/store_format "$run/$rev/tests/"
  cp tests/store_format/pair.blood.in "$run/$rev/tests/store_format/pair.blood"
  (cd "$run/$rev" && blood pkg fetch)
done
(cd "$run/$from" && blood test tests/store_format -k 'format pair export' --engine native --show-output)
sha256sum "$run/incident.sealed" "$run/source.db"
jq . "$run/control.json"
```

Record the printed original checkpoint and file hashes separately. Check the two build IDs, original checkpoint and SHA-256 of `incident.sealed` against the control. If any differ, **stop**. Only to approve this synthetic package, in the same shell:

```sh
test ! -e "$run/approved.json"
test ! -e "$run/refusal.db"
cp "$run/control.json" "$run/approved.json"
cp "$run/source.db" "$run/refusal.db"
(cd "$run/$to" && blood test tests/store_format -k 'format pair stage' --engine native --show-output)
(cd "$run/$from" && blood test tests/store_format -k 'format pair verify' --engine native --show-output)
cmp "$run/source.db" "$run/refusal.db"
sha256sum "$run/source.db" "$run/target.db"
```

## Evidence and limits

Record each snapshot ID anew: sealing uses fresh randomness. Compare the original database hash before and after. The two-build exercise uses three native selections with unchanged application sources and the same test overlay.

| Checkpoint | Incident version | Rows / journal entries / receipts | Pending notifications | Remaining |
| --- | ---: | --- | ---: | ---: |
| Original | 2 | 68 / 94 / 47 | 2 | £1,900 |
| Reopened stage | 2 | 68 / 94 / 47 | 2 | £1,900 |
| Destination at return hold | 3 | 69 / 96 / 48 | 3 | £1,900 |

The [incident checks](../../tests/store_format/incident.blood) require one pending update per version with zero attempts, no accounting events or bill credits, and one authorized proposal. Exact retries of both edits leave the destination checkpoint unchanged; changed input with the same key fails. The original must still verify byte-for-byte with its original version and balance.

`TrialGate` requires **Proved: 64 states, 256 generated edges**. It varies owner authority, current versus changed source, four target states (staged, incomplete, same copy, later edit) and four line controls (correct, released, penny off, double reservation). It checks the balance and checkpoint decisions, not the storage engine, arbitrary amounts, concurrency or crash recovery. Separate native tests exercise real encrypted local files and transactions with a fixed clock.

The locks last only while the rehearsal holds the handles. The drill has no background writers, live peers, durable activation, independent human witness or reverse import. It does not qualify other v25 layouts, v24, a production database, or a complete installation. [Full-store cutover and recovery](https://github.com/martinthommesen/Bloody-OpenMSP/issues/648) remain separate.
