# Return after a destination accepts work

**Keep v25. Do not switch a live installation.** This test transfers every partition of one synthetic store between two builds with the **same** indexed trace layout. It does not qualify every OpenMSP record family, a PostgreSQL target or a production fence. Use the [ordinary recovery procedure](../store-recovery.md) for a real backup. Never apply the test triggers, keys or approvals to it.

The [earlier incident exercise](store-format.md) stops at a later destination edit. Here the operator returns to the original **build**, not the original **file**. Reopening that file would lose the edit, disclose a revoked responder's reply and offer a customer update for a second delivery.

The [company recovery exercise](company-custody.md) checks an isolated read-only copy. Its separate export key does not change v25 key custody or authorize a writable return.

## Decide whether to proceed

For this fixture require **zero lost accepted edits, zero repeated customer updates, zero unknown effects and at most one writable business copy**. At the two stops require zero writers. Budget 15 minutes from the first stop to a checked return or an explicit hold. On a miss, keep both copies stopped; a timeout never releases a writer. This is a local exercise objective, not a service guarantee or a deadline for an operator to settle an unknown effect.

| Boundary | Required observation | Rows / journal entries / receipts |
| --- | --- | --- |
| Source only | Acme version 2, one reserved credit, one pending local lookup. West's enrolled responder creates a ticket and one pending TMF621 update. North exists only in the directory. Save the checkpoint and a closed copy separately. | 142 / 169 / 50 |
| Drained | No workers in flight. Fence the original. Interrupt staging at the target path after creating the schema and again after copying Acme. Require the path and sidecars to remain absent each time. Stage the same sealed inventory behind the waiting fence. Both guards refuse writes, including after an interrupted release. | 142 / 169 / 50 on the verified stage |
| Destination only | Accept "Destination confirmed the circuit is stable" once, despite a lost reply. Recheck West's original keyed reply, revoke the grant and require 403 on the same request. A synthetic peer accepts the update but drops its reply. Stop the worker; do not resend. | Version 3; one new edit receipt |
| Return requested | Require the peer's matching ID, payload digest and original 204, then record completion under the original unexpired lease. Seal an audit anchor and save a receipt without advancing the journal. Reject the earlier checkpoint. Freeze the destination. | 145 / 176 / 53 |
| Both stopped | Restore the old backup privately. It verifies against its own ID but not the latest one. Verify a current closed copy too. Reverse the logical transfer to a **fresh** path. Both retired copies must remain fenced. | 145 / 176 / 53 on the new copy |
| Original build only | The new copy retains version 3, the revocation, completed delivery, pending notices and receipts. The restarted worker cannot claim the completed delivery. Accept version 4 and run the local lookup once. A second poll does nothing. | 146 / 179 / 54 |
| Timer due on the returned copy | Record one missed first response at the customer deadline. Reopen and poll again at the same instant. Require unchanged bytes on the second poll. | 147 / 181 / 54 |

At every reconciliation check 100 seats × £20 = £2,000, one 5% reservation, no reversal, **£1,900 remaining**. Check the incident's site, service, one-hour deadline, private attachment parent and downloaded `abc` bytes. Require the original profile to decrypt, 64 trace frames, one trace index, 2,080 prompt tokens, one historical journal segment and one anchor before the edit, two after it. Acme's two pending notices become three, all with zero attempts. No accounting or supplier operation runs.

## Reconcile the two companies

Do not use matching totals as permission to release a copy. The [negative control](../../tests/v25_return/refusals.blood) prepares a fresh, sealed stage with a different grant in one saved reply. Ordinary store verification succeeds and the totals match, but the release check rejects that stage. Keep the original and the stage stopped.

Check these [effects](../../tests/v25_return/effects.blood) on both legs:

