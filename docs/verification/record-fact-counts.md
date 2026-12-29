# Verify node facts after an assertion batch

For this private [PostgreSQL comparison](../adr/0006-record-storage.md), install the [schema](../../adapters/database/postgres/schema.sql) in a fresh disposable database and import the verified synthetic v25 source. Keep earlier databases intact. [`record-qualification/7`](../../adapters/database/postgres/records.blood) changes the opaque record addresses and allows the application role to update one additional family, `fact_count`.

## Check the subject history

A fresh [IngestAssertions](../reference/context.md#ingestassertions) command appends every observation to the journal. For each subject, the [writer](../../adapters/database/postgres/fact_counts.blood) adds the new node observations in journal order to the [imported selection](../../adapters/database/postgres/bootstrap.blood). Future observations and retirements count. Edges remain in the journal and row order, outside the node projection.

The source collection determines which count can change. Each occupied node assertion selection has a sealed `fact_count` with revision equal to its length, from 1 through 500. All other counts stay in `selection` at revision zero, including the mandatory counts for empty subscription and site lists.

Before extending or [reading](record-node-detail.md) a subject, the [adapter](../../adapters/database/postgres/membership.blood) checks up to 501 positions against the authenticated count, including each row binding. An absent count requires an empty selection. A gap, a foreign member, a surplus row or a 501st node fact must abort the transaction. The owner lock covers the command. Each affected group gets one count insert or an update conditional on the previous revision. A stale revision must leave the old count intact. Discard every staged write on failure, including the receipt.

Run [full readback](../../adapters/database/postgres/verify_members.blood) to compare both count families, physical totals and exact row order with the restored source. A single lookup cannot detect the simultaneous loss of a count and every one of its members. These checks cannot detect rollback of an entire consistent database without independent evidence.

## Run the checks

From the checkout root, use the [pinned toolchain](../toolchain.md).

```sh
blood test tests/postgres/fact_counts.blood --engine native
blood test tests/state/record_fact_counts.blood --engine native
```

Require exhaustive `Proved` results for both [models](../../tests/state/record_fact_counts.blood).

| Model | Bounds and required outcome |
| --- | --- |
| FactCount | 501 states and 4,008 transitions. From absence or any count through 500, try increments of 1, 2 or 500, a repeat, a reset, a zero prior revision, an immutable update or the largest unsigned count. Only a legal advance changes the revision. Rejection leaves the same count available for retry. Check absence and counts 1 and 2 against all prefix lengths from 0 through 3. |
| FactBatch | 16 states and 144 transitions. Vary either position in a two-observation command. Compare the same subject, another subject and an edge with restored membership. Reject a foreign owner, deletion, missing row, reordered journal or wrong operation. Every check preserves the input, including a corrected retry. |

The [native scenarios](../../tests/postgres/fact_counts.blood) check sealed counts, substituted evidence, prefix gaps and interleaved subjects. Use the [private database exercise](postgres-runner.md#exercise-the-private-database) to check stale updates and refusal to modify the subscription count under the application role. The models exclude SQL, encryption, concurrent transactions, crash recovery and timing.
