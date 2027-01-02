# Service platform scenarios

A branch loses connectivity. The network provider needs to tell that branch whether its service is affected, coordinate with a carrier, check the repair and price the right subscription. A cold store that loses cooling needs the same decisions. Its sensors, promises and recovery checks differ.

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

Each company owns its sites. One department can use several sites, and a site can host several departments. Moving departments leaves the site’s identity and service history intact. A business with one location can start with a company and a site. [Site spaces](spaces.md) describe physical containment inside the site.

## Acceptance journeys

The scenarios follow a customer from site access and equipment purchases through an outage, a supplier action and a bill. Connectivity and cold storage share one carrier in the [outage fixture](../tests/journeys/outage.blood).

### Run the synthetic scenarios

Use the [paired queue exercise and proposed trial brief](verification/queue-trial.md) to check partner selection criteria, agree on the tasks, compare staff effort with an incumbent desk and record unfilled roles and what remains unverified for each provider. Record the costs, settlement evidence and expansion outcome in the [trial decision](verification/queue-trial-decision.md). The [MSP qualification map](msp-qualification.md) tracks the trial, six decisions and 34 delivery tickets against merged evidence, simulations and pending human steps.

The [proof index](verification.md#what-the-proofs-cover) links the verification guides for these journeys, including [shared outages](verification/agreements.md#assess-shared-outages). The warehouse has a radio backup. The cold store also depends on power from a depot. Restoring the carrier alone leaves the cold store’s case open. The [state check](../tests/state/journeys/shared.blood) varies radio availability, missing or expired evidence and reassessment.

[Compare repairs, procurement and onboarding](service-comparison.md) as possible follow-ups to the managed-network trial. [Replay the same private request](verification/repair-replay.md) for connectivity, cold storage and office ventilation to see why a healthy signal cannot close a reported problem.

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
