# Service platform design and acceptance plan

Start with a service the customer can name. A branch loses connectivity. The network provider needs to tell that branch whether its service is affected, coordinate with a carrier, check the repair and price the right subscription. A cold store that loses cooling needs the same decisions. Its sensors, promises and recovery checks differ.

This is a design and verification plan. For available operations see the [command guide](commands.md), [workspace](workspace.md) and [verification record](verification.md). The [service boundaries decision](adr/0003-service-boundaries.md) explains why one identifier cannot stand for the purchase, delivery, equipment, evidence and support obligation.

## Company structure

```text
Company group (optional)
└── Company (tenant)
    ├── Department
    │   └── Team
    ├── Company-wide team
    └── Site
        └── Space (optional, can contain other spaces)
```

Each company owns its sites. A single department can use several sites, and a site can host several departments. Keep these associations distinct from reporting lines. A move between departments must preserve the site identity, service history and access policy. Grouping companies must preserve the separation between tenants. A business with one location can start with a company and a site. Use [site spaces](spaces.md) for physical containment inside the site.

## Ownership and configuration

| Decision | Owner and input | Evidence to retain |
| --- | --- | --- |
| Who may act here? | An organization administrator delegates explicit rights for a site or company during a time window. | The acting principal, grant chain and authority at decision time. |
| What can a customer buy? | Catalog maintainers publish typed offerings and dependencies. Customers choose quantities and terms. | The chosen revision, approval, delivery and subscription. |
| Who owes what? | Each agreement names a party, duty, covered scope, conditions, effective interval and service clock. | Every matching term, any disagreement, the decision and separate deadlines. |
| What do we own or operate? | Purchasing records acquisition and custody. Operations associates physical and logical resources with services. | Source line identity, movements, assignments, replacements and disposal evidence. |
| Is support ready? | Operations reconciles discovered facts and assigns exceptions. An authorized customer signs off on the reviewed revision. | Evidence age, unresolved differences, accountable owner, expiry, decision and scope. |
| What is happening? | An approved source collects observations. Metric policy controls freshness, history, thresholds and recovery. | Source identity, measurement time, receipt time, gaps and transitions. |
| Who needs help? | Operations evaluates the service dependencies, redundancy and current contracts. | Per-customer impact, reason for review or suppression, case and permitted notifications. |
| Can a supplier act? | A reviewer approves the exact change, destination and window. A worker checks authority again when dispatching. | Immutable intent, attempt, receipt, postcondition and unresolved effects. |
| What is billable? | Finance selects an interval and charge terms, reconciles corrections and releases an export. | Currency, integer amounts, calculation basis and source revisions. |

Configuration changes a business decision only inside its permitted range. Reject unknown input and conflicting scopes. No profile may grant itself access, bypass customer sign-off, replace verified transport or reinterpret an approval after the fact. Read authority and write authority are distinct. Recheck both on each applicable path from the [command boundary](architecture.md).

## Acceptance journeys

[Follow a service interruption from report to review](standards/service-journeys.md) to see who acts, what the customer can see and how to check the outcome.

Use disposable encrypted stores and synthetic, explicitly enrolled sources. Validate from the workspace and the same commands used by workers. Include failure, retry, expiry, restart and concurrent updates.

1. **Two organizations on one dependency.** Give an administrator authority at only one branch. Verify grants expire and stop working on revocation, including a retry. Check lists, direct links, exports, sync and notifications for other branches and other organizations.
2. **Two vendors and a carrier.** Import purchases twice. Deliver primary and backup connectivity. Change a device under an approved replacement, then introduce a different serial. Keep unexpected evidence visible to reviewers. Withhold readiness until a customer signs the current scope. Expire an exception.
3. **One failure with different consequences.** Exercise a healthy alternate path, a confirmed loss and missing evidence. Only a confirmed, entitled impact creates a case. Decide notification permission separately. Track the carrier and customer clocks independently. Repeat the failure, collect recovery evidence and check outstanding obligations.
4. **A second business.** Deliver cold storage across two buildings with temperature and power measurements. Reuse the commercial, approval, equipment, case and billing paths. No required field should assume a router, circuit, interface or network address.
5. **An uncertain external effect.** Let an approved synthetic supplier apply a change and lose the reply. Stop automatic replay until an independent operator reconciles it. Check stale approvals, destination changes, denial and compensation.
6. **One billing period.** Exercise an amendment, partial period, cancellation and correction. Reconcile exported line amounts against independent expectations. Check repeat issuance, currency boundaries and spreadsheet-safe text.

