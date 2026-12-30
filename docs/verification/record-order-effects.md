# Check a delayed order reply against two records

A worker can [report late provider evidence](../reference/fulfillment.md#recorddelayedorderreceipt)
without sending the operation again. Use this offline comparison to check
whether the original order step and its linked work item are sufficient for
the decision. The worker still writes through v25. The private record adapter
allows [progress reads](record-commands.md#check-order-dispatch-progress)
and must reject the delayed write before opening a connection.

## Compare the stored result

Run both commands from the checkout root with the [pinned toolchain](../toolchain.md).
Let Blood choose the engine for the first file because its generated cases
use `std.Tape`. Keep the replay token if a generated case fails.

```sh
blood test tests/postgres/order_effects.blood
blood test tests/state/record_order_effects.blood --engine native
```

The [v25 test](../../tests/postgres/order_effects.blood) uses the encrypted
store on a simulated disk and clock. It reserves an application and a
reversal in separate fixtures. For each command, compare the complete
reply or fault with the [same handler](../../domains/orders/delayed.blood)
running on a journal prefix and at most two company rows. Check current
authority before selecting the step. Only the original worker can follow
the stored work item ID.

| Request | Expected outcome |
| --- | --- |
| One second before the deadline | 409 with unchanged storage |
| At the deadline | `action=review`, both IDs, current position and a seal for the second change |
| Same evidence one second later | Current position and review acknowledgement without a new seal or write |
| Different evidence for the same dispatch | 409 with unchanged storage |

Reopen both owners after each command. The first accepted report must
advance the step and order by one revision each, in that order. Check
the actor, time, operation, payloads and journal links. Preserve the
initial observation, clear the lease and put the matching line under
review. Replacing just those two rows and appending both entries must
reproduce the entire company partition, including locks, row order and
saved replies. The directory must stay unchanged.

The generated check drops the second entry, then separately changes an
actor, operation, timestamp or deletion flag. Even after recomputing both
links and the returned seal, the comparison must reject the altered pair.

## Check the finite model

Require exhaustive `Proved` for
[RecordOrderEffects](../../tests/state/record_order_effects.blood) with
112 states and 2,128 transitions. Each action switches direction or selects
one of four windows or 14 [report variants](../../tests/state/orders/delayed.blood),
including repeats. Compare application and reversal at the deadline, after
a competing freeze, after an unknown observation and with just two journal
positions and one revision per row remaining.

An applied, partial or rejected provider result adds evidence. Invalid
receipts, a lease, the wrong caller, changed dispatch fields or a stale
revision must leave both views unchanged. After acceptance, reload the
serialized partition and retry. In ordinary cases a separate ticket
advances the position. At the limit, both revisions and the journal
sequence reach `u64.MAX`. The exact retry must work in either case.
Changed evidence, an idempotency key and a suspended company must fail.

The model uses in-memory records and a synthetic prefix at the numeric
limit. These fixtures use webhook orders without subscribers. They exclude
provider calls, concurrent writers, login and PostgreSQL persistence.
They cannot establish SQL permissions, generation capacity, atomic updates
or recovery after a lost commit.