| Evidence | What must still be true |
| --- | --- |
| West's sign-in | Match the keyed enrollment reply to the company, responder, identity, security key requirement and grant. The original ticket reply is still stored. A bare operator and an expired session get 403. After withdrawal the review receipt must match the revoked policy and review row. A retry of the enrollment returns the old reply without restoring access. |
| West's pending update | One active, unfiltered TMF621 route points to the expected offline receiver. Match the event to the ticket, original journal entry, time and payload. Before dispatch there is no lease, response or attempt. After reconciliation expect one attempt, no live lease and the original 204. Even a different successful response (200) must hold the return. |
| Acme's completed order | The saved purchase and approval acknowledge versions 1 and 2. Both site grants have expired; retries get 403. Version 3 has two published steps with applied receipts and one linked commercial subscription. Each target has one `ClaimOrderStep` reservation and a matching deletion with the same payload hash. Neither lock is present. The installer's next claim is idle. |

The installer claim does not accept an idempotency key. Do not invent a missing command receipt or retry an external operation to discover its result.

## Check a due timer

The [timer worker](../../tests/v25_return/timer.blood) runs one cycle with only timers enabled. Its private simulated clock reaches the one-hour customer deadline without advancing the rehearsal clock. Check the stored duty first. A deadline view alone can project a breach before a worker has recorded it.

Require every retired or waiting copy under test, including the stale waiting backup, to refuse the due write with unchanged bytes. After confirming the return and checking version 4 and the completed local lookup, save the `before-tick` checkpoint. Run the same worker on the returned copy. Reopen and require two journal entries from `duty-worker` at the deadline. One advances the customer duty, and the other records a private `THRESHOLD` event for the same incident and duty. The two-hour supplier duty, incident, outbox, receipts and other companies must be unchanged.

Require `timer_journal_changes` to be two on the first cycle and zero on a fresh worker's second cycle. The general timer change count excludes contractual duties. Save the latest verified checkpoint in `final`. A missing checkpoint or any extra work means hold and reconcile.

## What enforces the stop

The [inventory](../../tests/v25_return/inventory.blood) reads the complete [verified source](source.md) through end of stream. `openmsp/test/v25-indexed-traces/1` binds the exact build pair, paths, direction (generation 1 outbound, 2 return) and independently recorded snapshot ID to an encrypted envelope. Keep a separate trusted record of those choices. This generation is a test decision, **not** an immutable store identity built into v25. The format label or a directory epoch alone does not identify a copy.

The packet carries ordered current documents, all journal entries including deletions, and keyed receipts for each stored owner. It does not copy SQLite pages, index addresses or closed segment references. The local writer rebuilds lookup keys, trace indexes, token balances, segments and receipt pages. Compare every key, fingerprint, result and private receipt evidence, not enumeration order: v25 walks pages, not a global receipt append log. Compare row and journal order separately. Require the original journal as a prefix and every old receipt intact on return. A receipt-only change invalidates an approval even when both journal heads match.

The [test fence](../../tests/v25_return/fence.blood) uses `BEGIN IMMEDIATE` to drain the SQLite writer and a persistent trigger to refuse the final partition publication. The source's business seals stay unchanged. The trigger and phase table change the working file's bytes. Preserve a separate byte-identical closed original. The exercise leaves that backup out of service. Never put a writable backup on a service path.

## Check the first staging commit

Use an unused private path for each direction. If the database or a `-journal`, `-wal` or `-shm` sidecar exists, preserve it and stop. The first commit creates the schema, copies every ledger and installs the waiting fence together. The [staging controls](../../tests/v25_return/staging.blood) inject a directory sync failure on either side of publication. Both calls must report 503 `commit_unknown`.

- Before publication the path can be occupied even though the store cannot open. Require readiness and reconciliation to fail. Preserve the file and refuse another creation there.
- After publication require the waiting trigger and a complete inventory on the first reopen. Reconcile twice and compare the permits and file bytes. A second creation must fail. Keep the source retired and byte-identical throughout.

