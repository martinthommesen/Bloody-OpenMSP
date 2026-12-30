# Verify assertion counts after a batch

For this private [PostgreSQL comparison](../adr/0006-record-storage.md), install the [schema](../../adapters/database/postgres/schema.sql) in a fresh disposable database and import the verified synthetic v25 source. Keep earlier databases intact. The [current format](../adr/0006-record-storage.md) gives each populated assertion selection its own `fact_count`.

## Check the subject history

A fresh [IngestAssertions](../reference/context.md#ingestassertions) or [StreamEdgeAssertions](../reference/automation.md#streamedgeassertions) command appends every observation to the journal. For each subject, the [writer](../../adapters/database/postgres/fact_counts.blood) appends observations in journal order to the two [imported selections](../../adapters/database/postgres/bootstrap.blood). A predicate puts the row in the outgoing selection. Other rows enter the node selection. Future observations and retirements count in both cases.

The source collection determines which count can change. Each populated assertion selection has a sealed `fact_count` with revision equal to its length, from 1 through 500. [Ticket histories](record-timeline.md) have separate `timeline_count` rows. Other counts stay in `selection` at revision zero, including the mandatory counts for empty subscription and site lists.

Before extending or [reading](record-assertion-history.md) a subject, the [adapter](../../adapters/database/postgres/membership.blood) checks up to 501 positions against the authenticated count, including each row binding. An absent count requires an empty selection. A gap, a foreign member, a surplus row or a 501st observation of either kind must abort the transaction. The owner lock covers each write. Each affected group gets one count insert or an update conditional on the previous revision. A stale revision must leave the old count intact. Discard every staged write on failure, including the receipt.

Run [full readback](../../adapters/database/postgres/verify_members.blood) to compare both count families, physical totals and exact row order with the restored source. A single lookup cannot detect the simultaneous loss of a count and every one of its members. These checks cannot detect rollback of an entire consistent database without independent evidence.

## Check a complete selection

[GetNode](record-node-detail.md) and [ListNodeAssertions](record-assertion-history.md) need every observation in each requested selection. The [assertion reader](../../adapters/database/postgres/assertion_members.blood) opens the sealed count first. One query then returns the ordered positions, bindings and matching encrypted records. Only the record lookup filters by family and length. The membership check still sees unexpected families, positions beyond the count and members without a matching record. A missing count still requires this query.

Require the count and every binding to agree before checking for missing records. A missing revision means the join found no record. A present revision with an empty payload means the envelope exceeds 16 KiB. Fetch it separately in the same snapshot and check its revision again. Open documents in position order only after the selection passes. Appends and full readback retain their separate checks of membership and counts.

For the [3,000-resource recovery trial](inventory-recovery.md), expect one fewer SQL submission per populated assertion selection compared with fetching memberships and documents separately. Each detail read needs one populated assertion selection. Each history read needs two. That predicts 9,000 fewer submissions per complete scan. Measure elapsed time separately on each server version.

## Run the checks

From the checkout root, use the [pinned toolchain](../toolchain.md).

```sh
blood test tests/postgres/fact_counts.blood tests/postgres/assertion_members.blood --engine native
blood test tests/state/record_fact_counts.blood tests/state/record_assertion_members.blood --engine native
```

Require nonempty exhaustive `Proved` results for the [count and batch models](../../tests/state/record_fact_counts.blood) and the [joined selection model](../../tests/state/record_assertion_members.blood).

| Model | Bounds and required outcome |
| --- | --- |
| FactCount | 501 states and 4,008 transitions. From absence or any count through 500, try increments of 1, 2 or 500, a repeat, a reset, a zero prior revision, an immutable update or the largest unsigned count. Only a legal advance changes the revision. Rejection leaves the same count available for retry. Check absence and counts 1 and 2 against all prefix lengths from 0 through 3. |
| FactBatch | 16 states and 144 transitions. Vary either position in a two-observation command. Compare the same subject, another subject and an edge with restored membership. Reject a foreign owner, deletion, missing row, reordered journal or wrong operation. Every check preserves the input, including a corrected retry. |
| AssertionMembers | 48 states and 2,304 transitions. For node and outgoing selections, cross absence or counts 1 and 2 with lengths 0 through 3. Also try twelve changes to a two-row result per selection. Check the first error, unchanged input and a corrected retry. Any case can follow another. |

The [native scenarios](../../tests/postgres/fact_counts.blood) check sealed counts, substituted evidence, prefix gaps and interleaved subjects. The [membership tests](../../tests/postgres/assertion_members.blood) check column counts, missing targets and the 500th and 501st positions. Use the [private database exercise](postgres-runner.md#exercise-the-private-database) to check stale updates, refusal to modify the subscription count and the order of read failures under the application role. The models exclude SQL, encryption, concurrent transactions, crash recovery and timing.
