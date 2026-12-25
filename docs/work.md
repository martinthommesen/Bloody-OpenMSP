# Manage the lifecycle of work

Use `CreateWorkItem` to start work. A ticket, problem or service order starts open. A change starts scheduled. The response contains the stable `id`, the readable `display_key` and the reviewed `version`. Supply either identifier as `work_item_id` and a positive `expected_version` for every operator edit. A stale edit returns 409. To retry after a lost response, use the [same request and key](commands.md#retry-a-command).

## Complete and reopen an incident

Each command below uses the version returned by the last one in a fresh tenant.

```sh
./openmsp call CreateWorkItem '{"tenant_id":"acme","title":"VPN disconnected","kind":"TROUBLE_TICKET"}'
./openmsp call TransitionWorkItem '{"tenant_id":"acme","work_item_id":"INC-1","expected_version":1,"target_lifecycle_state":"RESOLVED","status_change_reason":"Tunnel restored"}'
./openmsp call TransitionWorkItem '{"tenant_id":"acme","work_item_id":"INC-1","expected_version":2,"target_lifecycle_state":"CLOSED"}'
./openmsp call TransitionWorkItem '{"tenant_id":"acme","work_item_id":"INC-1","expected_version":3,"target_lifecycle_state":"OPEN","status_change_reason":"The tunnel dropped again"}'
```

[The lifecycle](../domains/lifecycle.blood) owns the legal transitions. The detail form asks the same code for the available destinations. A blueprint or access check can restrict a transition further. A status change writes one timeline entry, updates timers and resolves pages when work ends. Those changes commit as one unit.

| Kind | Who can do what |
| --- | --- |
| Trouble ticket or problem | Staff resolve before closing. They can reopen resolved or closed work by choosing Open and explaining why. Reopening resumes the remaining resolution budget. The first response stays recorded. Bulk resolution applies to active incident children opted into the broadcast. |
| Change | Staff start execution with In progress before completing the change. Completion or an abort permits closing. Closing preserves the time of completion. |
| Service order | Staff may hold or release an unstarted request. A worker can reserve a line only after release to Open or Acknowledged and after dependencies complete. Fulfillment controls active and terminal states. |

The reason is visible to anyone who can read the item by default. Use `comment_visibility` to restrict a reason or comment. It is required for a nonempty `comment_md`. Restricted explanations stay on the scoped timeline. The workspace uses a public reason and offers a separate note field for internal conversation.

An order with one failed or cancelled line ends when there is no remaining work. A worker can reject an order before starting it. Mixed completed and unsuccessful lines produce a partial result. A failed rollback stops the order for intervention. Finishing an order records the outcome, stops active clocks and resolves pages.

See the [transition model](../tests/state/lifecycle.blood) and [operator scenarios](../tests/lifecycle.blood) to change these rules.
