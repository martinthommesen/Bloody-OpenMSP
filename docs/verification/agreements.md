# Service agreements, cases and notices

Follow a service promise through entitlement, impact, outreach and recovery.

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

Check when evidence of lost capacity justifies an automatic customer case. Run this command from the checkout root.

```sh
blood test tests/state/journeys/shared.blood --engine native
```

## Publish terms and bind duties

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Agreement terms](../terms.md#verify-changes) | [Proofs](../../tests/state/terms/) check combined paths, effective revisions, terminal withdrawals, responsibilities, exceptions, independent action permissions and clock versions. | Authenticity of an external instrument or impact report |
| [Published agreements](../agreements.md#verify-the-boundary) | [Proofs](../../tests/state/agreements/) check multi-path duties, preview, publication, discovery, authority, live bindings, temporal lookup, privacy, retries and independent supplier clocks. [HTTP tests](../../tests/agreements/http.blood) exercise a deleted non-UTC calendar and encrypted reopen. | Historical topology reconstruction, external delivery and work timer settlement |
| [Agreement deadline queue](../agreement-workspace.md#prioritize-deadlines) | The [clock projection model](../../tests/state/duties/queue.blood) compares both parties across times, with and without a scheduler tick or storage reload; the [work deadline checks](../verification/service-desk.md) include it. [Scenarios](../../tests/duties/queue.blood) exercise filtering, pages, pauses, closure and access. | Real traffic volume and updates between page reads |
| [Agreement workspace](../agreement-workspace.md#limits-and-verification) | Live roles, signed proposals, typed fields and real HTTP transitions with journal counts across [models](../../tests/state/workspace_agreements/). | External signatures, keyboard and browser presentation |

## Assess shared outages

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Outage coordination](../sharing-workspace.md#record-an-accountable-response) | [Assignment and exposure models](../../tests/state/coordination/) cover handoffs, closure, current authority, delayed assessment and restart; [Scenarios](../../tests/coordination/) add a late recipient and outage disconnection; the [path model](../../tests/state/coordination/summary.blood) adds suspended sites, an alternate path, paging and expiry; [comparison](../../tests/state/sharing_ui/overview.blood) and [recorded actions](../../tests/state/sharing_ui/counts.blood) cover access, withdrawal, live health, assessment and action links. | Actual reading delivery, operator response or physical failover |
| [Impact review gate](../../tests/state/impacts/gate.blood) | Response gate against service labels across findings, operator review, reassessment and retry. The [workspace scenario](../../tests/workspace/impacts/review_gate.blood) checks the history when reduced backup becomes uncertain and verifies no case or notice is created. | Other policy gates, impairment thresholds and external delivery |
| [Impact queues](../../tests/state/impacts/worklist.blood) and [operator workspace](../../tests/state/impacts/workspace.blood) | Recovery, claim ownership, reassignment, tenant selection, input revision and role, including [recorded causes](../../tests/state/impacts/causes.blood). [Browser command scenarios](../../tests/workspace/impacts/) exercise correlated impacts, operator review and stale handovers. | Human conclusions and supplier response times |
| [Impact freshness](../../tests/state/impacts/freshness.blood) | Healthy or failed reading at ages 19, 20 and 90 seconds, expiry at 20 seconds, a zero or four-second recovery hold and optional reload: current health against recorded findings, stale review refusal, timer progress, idle retry and fresh recovery. [Generated renewals](../../tests/impact_freshness.blood), [worker checks](../../tests/impacts/freshness.blood) and [browser requests](../../tests/workspace/impacts/desk_health.blood) exercise the same commands. | Multiple dependencies, real collector timing and browser layout |
| [Shared carrier incident](../../tests/state/journeys/shared.blood) | Synthetic readings across paths: when the primary fails, a working backup keeps service available without redundancy; a stale backup reading or primary recovery before assessment leaves impact uncertain; only loss of both paths creates a customer case and outage notice; reassessment creates no duplicates. [Three companies](../../tests/journeys/outage.blood) exercise the encrypted store, customer and supplier obligations, recovery and withdrawal of access. | Live carriers and delivery endpoints |
| [Service impacts](../impacts.md) | Models check [investigation ownership](../../tests/state/impacts/investigation.blood), [shared interruptions](../../tests/state/impacts/interruption.blood), [maintenance windows](../../tests/state/impacts/maintenance.blood), [delivery enrollment](../../tests/state/impacts/profile.blood), [disputed or stale reviews](../../tests/state/impacts/review.blood) and [fresh evidence after a change](../../tests/state/impacts/continuity.blood). [Command scenarios](../../tests/impacts/) exercise worker expiry, rerouting and two services using one carrier path. | Live carriers, notification delivery and commercial decisions |

## Support customers and deliver notices

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Service case attachments](../../tests/state/support/files.blood) | Three audiences, two upload paths and both case origins; only provider staff can attach files to the internal ticket. | External file handling |
| [Service inbox](../../tests/state/support/queue.blood) and [case workspace](../../tests/state/support/workspace.blood) | Filters, customer waits, message authorship, private reports, shared notices and versioned HTTP replies; [Case scenarios](../../tests/workspace/cases/) exercise provider responses and customer follow-ups. | External notifications and physical repairs |
| [Customer reports](../../tests/state/support/authority.blood), [privacy](../../tests/state/support/privacy.blood) and [response](../../tests/state/support/response.blood) | Current entitlements, grant expiry, audience changes, restart, conflicting replies and independent case and work revisions; [Conversation tests](../../tests/support/) cover reply-driven SLA transitions, wait types and redaction. | External correspondence and contract interpretation by the parties |
| [Response settings](../../tests/state/assurance/review.blood) and [workspace access](../../tests/state/assurance/settings_workspace.blood) | Settings changes, evidence expiry, policy authority, restart and company selection; see [Inspect simulated actions](../../tests/assurance/response_review.blood) and [confirm through the workspace](../../tests/workspace/impacts/settings.blood). | Future readings and subsequent agreement amendments |
| [Service notice delivery](../notice-delivery.md) | Contract withdrawal, lease changes, expiry, changed evidence, worker assignment and destination checks with retries and reload in the [notice delivery model](../../tests/state/notice_delivery.blood). [Command and worker tests](../../tests/notice_delivery/) cover independent consent, dead letters, in-flight revocation and a signed post-quantum loopback; the [notice workspace model](../../tests/state/assurance/notice_workspace.blood) checks who can view, approve and revoke. | Live customer receivers, downstream effects and delivery guarantees |
| [Service cases and notices](../../tests/state/assurance/) | Outage authority, guarded resolution, subscriber assignments, scoped acknowledgements and changes after sign-off; [Command scenarios](../../tests/assurance/) cover restoration, direct alarms and the private incident lifecycle. | External message delivery and physical repairs |
