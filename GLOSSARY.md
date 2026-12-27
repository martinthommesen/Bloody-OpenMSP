# OpenMSP glossary

Use the same names in the workspace, command line, protocols and worker logs. The workspace calls a tenant an organization. Commands identify it by its slug.

## People and access

| Term | Meaning |
| --- | --- |
| **Provider** | The managed service provider operating the shared directory and catalog. An *external provider* is a separate system that carries out an operation or accepts a notification. |
| **Tenant** | One organization with its own **work items**, policies, records and journal. The **provider** can serve many tenants. |
| **Provider operator** | A [shared responder](docs/runtime.md#bind-an-identity) who selects one company at a time from their active **operator assignments**. An ordinary **operator** works in one company. |
| **Operator assignment** | A [company-approved interval](docs/administration.md#assign-a-provider-operator) when a named provider responder can support one company. A company group or a team membership grants no operator access. |
| **Principal** | An authenticated actor, role and tenant binding. Only the provider owner can hold a wildcard binding. |
| **Requester** | The person asking for service. A principal with the requester role can read their own requester-visible work. |
| **Audience** | The readers allowed to see an item or update. A wider audience on an update cannot widen access to its **work item**. |
| **JIT elevation** | Temporary access to a **principal**’s ordinary company-wide permissions, justified by an active ticket. The approval depends on the current policy, role and any operator assignment. |

## Service design

These terms describe the [service platform plan](docs/service-platform.md). The [command guide](docs/commands.md) covers available operations.

| Term | Meaning |
| --- | --- |
| **Company group** | A reporting group of companies. Group membership confers no access to another company's records. |
| **Company** | The business responsible for its departments and sites. Each company has its own **tenant**. |
| **Department** | A company unit that can contain teams and operate at several sites. |
| **Team** | Responders in one company. A team can report to a department or serve the whole company. |
| **Site** | A location owned by one company. Multiple departments can use it. A site can host several services. |
| **Space** | An optional [part of a site](docs/spaces.md) that can contain other spaces and installed equipment. A space confers no access. |
| **Shared supply** | One company's expiring health signal connected to an unbound resource at another company's site with explicit consent. The company using the signal controls which services depend on it. |
| **Supplier outage** | A period of impaired or failed supply. The provider coordinates the response in the supplying company. Each receiving company assesses its services separately. |
| **Exposure** | An accepted connection was eligible for a fault reading during a supplier outage. A working alternative path can preserve service. |
| **Agreement** | [Terms](docs/agreements.md) assigning responsibilities, entitlements and service targets to parties for a scope and interval. Multiple agreements may apply. |
| **Duty** | A named responsibility such as restoring service. A supplier may promise the provider a different response from the one the provider owes its customer. |
| **Site offer** | A published bundle of catalog items, dependencies and one plan revision available at a specific site. |
| **Site order** | A [purchase request](docs/site-orders.md) for a quantity of one **site offer**, subject to independent approval. Successful fulfillment starts a **product subscription**. |
| **Product subscription** | A customer's [purchase](docs/subscriptions.md) of a plan for a site over time. It keeps the agreed prices across changes to the published plan. A hub subscription separately routes events. |
| **Subscription entitlement** | A [monthly allowance or reservable capacity](docs/entitlements.md) included in a **product subscription** at one **site**. An **agreement** separately determines support duties and rights. |
| **Site bill** | A frozen record of charges and approved corrections for one site, currency and UTC calendar month. |
| **Bill transfer** | A provider reservation for one issued statement. The receiving system confirms acceptance or rejection with its own receipt. |
| **Billing adjustment** | A proposed debit or credit. Only the provider can authorize it. A debit also needs customer acceptance. |
| **Delivery** | A specific service provided to a customer. Replacing equipment can preserve this service's identity. |
| **Service activation** | A [customer-approved assignment](docs/service-activation.md) of **site order** items to a **delivery** at the same **site**. It links the **product subscription** to the service and records the support handover. |
| **Inventory source** | One worker account and profile authorized to report equipment at a specific site. A position key identifies a slot within that source. |
| **Manifest** | The expected physical positions, parents and asset IDs for one inventory source. An observation cannot authorize its own addition. |
| **Onboarding lead** | The operator [appointed for one site](docs/sites.md#designate-an-onboarding-lead) to approve the installation and support scope. An independent customer signatory decides the [handover](docs/readiness.md). |
| **Inventory review** | An open discrepancy between reported equipment and an expected installation. A matching report can restore evidence but cannot decide the review. |
| **Asset** | Something tracked through acquisition, custody and disposal. A leased device can provide a service even when the customer owns no asset. |
| **Resource** | A physical or logical dependency of a service. It can support several customers. |
| **Baseline** | The configuration accepted for a scope and revision. Observations describe what a source reported. |
| **Case** | An obligation to support a particular customer. Several cases can share a single **incident**. |

## Operations

| Term | Meaning |
| --- | --- |
| **Work item** | A trouble ticket, problem, change or service order with a lifecycle, audience and revision. A display key such as `INC-1` is local to its **tenant**. |
| **Incident** | Service disruption tracked as a trouble ticket. Commands use `TROUBLE_TICKET` for this kind of **work item**. |
| **Alarm** | A reported condition on a resource. Multiple observations can update the same alarm. Several alarms can point to one **incident**. |
| **Swarm** | Coordination of a master **incident** and linked tickets. Each ticket stays in its original **tenant**. |
| **Work agreement** | The [binding](docs/work-deadlines.md) between one incident and the duties that apply to it. A supplier duty has its own state and can continue after the customer incident closes. |
| **Service clock** | The time counted against a response or resolution obligation. Calendars and pauses can make this shorter than elapsed wall time. |
| **Incident page** | A request for a responder to acknowledge an **alarm** or **work item**. Acknowledging the page stops its escalation without resolving the incident. |
| **On-call schedule** | A rotation that selects a responder for an interval. An override replaces the scheduled responder for a specified period. |
| **Escalation policy** | The ordered targets and acknowledgement windows an **incident page** follows. A target can name a responder or resolve a schedule. |

## Catalog and fulfillment

| Term | Meaning |
| --- | --- |
| **SID URI** | A stable identifier for a service or resource. An alias can resolve to its canonical identity. |
| **CFS and RFS** | A customer-facing service and a resource-facing service that helps provide it. Both can have a **SID URI**. |
| **Assertion** | A sourced observation about a service, resource or relationship with a validity interval. One source can retire its own contribution. |
| **Blueprint** | A versioned catalog offering or work definition. A tenant override can refine the effective definition under its allowed rules. |
| **Service order** | A **work item** with one or more order lines. A line can depend on other lines and pin a **blueprint** revision. |
| **Order step** | The durable attempt to apply or reverse one line. An external effect can be recorded before the worker publishes the result. |
| **Compensation** | Reversing confirmed effects after cancellation or failure. A retained change remains in effect and requires follow-up. |
| **Connector binding** | A tenant's description of an integration, its scope and execution location. A separate worker profile approves a network destination. |

## Automation and evidence

| Term | Meaning |
| --- | --- |
| **Execution** | One agent run gathering evidence and proposing actions for a **work item**. Its trace orders observations by step. |
| **Supplier profile** | A named setting that a supplier can apply to one enrolled resource. Each permitted change names the current and desired profiles. The supplier revision identifies the exact starting state. |
| **Agent action** | One proposed tool call, including its exact input and destination. The policy can deny it, allow dispatch or require **approval**. |
| **Approval** | A time-limited decision on a proposed **agent action** or **JIT elevation**. A vote on an action applies to the reviewed payload. |
| **Lease** | A worker's temporary authority to process a task. Losing a mutation lease leaves the effect uncertain until **reconciliation**. |
| **Provider receipt** | Evidence from the external provider about an operation. It may confirm success or refusal, or leave the effect unknown. |
| **Reconciliation** | An independent decision about what actually happened after an uncertain operation. |
| **Retry receipt** | A saved command result bound to a **principal**, method, request and idempotency key. It makes retrying the same command safe within the command's replay policy. |
| **Audit seal** | A journal position and entry hash returned with a committed change. An **audit anchor** authenticates a batch of journal entries. |
| **Usage statement** | An authenticated revision of a tenant's monthly activity measurements. Pricing and invoicing are separate concerns. |
| **Sync cursor** | A signed position for one collection in one principal's view of a tenant. It lets the client resume an authorized read. |

## Relationships

**Which operation is safe to repeat?** A revision rejects a change based on outdated state. A [retry receipt](docs/commands.md#retry-a-command) handles the same command arriving again. A [lease](docs/worker.md) limits who may report the outcome. If a worker loses a reply, the [order journal](docs/orders.md) may need an independent decision before work can continue.

**Which signal ends an incident?** A maintenance window can suppress correlation without discarding a signal. A [page](docs/on-call.md) can be acknowledged while the alarm remains active. A [work item transition](docs/work.md) changes the ticket's state.
