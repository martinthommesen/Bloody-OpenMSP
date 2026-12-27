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
| [Agreement terms](../terms.md#verify-changes) | [Six proofs](../../tests/state/terms/) cover 566 states and 9,014 edges. Check combined paths, effective revisions, terminal withdrawals, responsibilities, exceptions, independent action permissions and clock versions. | Authenticity of an external instrument or impact report |
| [Published agreements](../agreements.md#verify-the-boundary) | [Seven proofs](../../tests/state/agreements/) cover 295 states and 4,786 edges. Check multi-path duties, preview, publication, discovery, authority, live bindings, temporal lookup, privacy, retries and independent supplier clocks. [HTTP tests](../../tests/agreements/http.blood) exercise a deleted non-UTC calendar and encrypted reopen. | Historical topology reconstruction, external delivery and work timer settlement |
| [Agreement deadline queue](../agreement-workspace.md#prioritize-deadlines) | The [clock projection model](../../tests/state/duties/queue.blood) explores 72 states and 864 transitions. The [work deadline checks](../verification/service-desk.md) include this model. It compares both parties across nine times, with and without a scheduler tick or storage reload. [Scenarios](../../tests/duties/queue.blood) exercise filtering, pages, pauses, closure and access. | Real traffic volume and updates between page reads |
| [Agreement workspace](../agreement-workspace.md#limits-and-verification) | Four proofs cover 88 states and 903 edges. [Models](../../tests/state/workspace_agreements/) check live roles, signed proposals, typed fields and real HTTP transitions with journal counts. | External signatures, keyboard and browser presentation |

## Assess shared outages

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Outage coordination](../sharing-workspace.md#record-an-accountable-response) | [Assignment and exposure models](../../tests/state/coordination/) check 74 states and 1,052 transitions across handoffs, closure, current authority, delayed assessment and restart. [Scenarios](../../tests/coordination/) include a late recipient and disconnection during an outage. The [path model](../../tests/state/coordination/summary.blood) adds 64 states and 512 transitions for suspended sites, an alternate path, paging and expiry. The [comparison](../../tests/state/sharing_ui/overview.blood) and [recorded actions](../../tests/state/sharing_ui/counts.blood) add 100 states and 860 transitions across access, withdrawal, live health, assessment and action links. | Actual reading delivery, operator response or physical failover |
| [Impact review gate](../../tests/state/impacts/gate.blood) | Eight states and 54 transitions compare the response gate with service labels across five findings, operator review, reassessment and retry. The [workspace scenario](../../tests/workspace/impacts/review_gate.blood) checks the history when reduced backup becomes uncertain and verifies no case or notice is created. | Other policy gates, impairment thresholds and external delivery |
| [Impact queues](../../tests/state/impacts/worklist.blood) and [operator workspace](../../tests/state/impacts/workspace.blood) | Three models, including [recorded causes](../../tests/state/impacts/causes.blood), cover 62 states and 520 edges across recovery, claim ownership, reassignment, tenant selection, input revision and role. [Browser command scenarios](../../tests/workspace/impacts/) exercise correlated impacts, operator review and stale handovers. | Human conclusions and supplier response times |
| [Shared carrier incident](../../tests/state/journeys/shared.blood) | 8 states and 40 edges check alternate paths, missing readings, interrupted evidence and repeated assessment. [Three companies](../../tests/journeys/outage.blood) exercise the encrypted store, customer and supplier obligations, recovery and withdrawal of access. | Synthetic readings, no live carrier or delivery endpoint |
| [Service impacts](../impacts.md) | Six models cover 256 states and 3,464 transitions. Check [investigation ownership](../../tests/state/impacts/investigation.blood), [shared interruptions](../../tests/state/impacts/interruption.blood), [maintenance windows](../../tests/state/impacts/maintenance.blood), [delivery enrollment](../../tests/state/impacts/profile.blood), [disputed or stale reviews](../../tests/state/impacts/review.blood) and [fresh evidence after a change](../../tests/state/impacts/continuity.blood). [Command scenarios](../../tests/impacts/) exercise worker expiry, rerouting and two services using one carrier path. | Live carriers, notification delivery and commercial decisions |

## Support customers and deliver notices

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Service case attachments](../../tests/state/support/files.blood) | 12 states and 60 edges cover three audiences, two upload paths and both case origins. Only provider staff can attach files to the internal ticket. | External file handling |
| [Service inbox](../../tests/state/support/queue.blood) and [case workspace](../../tests/state/support/workspace.blood) | Two models cover 90 states and 780 edges across filters, customer waits, message authorship, private reports, shared notices and versioned HTTP replies. [Case scenarios](../../tests/workspace/cases/) exercise provider responses and customer follow-ups. | External notifications and physical repairs |
| [Customer reports](../../tests/state/support/authority.blood), [privacy](../../tests/state/support/privacy.blood) and [response](../../tests/state/support/response.blood) | Three models cover 94 states and 1,064 edges for current entitlements, grant expiry, audience changes, restart, conflicting replies and independent case and work revisions. [Conversation tests](../../tests/support/) cover reply-driven SLA transitions, wait types and redaction. | External correspondence and contract interpretation by the parties |
| [Response settings](../../tests/state/assurance/review.blood) and [workspace access](../../tests/state/assurance/settings_workspace.blood) | Two models cover 50 states and 540 edges across settings changes, evidence expiry, policy authority, restart and company selection. [Inspect simulated actions](../../tests/assurance/response_review.blood) and [confirm through the workspace](../../tests/workspace/impacts/settings.blood). | Future readings and subsequent agreement amendments |
| [Service notice delivery](../notice-delivery.md) | [64 states and 1,152 transitions](../../tests/state/notice_delivery.blood) combine contract withdrawal, lease changes, expiry, changed evidence, worker assignment and destination checks with retries and reload. [Command and worker tests](../../tests/notice_delivery/) cover independent consent, dead letters, in-flight revocation and a signed post-quantum loopback. [24 states and 192 transitions](../../tests/state/assurance/notice_workspace.blood) check who can view, approve and revoke from the workspace. | Live customer receivers, downstream effects and delivery guarantees |
| [Service cases and notices](../../tests/state/assurance/) | Four models cover 104 states and 1,104 edges across outage authority, guarded resolution, subscriber assignments, scoped acknowledgements and changes after sign-off. [Command scenarios](../../tests/assurance/) cover restoration, direct alarms and the private incident lifecycle. | External message delivery and physical repairs |
