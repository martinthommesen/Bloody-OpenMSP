# Decide whether to restart delivery after restoring a backup

An older backup can show a notification as pending even after a customer received it. This drill restores a closed encrypted v25 SQLite store in a new private directory, inspects the later original and consults an offline receiver. It exercises the decision to restart workers on the later original. All stores and identities are disposable.

[Store recovery](../store-recovery.md) · [Run the checks](../verification.md) · [Add a state check](../verification.md#adding-a-state-check)

## What the drill exercises

The native scenario is [v25.blood](../../tests/recovery_direction/v25.blood), with its shared protocol and synthetic destination in [fixtures.blood](../../tests/recovery_direction/fixtures.blood).

1. Register a destination with a **one-attempt** policy. Queue three updates and save a verified snapshot ID and a closed backup. All three deliveries are pending at this checkpoint.
2. On the original, claim A and C and retain both grants. Dispatch A to the offline peer. It checks the delivery ID and payload, records acceptance and its HTTP 204 response, then drops the acknowledgement. **Interrupt the worker before it reports the result.** This leaves A in `sending`. Without this interruption, [poll_event](../../worker/runner.blood) reports the transport failure as status 0 through `CompleteDelivery`, which dead-letters A under the one-attempt policy. The receiver can confirm that B has never arrived. Its records for C are unavailable.
3. Append a keyed incident edit. Seal the journal, then seal it again with an idempotency key. The two claims, edit and first seal advance the journal by four. The edit and second seal add two receipts. The second seal alone changes the snapshot ID **without changing the journal head**. Verifying against the ID from before that seal must fail.
4. With workers paused, restore the backup into a new directory. Check both snapshot IDs, the common history, event IDs, delivery payloads, active subscription, claimants, lease hashes and deadlines. Compare the edit with its saved reply and read both keyed receipts through fresh database handles. Neither receipt exists in the restored copy.
5. Match each delivery ID and payload against the independent record. Apply the decision below, then repeat with the entire ledger unavailable.

| Destination evidence | Later original | Restart decision |
| --- | --- | --- |
| A: accepted, reply lost | Sending with an unexpired lease | Only the original claimant can report the receiver's recorded 204 for this ID and payload. A different claimant is refused without changing the database. Hold if the original success status is missing. No repeat send. |
| B: confirmed absent | Pending, no attempts | Allow the configured worker to claim under current authority and send once. |
| C: unknown | Sending, already at the attempt limit | Keep isolated. Restart a new worker at lease expiry: it moves C to `dead_letter` without dispatch. Leave C for manual reconciliation. |
| Ledger unavailable | All three outcomes unknown | Hold both copies. No completion, claim or send. All three files and the destination counters stay unchanged. |

After a successful restart, A and B each have one acceptance, C has none, both receipts and the edit still match, and four more journal entries account for A's completion, B's claim and completion, and C's move to `dead_letter`. Reopening the store shows `last_http_status` 204 for A and 202 for B. The backup and restored copy remain byte-identical to the checkpoint.

## Safe operator boundary

- Pause delivery and change workers and preserve the original, backup and restored copies before inspecting either copy.
- Verify each copy against its independently recorded snapshot ID. Do not initialize a replacement store at a failed path.
- Use an independent destination ledger. Never submit a live write to discover whether it already ran.
- Treat a missing entry or a payload mismatch as unknown. A retryable unknown action can be sent again as soon as its lease expires. Keep the worker stopped unless each such action is isolated. Never replay a dead letter to test whether the customer received it.
- Select a verified later original only when the later edit matches its independent record and the destination reconciliation is safe. Do not silently discard later edits or activate a restored copy automatically.
- Record the recovery point, later snapshot ID, decision time, unresolved IDs and authorizing operator in the recovery log. Keep lease values and keys private. This drill supplies a synthetic operator; a real restart requires your own approval process.

## Proof bounds

[RecoveryDirectionModel](../../tests/state/recovery_direction.blood) checks **512 states and 4,608 transitions**. Nine toggles cover verification of each copy, the edit, ledger, restart authority, three outcome classes and isolation. The same `recovery_plan` used by the drill must preserve the counts, refuse an unverified restore, hold when evidence or authority is insufficient, and never activate the restored copy.

[RestoreClaimModel](../../tests/state/restore_claim.blood) checks **192 states and 1,728 transitions** using registration, queue, claim and completion commands. It varies the destination result, availability of the recorded HTTP status, one or two attempts, expiry, payload match, restart authority and subscription withdrawal. A completed update requires its original success response before reporting it. After partition serialization and reload, only a confirmed pending update on an active route may receive a new claim. A later idle claim checks that an unknown exhausted delivery remains held.

The models cover one instance of each class or one delivery at a time. The native drill creates new worker objects against the real database and advances a simulated clock for expiry. It excludes OS process failover, concurrent writers, network faults beyond the offline acknowledgement loss, external ledger reliability and human approval. There is no automatic failback or production reconciliation command.

## Run the checks

```sh
BLOOD_NO_VERDICT_CACHE=1 blood test tests/recovery_direction/v25.blood tests/state/recovery_direction.blood tests/state/restore_claim.blood --engine native --show-output
blood run .agents/skills/check.blood
```

Both model tests require `Proved` at the stated bounds. Keep the two `RESTORE_DRILL` lines. Each records the trusted point and journal count, later ID, decision, counts by outcome, unresolved delivery IDs and restart actor. `elapsed_ns` measures from opening the unused restore location through the decision, including verification and refusal checks. It excludes initial backup creation, worker cycles and human response. Expect `ResumeOriginal` with `1/1/1` and `recovery-operator`, then `Hold` with `0/0/3` and `none`.
