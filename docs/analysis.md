# Investigate an incident

Open an active incident and choose **Investigate incident**. This is a local read. It creates no execution, sends no text to an external service and gives no permission to dispatch a change. Reload to read current evidence. Use [the service view](service-map.md) to trace a failing input and [action review](actions.md) for any proposed intervention.

This investigation works even with assistance disabled. For public tickets, an operations responder can separately request a [cited offline draft](incident-drafts.md) by command when the company has enabled it. Drafting consumes one simulation unit; it never posts a reply.

## Follow the evidence

- On a service case, start with the current delivery. Open the service to inspect its requirements, possible causes and shared dependencies. A monitored case also shows the impact recorded by the last assessment. The two can disagree while recovery is being verified. A customer follow-up remains independent even if it refers to that case. Check the report with the customer.
- On a resource incident, verify the target first. A missing target needs identification. An unknown target or an expired observation calls for new evidence. The projected graph follows up to six impact hops. A link to a customer-facing service shows possible exposure. Use [impact assessment](impacts.md) to determine whether an interruption occurred.
- Customer staff see a count on shared work. Alarm identities and revisions require provider operations access.
- Compare active alarms with changes to the resource or dependencies. The change search uses [the correlation rules](reference/context.md#correlaterecentchanges), four dependency hops and two hours of history. It returns at most fifteen changes and allows up to one minute of clock skew. Check the timing and another observation before assigning a cause.
- Under **Related reading**, each excerpt belongs to the revision shown. Open the article to read the current instructions. If the article has changed, a notice appears above the text. Review the new instructions before acting. If the article is unavailable, reload the investigation to check the remaining suggestions.
- To [cite guidance](knowledge.md#capture-and-review-runbook-outcomes), choose **Helped**, **Failed** or **Needs correction** under that revision. Use **Search articles** to find up to five other matches without leaving the incident. **Show suggestions** returns to the automatic matches. **Draft a private correction** records a correction and assigns a review. Search and save feedback before editing the incident: these are separate forms. For urgent work, go straight to **Details** and save the state change without feedback.

The [knowledge search](knowledge.md) ranks up to three permitted articles from the ticket title and the start of its stored description. The combined input ends on a UTF-8 boundary at or before 1,024 bytes. Private case messages never enter the query.

If there are too many articles to rank, stay on the incident. Under **Related reading**, choose a **Type** such as FAQ and select **Search**. Enter a phrase to rank matching articles or leave the search box empty to see recent articles of that type. You can cite a revision, rate it or draft a private correction here. If the type still exceeds the limit, no partial results appear. Try another type, use **Browse knowledge** to page through the library or save the incident without feedback.

The suggestions are deterministic. They use the service state, target freshness, recent changes and simple English symptom words. Unfamiliar wording can produce generic advice. A correlation cannot establish causation. A proposed check cannot settle a customer report, clear an alarm or verify restoration.

## Read the same assessment by API

Call [PreviewIncidentAnalysis](reference/automation.md#previewincidentanalysis) with `{"work_item_id":"INC-1"}` or the stable work ID in the selected company. Staff must be able to see the incident. Service cases additionally require provider access to the current site and a valid link between the case and its internal ticket. A requester cannot use this route. Closed or resolved work returns a conflict.

For a read that must include a specific commit, pass the [common consistency fields](reference.md#common-fields) along with the work ID. If the visible library exceeds 1,024 articles or 8 MiB of titles and bodies, `brief.reading_limited` is true. OpenMSP returns the rest of the assessment with no citations. Browse the library or narrow a [knowledge search](knowledge.md#try-a-search) with the `entry_kind` API filter. A search with no matching articles leaves this flag false.

Compare `brief.work_version` with the ticket. The `evidence_digest` identifies the returned evidence and advice, including the revisions of the selected citations. It can change when observations age, articles change or a different reader has access to other material. It is a comparison aid. It has no signing, permission or concurrency semantics. Keep the entire response inside the same access boundary as the ticket.

## Investigate a possible repeat

For a monitored delivery, compare its [next-day recurrence forecast](preventive-analysis.md) with a simple frequency rule. A problem manager can inspect the cited outages and confirm a separately reviewed problem link. The company must enable that simulation explicitly. The investigation above and manual problem workflow remain available with the simulation disabled.

## Verify the behavior

Run `blood test tests/analysis tests/state/incident_brief.blood tests/state/incident_delivery.blood tests/state/incident_reading.blood --engine native` from the checkout root.

The [analysis scenarios](../tests/analysis/), [ticket state checks](../tests/state/incident_brief.blood), [delivery state checks](../tests/state/incident_delivery.blood), [reading limits](../tests/state/incident_reading.blood), [workspace analysis scenarios](../tests/workspace/analysis.blood) and [citation model](../tests/state/workspace/incident_citation.blood) are covered by the [incident analysis proofs](verification/service-desk.md#investigate-incidents-and-page-responders). The [proof limits](verification.md#what-the-proofs-cover) record the aggregate scope. A citation identifies the revision shown without granting article access, and an optional or oversized reading never suppresses the rest of the assessment.

These checks exclude simultaneous edits, browser interaction and diagnostic accuracy on real incidents.
