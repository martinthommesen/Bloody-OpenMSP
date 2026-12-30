# Verify the reported ticket type

Run the [HTTP and command scenarios](../../tests/tmf/ticket_type.blood) and [state model](../../tests/state/tmf/ticket_type.blood) from the checkout root with [Blood 0.0.23](../verification.md).

```sh
blood test tests/tmf/ticket_type.blood tests/state/tmf/ticket_type.blood --engine native
```

## What a caller can rely on

A requester can report a business label such as `Bill Dispute` when opening a ticket. The [TMF621 adapter](../../adapters/tmf/input.blood) maps `ticketType` to [CreateWorkItem](../reference/workspace.md#createworkitem) input `ticket_type` before the service records the request for retries. The [work domain](../../domains/work.blood) accepts 1–128 Unicode scalar values on one line with at least one visible mark and no surrounding whitespace. It preserves the exact label. Even a label of `CHANGE` leaves the work kind `TROUBLE_TICKET`.

The [public view](../../adapters/tmf/view.blood) returns `ticketType` only when recorded. Older tickets and new tickets created without it stay unclassified. An earlier release could discard this field on TMF creation. Repeating that request with the label can now return 409 because the effective input changed. Check the original ticket before opening another.

[TMF621 v5.0.1 creation](https://github.com/tmforum-apis/TMF621_TroubleTicket/blob/main/TMF621-Trouble_Ticket-v5.0.1.oas.yaml#L3709-L3812) requires `description`, `severity` and `ticketType`. The [local profile](../protocols.md#write-a-resource) requires `name` and keeps those three fields optional. It accepts a reported type only on creation and defines no category list. The checks cover this subset and exclude TM Forum certification.

## Exhaustive checks

The model requires `Proved` over 60 states and 900 generated edges. Each of 15 actions sets one input, including repeats. Each state runs a fresh HTTP scenario with simulated storage and a requester in one company.

| Input | Values |
| --- | --- |
| Creation route | TMF621 POST or `/rpc/CreateWorkItem` |
| Reported type | Absent, multiword label, 128 or 129 non-ASCII characters, empty, padded, multiline, invisible only, null or a number |
| Retry | Same input, different label or same input after staff restrict visibility |

An invalid first submission must return 400, preserve the store bytes and allow correction with the same key. After a successful creation, an identical retry must return the original body. Changing the label with that key must return 409. Losing visibility must make both replay and detail GET return 404. Otherwise the detail GET must preserve the original label or its absence. Neither retry nor read may change the store.

The scenarios also check selected fields on lists and detail, rejected patches, a successful rename, replay of the original revision, absence after reopening, sync visibility and three queued deliveries. Creation queues a local update and a [ticket notice](ticket-status-events.md#check-an-opening). The rename queues a second local update. Replay the rename scenario with tape seed 353. Use seed 366 to check that subscriptions matching `ticket_type` or its value each receive the classified ticket once and skip the unclassified ticket. Local work events carry `ticket_type` only when the requester supplied a label. No network delivery occurs.

The finite model excludes arbitrary Unicode strings, multiple simultaneous errors, concurrent writers, external receivers and recovery of labels discarded before storage.
