# Compare assertion history and node lookups

Run the [offline trial](../../tests/postgres/assertion_ingest.blood) from the checkout root with the [pinned compiler](../toolchain.md). It uses an encrypted v25 store on a simulated disk.

```sh
blood test tests/postgres/assertion_ingest.blood --engine native
```

## Check the source

The [fixture](../../tests/postgres/assertion_ingest/oracle.blood) registers a topology connector, creates aliases for a cold room and its sensor, then records one service observation. A worker sends seven observations through [IngestAssertions](../reference/context.md#ingestassertions). The last edge points into another company. Require 403 for the entire batch and a successful retry of the first six observations with the same key.

Check [GetNode](../reference/context.md#getnode) through both aliases. The later of two service observations with equal effective times must win. The sensor changes from `Probe` to `Future` exactly 60 seconds later on a separate simulated clock. Retiring the service and its outgoing edge leaves no current service, so the lookup returns 404. An operator then confirms the service manually.

The ten stored assertions include three edges. Check the canonical endpoints, original spelling of the retirement, source priority, freshness deadline and journal actor against the [history rules](../protocols.md#interpret-assertion-history). [ListNodeAssertions](../reference/context.md#listnodeassertions) on v25 must return all seven service rows in reverse order, including both outgoing edge observations.

## Compare the private database

Run the [private database exercise](postgres-runner.md#exercise-the-private-database) on Linux. Before the durable fixture, the [assertion controls](../../tests/postgres/assertion_controls.blood) import the one-observation snapshot into its own transaction. First compare [nine source refusals](record-assertion-writes.md#check-source-identity) against v25. Check the exact faults and unchanged database image after each attempt.

Then compare the 16 ingest, replay and projection calls against v25, including exact faults and replays of both an imported receipt and a new one. Wrong company, missing worker binding and lost ingest access must return 403. A stale binding version and changed input on a saved key must return 409.

Reads, early refusals and exact replays must leave the visible sealed records and membership bindings unchanged. Restore the small partition and compare its ordered rows, journal, lookup indexes and four receipts by key. Reject stale updates to each of the two service counts and an attempt to change the fixed subscription count. Compare [seven history calls](../../tests/postgres/assertion_ingest/history.blood) against the same source, including ordered pages, access refusals and a malformed token.

The [capacity trial](../../tests/postgres/assertion_ingest/capacity.blood) adds 498 sensor observations to the two already present. Both stores must show `Reading 500`, replay the batch and accept another edge. Verify all 502 sensor observations across a page of 500 and a page of two.

A final batch contains a service observation followed by sensor observation 501. The v25 store accepts both. The record adapter must return 409 while appending memberships. Close that session immediately to roll back all staged changes. A fresh session must find no transfer header, records or memberships for either owner.

Use a [separate transaction](../../tests/postgres/assertion_ingest/capacity.blood) to reach the outgoing limit. Start with one edge, refuse 500 more and confirm rollback. Retry with the same key and 499 edges. Check the count, replay and newest-first page against the source.

See the finite checks for [assertion history](record-assertion-history.md), [assertion writes](record-assertion-writes.md), [fact counts](record-fact-counts.md) and [node detail](record-node-detail.md). This trial covers one synthetic company and its provider. Subscriber delivery, concurrent writers and recovery of committed assertions after restart remain outside this trial.
