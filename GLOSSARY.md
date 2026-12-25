# OpenMSP glossary

A provider operates services for separate tenants. The same terms apply to the command line, protocol adapters, console and workers.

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
| Execution | One agent run gathering evidence and proposing actions for one work item |
| Action | A proposed tool call whose exact input, authority and destination are reviewed together |
| Review | A time-limited request for an independent decision on an action or temporary support access |
| Lease | A time-limited right to process a task. A lost mutation lease requires reconciliation |
| Reconciliation | Recording what an external provider actually did after an uncertain outcome |
| Receipt | A saved outcome bound to a command, caller and idempotency key |
| Audit seal | A sequence and entry hash identifying a committed change in a tenant journal |

## Relationships

A tenant owns its work items. A service order is one work item with one or more dependent order lines. A line can pin a blueprint revision and target a CFS. A failed line can require compensation of completed dependencies.

An alarm describes a condition. Multiple deliveries can update one alarm. Several alarms can refer to one ticket. A maintenance window may suppress correlation without discarding the underlying signal.

A work item revision protects a caller against concurrent changes. A receipt handles repeated delivery of a command. A lease limits who may report a result. These controls answer different questions and can apply to the same workflow.
