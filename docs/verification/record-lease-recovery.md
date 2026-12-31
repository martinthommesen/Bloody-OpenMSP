# Check an alarm lease across a restart

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

Run the [offline scenario](../../tests/postgres/lease_recovery.blood) and [recovery model](../../tests/state/record_lease_recovery.blood) from the checkout root.

```sh
blood test tests/postgres/lease_recovery.blood --engine native
blood test tests/state/record_lease_recovery.blood --engine native
```

## Exercise the private database

Use the [staged PostgreSQL runner](record-linux.md#exercise-the-private-database) with a fresh disposable cluster. The [live comparison](../../tests/postgres/live.blood) uses synthetic records and a simulated application clock. It makes no callback.

1. After the alarm acknowledgement and release, two deliveries are pending. The day worker claims the first. Both databases commit the grant, including its lease hash, deadline, attempt count and new journal entry. PostgreSQL updates the encrypted queue slot at its original ordinal.
2. After a clean database restart, the [reopen check](../../tests/postgres/recovery.blood) reconstructs the same claim on a new v25 fixture. Before replaying the Acme acknowledgement on PostgreSQL, it checks the stored release and pending second job, the independent stored predecessor audit entry (or genesis when the first checked entry is index 1), the next journal link, the exact head and the first job's worker, revision, lease hash and deadline. It compares all owners against the reconstructed fixture. Reading the stored predecessor adds one test-only audit lookup when the first checked entry is not index 1; it does not add a production command query or change the paired timing workload.
3. The test replays historical acknowledgements in transactions that roll back. A competing worker can claim the second job one second before the first expires. At the deadline the original completion fails. A replacement grant counts a second attempt, and its worker cannot settle it with the old token. The trial rolls back and the check compares the original stored ciphertext.
4. The [delivery comparison](record-deliveries.md) starts again with the original grant. It checks completion, backoff, retry and expiry without persisting further PostgreSQL changes. The reopened data can be checked again.

The fresh comparison also exercises a lost alarm reply through the [recovery helper](../../tests/postgres/recovery.blood). A winner commits a release while a second session keeps the earlier SERIALIZABLE snapshot and retries a competing release. The stale command must return the typed `Error.Conflict(.Serialization)` for the aborted query; every other conflict cause, error or uncertain outcome fails the control. The public wrapper still maps any confirmed conflict to 503 `store_busy`. The stale session must refuse `COMMIT`, and the stored winner evidence must remain unchanged. The synthetic [protocol model](postgres.md#what-the-models-prove) and native mapping controls establish only typed classification and the public mask; they exclude server execution. Only the live Linux exercise establishes the server's actual serialization response and rollback behavior, and no live `40001` result is assumed before that run succeeds.

Reconstructing a token is specific to this deterministic fixture. [ClaimDelivery](../reference/delivery.md#claimdelivery) does not accept an idempotency key. A new claim can select another job. Never dispatch on a grant with an unknown commit outcome or print a lease in diagnostics.

## Finite evidence

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Alarm lease recovery](../../tests/state/record_lease_recovery.blood) | 2 states and 12 edges. Reload two jobs and one grant. Only matching evidence opens the checked state. Seven controls change the head, queue slot, slot revision, actor, deadline, token or prior link. Closing, claiming another job, completing before expiry or replacing at expiry returns to the original committed snapshot after the trial is discarded. | PostgreSQL storage, concurrent sessions, process failure, real clock drift and receiver effects |
| [Journal predecessor links](../../tests/state/record_lease_recovery.blood) | 7 states and 49 edges. Bind production `valid_journal_entry` and `valid_journal_link` over genesis via `valid_journal_link(...,1,"")`, a valid prior entry, wrong tenant, wrong number, bad digest, a mismatched independent predecessor and an unexpected predecessor at genesis. Only exact links pass; the [native test](../../tests/postgres/lease_recovery.blood) checks every case and the existing readback chain check validates stored links. | PostgreSQL storage, real server execution and concurrent writers |

A passing private run covers an orderly restart with one committed lease. It leaves crash recovery, a committed completion across restart and recovery of a sent callback untested.
