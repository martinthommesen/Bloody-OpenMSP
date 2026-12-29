# Verify TM Forum field selection

Run the [conditional ticket model](../../tests/state/tmf/field_selection.blood) and [HTTP scenarios](../../tests/tmf/field_selection.blood) from the checkout root with [Blood 0.0.23](../verification.md).

```sh
blood test tests/state/tmf/field_selection.blood tests/tmf/field_selection.blood --engine native
```

## Check a cached ticket

The model requires `Proved` over 27 states and 243 edges. Nine actions set one input at a time, including repeats. Each state creates a ticket through HTTP, reads it as the owner and reuses the returned `ETag` in `If-None-Match`.

| Input | Values |
| --- | --- |
| Cached response | Full ticket, `fields=name`, `fields=status` |
| Requested response | Full ticket, `fields=name`, `fields=status` |
| Second read | Owner at the same revision, owner after a rename, requester without visibility |

At the same revision the owner gets a bodyless 304 only for the cached selection. A different selection or a rename requires 200, a new tag and the current fields, even when the selected status survives the rename. The hidden ticket returns 404 without a validator or location. The second GET must leave the tenant partition unchanged. The model uses one ticket, two principals, two revisions and simulated storage. It excludes arbitrary field names, concurrent edits and intermediary caches.

The scenarios also check collection and detail agreement, identity-only results, weak and mixed tags, rejected edits and retry with the full tag. They compare the same service ID in two companies, then advance the clock to the 600-second freshness deadline. A changed service status must invalidate its tag. Other checks cover usage CSV rejection of `fields` and the generated GET parameters for all eleven [local resources](../protocols.md#read-a-collection-or-item).

## Scope of the contract

[TMF621 v5.0.1 ticket detail](https://github.com/tmforum-apis/TMF621_TroubleTicket/blob/main/TMF621-Trouble_Ticket-v5.0.1.oas.yaml#L286-L298) and [TMF638 v5.0.0 service detail](https://github.com/tmforum-apis/TMF638_ServiceInventory/blob/main/TMF638-Service_Inventory_Management-v5.0.0.oas.yaml#L204-L216) allow first-level attribute selection. Both [ticket fields](https://github.com/tmforum-apis/TMF621_TroubleTicket/blob/main/TMF621-Trouble_Ticket-v5.0.1.oas.yaml#L4004-L4009) and [service fields](https://github.com/tmforum-apis/TMF638_ServiceInventory/blob/main/TMF638-Service_Inventory_Management-v5.0.0.oas.yaml#L6787-L6792) use comma-separated names.

The [read adapter](../../adapters/tmf/read.blood) selects only properties of the [public JSON view](../../adapters/tmf/view.blood) after the [authorized lookup](../../application/details.blood). OpenMSP keeps `id`, `@type` and `href` on each selection. It uses weak comparison for [If-None-Match](https://www.rfc-editor.org/rfc/rfc9110.html#section-13.1.2) and strong comparison for [If-Match](https://www.rfc-editor.org/rfc/rfc9110.html#section-13.1.1). Requiring a named full revision on [PATCH](../../adapters/tmf/write.blood) is local policy.

This check covers JSON resource reads. It excludes nested selection, hub operations, field selection on writes and [CSV downloads](../../adapters/tmf/usage.blood). It establishes neither full schema conformance nor TM Forum certification.
