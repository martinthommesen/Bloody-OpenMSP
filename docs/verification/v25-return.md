# Return after a destination accepts work

**Keep v25. Do not switch a live installation.** This test transfers every partition of one synthetic store between two builds with the **same** indexed trace layout. It does not qualify every OpenMSP record family, a PostgreSQL target or a production fence. Use the [ordinary recovery procedure](../store-recovery.md) for a real backup. Never apply the test triggers, keys or approvals to it.

The [earlier incident exercise](store-format.md) stops at a later destination edit. Here the operator returns to the original **build**, not the original **file**. Reopening that file would lose the edit, disclose a revoked responder's reply and offer a customer update for a second delivery.

The [company recovery exercise](company-custody.md) checks an isolated read-only copy. Its separate export key does not change v25 key custody or authorize a writable return.

## Decide whether to proceed

For this fixture require **zero lost accepted edits, zero repeated customer updates, zero unknown effects and at most one writable business copy**. At the two stops require zero writers. Budget 15 minutes from the first stop to a checked return or an explicit hold. On a miss, keep both copies stopped; a timeout never releases a writer. This is a local exercise objective, not a service guarantee or a deadline for an operator to settle an unknown effect.

| Boundary | Required observation | Rows / journal entries / receipts |
| --- | --- | --- |
| Source only | Acme version 2, one reserved credit, one pending local lookup. West's enrolled responder creates a ticket and one pending TMF621 update. North exists only in the directory. Save the checkpoint and a closed copy separately. | 142 / 169 / 50 |
| Drained | No workers in flight. Fence the original, interrupt staging after Acme and reopen the partial path: no business rows. Leave it closed. Start from the same sealed inventory at an unused name. Both guards refuse writes, including after an interrupted release. | 142 / 169 / 50 on the verified stage |
| Destination only | Accept “Destination confirmed the circuit is stable” once, despite a lost reply. Recheck West's original keyed reply, revoke the grant and require 403 on the same request. A synthetic peer accepts the update but drops its reply. Stop the worker; do not resend. | Version 3; one new edit receipt |
| Return requested | Require the peer's matching ID, payload digest and original 204, then record completion under the original unexpired lease. Seal an audit anchor and save a receipt without advancing the journal. Reject the earlier checkpoint. Freeze the destination. | 145 / 176 / 53 |
| Both stopped | Restore the old backup privately. It verifies against its own ID but not the latest one. Verify a current closed copy too. Reverse the logical transfer to a **fresh** path. Both retired copies must remain fenced. | 145 / 176 / 53 on the new copy |
| Original build only | The new copy retains version 3, the revocation, completed delivery, pending notices and receipts. The restarted worker cannot claim the completed delivery. Accept version 4 and run the local lookup once. A second poll does nothing. | 146 / 179 / 54 |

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

## What enforces the stop

The [inventory](../../tests/v25_return/inventory.blood) reads the complete [verified source](source.md) through end of stream. `openmsp/test/v25-indexed-traces/1` binds the exact build pair, paths, direction (generation 1 outbound, 2 return) and independently recorded snapshot ID to an encrypted envelope. Keep a separate trusted record of those choices. This generation is a test decision, **not** an immutable store identity built into v25. The format label or a directory epoch alone does not identify a copy.

The packet carries ordered current documents, all journal entries including deletions, and keyed receipts for each stored owner. It does not copy SQLite pages, index addresses or closed segment references. The local writer rebuilds lookup keys, trace indexes, token balances, segments and receipt pages. Compare every key, fingerprint, result and private receipt evidence, not enumeration order: v25 walks pages, not a global receipt append log. Compare row and journal order separately. Require the original journal as a prefix and every old receipt intact on return. A receipt-only change invalidates an approval even when both journal heads match.

The [test fence](../../tests/v25_return/fence.blood) uses `BEGIN IMMEDIATE` to drain the SQLite writer and a persistent trigger to refuse the final partition publication. Staging happens privately, before exposing the new path. The source's business seals stay unchanged; the trigger and phase table **do** change the working file's bytes. Preserve a separate byte-identical closed original. The harness leaves that backup out of service. Never put a writable backup on a service path.