### Run the synthetic scenarios

Run these suites from the package root. Each uses isolated fixtures for the journeys numbered above. Leave the engine unset for journeys 2 and 6 so Blood can run the generated installation and billing cases in the VM.

| Journey | Blood command | Inspect |
| --- | --- | --- |
| 1 | `blood test tests/sites tests/shared --engine native` | Delegated scope, visibility of shared resources and withdrawal |
| 2 | `blood test tests/assets tests/spaces tests/replacements tests/readiness` | Purchase replay, replacement identity and current sign-off |
| 3 and 4 | `blood test tests/journeys tests/state/journeys tests/assurance --engine native` | Three companies, distinct paths, scoped notices, independent clocks and evidence of recovery |
| 5 | `blood test tests/suppliers tests/tools --engine native` | Named changes, review, dispatch and ambiguous outcomes |
| 6 | `blood test tests/subscriptions tests/finance tests/billing_proration.blood` | Period boundaries, revisions, correction limits and exported amounts |
| Parallel trial | `blood test tests/shadow tests/state/shadow --engine native` | Independent sources, intervals, disagreements and review |

In the [shared carrier scenario](../tests/journeys/outage.blood), a carrier supplies a warehouse and a cold store. A radio path protects the warehouse. The cold store depends on a power delivery signed off at a separate depot and the carrier. Check that the warehouse loses redundancy while only the cold store receives a case and notice. Restore connectivity while the depot is still without power. Healthy carrier and temperature readings cannot close the case. Restore power and let the recovery interval pass. All three sources must supply fresh evidence. Customer recovery leaves the supplier obligation open. Check all three audit chains after withdrawing customer access.

The [state check](../tests/state/journeys/shared.blood) also takes the radio offline, lets evidence expire and restores the carrier before the first assessment. It repeats each assessment to check for duplicate effects. An unknown outcome must stay open for review.

### Before any monitoring cutover

Run a second, independent synthetic observation stream [in parallel](shadow.md). Start with [four monitored ports](shadow.md#compare-four-monitored-ports) to verify the two interface formats against known outage times. Compare the same entities and intervals, including quiet periods. Account for missing samples, clock skew, counter resets, disagreement, duplicate alarms, detection lag and recovery lag. Exercise stale topology, maintenance, supplier silence and partial recovery. Fail a comparison with missing evidence. Preserve discrepancies for an accountable decision.

Use a [service exercise](service-exercises.md) to compare availability, impact transitions, investigations, cases and notices with an independently prepared timeline for each customer.

A local pass describes only the tested sources, workload and intervals. It cannot authorize a production change. Real deployment requires approved source access, acceptable coverage and lag, an accountable operator, a rollback plan and a separate cutover decision.

## Reference points

- [W3C Organization Ontology](https://www.w3.org/TR/vocab-org/) distinguishes organizational units, membership and sites. The reporting structure and isolation rules here are OpenMSP design choices.
- [CSDM](https://www.servicenow.com/products/it-operations-management/what-is-csdm.html) links business outcomes, service delivery and technical configuration. Keep those links traceable across owners.
- [TM Forum Open APIs](https://www.tmforum.org/open-digital-architecture/open-apis) distinguish product, service and resource inventories (TMF637, 638 and 639), agreement and ordering (651, 622 and 641), performance and alarms (628 and 642), service problems and tickets (656 and 621), usage and billing (635 and 678). These are modelling references. The [protocol guide](protocols.md) defines the implemented wire contracts.
- [RFC 8345](https://www.rfc-editor.org/rfc/rfc8345) separates a topology from its supporting networks. [RFC 8348](https://www.rfc-editor.org/rfc/rfc8348) describes hardware identity. [RFC 8343](https://www.rfc-editor.org/rfc/rfc8343) identifies counter discontinuities. [RFC 8641](https://www.rfc-editor.org/rfc/rfc8641) distinguishes periodic and on-change updates.
- [Monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/) explains why a user-visible symptom, a cause and an actionable page require different evidence.
