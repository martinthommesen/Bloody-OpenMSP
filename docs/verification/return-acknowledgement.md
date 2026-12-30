# Check an unanswered alarm acknowledgement

During the [interrupted transfer exercise](record-stream.md#live-interruption-exercise), an operator acknowledges an alarm in Acme and loses the reply. Retrying immediately could create the very audit entries, delivery and receipt the operator needs to check. The [test](../../tests/postgres/stage_resume/return.blood) reads the staged database in a fresh read-only transaction before deciding what happened.

**Keep the original store frozen and other writers and workers stopped.** Even before this acknowledgement, Acme has a saved reply that exists only on the target. Seeing the earlier state cannot prove that an outstanding writer rolled back. The [pre-write return procedure](stage-fence.md#reopen-only-the-original) no longer applies.

## What the test requires

The trial uses one alarm, one active TMF642 subscription and the operator `night-watch`. The subscription starts after the alarm arrives. The [observer](../../tests/postgres/stage_resume/late.blood) predicts the claim in memory using a verified copy of the original, the first receipt-only request and the same fixed clock as the writer.

| Acme generation | Required evidence |
| --- | --- |
| 2, before the claim | The alarm is unacknowledged at revision 1. Two receipts exist. There is no delivery or claim receipt. This generation cannot qualify for a [return copy](../../tests/postgres/stage_resume/acceptance.blood). |
| 3, after the claim | Revision 2 names the responder. The alarm and one pending delivery extend the audit chain by two entries. The event identifies the alarm change. The queue contains that delivery with zero attempts. The third receipt contains the exact acknowledgement and audit seal. |
| 4, after a repeat under a new key | The fourth receipt preserves the decision without a new seal. The alarm, history and queue stay unchanged. This invalidates the generation 3 copy. |

For each transition the test checks the provisional write, rolls it back and requires the previous state. Only a confirmed rollback permits the test to proceed. It then commits once and withholds the result from the observer. The observer checks current access, the original request and key, the checkpoint, ordered records and receipts, and the other four scopes. It must recover the exact reply and reject an attempted release under the same key. Both results require a confirmed read commit and successful session close.

## Verify the result

From the checkout root with the [pinned toolchain](../toolchain.md) and `OPENMSP_TEST_*` settings unset, run the [native scenarios](../../tests/postgres/stage_resume/late.blood), [observation models](../../tests/state/return_late.blood) and [return eligibility checks](../../tests/state/return_generation.blood).

```sh
blood test tests/postgres/stage_resume/late.blood tests/state/return_late.blood tests/state/return_generation.blood --engine native
```

Require eight passes and a nonempty exhaustive `Proved` verdict for each model. `ClaimObservation` covers 5 states and 67 edges. `LateObservation` covers 5 states and 59 edges. Each starts ready and distinguishes rollback and commit before and after observation. Both try 14 checks in each of those four states, including withdrawn access, changed requests, conflicting evidence and failed or uncertain reads. A rejected inspection must preserve the state. In each committed claim state four extra checks remove the reply, restore the old alarm, substitute an event ID or remove the queue slot. All four must fail. The [generation model](record-stream.md#check-a-return-after-new-writes) separately covers 405 states and 11,610 edges.

For PostgreSQL, run the [stream comparison](stream-runner.md) on a fresh disposable installation. Require matching owner and records fingerprints after restart and restore. The live trial covers five scopes, with up to 200 records and 200 selection entries per scope. The models assume authenticated observations. The trial simulates a lost reply by withholding a confirmed result. It does not interrupt a database connection, test concurrent writers, dispatch a webhook or authorize a cutover.
