# Use the workspace

Build the binary with [Blood 0.0.23](../README.md#build). Run `./openmsp demo 3000` on a trusted development machine and open [127.0.0.1:3000](http://127.0.0.1:3000/). Use this exact origin. An alias such as localhost will fail the origin check. Stop the process to discard the sample workspace. It uses Blood's simulated filesystem, a new random key and synthetic identities. It ignores database, authentication and session environment settings. Both demo identities share changes until the process stops.

## Work an incident from both sides

1. Select Alex Kim. Open shows eight active items, Mine shows three and Unassigned shows two. Select the Oslo incident. Use **Assign to me**, select **In progress**, give a reason and save.
2. Post an update visible to **Provider staff only**. Then post another visible to **Requester and staff**. Use the account menu to sign out.
3. Select Casey Liu. Open the same incident. Confirm the public reply is visible and the private note is absent. Open **Service catalog** to request the new starter setup. Check that the order appears in **My requests**.
4. Return as Alex and open **Audit**. Choose **Seal entries**. Under **Sealed batches**, verify the last entry of the new batch. Follow [Review audit history and monthly usage](evidence.md) to check the journal, issue a statement or compare signed revisions.

Try the same work in two tabs. Assign an unassigned item in one and submit an edit from the older tab. A conflict means somebody has saved a newer revision. Reload and reapply the edit to that version. A retry of the identical successful form returns its original result. Changing inputs while reusing that form's action key produces a conflict.

## Read the queue and update history

- **Filter by state** using any [work status](../domains/lifecycle.blood). The selection stays visible when you reload or change tabs. For example, open **Closed** and choose **Aborted** to isolate abandoned changes. A closed state on **Open** can leave the filtered list empty.
- **Schedule coverage** under **On call**. Review current responders, preview a handoff, arrange cover and manage escalation policies, calendars and SLA targets. Follow the [scheduling exercise](scheduling.md) with the demo team.
- **Read the SLA** on the queue and detail page. **Met** means all assigned targets finished within budget, even while work continues. With a resolution target still running, the next deadline supplies the remaining time. **Running** means the calendar cannot project a deadline within its forecast horizon. **Paused** means unfinished targets are on hold. A breached target remains visible.
- **Attach a file** from any visible work item. Check who can see the file before uploading it. Select its name to download it and refresh the page after five minutes to renew links. The [attachment guide](attachments.md) covers formats, size limits, sharing and removal.
- **Post an update** to return to the newest activity. The workspace shows up to 25 visible entries per page. **Next** takes you to older entries and **Previous** to newer ones. An outdated page beyond your visible history returns to the first page. Refresh from there if someone posts while you browse. [Timeline commands](work.md#read-activity) use the same order.
- **Edit an article** in Knowledge to change its title or content. The form preserves the original incident and related services. A stale edit conflicts. Reopen the article and apply your changes to its latest version. The source work item must still be visible to the editor.

## Manage a service order

Open the order in **My requests** or the work queue. **Fulfillment** shows each requested change, its prerequisites and the latest result. Refresh for new results. Requesters can cancel their own visible orders. Staff can cancel orders they can access. Expand **Cancel order** and enter a reason visible to the requester and staff. A queued order stops immediately. For work in progress, cancellation stops unstarted items and waits for the worker to check and reverse existing changes.

Administrators can open **Order journal** to compare provider operations, connector revisions, receipts and decisions. If a step needs independent review, check the operation at the original provider before choosing a verified outcome. Leave the step under review when the result is uncertain. Neither the worker who dispatched a change nor the worker who reserved its reversal may decide the reversal.

Enter the provider reference for an applied, partially applied or reversed change. Add a case ID and a reason for every decision. Keep credentials and personal details out of these fields. **Record decision** normally leaves the result awaiting publication by the worker. **Retain the change** ends recovery immediately with a change still in effect. Use it only after confirming that the provider refused reversal of a fully published change.

If the order or step has changed, reload and check the provider evidence again. See [order fulfillment](orders.md#cancel-and-reconcile) for the command contract.

## Manage integrations

Administrators can [register connectors, authorize exact tools and targets, and manage webhook subscriptions](integrations.md). The **Deliveries** tab shows attempt counts, outcomes and retry timing. Worker connections require separate deployment approval.

## Use a private local store

Follow the [private database setup](../README.md#try-a-private-local-database). Open the address printed by `serve`, then enter the key provisioned for your identity. Use a separate random key per principal. Treat the key as a credential with full access to that principal's commands. Keep it out of URLs, screenshots, logs and support cases. The server accepts loopback HTTP for isolated development only. Use a trusted machine without unrelated local services. Cookies are scoped to a host across ports.

[Runtime settings](runtime.md#settings) cover the listener, database key, access bindings, session duration and capacity. The demo ignores private store settings.

Each login gets a fresh handle, a separate submission token and a fixed expiry. The server stores a digest of the handle and the principal in memory. Sign-out invalidates the handle. A restart ends all sessions. A full session table returns 503 for a new login. Browser writes require both a valid form token and the configured origin, except sign-in which verifies origin before a session exists. The browser never needs to read the session cookie. Command API callers still use bearer credentials.

| Identity | Starting page and access |
| --- | --- |
| Owner | Select or create an organization. The wildcard binding is exclusive to this role. |
| Admin | Work queue and organization management, including audit and integrations |
| Operator and client | Work queue, service catalog, knowledge, approvals and operations. Provider-only notes remain private to provider staff. |
| Requester | Own requests, available catalog offerings and public knowledge |
| Auditor | Read-only audit history, batch proofs and monthly statements |
| Worker, edge and SCIM | No interactive sign-in |

## Manage an organization

Open **Directory** to set the portal name and color, change approval rules, organize work by sub-unit or manage responders. The account menu offers theme and density preferences for this browser. Owners use **Organizations** to select a tenant or restore access. Follow the [administration guide](administration.md) for the two-role demo and command contracts.

## Trace one action

**Assign to me** puts the signed-in actor on the current work item. The browser supplies the work reference and the version the operator saw. The application gets the actor from the session.

1. [The HTTP adapter](../workspace/http.blood) verifies the session, origin, form and selected organization. [Navigation](../workspace/navigation.blood) maps each page to a role capability.
2. [The work form](../workspace/work.blood) chooses `UpdateWorkItem`. [The command boundary](../kernel/command.blood) checks authority before replay. [The domain](../domains/work.blood) checks record visibility and revision. [Storage](../adapters/database.blood) commits the change with its receipt and journal entry or rolls back the transaction.
3. A 303 response sends the browser to a fresh read. [The queue](../domains/queue.blood) computes counts **after** visibility and search filters, **before** slicing the current page. Select **Mine** to see the newly assigned work.

To change this behavior, run `blood test tests/state/workspace.blood --engine native` and `blood test tests/workspace.blood` from the repository root. The [finite models](verification.md) include typed role checks and the real HTTP router. Add a new transition case before changing a rule. Use [Blood's restricted HTML element builder](https://github.com/anomalyco/blood/tree/v0.0.23/pkg/html) for options inside a select. The [Choice renderer](../workspace/elements.blood) keeps the option values and labels escaped.

## Operating limits

This server renders complete pages using native Blood HTML. Refresh for new activity. Titles, comments and article bodies appear as text. Search uses the stored tokenized fields. Catalog controls cover the supported scalar schema types. An [order page](../workspace/orders/progress.blood) shows the request and pinned plan's progress. The [journal](../workspace/orders/journal.blood) and [decision form](../workspace/orders/decision.blood) use the same [commands](../workspace/orders/submit.blood) as the API. Actual fulfillment depends on the configured provider and worker. Configuration and automation commands are also accessible through the [local API](protocols.md). A synthetic page or decision never contacts a real responder or provider in demo mode.
