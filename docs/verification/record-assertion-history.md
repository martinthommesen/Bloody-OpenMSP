# Check the history of a subject and its outgoing relationships

Run [ListNodeAssertions](../reference/context.md#listnodeassertions) against a frozen v25 fixture and the [private PostgreSQL comparison](../adr/0006-record-storage.md). A customer’s service history includes observations of that service and changes to relationships it reports. A relationship pointing **to** the service belongs to the reporting subject. The latest [node projection](record-node-detail.md) answers a different question and can be absent even when there is history.

## Compare pages

The [read path](../../adapters/database/postgres/assertion_history.blood) checks the company and current access before resolving the trimmed subject or its alias. It retrieves up to 500 node observations and 500 outgoing observations. The [two counts](record-fact-counts.md) include superseded reports, future observations and retirements. Use a fresh target when the record format changes.

Run the shared [alias and count checks](record-node-detail.md#check-alias-and-count-lookup). A direct subject returns both count slots together. Finish the node observation read before opening the outgoing count. Even an absent count requires checking for unexpected members.

The [source check](../../adapters/database/postgres/assertion_order.blood) requires each version-one observation to point to its own journal change. Positions must increase in source order. Gaps for other collections are valid. A swap between a node and an edge can preserve both individual selections while changing the result, so check the complete order during import and readback.

At query time, reject an invalid selection, a repeated ID or a journal position that repeats, decreases within a selection or exceeds the company checkpoint. Merge the two streams in increasing position order. The [domain handler](../../domains/topology.blood) selects the exact subject, reverses the rows once and applies the caller’s page. An unknown subject returns an empty page. Discard the private transaction on error.

In the [live trial](record-assertion-ingest.md), use the client’s first page of two service observations and the operator’s continuation. The first page contains the manual confirmation and the withdrawn relationship. Token `2` takes precedence over offset 1 and returns the five remaining observations. Verify each row, the visible total, the continuation and the consistency fields against v25. Confirm the source checkpoint and destination records remain unchanged.

The [node fixture](../../tests/postgres/node_detail.blood) also compares a continuation containing an observation whose envelope exceeds 16 KiB. The [complete selection checks](record-fact-counts.md#check-a-complete-selection) apply even to a one-row page. Require a 409 for a member beyond the node count and for an outgoing member without a count. Neither refusal may change the stored evidence.

## Run the offline checks

```sh
blood test tests/postgres/assertion_order.blood tests/postgres/assertion_history.blood
blood test tests/state/record_assertion_order.blood tests/state/record_assertion_history.blood --engine native
```

Require nonempty exhaustive `Proved` results for both models.

| Model | States and generated edges | What to verify |
| --- | --- | --- |
| [Assertion order](../../tests/state/record_assertion_order.blood) | 48 and 672 | Cross twelve source variants with node or edge and report or retirement. Check that the ordinary audit passes each fixture. Accept only the original order with matching journal positions, revision and kind. After each refusal, check an unchanged source and a successful correction. |
| [Record history](../../tests/state/record_assertion_history.blood) | 576 and 10,368 | Cross two companies, direct and aliased names, four principals, six histories and six page requests. Compare selected and complete execution, independent expected order, access refusals, malformed tokens and unchanged inputs. |

The [scenario tests](../../tests/postgres/assertion_history.blood) also check current assignments, expiry and a corrected retry. These models exclude SQL execution, concurrency, crash recovery and large histories. A small page may still load 1,000 candidate rows, including separate reads of [large records](record-capacity.md). Measure total memory and latency before using these bounds for sizing.
