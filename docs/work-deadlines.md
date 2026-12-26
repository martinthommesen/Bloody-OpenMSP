# Follow customer and supplier deadlines independently

A cold-store operator owes one company a restoration. A maintenance supplier has a different commitment to the operator. Waiting for that supplier may pause the customer clock while the supplier still owes a response. Restoring the customer's service can finish the customer clock without confirming the supplier's repair.

Use [published agreements](agreements.md) to select the promises. A work binding keeps the original clock specifications and calendars for that case. A subsequent amendment, expiry or withdrawal changes future bindings. Existing obligations continue under their accepted terms. Local service policies still have their own timers and escalation rules. The agreement clocks do not generate pages, send notifications or change charges.

## Review an incident in the workspace

Provider owners can start from [all agreement deadlines](agreement-workspace.md#prioritize-deadlines). Open **Agreement deadlines** on an incident. A customer can select a site with current **View** access to see the timers for that site and that incident. Both checks apply on every request. The view shows elapsed active time, time target, calendar basis and the latest running, paused or completed state. A completed clock can still have breached. The reader sees neither a supplier report nor its agreement, parties, named calendar, private reason or evidence reference.

A provider owner can bind an unbound open incident. A service case uses its existing binding. Work on a service case through its authorized internal view.

1. Choose the affected site. If a delivery is affected, choose it and select **Load components**. Check the loaded scope. For a local incident you can select a single resource or an asset at that site.
2. For a delivery, check each affected dependency. The choices include reachable backup paths and dependencies at another active site in the same company. Select a dependency only when you have verified its impact.
3. Select a duty and enter a brief reason free of personal data. The picker checks support on every path and omits duties with competing accountable parties. The review checks the combined assessment again.
4. Review the work item, scope, equipment, responsible parties, governing revisions, calendar versions and targets. Confirm to start the obligations. If the selected references, coverage or work version changed, start a fresh review.
5. Return to **Agreement deadlines** for a private history. Open a linked revision for its original clauses. Use **Record supplier progress** with an independently verified reference to move a supplier duty. For another affected component, use **Add supplier duties** and check the newly applicable clocks before confirming.

The provider view identifies each promise by agreement revision and clause. Progress and thresholds are separate events. The labels in the picker come from current inventory, so a removed component may have no current display name. The binding keeps its original IDs and clocks.

## Attach current terms

For an existing open incident, a provider owner with any required temporary access calls [BindWorkAgreement](reference/agreements.md#bindworkagreement). Use an exact, reviewed work version and service path. If more than one dependency is affected, specify the delivery with `service_id` and list the affected `resource_ids`. The binding retains all paths and creates each deadline once per governing clause. A site-wide promise can start one customer clock alongside separate duties for both carriers. Supply a fresh idempotency key for every new write. An exact retry can recover the original outcome while authorization, live eligibility and any supplied review conditions still hold. To inspect current progress use a read command.

```json
{
  "tenant_id": "acme",
  "work_item_id": "INC-1",
  "expected_version": 1,
  "site_id": "site-id",
  "service_id": "delivery-id",
  "resource_id": "resource-id",
  "duty": "restore",
  "reason": "Confirmed cold room outage",
  "idempotency_key": "cooling-208"
}
```

For a manual review, first ask `ListBindingDuties` for candidates on the proposed path. Call `ResolveAgreement` for the selected duty without specifying a historical instant. Pass its `coverage_token` as `expected_coverage_token` on the write. For a supplier addition assess the new component under the original site, service and duty. The workspace always submits this check. Direct API callers can omit it to use the current assessment without a prior review.

The token binds the current actor, role, company, path, agreement and clause revisions, supplier evidence, target specifications and published calendar snapshots. A later review of unchanged evidence returns the same value. A version, withdrawal, schedule boundary or other relevant change can invalidate the token, even during a retry. A retry still checks work visibility. Use `GetWorkAgreement` to inspect an earlier successful result if its token is stale.

Only supply relevant IDs. Use the verified path for this incident. The current terms must authorize support without unresolved exclusions or conflicting accountability. A support grant can exist without a timed target. In that case `GetWorkDeadlines` returns an empty `deadlines` list. Binding starts at the current transaction second. It does not infer elapsed time before approval or grant permission to send a message.

When creating a case automatically, independently verify current impact and readiness. Resolve the relevant duty in that same transaction. Use `bind_work_obligations(mut t,work,coverage)?` with the stored open incident and the trusted coverage result. [The binder](../domains/duties/binding.blood) enforces explicit automatic case permission for that path. A failed check aborts the whole transaction. Never accept a serialized decision from a caller.

## Follow live promises

| Read | Audience and outcome |
| --- | --- |
| [GetWorkAgreement](reference/agreements.md#getworkagreement) | The provider owner can inspect terms, individual clocks, supplier state and event history. |
| [GetWorkDeadlines](reference/agreements.md#getworkdeadlines) | A reader who can see the incident and has a live site grant sees customer deadlines only. |

A read projects elapsed time without advancing a stored cursor. The [timer engine](../domains/sla/clock.blood) counts business seconds and honors each promise's own pause states. A clock reaching its target is in breach. Progress into `IN_PROGRESS` completes first response. A terminal state completes any remaining clocks for that duty. Reopening resumes resolution with the consumed time intact. First response stays complete.

Customer duties follow the incident's authorized transitions, including an explicit recovery or coordinated resolution. Supplier duties move independently. Use [TransitionSupplierDuty](reference/agreements.md#transitionsupplierduty) only with evidence of what happened. Choose the supplier record's `id` as `duty_id` and its current `version` as `expected_version`. Use an opaque evidence reference and a short reason free of personal data. Supplier status follows the same transition rules as an incident. Recording a supplier update never changes the customer's work item.

For example, suppose the maintenance partner confirms on-site inspection has started. Read the current supplier duty again if a previous update or a deadline milestone has changed its version.

```json
{
  "tenant_id": "acme",
  "work_item_id": "INC-1",
  "duty_id": "supplier-duty-id",
  "expected_version": 1,
  "target_lifecycle_state": "IN_PROGRESS",
  "reason": "Partner confirmed the inspection has started",
  "evidence_reference": "partner/report-84",
  "idempotency_key": "inspection-84"
}
```

If another component is affected, use [AddSupplierDuties](reference/agreements.md#addsupplierduties) with the binding's current version. It checks the new resource or asset under the original company, site, delivered service and duty. A repeated supplier clause in an agreement cannot start a duplicate clock. A newly affected supplier starts at the time the additional duty is recorded.

## Operate the timers

Call `Tick` regularly to record private milestones. A running clock records the most urgent new threshold at 75 percent, 90 percent or breach. Inspect `GetWorkAgreement` for the newest events first. `Tick` keeps its usual counts for operational work. Its response omits separate agreement activity. A quiet repeat preserves duty versions. A supplier can remain active after the customer's incident closes. Reading a completed interval requires no time zone data from the current host. An active or reopened clock requires its original schedule. Missing data aborts the affected transaction. Restore the time zone database or investigate the source record before retrying.

The private records are separate from work descriptions, timeline entries, synchronization data and event subscriptions. A binding does not modify the work item's version. Use the correct version for each command. Only explicit provider-controlled operations record supplier progress.

## Verify the implementation

Use [the public route tests](../tests/duties/) and [the state checks](../tests/state/duties/) for clock changes. The HTTP workflow binds a customer and supplier, removes a business calendar and settles the customer incident from a different company's approved coordination workflow. The original calendar still applies and the supplier remains accountable.

| Bound | Production behavior |
| --- | --- |
| [Authority](../tests/state/duties/authority.blood) · 49 states and 686 edges | Seven identities across five commands, including case-linked work. |
| [Review tokens](../tests/state/duties/review.blood) · 32 states and 320 edges | Eight changes to a reviewed assessment on initial and additional obligations, with and without a retry. |
| [Guard conditions](../tests/state/duties/boundary.blood) · 18 states and 180 edges | Nine faults on binding and on supplier updates. |
| [Timing](../tests/state/duties/timing.blood) · 25 states and 250 edges | Five independent progress states across five boundary instants. |
| [Impact](../tests/state/duties/impact.blood) · 16 states and 144 edges | Eight authorization cases across manual and automatic binding. Untimed support can qualify. An active purchase alone cannot. |
| [Atomicity](../tests/state/duties/settlement.blood) · 15 states and 120 edges | Five conditions for a second obligation across three settlement paths. |
| [Retired schedules](../tests/state/duties/zones.blood) · 18 states and 126 edges | Active, partially and fully completed promises with available or missing host time zones across reads, polls and transitions. |

The [workspace scenarios](../tests/workspace/duties/) exercise the real HTTP router with separate provider and requester sessions, a dual-path interruption and a third supplier. The [workspace models](../tests/state/workspace_duties/) cover component choices (18 states and 180 edges), work and site visibility (10 and 60), review and reporting (8 and 64), and projected deadlines through a full day of elapsed time (60 and 840). Use `blood test tests/workspace/duties tests/state/workspace_duties tests/duties tests/state/duties` and `blood test tests/workspace/duties_generated.blood --engine vm`. The first command includes a generated deadline test, so let Blood select its engine.

These finite checks cannot attest supplier statements, reconstruct the topology at an earlier time or prove service recovery. Integrations must verify those facts separately.
