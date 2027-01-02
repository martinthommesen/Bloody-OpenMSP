# Use the workspace

[Build OpenMSP](../README.md#build) on a trusted development computer. From the checkout root, run `./openmsp demo 3000` in Bash or Zsh, or `.\openmsp.exe demo 3000` in PowerShell on Windows. Open [127.0.0.1:3000](http://127.0.0.1:3000/). Use this exact origin. An alias such as `localhost` fails the origin check.

The demo uses Blood's simulated filesystem, a new random key and synthetic identities. It ignores database, authentication and session environment settings. Everyone using the same process shares the changes. Press Ctrl+C to discard them.

If you return to the role list after choosing a role, open **Back here after choosing a role?** Check the address and port printed at startup. If the list returns again, try Firefox or Chromium. The browser must accept secure cookies on `127.0.0.1`.

## Start with your company

Requesters and client staff start in [Overview](overview.md). Use **My requests** or **Work queue** to follow individual work. Provider staff can open **Overview** from the same navigation after choosing a company.

[Provider operators](administration.md#assign-a-provider-operator) start at **Assigned companies**. Search for a company by name or ID, or choose [Service operations](provider-operations.md) under **Shift** to see the most urgent work first. Each approved company in **Assigned companies** shows the shift end in UTC. A separate read shows the number of active sites, services and open support cases when company policy permits it. An unavailable summary means the workspace could not read those records. Use the company name in the sidebar to switch companies.

When company policy requires a support ticket, select **Check ticket access**. Local operators opening a protected queue arrive at the same [ticket access screen](actions.md#temporary-support-access). Have the active ticket reference ready. Access can cover your usual role throughout this company. Choose **End access** as soon as the work is done.

Provider owners can [set up or find a company](administration.md#choose-the-organization) in **Organizations**. Choose **Service operations** under **Provider** to [triage active companies](provider-operations.md). Filter by company group, open a company's deadlines and check unresolved impacts before assigning work.

Use **Respond** for work, help and alerts. **Site services** groups the sites, services and equipment you can see. **Purchasing** covers orders and bills. Your role determines which links appear. On a phone, open the menu to change sections. Choose **Close menu**, press Escape or tap the shaded area beside the menu when present. Check the company and work reference above the title before making changes.

In a [private local store](#use-a-private-local-store), open **Site services**, then **Service decisions**. Select a site to find outstanding reviews. A provider can select **Start a review** and choose an accepted service line. Customer reviewers can compare the evidence and respond under their own site permissions. See the [five workflows](service-decisions.md) and [request contracts](reference/decision-core.md).

## Compare two companies

Sign in as one person at a time. Choose **Sign out** from the account menu to switch. For a side-by-side comparison, use separate browser profiles.

### Morgan Lee can see both companies

1. In **Organizations**, select **Open queue** for Northstar. Go to **Sites**, then **Bergen terminal**. Under **Site details**, check that **Company** is Northstar.
2. Open **Settings**. Both Customer support and Dispatch use the site. A department link gives no access by itself. Open **Access** to see Casey Liu's separate site grant.
3. Return to **Organizations**. Select **Open queue** for Frostline Logistics, then **Sites**. Morgan can see both Harbour cold store and Hill depot. Both companies belong to Harbour Group.

### Casey Liu and Alex Kim see different levels of detail

1. Sign in as Casey, a Northstar requester. **Overview** shows reduced backup at Bergen terminal. Select **Services**, choose **View services** for Bergen terminal and open **Resilient internet**. Internet access still works. Casey sees **Reduced backup** and a description of what it means.
2. Sign in as Alex, the Northstar administrator. From **Work queue**, follow the same path through **Services**. Under **Requirements**, one of the two circuits must work. **North Coast fibre** is **Unavailable**. **Metro Wireless backup** is **Healthy**. The [monitoring guide](monitoring.md) explains how readings from different devices contribute to one service assessment.
3. Choose [Map history](service-map.md#compare-an-incident-with-the-live-map) and compare the fibre observation time with the current delivery. The late reading changes the assessment without changing what was known then.

### Noor Park sees one Frostline site and its outage

1. Start on **Overview**. Harbour cold store shows one unavailable service, one open case and one unread notice. Noor cannot see Hill depot or the Northstar sites.
2. Open **Cases and notices**, then **View inbox** for Harbour cold store. Select **Service outage** for Chilled storage. The case says monitoring opened it. Under **Customer deadlines**, check the 30-minute first response and two-hour resolution targets.
3. Go back to the inbox and open **Notices**. Find the outage for Chilled storage.

The [sample sensor](../workspace/demo/signals.blood) reports 11 °C against an 8 °C threshold. The [cold store setup](../workspace/demo/cold_storage.blood) includes the signed handover and repair terms that allow an automatic case and notice.

The demo takes readings at startup. They expire an hour after measurement. Site grants last a day from issue. Restart the demo for fresh data. See the [company setup](../workspace/demo/companies.blood) and [access tests](../tests/demo/company.blood).

## Find work and return to the same view

On the queue, **Search this view** keeps the current tab, sort order and filters and starts on the first page. If you search **Mine** for an unassigned incident, switch to **Open** to look for it. **Clear search** keeps the filters. **Clear filters** keeps the search. On other screens, **Search open work** starts in the current company's open queue.

Open a work item and use **Work queue** or **My requests** above its title to return to the same results and page. If the list has changed and the page is empty, use **First page** to keep your selection. On a phone, each subject is followed by its priority, state, assignee and service deadline.

## Triage incidents with the keyboard

From **Work queue**, open **Live triage**. Staff can use this view in a browser with JavaScript. **Standard queue** works without it.

1. Choose **Open**, **Mine** or **Unassigned** and a priority. **Save filter** remembers just these choices on this device, separately for each signed-in identity, role and company. A company login also uses its verified subject and grant. The queue shows up to 25 matches per page, in priority order.
2. Press **Ctrl K** (Mac: **⌘ K**) or choose **Find work and services**. Search by ticket key or text, or by service name, code or category. The first ten permitted matches of each type appear, independent of the queue filter. Tab to a result and press Enter. A service opens its own page. A work item opens beside the queue, or below it on a narrow screen. Escape dismisses the palette.
3. Use Space on the checkboxes to select up to 25 incidents. Enter on a subject moves focus to its heading. Tab past **Full work item** to **Reply**. Check **Visible to** before posting. Unsent text stays with this item through live updates. Post or clear it before changing items. Leaving or reloading the page discards it.
4. Choose a responder under **Assign to**. **Alt Shift A** opens **Preview assignment** even from the editor. Review the recipient, ticket keys, titles and selected versions. Tab from **Cancel** to **Confirm assignment** and press Enter. Focus returns to the calling control. Each assignment commits separately. The results identify changed tickets; review them and select again. If a response was lost, check the queue before retrying the remaining selection with the same recipient.

The view checks for updates five seconds after each successful read. Selected, focused and open work can remain **Outside page** without changing the counts. **Stale** means the last reading could not be confirmed. Replies and assignment pause until an authorized read succeeds. On reconnect, inaccessible rows, selection and drafts disappear. Expiry or loss of the session clears the view. Sign in again to resume. No results, counts, selections or replies go into the saved filter.

**Store busy** means the write was refused. Retry the same action. For **Reply not confirmed**, check the activity before sending again. For **Commit outcome unknown**, stop writers and have the operator [reconcile the store](verification/command-commit.md#reconcile-an-uncertain-outcome) before continuing. **I checked the outcome** only unlocks the controls. It does not send anything. An unchanged retry uses the original key; an edited reply or audience is a new request.

For an [offline keyboard exercise](verification/workspace.md#check-live-triage), use two synthetic responders. The list and recent activity are separate reads. Open **Full work item** for the ticket page and files.

## Work an incident from both sides

Start with a fresh demo. For a live incident, staff can [investigate the evidence](analysis.md) before proposing a change.

1. Sign in as **Alex Kim**. Check the queue counts. **Open** shows eight items, **Mine** three and **Unassigned** two. Open **INC-1**, titled **VPN unavailable in Oslo**. Under **Details**, select **Assign to me**. Alex Kim becomes the assignee and the incident stays **Open**. To acknowledge it, select **Acknowledged** under **State** and choose **Save changes**.
2. Select **In progress**. For **Reason for state change**, enter `Checking the backup path`. The requester will see this reason. Choose **Save changes**.
3. Choose **Write an update**. Enter `Coordinate with the carrier` and choose **Provider staff only**. Write a second update, `We are checking your connection`, and choose **Reply to requester**. For an update intended for staff in the company, use **Internal note · organization staff**. Sign out.
4. Sign in as **Casey Liu**. In **My requests**, open **INC-1**. Check that the reason and the reply appear and the provider note stays private. Under **Service catalog**, choose **New starter setup**, then **Submit request**. Find the new service request in **My requests**. Sign out.
5. Return as **Alex**. Open **Audit** and choose **Seal entries**. Under **Sealed batches**, choose the **Verify** link for the last entry in the batch. Look for **Proof verified**. See [Review audit history and monthly usage](evidence.md) to check the journal, issue a statement or compare signed revisions.

On a ticket, **Updated** is the time used for the status, deadlines, visible activity and files on that page. If someone saves a change while it loads, refresh to see the change. Each activity or file page takes a new reading. A download checks your access again, even if you still have the link.

Try the same work in two tabs. Assign an unassigned item in one and submit an edit from the older tab. If the work has changed, choose **Review draft**. Compare the current owner, priority and state with the draft, then save the values you want to keep. **Open latest version** discards the draft. The conflict page reads the latest ticket, visible activity and files together and keeps your draft values in the edit form. You need continued access to see either version.

Choose a suggested assignee or confirm the exact ID if it falls outside the list. If you enter a reason, also choose a new state. Check who can read the reason before saving. A retry of the identical successful form returns its original result. Changing inputs while reusing that form's action key produces a conflict.

## Ask for help before submitting

In **New request**, choose **Affected service** if you know which service failed. **Next services** and **Previous services** keep your title, description and priority without saving or sending the ticket. Choose the service on the page you submit. If a service is withdrawn, you can browse for a replacement or submit without one. Leaving the form discards the draft.

When reopening an incident, give a visible reason. The form identifies who can read it. A rejected edit retains your draft, but you must confirm any new assignee outside the suggestions again. If someone changed the ticket while your edit was being checked, compare their changes with your draft before correcting the reason and saving.

You can still open **New request**, **Service catalog** or **Knowledge** directly. To look for guidance first, select **Get help**. With the demo running, sign in as Casey Liu and try both paths.

1. Enter `I need access to analytics` and choose **Find help**. Open **Analytics access guide** in its new tab. Return to the suggested service and choose **Use this service**.
2. Set **Access level** to **View reports**. Choose **Review request** and check the service revision and selected value. Choose **Edit details** to change it, then **Review request** again. Only **Submit request** creates the order. Your original question stays out of the order.
3. Open **Get help** again. Enter `I cannot reach the office gateway`. Read **Connecting from another office** or choose **Draft a ticket**. The description starts with your question. Give the ticket a title, edit the description and select **Submit ticket** to send it.

The workspace uses [knowledge search and catalog recommendations](knowledge.md) within your current organization. It checks visibility and the current catalog revision again when you choose or review a service. A changed recommendation requires a fresh choice. A changed article opens at its latest visible revision with a notice. Review is read-only. Leaving the page, changing preferences or signing out can discard unsent details.

## Report a problem or read a notice

If you have support rights at an active site, **Get help** offers **Report a problem at a site**. Site support can read your report. Follow replies in **Cases and notices**. To browse existing reports, open **Cases and notices** and choose a site. You can also open this inbox from **Services** to see one delivery. Follow [Report a service problem](support.md#use-the-workspace) to ask for help privately, respond to a customer or follow up on a monitored outage.

## Check support for a site

Open **Support coverage** for a site or delivered service. Provider owners can also register parties, check versions and publish scoped changes in **Agreements**. See [Look up support and manage agreements](agreement-workspace.md).

## Read the queue and update history

- **Check the time** next to **Updated**. Deadlines reflect that snapshot. Choose **Refresh** for a new reading. Open the item for the exact deadline in UTC.
- **Return to the same work** with the queue link above the item. It keeps the tab, search, filters, sort and queue page. **Clear filters** removes type, priority and state while keeping your tab, search and sort.
- **Filter by state** using any [work status](../domains/shared/lifecycle.blood). The selection stays visible when you reload or change tabs. For example, open **Closed** and choose **Aborted** to isolate abandoned changes. A closed state on **Open** can leave the filtered list empty.
- **Schedule coverage** under **On call**. Review current responders, preview a handoff, arrange cover and manage escalation policies, calendars and SLA targets. Follow the [scheduling exercise](scheduling.md) with the demo team.
- **Read the SLA** on the queue and detail page. **Met** means all assigned targets finished within budget, even while work continues. With a resolution target still running, the next deadline supplies the remaining time. **Running** means the calendar cannot project a deadline within its forecast horizon. **Paused** means unfinished targets are on hold. A breached target remains visible.
- **Attach a file** from any visible work item. Check who can see the file before uploading it. Select its name to download it and refresh the page after five minutes to renew links. The [attachment guide](attachments.md) covers formats, size limits, sharing and removal.
- **Post an update** to return to the newest activity. The workspace shows up to 25 visible entries per page. **Next** takes you to older entries and **Previous** to newer ones. An outdated page beyond your visible history returns to the first page. Refresh from there if someone posts while you browse. [Timeline commands](work.md#read-activity) use the same order.
- **Resolve with guidance** on an active incident to report whether a cited revision helped or to [assign a private correction](knowledge.md#capture-and-review-runbook-outcomes). Feedback is optional. Change the incident state independently under **Details**. Open the citation later to compare outcomes or review a draft.
- **Edit an article** in Knowledge to change its title or content. The form preserves the original incident and related services. A stale edit conflicts. Reopen the article and apply your changes to its latest version. The source work item must still be visible to the editor.

On a phone, read the owner and remaining time below each subject. Open the item and use **Write an update**, **Files** or **Details** to skip a long activity history.

## Review a request or clear an alarm

Open **Approvals**, check the requester and expiry, choose a decision, enter your reason and select **Record decision**. The receipt identifies the request and its current status. A request can stay pending while another reviewer decides.

For a tool change, [check the proposed effect](actions.md#review-a-tools-effect). Compare **Expected revision** with the current provider state and check any destination revision separately. **Save amendment** clears earlier votes. Another reviewer must decide on the revised proposal. If a different form has already changed it, reload **Approvals** before continuing.

In **Alerts**, choose **Acknowledge** to record who is responding. When the fault is fixed, expand **Clear alarm**. Confirm that linked pages can also be resolved before choosing **Confirm clearance**.

## Find a site

Open **Sites** to find a location by name, code or address. Select one for equipment health and your effective access. Company administrators can add sites and manage permissions. A delegate can issue a shorter grant with fewer rights. Follow the [site guide](sites.md#in-the-workspace) to set up or revoke access.

## Check service health

Choose **Services** and a site. Search by name, code or category. Choose a health count to narrow the list. Select a delivery for its current health and assessment time. Staff can [trace dependencies](service-map.md#follow-a-service-in-the-workspace) across company sites. A customer sees only the deliveries at a site they can view. Provider staff can [preview and apply a definition](service-map.md#review-a-definition-before-applying-it) and check which services might change. For a new installation, choose [Import map](service-map-import.md#import-from-the-workspace) to review a file and open receipts for the company.

To compare the installation with live reports, choose [Connections](observed-links.md#inspect-a-connection-in-the-workspace). Operators can review both ends. Administrators can register an observer from a resource and revise its collection policy.

Choose [Reliability](reliability.md#in-the-workspace) on a delivery to review its measured availability, gaps and daily results. Select **Objective history** for an older period. Customers with current site access can download the report.

For cross-company dependencies, use [Shared supply](sharing-workspace.md) under **Operations**. A provider owner offers a signal from a measured resource. An independent administrator at the receiving company chooses where to use it.

## Investigate an interruption

Open **Service impacts** to check customers affected by one input, record an assessment or claim an investigation. The [impact guide](impacts.md#use-the-review-queue) explains recovery evidence and the difference between permission to act and a case or notice that was created.

## Check site charges and bills

Open **Billing** to [preview a period, compare a statement or request a correction](finance.md). Provider owners can also record metered usage and keep a private receipt for a bill imported into the accounting system.

## Check equipment at a site

Open **Assets** or use **Sites**, then **View assets**. Look up an exact serial number or filter by status. Staff can organize equipment under [site spaces](spaces.md). They can [receive purchases and manage custody](assets.md#in-the-workspace). Customers see only deployed equipment at sites they can view.

For a technical comparison, open **Operations**, then **Inventory checks**. [Compare a report with the installation](inventory-workspace.md) and resolve differences after a fresh matching observation. Follow the [monitoring guide](monitoring-workspace.md) to review current health and alerts.

## Review support at a site

Open **Handover** and choose a site. Staff prepare the support proposal and investigate blockers. The designated onboarding lead approves the equipment and support scope. A separate company reviewer decides whether to accept the handover. Follow the [handover guide](handover-workspace.md) to review the current status, withdraw a proposal or trace an earlier decision.

## Buy a service at a site

As the provider owner, open [Plans and Offers](publication.md#publish-in-the-workspace) to set company rates and publish reviewed offers at an active site.

Use **Service orders** in the workspace or open a site and follow **Service orders**. Confirm the site name and code. Switching sites clears the selection. To prepare a local example, [publish a cold-room offer](site-orders.md#prepare-the-offer-as-the-provider) and grant the buyer and reviewer separate access. Use a private store with synthetic records and separate browser sessions.

1. As the buyer, choose **Offers** and open **Monitor a cold room**. Enter the quantity, room and temperature. Choose **Place order**. You need `VIEW` and `ORDER`. A separate reviewer checks the price. Buyers with `SUBSCRIPTIONS` also see the price. Follow progress in **Orders**. Cancel there while approval or fulfillment is pending.
2. As the reviewer, open **Orders** and choose **Pending approval**. Compare the requested quantity, item values, units, prerequisites, duration, included entitlements, prices, totals and any metered charges with the approved budget. Field labels come from the catalog revision the buyer used. Record a reason and choose **Approve order** or **Reject order**. Review requires `VIEW`, `APPROVE` and `SUBSCRIPTIONS`. The buyer cannot approve their own order. Keep prices out of the reason because the buyer will see it.
3. As site staff, open the approved order to [inspect fulfillment](#manage-a-service-order). Run the [order worker](orders.md#process-one-step). Completing every item starts one subscription. Leave uncertain provider effects under review.
4. After a [support handover](readiness.md) and fresh observations, open the completed order. Select an installed delivery for each item. Review the current contract quantity, give the customer a short summary and record the evidence reference. Choose **Propose activation**.
5. As a different customer with `VIEW` and `SIGN_OFF`, open **Activations**. Compare the proposed services with the installation and any signed assignment. Record the reason and evidence reference. Choose **Accept activation** or **Reject activation**. [Activation](service-activation.md) records which services satisfy the purchase. It leaves the subscription and support agreement unchanged.
6. Under **Subscriptions**, a reader with `SUBSCRIPTIONS` can inspect purchased terms. The provider owner can change quantities or plans, extend a fixed term, suspend, resume or cancel. A quantity change requires a new activation review. A pause keeps the signed assignment on file. Switching to a different plan or unit breaks the link. A new activation requires the original plan and unit.
7. Open **View entitlements** to check what remains. With `VIEW`, `SUBSCRIPTIONS` and `ORDER`, a customer can choose **Request a change**, review its effects and submit it to the provider owner. Use **Changes** to [follow the request](entitlements.md#follow-a-request).

To find work that needs a decision, use **Orders**, then **Pending approval** for purchases and **Changes**, then **Awaiting decision** for subscription requests. Use **All orders** or **All changes** to clear the filter. The overview shows up to three entries per section. Choose **View all** when more entries are available.

If **Orders** shows **Offer changed**, open the original order and choose **Review new offer**. Check the copied answers and complete any changed forms. The editor reuses a single-line answer only when the item code, form revision and prerequisites match. Use the API to preserve multiline values. Give a reason and choose **Compare orders**. **Revise request** keeps your edits. **Keep original order** leaves it pending. **Cancel order** closes it without accepting revised terms, including when the offer is unavailable.

To send the new order for independent approval, check the confirmation and choose **Replace order**. Follow **Replaces** or **Replaced by** to see the request history. [Changed offers](site-orders.md#when-an-offer-changes-before-approval) explains the API sequence.

Rates use the [displayed currency scale](../workspace/core/money.blood). Unrecognized scales stay in exact minor units. Monthly totals show a full month before proration, usage or corrections. Activation applies once at purchase.

A stale review fails without committing a change. Reopen the order or activation and compare the latest records before trying again. To recover a lost reply, repeat the original form submission without editing any field. Starting a new form creates a new request.

To verify the flow locally, run `blood test tests/workspace/service_orders tests/state/service_workspace --engine native`. [State checks](verification.md) compare visible controls, direct submissions, retries and persisted records for permitted and denied requests.

## Manage a service order

Open the order in **My requests** or the work queue. **Fulfillment** shows each requested change, its prerequisites and the latest result. Refresh for new results. Requesters can cancel their own visible orders. Staff can cancel orders they can access. Expand **Cancel order** and enter a reason visible to the requester and staff. A queued order stops immediately. For work in progress, cancellation stops unstarted items and waits for the worker to check and reverse existing changes.

Administrators can open **Order journal** to compare provider operations, connector revisions, receipts and decisions. If a step needs independent review, check the operation at the original provider before choosing a verified outcome. Leave the step under review when the result is uncertain. Neither the worker who dispatched a change nor the worker who reserved its reversal may decide the reversal.

Enter the provider reference for an applied, partially applied or reversed change. Add a case ID and a reason for every decision. Keep credentials and personal details out of these fields. **Record decision** normally leaves the result awaiting publication by the worker. **Retain the change** ends recovery immediately with a change still in effect. Use it only after confirming that the provider refused reversal of a fully published change.

If the order or step has changed, reload and check the provider evidence again. See [order fulfillment](orders.md#cancel-and-reconcile) for the command contract.

## Manage integrations

Administrators can [register connectors, authorize exact tools and targets, and manage webhook subscriptions](integrations.md). The **Deliveries** tab shows attempt counts, outcomes and retry timing. Worker connections require separate deployment approval.

Under a monitor, choose **Plan a supplier change** to schedule private work. Review the exact profile change on the ticket. Use **Automation** to [verify uncertain supplier outcomes](managed-changes.md#check-the-result) before anyone sends another request.

## Use a private local store

Set up the database in [Bash](../README.md#try-a-private-local-database) or [PowerShell](development.md#try-a-private-store-in-powershell). Open the address printed by `serve`, then enter the key provisioned for your identity. Use a separate random key per principal. Treat the key as a credential with full access to that principal's commands. Keep it out of URLs, screenshots, logs and support cases. The server accepts loopback HTTP for isolated development only. Use a trusted machine without unrelated local services. Cookies are scoped to a host across ports.

[Runtime settings](runtime.md#settings) cover the listener, database key, access bindings, session duration and capacity. The demo ignores private store settings.

When the [offline company provider](company-sign-in.md) is configured, enter your organization ID and provider code. Open your account menu to check the verified identity and second factor. Other accounts can choose **Use an access key instead**.

Each login gets a fresh handle, a separate submission token and a fixed expiry. Sign-out invalidates the handle. A restart ends all sessions. Browser writes require both a valid form token and the configured origin, except sign-in which verifies origin before a session exists. The browser never needs to read the session cookie. Command API callers still use bearer credentials.

A private process admits up to 512 sessions by default, with up to eight for one tenant, actor and role across all devices. The same actor name at another company has a separate allowance. Set [both limits](runtime.md#settings) for your deployment. A process with one slot can serve just one signed-in user at a time.

Sign in again from the same active session to replace it without using another slot. A failed replacement leaves that session usable. Switching users or roles requires a free slot. A successful switch ends this browser's previous session, so forms from an earlier role stop working. A full process returns 503. If there is space but you have reached your own limit, you get 429. In either case, sign out on another device or wait for an existing session to expire. Closing the tab leaves the session active. See [workspace verification](verification/workspace.md) for session, origin and capacity checks.

| Identity | Starting page and access |
| --- | --- |
| Owner | Select or create an organization. The wildcard binding is exclusive to this role. |
| Admin | Work queue, sites and organization management, including audit and integrations |
| Operator | Work queue, service operations, raw alerts, monitoring, inventory, impact response and support in one company |
| Provider operator | [Assigned companies](administration.md#assign-a-provider-operator), then the selected company's work queue or overview during an approved shift. Follow [Ticket access](actions.md#temporary-support-access) if the company requires it. |
| Client | Company overview, shared work, authorized sites, guided help, catalog, knowledge, approvals and paging for visible work. Raw equipment alarms and provider notes stay private. |
| Requester | Own requests, authorized sites, guided help, available catalog offerings and public knowledge |
| Auditor | Read-only audit history, batch proofs and monthly statements |
| Worker, edge and SCIM | No interactive sign-in |

### Retry a private sign-in

If a local sign-in returns you to the form, open the exact `http://127.0.0.1` address and port the server prints. Keep that origin for the entire visit. The workspace uses a secure, HTTP-only session cookie. Your browser must accept it on loopback. For a script, use the [documented API](../README.md#try-a-private-local-database) with its own bearer key.

If you see **Sign-in failed** (401), check your access key or your organization and provider code. Ask your administrator for help if it still fails. A 429 with `Retry-After` tells you how many seconds to wait, rounded up. Trying early never extends the wait. You can retry as soon as the wait ends. Your open sessions keep working.

If the company directory is unavailable (503), try again later. This does not count as a failed sign-in or use up a provider code. The code must still be valid when you retry.

Each private server process counts failed sign-ins across all browsers. By default, five failures pause sign-ins for 30 seconds, even if you change browsers or clear cookies. The server also counts failures for each browser with a recognized retry cookie. Reaching either limit starts the same pause. Everyone using that process can experience the pause.

The random, secure, HTTP-only retry cookie grants no access. The server never indexes failures by the submitted key. Successful authentication clears only the caller's live retry record and leaves the process count and other browsers' records intact. Each count expires after five idle minutes by default. The process and the browser that started a pause can count from zero at its deadline. Other browsers keep their own counts until success or idle expiry. See [sign-in retry checks](verification/workspace.md).

Viewing the form alone cannot reserve a slot indefinitely. If every slot has a recent failure, a browser without a recognized cookie gets a 429 before the server checks the key. This adds no failures. Tracked browsers can still sign in unless a pause is active. A successful sign-in or an expired count frees room. Reload the sign-in page when the wait ends.

A restart clears retry records. Processes have independent limits and the demo has none. Use [the policy settings](runtime.md#settings) to tune the limits. Apply traffic controls at the network boundary as well.

## Manage an organization

Open **Directory** to set the portal name and color, change approval rules, organize work by department or manage responders. Choose [Structure](administration.md#explore-a-reporting-line) to follow a reporting line, move a team or see the departments using a site. The account menu saves theme and density in this browser. When you save, the workspace returns to the current screen with its [selected fields](../workspace/core/navigation_context.blood). That includes the on-call preview time and asset purchase source or reference filters; it excludes CSRF tokens, action keys, review tokens, supplier details and unrelated screen fields. Unsent form details are discarded. In a target picker, changing the search resets the picker page and keeps the parent list in place. Owners use **Organizations** to select a tenant or restore access. Follow the [administration guide](administration.md) for the demo walkthrough and command contracts.

## Trace one action

**Assign to me** puts the signed-in actor on the current work item. The browser supplies the work reference and the version the operator saw. The application gets the actor from the session.

1. The request must pass the origin, session and submitted-token checks. The screen's form rules set the field count, byte limit and upload type; navigation checks access to the screen and selected company. See [workspace checks](verification/workspace.md).
2. The work form submits `UpdateWorkItem` with the session actor, selected company and submitted action key. Authority is checked before replay, then record visibility and revision. The change commits with its receipt and journal entry or rolls back. See [workspace command checks](../tests/state/workspace_commands.blood), [command retries](../tests/state/retry.blood) and the [execution path](architecture.md#from-caller-to-commit).
3. A 303 response sends the browser to a fresh read. [The queue](../domains/work/queue.blood) computes counts **after** visibility and search filters, **before** slicing the current page. Select **Mine** to see the newly assigned work.

The [screen handler](../workspace/http/screens.blood) keeps submissions, attachments and report downloads separate from rendering. Only a page read can redirect a responder to **Support access** after the server confirms that the company requires a ticket. A failed download or update keeps its error.

The [help workflow](../workspace/components/help/protocol.blood) submits questions by POST. It obtains a suggestion, then sends the chosen ID, revision digest and explicit field values for review. [Article links](../workspace/components/help/views.blood) carry the cited version. [Order review](../workspace/components/help/review.blood) sends the original strings to the catalog form. Tickets use the new-work form. The [HTTP scenarios](../tests/workspace/guided.blood) cover stale choices, draft edits and retries.

## Operating limits

Questions accept up to 1,024 UTF-8 bytes. Ordinary forms accept 128 controls. Guided and catalog forms allow the full 128-field schema, up to 128 undeclared extension fields and seven metadata fields. Service orders allow up to 128 items with 128 fields each, one marker per item and eight fields for the request. A replacement adds the updated offer version and the reason. For larger encoded forms use the [site order commands](reference/site-orders.md). Scheduling uses its own [row limits](../workspace/components/scheduling/values.blood). Use **Choose…** to leave a selection unset. **Empty string** is an explicit value when offered.

The [URL-encoded body limit](../workspace/http/forms.blood) is 256 KiB by default, 1 MiB on **Inventory** and **Assets**, and 512 KiB on **Services**. The larger envelopes allow for encoding and review fields. They do not increase the 256 KiB limits for a [purchase CSV](assets.md#purchase-format) or a [service map](service-map-import.md#prepare-the-layout).

The server renders complete pages with [native Blood components](../workspace/components/README.md). Private pages use `no-store`. Only the public stylesheet with the current content digest can be cached for a year. Outside live triage, refresh for new activity. Titles, comments and article bodies appear as text. Search uses the stored tokenized fields. Catalog controls cover the supported scalar schema types. An [order page](../workspace/components/orders/progress.blood) shows the request and pinned plan's progress. The [journal](../workspace/components/orders/journal.blood) and [decision form](../workspace/components/orders/decision.blood) use the same [commands](../workspace/orders/submit.blood) as the API. Actual fulfillment depends on the configured provider and worker. Configuration and automation commands are also accessible through the [local API](protocols.md). A synthetic page or decision never contacts a real responder or provider in demo mode.