A complete waiting copy still requires a release decision. An owner records one decision per direction in a separate disposable witness database. Under locks, authenticate the latest decision and the exact encrypted inventory, verify both heads and require the retired and waiting triggers. Check the [peer's delivery evidence](../../tests/v25_return/destination.blood) again at release. Hold if the peer is unavailable, the pending notice already has a response or the completed notice has a different response.

## Recover a lost release reply

Stop callers and workers throughout this check. Consume the decision **before** committing removal of the waiting trigger. In the same target transaction as the removal, save a sealed publication receipt for that exact permit. The receipt covers the builds, paths, generation, two snapshot IDs and encrypted inventory digest. It stays with that copy when it retires. It adds no application receipt or journal entry.

| Evidence on reopening | Owner action |
| --- | --- |
| Unspent decision, matching retired source and waiting target, no receipt | Recheck the delivery evidence and both copies before retrying publication. Confirmation alone cannot activate a target. |
| Spent decision, target still waiting | **Hold.** A stop between the commits and a stale restore can look identical. Never replay a spent decision. |
| Spent decision, active target with matching receipt and no waiting trigger | Confirm the committed release before admitting work. Require both unchanged heads, the retired source fence and matching peer evidence. Repeat confirmation and compare bytes. Neither the witness nor the target may change. |
| Missing witness, changed head, conflicting evidence or unexpected fence | **Hold.** Preserve all copies and reconcile later work. A failed confirmation does not stop a writer that is already running. |

For the return, also lock the original file through publication and confirmation. Require its original snapshot and its retirement trigger, plus the forward publication receipt on the retired destination. In a private temporary directory, the [negative controls](../../tests/v25_return/refusals.blood) substitute a waiting backup at the destination path and later a pre-drain backup at the original path. Each has the expected business snapshot. Neither can authorize another writer. A third copy carries a valid publication receipt for a different inventory. Confirmation rejects it against the original permit and witness. Preserve the displaced files and each rejected restore.

**Confirm only before admitting work.** The witness records release decisions. It cannot distinguish an active copy made just after publication from that same copy restored after later edits. Once work may have started, [reconcile everything accepted since the backup](../store-recovery.md#preserve-work-since-the-backup) before considering any restart.

Before trying a write, the rehearsal locks the existing copy and checks the expected phase and exact trigger. A pre-drain restore cannot accept a probe first. Release the lock before each set of probes so that contention does not mask a missing trigger. The executable probes cover a direct incident edit, a provider directory write, HTTP test-router ticket creation, a due timer, a delivery claim and a local action claim. These reach the [same transaction boundary](../../adapters/database/transactions.blood). The synthetic trigger returns 500 there. The test compares file bytes after refusals. A contending writer also exhausts a four-millisecond simulated budget with 503 `store_busy`. These checks do not stop network ingress or an already dispatched external request.

## Repeat on disposable data

Run the [native exercise](../../tests/v25_return/rehearsal.blood) with both ends on your trusted checkout:

```sh
BLOOD_NO_VERDICT_CACHE=1 blood test tests/v25_return tests/state/v25_return.blood --engine native --show-output
```

On Linux require seven passes, including [supervised release recovery](../../tests/v25_return/release_retry.blood). The supervisor exercise uses Linux file checks and returns early on other platforms. Both [finite checks](../../tests/state/v25_return.blood) must report **Proved**.

- `ReturnStage` requires 6 states and 18 generated edges. On a simulated disk, interrupt after the schema or Acme, or complete the stage. Try each action against an unused name, a waiting copy, an existing file and each of the three sidecars. The fixture includes a receipt-only company and another company's ticket. The model does not simulate sync failures or concurrent writers.
- `ReturnGate` requires 128 states and 896 generated edges. Seven binary choices vary consumption, decision generation, each head, each required phase and the presence of a matching receipt. At each state the model checks all 16 combinations of the pending, started, published and confirmation files. Only a completed publication can qualify for supervised confirmation. The model checks file presence. The [native controls](../../tests/v25_return/release_controls.blood) also check contents. It does not model SQL, receipt authentication, the extra original-file lock on return, crash ordering or arbitrary concurrency.

For the separate Linux two-build run use Blood 0.0.23, fresh private directories and only trusted local Git objects. The [boundary driver](../../tests/v25_return/pair.blood.in) is deliberately outside normal test discovery. It uses fixed names one directory above the checkout. Do not install it in a working checkout.

```sh
set -euo pipefail
umask 077
export BLOOD_NO_VERDICT_CACHE=1
base=$(mktemp -d)
mkdir "$base/run"
from=05aa2321088134c89155707b53f9cce4432a838a
to=1ba771e2193cbdecb1125ccc21204422a0367a03
for rev in "$from" "$to"; do
  mkdir "$base/$rev"
  git archive "$rev" | tar -x -C "$base/$rev"
  cp -R tests/v25_return "$base/$rev/tests/"
  cp tests/v25_return/pair.blood.in "$base/$rev/tests/v25_return/pair.blood"
  (cd "$base/$rev" && blood pkg fetch)
done
cp -R tests/store_format "$base/$from/tests/"
for phase in source drain stage activate edit restore reactivate finish; do
  case "$phase" in stage|activate|edit) rev=$to ;; *) rev=$from ;; esac
  printf '%s' "$phase" > "$base/run/phase"
  (cd "$base/$rev" && blood test tests/v25_return/pair.blood --engine native --show-output)
  test -s "$base/run/$phase.ready"
  sha256sum "$base/run/"*.db
done
```

Require exactly one native pass per phase. The source step saves a separate synthetic receiver record in `pending` before exporting the inventory. Each forward step rereads it, including confirmation after activation. Before editing or resuming, each owner creates a separate one-use admission file bound to the confirmed permit (`admitted` or `resumed`). The edit step uses the verified pending record and records the receiver's final response in `peer` for the reverse steps. If the driver stops after admission, hold for reconciliation. A matching active snapshot cannot override a later marker or a completed peer record. These files simulate observations by the same trusted test operator. They do not establish custody at a real receiver.

For a negative run, keep separate copies of the evidence and all closed databases. Before `activate` and again before `edit`, withhold `pending`, substitute a completed outcome or change the payload digest. Each attempt must hold, leave every database byte-identical and produce no marker. Restore the original peer record before proceeding. With a valid pending record in place, supply a separate completed peer record, then test a pre-existing admission file. Both must hold before any probe or edit. Repeat with an incorrect completed response before `reactivate` and `finish`.

Both `activate` and `reactivate` deliberately lose the release reply after commit. The next process (`edit` or `finish`) reopens the witness and copies, confirms the receipt twice and refuses a second release before accepting work. Compare `start`, `current`, `before-tick` and `final` in the run directory with the table. Save fresh snapshot IDs for each run.

For process interruption use a **separate** fresh run under a supervisor. Create an empty `interrupt` file beside `phase`, launch each test in its own process group and wait for the exact phase name in its newly created `.ready` file. Stop only that owned group with `SIGKILL`, confirm termination, then start the next phase. Require seven interruption markers. Remove the interrupt flag before `finish`. No marker, unexpected exit, timeout or hash change on a closed copy means stop. The markers follow completed database work. They do not simulate a power loss during a disk write.

## Stop before the release marker

Run a separate, fresh two-build exercise on Linux. Leave `run/interrupt` absent. Keep the same eight phases and revisions. Give one trusted supervisor exclusive control of admission and a separate private `$base/supervisor` directory beside `$base/run`. The [test driver](../../tests/v25_return/boundary.blood) only reads the supervisor's files. Everything runs on one trusted test host. This exercise assumes the supervisor keeps its evidence independently of the database copies and starts no other process during the stop.

At **activate** on the destination build and **reactivate** on the source build, replace the ordinary test invocation with this sequence. Write every control file once, without a trailing newline. Keep all the files for inspection.

1. Leave the phase name in `run/phase`. Choose a fresh token of 64 lowercase hexadecimal characters and save `<phase> <token>` in `supervisor/<phase>.pending`. Verify no started, published, confirmation or ready file exists for that phase.
2. Launch the same native test in its own process group. Before spending the decision it creates `run/<phase>.started` with the same phase and token. After both commits and the lost reply, it creates `run/<phase>.published` and pauses for 60 seconds. Capture the complete line in the supervisor. Require the exact phase and token followed by a space and a 64-character lowercase hexadecimal digest. The digest covers the ticket, closed database and witness bytes, permits, peer evidence, sealed inventories and phase inputs. The test limits each observed file to 8 MiB.
3. Require the ready marker to be absent. Stop only that owned process group with `SIGKILL` during the pause. Verify termination and compare the closed files with the supervisor's observations. Keep admission closed. Check that the next phase never started. For the first release there must be no `admitted` file or completed peer evidence. For the return there must be no `resumed` file or subsequent checkpoint.
4. Only if the supervisor can attest to all of this, create `supervisor/<phase>.confirm` containing `no-admission <phase> <token> <digest>` from its captured line. Leave the pending ticket untouched. Repeat the exact phase on the same build. Require one native pass, byte-identical databases and witness, and a new `run/<phase>.ready` marker containing the complete observed line. The retry rechecks the sealed publication receipt under the usual locks. It performs no write probes and never spends a decision or admits work.
5. Continue with the ordinary `edit` or `finish` phase. It must recheck the ticket, observed bytes, ready marker and supervisor confirmation before admission. Only `run/phase` advances to the next command. The driver checks that command separately and uses the original phase name when comparing the release digest. Require confirmation of the release and a one-use admission record. Every later phase checks the completed release markers against the retained supervisor evidence. Losing the supervisor after the first edit must block the second release. Across the whole run require two supervised stops and eight completed phases.

**Hold** on an unexpected exit, timeout, missing evidence, changed token or peer, unexpected database sidecar, changed copy or any uncertainty about admission. A spent decision with a waiting target always holds, even if the supervisor observed those exact bytes. Never create a confirmation from the run directory after the fact or erase evidence to retry. The ordinary driver still refuses a repeated release. This exercise covers a process stop after publication and before the phase marker. It cannot recover lost supervisor state or determine whether another process already admitted work.

## Evidence and exclusions

The following historical result covers the [earlier seven-phase driver](https://github.com/martinthommesen/Bloody-OpenMSP/blob/b0f43e98c339da3184251c354743e70dc6ee6d1e/tests/v25_return/pair.blood.in). Repeat the eight phases above for publication receipts and independent confirmation in both directions.

On Linux x86-64, the run from the [source](https://github.com/martinthommesen/Bloody-OpenMSP/commit/05aa2321088134c89155707b53f9cce4432a838a) to the [destination](https://github.com/martinthommesen/Bloody-OpenMSP/commit/1ba771e2193cbdecb1125ccc21204422a0367a03) to the source build reached all six interruption markers and passed `finish`. The seven invocations took about 120 seconds combined including compilation. The closed original stayed byte-identical throughout. The two restored backups matched their respective sealed checkpoints; only the later one included the revocation. Separately, [pre-index](https://github.com/martinthommesen/Bloody-OpenMSP/commit/323dd6462f0a4ab1cc404ef495698c3ccf683dd5) and [indexed](https://github.com/martinthommesen/Bloody-OpenMSP/commit/255f8bccc32602e96cb7467a37b80dd044ea3e10) CLIs refused one another's closed test copies in both directions on inspection and ticket creation (409, unchanged bytes). Never infer compatibility from `openmsp/v25/aes-256-gcm`.

This is a full read of a small fixture, not a bounded database lookup. Its 46 journal families across the two legs include site setup, catalog and order evidence, agreements, service links, monitoring, a bill, credit, tickets, a profile, trace records, enrollment, review and deliveries. There is no general transfer of inventory graphs, accounting runs, other approval types, shared outages or worker queues. A database candidate that cannot import the enrolled directory, pending TMF621 job or deleted order locks must reject the whole copy. Do not omit them or convert a notification to a different event type.

All files use a public test root and one trusted host. No separate company keys, external witness custody, rollback-resistant storage, live identity service or independent operator approval. No protection against a database administrator, replacement of the witness, an arbitrary writable clone or commands outside the tested paths. The timer check covers one contractual deadline. Simultaneous live listeners, concurrent workers, feed, order, edge and remote change workers remain untested here. Keep [record transactions](https://github.com/martinthommesen/Bloody-OpenMSP/issues/646), [database profiles](https://github.com/martinthommesen/Bloody-OpenMSP/issues/647) and [complete cutover](https://github.com/martinthommesen/Bloody-OpenMSP/issues/648) unqualified until the functional, security, recovery and operational evidence is available.