An owner records one decision per direction in a separate disposable witness database. Under locks, authenticate the latest decision, verify both heads and require the retired and waiting triggers. Consume the decision **before** committing removal of the waiting trigger. A stop before consumption rolls back and can be retried after checking both copies. A stop between commits consumes the decision but may leave no writer. Inspect publication and hold; never replay a spent decision, even against the same old stage. A lost acknowledgement is not a rollback. See the [refusals](../../tests/v25_return/refusals.blood) and [delivery reconciliation](../../tests/v25_return/destination.blood).

The executable probes cover a direct incident edit, a provider directory write, HTTP test-router ticket creation, delivery claim and local action claim. These reach the [same transaction boundary](../../adapters/database/transactions.blood). The synthetic trigger returns 500 there, not an operational maintenance response. The test compares file bytes after refusals. A contending writer also exhausts a four-millisecond simulated budget with 503 `store_busy`. These checks do not stop network ingress or an already dispatched external request.

## Repeat on disposable data

Run the [native exercise](../../tests/v25_return/rehearsal.blood) with both ends on your trusted checkout:

```sh
BLOOD_NO_VERDICT_CACHE=1 blood test tests/v25_return tests/state/v25_return.blood --engine native --show-output
```

Require four passes, no skips or refusals. [ReturnGate](../../tests/state/v25_return.blood) requires **Proved, 64 states / 384 generated edges**. Six binary choices vary consumption, decision generation, each head and each required phase. This checks the actual release predicate, not crash ordering, cryptography, SQL or arbitrary concurrency.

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
for phase in source drain stage activate edit restore finish; do
  case "$phase" in stage|activate|edit) rev=$to ;; *) rev=$from ;; esac
  printf '%s' "$phase" > "$base/run/phase"
  (cd "$base/$rev" && blood test tests/v25_return/pair.blood --engine native --show-output)
  test -s "$base/run/$phase.ready"
  sha256sum "$base/run/"*.db
done
```

Require exactly one native pass per phase. Compare `start`, `current` and `final` in the run directory with the table. Save fresh snapshot IDs for each run. For process interruption use a **separate** fresh run under a supervisor: create an empty `interrupt` file beside `phase`, launch each test in its own process group, and wait for the exact phase name in its newly created `.ready` file. Stop only that owned group with `SIGKILL`, confirm termination, then start the next phase. Remove the interrupt flag before `finish`. No marker, unexpected exit, timeout or hash change on a closed copy means stop. The markers follow completed database work; they do not simulate a power loss during a disk write.

## Evidence and exclusions

On Linux x86-64, the [source](https://github.com/martinthommesen/Bloody-OpenMSP/commit/05aa2321088134c89155707b53f9cce4432a838a) → [destination](https://github.com/martinthommesen/Bloody-OpenMSP/commit/1ba771e2193cbdecb1125ccc21204422a0367a03) → source-build run reached all six interruption markers and passed `finish`. The seven invocations took about 120 seconds combined including compilation. The closed original stayed byte-identical throughout. The two restored backups matched their respective sealed checkpoints; only the later one included the revocation. Separately, [pre-index](https://github.com/martinthommesen/Bloody-OpenMSP/commit/323dd6462f0a4ab1cc404ef495698c3ccf683dd5) and [indexed](https://github.com/martinthommesen/Bloody-OpenMSP/commit/255f8bccc32602e96cb7467a37b80dd044ea3e10) CLIs refused one another's closed test copies in both directions on inspection and ticket creation (409, unchanged bytes). Never infer compatibility from `openmsp/v25/aes-256-gcm`.

This is a full read of a small fixture, not a bounded database lookup. Its 46 journal families across the two legs include site setup, catalog and order evidence, agreements, service links, monitoring, a bill, credit, tickets, a profile, trace records, enrollment, review and deliveries. There is no general transfer of inventory graphs, accounting runs, other approval types, shared outages or worker queues. A database candidate that cannot import the enrolled directory, pending TMF621 job or deleted order locks must reject the whole copy. Do not omit them or convert a notification to a different event type.

All files use a public test root and one trusted host. No separate company keys, external witness custody, rollback-resistant storage, live identity service or independent operator approval. No protection against a database administrator, replacement of the witness, an arbitrary writable clone or commands outside the tested paths. No simultaneous live listeners, timer, feed, order, edge or remote change workers. Keep [record transactions](https://github.com/martinthommesen/Bloody-OpenMSP/issues/646), [database profiles](https://github.com/martinthommesen/Bloody-OpenMSP/issues/647) and [complete cutover](https://github.com/martinthommesen/Bloody-OpenMSP/issues/648) unqualified until the functional, security, recovery and operational evidence is available.
