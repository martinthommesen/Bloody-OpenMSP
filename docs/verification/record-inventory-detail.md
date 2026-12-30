# Compare published service and resource details

The [TMF reader](../../adapters/tmf/read.blood) requests a single node by pairing [ListNodes](../reference/context.md#listnodes) with a typed service or resource lookup. The private PostgreSQL comparison exercises this request against imported records. Ordinary collection queries stay outside the comparison.

Run the [scenario](../../tests/postgres/inventory_detail.blood) and [state check](../../tests/state/record_inventory_detail.blood) from the checkout root.

```sh
blood test tests/postgres/inventory_detail.blood
blood test tests/state/record_inventory_detail.blood --engine native
```

## Which row can qualify

After [authorization](../../application/authorization.blood), the [loader](../../adapters/database/postgres/node_detail.blood) resolves a plain alias in the selected company. A link beginning with `~` carries the subject digest directly, even when that link is also an alias. [GetNode](record-node-detail.md) treats the same spelling as a literal SID or alias.

Both paths use the [ordered selections](record-detail-index.md) of at most 500 stored nodes and 500 node assertions. The [inventory projection](../../domains/integrations/inventory.blood) checks the current layer and exact selector. A digest of a plain SID cannot give that SID a second public link. Missing nodes and wrong layers return 404. An ambiguous opaque link or a misplaced or repeated member returns 409. On success the [detail reader](../../application/details.blood) returns the node directly.

## What to check

Require an exhaustive `Proved` result for 140 states and 1,960 generated edges. Cross seven selectors with five histories, both published layers and two roles (client and requester). Selectors cover a plain SID, an alias to a SID containing a slash, its opaque link, a digest of the plain SID, the raw slash path, a malformed digest and an unknown ID. Histories cover a current observation, a stored node, an equal-time replacement, a future replacement and retirement. Each state can retry or change one input. The model compares complete replies or faults with an authorized full partition and checks that the source and directory stay unchanged.

Use the [private database exercise](postgres-runner.md#exercise-the-private-database) for SQL coverage. The fresh-store comparison stages a synthetic company and checks nine inventory reads and [seven party role reads](record-published-detail.md#compare-a-party-role) against the local store. One alias shares a spelling with a valid opaque link. For inventory, expect three successful reads, four 404 faults and two 403 faults. The two denials cover a requester and an operator from another company. The test compares the visible sealed records before and after the reads. Closing the session discards the transfer.

The model substitutes source ordinals for SQL. It excludes concurrent updates, provider shifts, damaged storage and timing. The comparison leaves gateway routing, representation and conditional responses to the [TMF tests](../../tests/tmf/read.blood).
