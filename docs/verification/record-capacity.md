# Check alarm and delivery sizes before import

Run the [native scenarios](../../tests/postgres/record_capacity.blood) and [state check](../../tests/state/record_capacity.blood) with synthetic data from the checkout root.

```sh
blood test tests/postgres/record_capacity.blood tests/state/record_capacity.blood --engine native
```

## Which fixtures qualify

The [record adapter](../../adapters/database/postgres/capacity.blood) measures each document as compact JSON in UTF-8. Both limits in its row must hold. One KiB is 1,024 bytes.

| Document | Without the fields that can change | Complete document | Fields excluded from the first measurement |
| --- | ---: | ---: | --- |
| Uncleared alarm in a company with an active TMF642 hub | 1,472 KiB | 1,504 KiB | `version`, `updated_at`, `ack_state`, `ack_actor_pseudonym_id`, `ack_at` |
| Uncleared alarm in a company without a hub | 3,040 KiB | 3,068 KiB | The same acknowledgement and revision fields |
| Pending or sending delivery | 3,040 KiB | 3,068 KiB | `version`, `updated_at`, `status`, `attempt_count`, `next_attempt_at`, `last_http_status`, `lease_hash`, `lease_actor` |

[Import](../../adapters/database/postgres/bootstrap.blood) and [readback](../../adapters/database/postgres/readback.blood) check the whole company. A hub registered after an alarm still counts. The qualification reserves room for every active hub regardless of filters, including those that only request creation events. Admission is strict: every subscription row must be an active TMF642 hub, and cancelled, page and notice deliveries are rejected rather than kept as unrelated records. The mixed-subscription selection fixture in [verify_members](../../tests/postgres/verify_members.blood) is helper-only; whole-company admission rejects it before readback. Cleared alarms, previously delivered or dead-letter deliveries and other unrelated records still have to fit their sealed fields.

The [queue check](../../adapters/database/postgres/deliveries.blood) also measures the updated alarm and each new or revised delivery, including a closing revision. Each sealed field passes a final byte check before it reaches the driver. Oversize data returns a 409 conflict. Discard the entire transaction. Shorten the synthetic fixture or actor identity and retry with the [verified source](source.md). Keep the original source intact. Never truncate an event, omit a matched hub or discard earlier committed work to fit.

Even without a hub, repeating the current acknowledgement with a new key saves a reply containing the complete alarm, its consistency position and a fingerprint. An alarm of 3,145,580 bytes fits its own sealed field with just nine bytes to spare. The reply exceeds the limit. The smaller import ceiling leaves room for that reply. The command stages the actual encrypted reply before advancing the checkpoint, including when the journal stays unchanged.

## Why an HTTP body can fit and a delivery can fail

The [outbox](../../domains/deliveries_outbox.blood) serializes the alarm into an event. The [delivery](../../domains/deliveries_queue.blood) stores that event as a JSON string. Quotes and backslashes need another escape. An alarm with 800,000 backslashes in `probable_cause` can fit both its own sealed field and the [4 MiB body limit](../../transport/policy/payload.blood). Its encrypted delivery can exceed 4 MiB.

The complete alarm can expand to twice its encoded length when quoted. At 1,504 KiB this leaves 32 KiB within the 3,040 KiB limit for the event wrapper and delivery fields. Another 28 KiB separates the two delivery limits. The [record envelope](../../kernel/encryption.blood) adds a 16-byte authentication tag before standard base64 encoding and 167 bytes of JSON framing, format, salt and nonce. A 3,068 KiB document therefore occupies at most 4,189,031 bytes, below the 4,194,304-byte limits in the [SQL schema](../../adapters/database/postgres/schema.sql) and [libpq adapter](../../adapters/database/postgres/client/results.blood). Each input or output batch still has an 8 MiB text budget.

The [local v25 store](../../adapters/database/partitions.blood) seals a whole partition. Pinned BSQLite budgets [64 MiB per buffered record](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/bsqlite/tree/btree.blood#L8-L9), including the [encoded row header](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/bsqlite/write/drain.blood#L8-L23). Check each store independently.

## Memory and proof boundaries

Measurement uses a one-byte output buffer. Only documents above the first limit and within the second need a temporary copy with the changing fields removed. Budget separately for the entire source owner, decoded pages, provisional fan-out and database buffers. The [queue](record-deliveries.md) admits at most 16 active jobs, almost 48 MiB of complete delivery JSON at the limit. A command can prepare work for up to 128 hubs before the queue check. These limits cannot predict peak memory or time holding the company lock.

Require a nonempty exhaustive `Proved` verdict for 16 states and 256 generated edges. The model checks all six document limits and the final sealed field at the limit and one byte over. Two controls exercise alarms just above the subscribed limit when the alarm is cleared or the company has no hub. Any input can follow any other, including a corrected retry. Native scenarios exercise real alarm ingestion, hub registration, acknowledgement, encryption, rejection with an unchanged checkpoint and exact replay after correction. These checks exclude database execution, concurrent writes, crash recovery, delivery to receivers and throughput.

On a fresh schema, the [private PostgreSQL exercise](record-linux.md#exercise-the-private-database) also [checks the final reply limit](../../tests/postgres/reply_bounds.blood). It imports a small alarm without a hub and enlarges only the pending command's copy to reach the check that import normally prevents. The sealed reply must fail with a 409 before the generation, receipt count, journal or stored records change. Using the original alarm and the same key must advance the generation and receipt count once without adding a journal entry. Both the unchanged decision and its exact replay must match v25. The exercise rolls back the entire transaction.
