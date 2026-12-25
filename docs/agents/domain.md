# OpenMSP vocabulary

Follow the [execution model](../architecture.md) and [command boundary](../../kernel/command.blood). Keep the public spelling of methods and enum values in examples. When a decision changes a public contract, capture the invariant and recovery path with it.

| Term | Meaning |
| --- | --- |
| Provider | The MSP responsible for the directory and shared catalog |
| Tenant | One client organization and the scope of its operational state |
| Principal | An authenticated actor, role and tenant binding |
| SID URI | A stable service or resource identity in the TM Forum information model |
| CFS and RFS | A customer-facing service and a resource-facing service that helps realize it |
| Assertion | A sourced observation about a graph node or relation with a validity interval |
| Blueprint | A versioned catalog or process definition. Orders retain their selected revision |
| Work item | A ticket, service order, change or problem with its own lifecycle, audience and revision |
| Lease | A time-limited claim on a task that can expire or be reassigned |
| Receipt | A saved outcome bound to a command, caller and idempotency key |
| Audit seal | A sequence and entry hash identifying a committed change in a tenant journal |

Check intended terminology against the [upstream contracts](https://github.com/martinthommesen/openmsp/tree/6ae071742e450edbc4f7f8386f6f697ba4cee4edbad3143cc81dd0b9f74d57ba/proto/openmsp/v1). State which guarantees are provided locally.
