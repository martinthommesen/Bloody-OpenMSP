# Manage the lifecycle of work

Use `CreateWorkItem` to start work. A ticket, problem or service order starts open. A change starts scheduled. The response contains the stable `id`, the readable `display_key` and the reviewed `version`. Supply either identifier as `work_item_id` and a positive `expected_version` for every operator edit. A stale edit returns 409. To retry after a lost response, use the [same request and key](commands.md#retry-a-command).

For an incident with a verified connector and a single primary target, [request recovery](recovery.md) to keep the tool receipt separate from resolution.

Use `ListWorkItems` to filter the queue. Supply `kinds` and `lifecycle_states` as arrays of strings. For example, `{"kinds":["TROUBLE_TICKET"],"lifecycle_states":["OPEN","ACKNOWLEDGED"]}` selects visible tickets in either state. Omit a filter or pass `[]` to leave that field unrestricted. A scalar, `null` or a non-string list element returns 400.

## Page through open incidents

```sh
./openmsp call ListWorkItems '{"tenant_id":"acme","queue":"open","kinds":["TROUBLE_TICKET"],"sort":"priority","page":{"page_size":25}}'
```

Lower priority numbers come first, then the earliest running deadline (undated last), then ticket ID. `totals` counts all matching work visible to you across Open, Mine, Unassigned and Closed. Pass `page.next_page_token` back as `page.page_token` with the same filters. The token is a position, not a saved snapshot. A later request checks your access again and may see new work or a changed clock. Restart from page one after a change.

The [indexed selection](verification/incident-queue.md) covers small priority pages for staff and requesters, including the default workspace queue when all their work is incidents. Other views still work through the full selection. Opening the encrypted company remains proportional to its size, including attachments.

## Complete and reopen an incident

Each command below uses the version returned by the last one in a fresh tenant.

```sh
./openmsp call CreateWorkItem '{"tenant_id":"acme","title":"VPN disconnected","kind":"TROUBLE_TICKET"}'
./openmsp call TransitionWorkItem '{"tenant_id":"acme","work_item_id":"INC-1","expected_version":1,"target_lifecycle_state":"RESOLVED","status_change_reason":"Tunnel restored"}'
./openmsp call TransitionWorkItem '{"tenant_id":"acme","work_item_id":"INC-1","expected_version":2,"target_lifecycle_state":"CLOSED"}'
./openmsp call TransitionWorkItem '{"tenant_id":"acme","work_item_id":"INC-1","expected_version":3,"target_lifecycle_state":"OPEN","status_change_reason":"The tunnel dropped again"}'
```

[The lifecycle](../domains/shared/lifecycle.blood) owns the legal transitions. The detail form asks the same code for the available destinations. A blueprint or access check can restrict a transition further. A status change records a timeline entry, updates [service deadlines](deadlines.md) and resolves pages when work ends. Those changes commit as one unit.

| Kind | Who can do what |
| --- | --- |
| Trouble ticket or problem | Staff resolve before closing. They can reopen resolved or closed work by choosing Open and explaining why. Reopening resumes the remaining resolution budget. The first response stays recorded. Bulk resolution applies to active incident children opted into the broadcast. |
| Change | Staff start execution with In progress before completing the change. Completion or an abort permits closing. Closing preserves the time of completion. |
| Service order | Staff may hold or release an unstarted request. A worker can reserve a line only after release to Open or Acknowledged and after dependencies complete. Fulfillment controls active and terminal states. |

Reopening requires a [visible explanation](operational-reviews.md). The reason is visible to anyone who can read the item by default. Use `comment_visibility` to restrict a reason or comment. It is required for a nonempty `comment_md`. Restricted explanations stay on the scoped timeline. The workspace uses a public reason and offers a separate note field for internal conversation.

[Order processing](orders.md) validates the pinned plan before starting. A failed line can trigger reversal of earlier changes. A missing answer or failed rollback freezes dispatch for review. Finishing an order records the outcome, stops active clocks and resolves pages.

See the [transition model](../tests/state/lifecycle.blood) and [operator scenarios](../tests/lifecycle.blood) to change these rules.

A work item records `status_changed_at` when it is created or changes lifecycle state. In the [TMF views](protocols.md#integrate-a-service-client) this is `statusChangeDate`. Edits, assignments and deadline updates can advance the version and `updated_at` independently.

## Trace a suspected cause

As staff, open a problem in the work queue and choose **Link an incident or change**. Enter a visible work key in the same company and choose **Review link**. Check both revisions and the change resource. Use **Record hypothesis** for an incident or **Link corrective change** for a change. If either item changed, reload the problem page and review the pair again.

This example uses the local owner CLI in a fresh synthetic tenant named `acme` with no work items. It links the problem to both the incident and a planned change.

```sh
./openmsp call CreateWorkItem '{"tenant_id":"acme","title":"Packet loss","kind":"TROUBLE_TICKET"}'
./openmsp call CreateWorkItem '{"tenant_id":"acme","title":"Stale forwarding entry?","kind":"PROBLEM","visibility":"MSP_INTERNAL","primary_resource_uri":"sid:lab:west","assignee_pseudonym_id":"lin","planned_end_at":"2027-01-15T09:00:00Z"}'
./openmsp call CreateWorkItem '{"tenant_id":"acme","title":"Refresh the entry","kind":"CHANGE","visibility":"MSP_INTERNAL","primary_resource_uri":"sid:lab:west"}'
./openmsp call LinkWorkItems '{"tenant_id":"acme","source_work_item_id":"PRB-2","target_work_item_id":"INC-1","link_kind":"suspected_cause_of","expected_problem_version":1,"expected_target_version":1}'
./openmsp call LinkWorkItems '{"tenant_id":"acme","source_work_item_id":"PRB-2","target_work_item_id":"CHG-3","link_kind":"mitigated_by","expected_problem_version":1,"expected_target_version":1}'
./openmsp call ListWorkItemLinks '{"tenant_id":"acme","work_item_id":"PRB-2"}'
```

The problem now shows **May explain** and **Mitigation** links. Follow them in either direction. Record a competing explanation as a separate problem linked to the same incident. The [link command](reference/workspace.md#linkworkitems) leaves both records unchanged.

Choose a corrective change with a primary resource. If the problem names a resource, the change must target that same resource. The API checks this even when you omit both revisions for `mitigated_by`, comparing current canonical resource identities through registered aliases. The workspace uses `PreviewProblemLink` to show the reviewed versions and target resource (the current change resource or the incident's stored resource) without writing; the commit rechecks versions and current aliases. Send both revisions as shown to catch edits since your review. Recheck the target before acting if the change has since been edited.

For structured follow-up, select an existing [work extension](blueprint-releases.md#write-a-manifest) with `blueprint_id` at problem creation. Staff can see the assignee, planned end and declared `WORK_ITEM_EXTENSION` values on the problem. Use `UpdateWorkItem` or `TransitionWorkItem` with the current `expected_version` and complete `custom_fields_json` to record the review. The [synthetic example](../tests/problem_links.blood) defines keep, revise and stop choices and a verification reference. These fields and its transition guard belong to that example.

Check for recurrence separately from incident recovery and change completion. If an eligible job ran without samples, keep the finding inconclusive and retain the assignee and next check. With complete observations, limit the finding to that window.

## Compare slow incident paths

Open **Work queue**, then **Incident delays** to [reconcile a company's incident history](incident-process.md). Compare two periods with the same team or incident filter, expand a path and follow its source events. The view separates time working, waiting and outside service hours. It flags unusual patterns without treating them as policy violations.

## Read activity

`ListTimelineEntries` returns a ticket's visible entries in reverse posting order. Two entries with the same timestamp retain that order after reopening the store. To match the workspace, send `"page":{"page_size":25,"offset":0}` and supply the returned `page.next_page_token` as `page.page_token` on the next call. A missing token ends the list. This is offset paging over the current visible history. A new post between reads can move the boundary.

```sh
./openmsp call ListTimelineEntries '{"tenant_id":"acme","work_item_id":"INC-1","page":{"page_size":25,"offset":0}}'
```

When [editing a linked article](knowledge.md#write-and-edit-an-article), omitting `source_work_item_id` keeps the link. To detach it, send `"source_work_item_id": null`, not an empty string. Both operations require read access to the linked ticket. Omit `related_cfs_uris` to keep the service list or send `[]` to clear it. Supply the current `expected_version` to `UpsertKnowledgeEntry` and check the next revision with `GetKnowledgeEntry`.

## Coordinate a major incident

Use `AttachToMajorIncidentSwarm` with `master_work_item_id` and `child_work_item_id`. Both accept a stable ID or the ticket's display key within its tenant. The provider owner can also name `master_tenant_id` and `child_tenant_id` for a cross-tenant update. A membership belongs to one master and one child, using both tenants and stable ticket IDs. A child can participate in multiple swarms. Each pair has its own membership ID and opt-in setting.

Omit `expected_membership_id` on first attach. To change a membership, pass the current ID and save its replacement. To detach, use `DetachFromMajorIncidentSwarm` with the current `membership_id`. A missing or blank ID fails validation. A stale ID or another master's ID conflicts. Replay the original idempotency key to confirm a previous detach without disturbing a later attachment. `ListSwarmChildren` returns stable references and current membership IDs.

Only opt in with `propagate_sanitized_updates` for a shared public update. `BroadcastSwarmUpdate` takes `sanitized_public_message_md` and optional `resolve_all_children`. Check each outcome's status and lifecycle. An opted-out child is skipped. Keep all customer-specific and internal details out of the message. The service rejects email-like content but cannot decide whether a message is appropriate for all tenants.

For a shared disruption with separate customer duties, open **Incident command** on the coordinating ticket. [Hand over command and track updates](incident-command.md) describes the monitored cases, independent notice approvals, worker timers and recovery checks. While coordination is active, membership changes and free-text broadcasts on that master are blocked.

## Check recent changes during an incident

Run `CorrelateRecentChanges` with an `origin_sid_uri` in the incident tenant. The search starts at the origin and follows only `DEPENDS_ON` and `REALIZED_BY` in both directions. A change linked by `MODIFIED` can explain several symptoms. It occupies one place in the results and lists all matching targets. Treat it as a lead for investigation.

- The default search spans two hours and four dependency hops. Set `lookback_seconds` up to 604800 and `max_hops` up to six. A zero selects the default. The inclusive upper bound allows 60 seconds of clock skew.
- Provide `occurred_at` in the change properties as UTC epoch seconds or an RFC 3339 timestamp. The [ranking code](../domains/incidents/correlation.blood) selects the nearest 15 distinct events, newest first at the same distance, then by URI. The query cannot rank an event without a timestamp.
- `any_modified_node_stale` reflects the matched nodes. For `GetBlastRadius`, `target_is_stale` reflects the requested targets. Multiple sources can confirm one dependency. It stays fresh while any source is current. Each affected service flags expiry in `has_stale_topology_hop` if any shortest path includes a stale dependency or node. The result is independent of ingestion order.

When correcting an alias, read its `revision` with `ListEntityAliases`. Include that value on the corresponding row in `UpsertEntityAliases`. Omit it only when creating a mapping. A stale, missing or deleted revision on replacement rejects the entire batch. Register aliases before ingesting facts under those names. An alias cannot hide a recorded identifier. Use `expected_revision` when deleting a mapping.
