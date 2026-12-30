# Verify ticket creation and status notifications

## Check an opening

Use a disposable company and a synthetic ticket. Leave the delivery worker stopped. Register a [TMF621 hub](../protocols.md#subscribe-to-events) with `query` set to `eventType=TroubleTicketCreateEvent`.

1. Create a trouble ticket with a fresh key. Read it with `fields=status,creationDate` before editing it. Save the ticket ID and those two values.
2. As an administrator, call [ListWebhookDeliveries](../reference/delivery.md#listwebhookdeliveries) with the new subscription ID. Expect one pending delivery. Repeat the creation request with the same key and inputs. The same delivery ID should remain. The list omits event types and bodies.
3. [Approve a synthetic receiver](../worker.md#approve-a-destination) for this subscription. Use the mutual TLS configuration without the two signing fields and run one worker cycle. At the receiver, inspect the [creation notice](https://github.com/tmforum-apis/TMF621_TroubleTicket/blob/main/TMF621-Trouble_Ticket-v5.0.1.oas.yaml#L3274-L3291). Its `@type` and `eventType` are both `TroubleTicketCreateEvent`. Check `correlationId` against the ticket ID. Under `event.troubleTicket`, compare `status` and `creationDate` with the read in step 1. Expect `acknowledged` and the opening time. The [delivery test](../../tests/tmf/creation_delivery.blood) checks the list and worker views offline.

A new ticket opened by an alarm also produces this notice. Editing a ticket or linking an alarm to an existing one must not produce another opening notice. A ticket tied to a site order or service case stays outside this company hub.

Repeat with a fresh, unfiltered subscription and a new ticket. The [outbox](../../domains/deliveries/outbox.blood) queues a local update followed by the notice. Look for two delivery IDs with the same `jetstream_seq` in step 2. Both point to the opening journal entry. The local event ID is its hash. The creation event ID is the digest of the encoded pair `[eventType, entry hash]`. Each matching subscription gets a separate delivery of the same event. Delivery order at the receiver can differ.

## Check a status change

Register a [TMF621 hub](../protocols.md#subscribe-to-events) with `query` set to `eventType=TroubleTicketStatusChangeEvent`. Approve the [worker destination](../worker.md#approve-a-destination) separately. Move an incident from open to in progress. Check the receiver for one [status event](https://github.com/tmforum-apis/TMF621_TroubleTicket/blob/main/TMF621-Trouble_Ticket-v5.0.1.oas.yaml#L3679-L3708). This example uses synthetic identifiers.

```json
{
  "@type": "TroubleTicketStatusChangeEvent",
  "eventType": "TroubleTicketStatusChangeEvent",
  "eventId": "af2969ff5297f86481e3771831beebe5f90889c338f71b75ceffe5e10419f8ec",
  "eventTime": "2027-01-15T08:00:05Z",
  "correlationId": "64104272-047c-81fc-a242-9a0305f66576",
  "event": {
    "troubleTicket": {
      "@type": "TroubleTicket",
      "id": "64104272-047c-81fc-a242-9a0305f66576",
      "href": "/tmf-api/troubleTicket/v5/troubleTicket/64104272-047c-81fc-a242-9a0305f66576",
      "status": "inProgress",
      "statusChangeDate": "2027-01-15T08:00:05Z"
    }
  }
}
```

Use the company from the [authenticated delivery](../worker.md#event-contract) and an authorized account to read the ticket. For company `acme`, append `?tenantId=acme&fields=status,statusChangeDate` to the link. At the same revision, the returned item must equal `event.troubleTicket`. The notice excludes the requester, title, comments, change reason and other ticket details.

The [outbox](../../domains/deliveries/outbox.blood) records the timeline entry's sequence on the delivery and uses its hash as `eventId`. All matching subscriptions share that event ID. Each gets its own delivery ID. Deduplicate attempts by the delivery ID in the request header. Group changes by company and `correlationId`, the ticket ID. Two changes can share a timestamp or arrive out of order. Read the current ticket to reconcile them.

## Compare the visible status

The [ticket projection](../../domains/integrations/ticket_status.blood) maps local states to the TMF621 v5.0.1 vocabulary. The same mapping applies to item and collection reads.

| Local lifecycle state | Ticket status |
| --- | --- |
| `OPEN`, `ACKNOWLEDGED` | `acknowledged` |
| `IN_PROGRESS` | `inProgress` |
| `WAITING_CUSTOMER`, `WAITING_VENDOR`, `WAITING_CHANGE`, `AWAITING_CLIENT_INFO`, `PENDING` | `pending` |
| `AWAITING_CLIENT_SIGN_OFF`, `HELD` | `held` |
| `REJECTED`, `CANCELLED`, `CLOSED`, `RESOLVED` | `rejected`, `cancelled`, `closed`, `resolved` respectively |

On upgrade, refetch cached tickets without `If-None-Match`. The three `WAITING_*` states now render as `pending` on tickets. A full [validator](tmf-fields.md) can retain the same revision across that change. The local lifecycle, stored revisions and existing delivery bodies stay intact. Earlier transitions are never backfilled.

Only a transition between different projected statuses produces the status event. For example, moving from `OPEN` to `ACKNOWLEDGED` still updates the local history and change date. The local work upsert still fires. An unfiltered subscription receives both events on a move from `OPEN` to `IN_PROGRESS`. Each event has its own source entry. Only approve destinations trusted with internal company records.

## Run the checks

Use the [pinned Blood toolchain](../toolchain.md) from the checkout root.

```sh
blood test tests/tmf/creation_event.blood tests/tmf/creation_delivery.blood tests/tmf/status_event.blood tests/worker/ticket_status.blood --engine native
blood test tests/state/tmf/ticket_status.blood tests/state/tmf/ticket_fanout.blood tests/state/discovery.blood --engine native
blood test tests/workflow_regressions.blood tests/recovery/settlement.blood tests/worker/event_body.blood --engine native
```

Require a nonempty exhaustive `Proved` result for each model.

| Model | Finite inputs and expected outcome |
| --- | --- |
| [TicketStatus](../../tests/state/tmf/ticket_status.blood) | 484 states and 21,296 edges. Set either starting or requested state to any of the 22 local lifecycle states. Check both public and local target spellings. Require the patch adapter to return 409 for the same public status and select the expected local target for a distinct one. Compare the separate staff command with the independent transition table and ticket spelling. Invalid states and refused moves must preserve both partitions. Each accepted move adds one timeline entry. The status-only subscription gets exactly one notification when the projected status changes. |
| [TicketFanout](../../tests/state/tmf/ticket_fanout.blood) | 108 states and 1,836 edges. Combine six actions with nine filters and active or retired registration. Check creation, edits, comments, public and equivalent status changes and restricted case closure. Compare the full local update and both notice types with their source entries. Check event names, case-sensitive selection, matching text, titles absent from notices and distinct delivery IDs. A keyed retry must leave the partition unchanged. |

The [HTTP and outbox checks](../../tests/tmf/status_event.blood) register three matching receivers and retire one before the first transition. The two active subscriptions must have the same event ID and bytes with different delivery IDs. Retiring the second receiver cancels its pending delivery. Only the remaining subscription gets the next change. The checks also compare the reopened queue with the authorized read and reject altered history.

Echo `pending` by merge patch and by JSON Patch for all three `WAITING_*` states. Expect 409, unchanged store bytes and a successful change to `inProgress` at the same revision. With tape seed 375 also try `open` from `ACKNOWLEDGED`, `waiting_customer` from `WAITING_VENDOR` and `held` from `AWAITING_CLIENT_SIGN_OFF`. All three must fail without a write. For two transitions at the same instant, check the status against the target in each timeline entry. Replacing both the sequence and event ID with the other entry’s values must fail the comparison.

The [worker scenario](../../tests/worker/ticket_status.blood) checks that a move to `HELD` at version 2 succeeds with a fresh key. Reusing the original key on that same snapshot must fail with a fingerprint conflict. A simulated receiver checks the signed bytes across lease replacement and dead-letter replay. The scenario also exercises stale approval, revoked access and retirement. The [swarm rollback test](../../tests/worker/event_body.blood) forces an oversized local upsert after a status change. Both companies must remain unchanged until a corrected retry. [Automatic recovery](../../tests/recovery/settlement.blood) must preserve alarm events and page handling.

These checks cover synthetic tickets and the local queue. The finite models exclude concurrent actors, arbitrary filters and histories, transport and crashes. The [private PostgreSQL comparison](record-deliveries.md) covers delivery handling separately. These checks do not exercise ticket transitions on PostgreSQL or establish TM Forum certification.
