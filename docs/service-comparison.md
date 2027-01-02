# Which service should follow managed networks?

**Investigate covered, non-emergency repairs on already monitored building systems after the [managed-network trial](https://github.com/martinthommesen/Bloody-OpenMSP/issues/624).** An office worker reports a rattling air handler. The desk needs to know who owns the repair, whether the noise stopped and what to tell the worker. A healthy power reading answers none of those questions.

This [research recommendation](https://github.com/martinthommesen/Bloody-OpenMSP/issues/547) does not expand the trial or authorize a product, sale or outreach. The public records below show purchases and use, not demand for OpenMSP. The buyers for the proposed workflows, requests, controls and outcome measures are assumptions. No buyers were interviewed.

## Compare the workflows

| Workflow | Buyer evidence | Completed request | Reuse today | Required extensions | Sensitive or local fields | Success measure | Strongest reason to reject |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Facilities and field service | [UK Health Security Agency](https://www.find-tender.service.gov.uk/Notice/060801-2025) used maintenance software to record reactive work. | Technician retests the air handler; reviewer confirms the result to the reporter. | Site access, signed handover, repair duty, private ticket, deadlines | Routine triage, restricted visit record, independent review | Room, entry restrictions, visit window, photos | Verified repairs answered on time / covered repairs due | Jobs without approved monitoring or dependencies can fail readiness. |
| Procurement with finance approval | [National Energy System Operator](https://www.find-tender.service.gov.uk/Notice/015242-2025) bought a purchase-to-pay platform. [UC Berkeley](https://procurement.ucop.edu/2025-annual-report/continuous-improvement) processed over 139,000 orders of equipment and other purchases through BearBUY in FY25. | Finance approves two scanners; receiving matches both serials to the order. | Purchase import, revision checks, partial receipts | Spending limits, quote approval, finance order and receipt reconciliation | Budget code, grant, prices, supplier terms | Correctly approved lines fully received on time / approved lines due | A [site subscription order](site-orders.md) cannot authorize spending on goods. |
| HR and IT onboarding | [Financial Conduct Authority](https://www.find-tender.service.gov.uk/Notice/018578-2023) awarded an identity governance contract. [Sacramento](https://www.cityofsacramento.gov/content/dam/portal/it/digitalstrategy/Enhancing%20IT%20Processes%20for%20Employee%20Transitions.pdf) introduced HR-triggered IT forms after missed handoffs. | A new starter receives a laptop and verifies read-only access on day one. | Forms, [directory provisioning](protocols.md#provision-people-and-groups), custody, time-limited grants | Dated HR events, separate beneficiary and access approvals, cancellation checks | Worker ID, start date, roles, delivery address | Starters equipped with only approved access at start / confirmed starters due | A rescinded hire can leave live access. Directory membership alone cannot establish who can sign in. |

**Why repairs lead.** The [London School of Hygiene & Tropical Medicine](https://www.find-tender.service.gov.uk/Notice/008507-2023) bought remote monitoring, callouts and reactive repairs together. [Harvard](https://www.energyandfacilities.harvard.edu/operations-center) monitors alarms and takes routine ventilation requests at the same desk. Within an existing agreement, that desk can coordinate repairs without taking on spending or access decisions. Procurement could keep spending authority in one finance system. Onboarding must reconcile employment and application access decisions across systems.

**Why the lead is narrow.** [Warwickshire](https://www.find-tender.service.gov.uk/Notice/022696-2026) bought callouts but made monitoring optional. The share of routine jobs that would qualify is unknown. These public-sector and university examples cannot establish market size, savings or willingness to switch. The [enterprise service management study](https://link.springer.com/article/10.1007/s12525-024-00735-x) measures organizational capability, not buyer preference.

## Follow each request to closure

### Repair the air handler

1. **Confirm authority.** Assume a facilities director funds coordination under an existing agreement that [covers `repair`](agreements.md#check-coverage). The designated lead reviews the team, runbook and service inputs. A different customer signatory accepts the [site handover](readiness.md#review-as-the-customer). No new purchase or charge is needed.
2. **Report and assign.** The worker has `VIEW` and `SUPPORT` at East office. They choose **Office ventilation** and [report the noise](support.md#use-the-workspace). Staff reply, assign the internal ticket and arrange a visit. Only the reporter in that role and authorized staff can read the conversation. Keep entry credentials and occupant details out of it.
3. **Verify the symptom.** The technician records "AHU-3 panel secured; no rattle when running." A different reviewer checks the finding and replies "Noise gone on retest." A failed retest keeps the request open. A recurrence after resolution gets a [linked follow-up](support.md#continue-the-conversation), not a change to the earlier result.

[Berkeley](https://facilities.berkeley.edu/operating-units/customer-service-center/maintenance-requests) distinguishes dispatch from repair and lists noisy air handlers as non-immediate work. The [Home Office](https://www.find-tender.service.gov.uk/Notice/116075-2026) measures permanent resolution against deadlines. [Ohio University](https://www.ohio.edu/facilities/facilities-management-work-order-flow) separates technician finish from manager closure.

**What would have to change:** [Intake](../domains/assurance/support_intake.blood) currently assigns priority 3 and `MAJOR` even to the rattle. Add routine triage for this workflow only. [Operator access](../domains/sites/authority.blood) is broader than a named assignment. Restrict visit details to authorized participants and require a different reviewer to approve the current site, equipment, finding and work revision. Recheck after reassignment or equipment replacement. Neither a note nor a status of `RESOLVED` enforces that review.

Exclude emergencies, safety certification, preventive schedules, route planning, offline visits, live building controls, quotes and new parts orders.

### Receive two scanners

Assume a procurement lead funds the process. A store supervisor requests two scanners. A finance delegate checks the budget, price and quantity against the quote. Require fresh approval for a changed quote. [Tulane](https://epro.tulane.edu/purchasing-faq) routes approvals by budget responsibility and prohibits self-approval.

Purchasing issues the order in finance. Receiving [records one serial](assets.md#try-a-partial-delivery) and a packing reference, leaving the missing unit open. Purchasing tracks the discrepancy in a linked ticket and closes it after the second receipt and requester confirmation. [Berkeley](https://supplychain.berkeley.edu/how-find-status-your-order) keeps the requisition, order, receipts and voucher distinct. Keep payment, tax and bank details in finance; show the requester fulfillment status.

### Equip one new starter

Assume HR operations and IT jointly sponsor the process. [Austin Community College](https://acchelp.austincc.edu/TDClient/277/Portal/KB/Article/20216/How-to-submit-an-Employee-Onboarding-Request) has managers request equipment and access after HR confirms a hire. Here the manager requests a laptop and read-only access. The application owner approves the person, scope and date. The existing [grant receipt](../domains/orders/observations.blood) checks the requester, not a separate starter.

IT records [device custody](assets.md#move-one-unit) and verifies access with the starter. Close the support task only after recording both confirmations. On cancellation, stop fulfillment, reconcile the device and verify removal of grants and sessions. HR retains payroll, identity documents and cancellation reasons; IT needs a scoped worker reference and timing.

## Check the recommendation

[Replay the three repairs](verification/repair-replay.md) against the [paired outage](service-platform.md#run-the-synthetic-scenarios). Radio protected the warehouse when fibre failed. The cold store needed fresh power and service evidence after fibre returned. All three private reports stayed open through recovery. At the office, a second delivery with no monitor or dependencies failed [readiness](../domains/assurance/readiness_service_inputs.blood) even at the signed site. A generic ticket did not confer coverage. Never invent telemetry to pass this check.

All three used the same private request. Keep room and trade on the visit, budget rules in finance, worker attributes in HR and sensor details on the [service map](adr/0003-service-boundaries.md). Making any of these mandatory on every request would exclude unrelated services.

After the network trial, with separate permission, ask two unrelated buyers which workflow they would fund. Agree on a baseline and the minimum eligible share and time savings needed to justify setup. To estimate that share, count only non-emergency jobs covered by agreement, with approved monitoring and connectivity during the visit. Divide by all repairs requested in the same period.

Compare matched synthetic cases with the current process. Count each due repair once, including unresolved and late work. Success requires the right site, authorized evidence, a verified result and a customer answer by deadline. Compare raw counts, staff minutes across roles, repeat visits and exceptions. Include failed retests, stale decisions, interruptions and retries. Stop on disclosure, unauthorized action, lost records or false closure.

- **Reject repairs** if dispatch, offline or unmonitored work dominates, too few jobs qualify or effort does not improve without sacrificing correctness.
- **Prefer procurement** if buyers prioritize approval-to-receipt tracking and finance can remain authoritative through verified references.
- **Prefer onboarding** if missed starts cost more and buyers can verify a minimal HR event, independent access approval and effective cancellation.
- **Choose none** if buyers disagree, lack a baseline or need unrelated mandatory fields.
