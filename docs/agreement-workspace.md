# Look up support and manage agreements

Open **Support coverage** from the workspace. Provider owners open **Agreements** and select **Coverage**. An active company, a live session and current **View** access to the site are required. If the company requires temporary provider access, obtain it first.

## Prioritize deadlines

Provider owners can open **Agreements** and then **Deadlines** to see outstanding commitments across incidents in one company. Start with **Needs attention**. The queue includes overdue targets, approaching deadlines, warnings at 75% or 90% of active time and running clocks without a calculable deadline. A missing projection can mean the calendar has no more scheduled hours.

- Set **Due within** to the period you want to cover, from one second to seven days. **Due soon** includes a target exactly at the end of that period. A target reached now is overdue.
- Search by party, incident key, title or site. Filter by promise and target. Totals follow those filters and include every status and page. They count clocks. An incident can have several.
- Open the incident link to inspect the signed terms, report supplier progress or check the history. Restoring customer service does not finish a supplier repair. Read [how the clocks advance](work-deadlines.md).
- Choose **Completed late** to review missed commitments separately from active work. Reopen the first page after a change. Times and ranking are recalculated on each request.

The [command](reference/agreements.md#listagreementdeadlines) reads the same calendars as the scheduler. Opening the queue cannot send a warning, complete work or acknowledge an alert.

## Check a duty

1. Find the site by name, code or address.
2. Start with **Site-wide coverage** or choose a delivered service, then **Check coverage**. A service may have its own duties, exclusions or timing rules.
3. Select a listed duty to see the current first response and resolution targets. Each target shows its time basis and which work states pause it. A supported duty can have no time target.

Only confirmed support appears. A missing label could mean the terms are incomplete, disputed, excluded, lapsed or have changed since the link was shared. Ask the provider to verify the agreement when unsure. A time target describes an obligation. It is not the due date of a specific case.

A provider can share a link to a site's coverage within the authorized workspace. For example, use `/app/agreements?tenant=acme&site=<site-id>`. Selecting a service adds `service`, and selecting a duty adds `duty`. Every visit checks access and current terms again. Avoid sensitive text in a duty label. Its name appears in customer links.

For a specific incident use [Agreement deadlines](work-deadlines.md#review-an-incident-in-the-workspace) on the work item. The target attached to a case can differ from a later agreement revision.

## Prepare a provider agreement

Only a provider owner manages the portfolio. Tenant administrators, company operators, customers and suppliers cannot publish terms from those roles. The sample demo identities are an administrator and a requester. Use the [private setup](workspace.md) and synthetic provider credentials to try this workflow.

1. Open **Parties**. Register the provider with its business name, a stable lowercase code and the **Provider** role. Register the supplier separately if it will owe a commitment to the provider. A party identifies responsibility and grants no login or site rights.
2. Open **New agreement**. Enter a code, a name and a brief, non-sensitive reason such as a contract reference. Leave the start blank for publication time. Schedule future changes using UTC. The end is exclusive. Leave it blank for no scheduled end.
3. Add a clause for each distinct duty or party. Select the named scope, promise, responsible party and responsibility. Check exclusions explicitly. For example, choose a cold room site, a provider and the duty `restore`. Set support to **Allow**. Set each automatic permission independently. An unspecified permission cannot grant an action.
4. Enter a response or resolution target in your preferred unit. Zero omits that target. Clear its pauses and calendar when removing one. If you select a business calendar, review its exact version, zone, weekly hours and holiday dates. Manage calendars in **On call**.
5. For a supplier repair obligation, add a separate clause. Choose the supplier party and **Supplier** promise. Leave all three customer permissions unspecified. You can assign a different time target or calendar to this duty.
6. Choose **Review agreement**. Check all included clauses, parties, exclusions and permissions. Return to editing if needed. Confirm and publish only when the complete proposal matches the approved instrument.

Review is read-only. The server signs the exact proposal for this login, company and submission key. Publication rechecks current authority, the expected revision, references and calendar versions. An identical successful retry returns its original result. If a version changed, reopen the latest record and review the change again. A review cannot reserve a code or schedule.

## Trace changes and withdrawals

Use **Agreements** to filter by site. The provider list includes company-wide scopes and latest publications that reference the site or its services, resources or equipment. Scheduled, expired and withdrawn records remain visible for review. A site match does not prove eligibility.

Open a record to see publication reasons, actors, effective dates and the exact business schedules used by that revision. Select an earlier revision to inspect its original terms. For a correction choose **Revise agreement** on the latest record. Replacing an agreement publishes the complete new set of clauses. Confirm every retained duty. When a calendar has changed or been deleted, select its current version or a replacement explicitly.

To end all present and scheduled terms, use **Withdraw agreement** on the latest revision. Supply a reason and confirm. The signed form binds your decision to the displayed revision. Withdrawal is final. Earlier publications stay available in the record. The [agreement guide](agreements.md) explains historical decisions and customer and supplier clocks.

## Limits and verification

The browser accepts forms up to 256 KiB, including the encoded review data. The editor also limits a form to 16,384 posted fields and 131,072 directory options. This prevents a long exclusion list from multiplying a large portfolio into an unbounded page. For very large portfolios and agreements, use the [command reference](reference/agreements.md) and its paged lists. The workspace keeps an unsaved draft in the form. Navigating away or changing preferences can discard it. Keep approved instruments in the authorized records system.

The [workspace tests](../tests/workspace/agreements/) use disposable databases, synthetic users and the real HTTP router. The [state models](../tests/state/workspace_agreements/) exercise role boundaries, form validation and signed review. Their finite cases cover the declared inputs. They cannot establish that a real provider obtained a customer's approval.
