# Follow a service interruption from report to review

A branch still cannot take payments after its carrier reports a repair. Keep the company, site and service reference together. Compare the times of the carrier's repair, the monitor's recovery and the customer's first successful payment.

## Find the right company and responder

- **Provider owner.** [Service operations](../provider-operations.md) ranks urgency within each page of up to eight active companies. Check **Reports unavailable** and **Outside this page**. Follow **Next companies** even if every visible service looks healthy.
- **Company administrator.** Check shift times before approving the owner's [operator assignment](../administration.md#assign-a-provider-operator). Company groups grant no access. Review [site permissions](../sites.md) and [directory provisioning](../protocols.md#provision-people-and-groups) when people change roles.
- **Provider operator.** Open **Assigned companies** and select the company. Use **Check ticket access** if prompted. [End temporary access](../actions.md#temporary-support-access) when finished.

In an [incident queue rehearsal](../incident-queue.md), administrators can match held rows by `source_id` when present. The preview imports nothing.

## Choose how to report the problem

| Customer's goal | Where to start | What to check |
| --- | --- | --- |
| Discuss a site interruption privately | Open [Cases and notices](../support.md). Select the site and **Report a problem**. Choose the delivery and duty as prompted. | Requesters and clients need site view and support rights. Use **Check available support** when offered. If unavailable, contact the provider. After a lost response, check the inbox before trying again. |
| Report a general incident | As a requester, open **New request**. Pick an [affected portal service](../reference/context.md#listportalservices) or leave it blank. | Browse 25 services at a time before typing. Compare IDs if names match. Changing pages clears the form. If the service disappears, review the returned draft and choose again or submit without it. |
| Ask for help or order a service | Open [Get help](../workspace.md#ask-for-help-before-submitting). Read the suggested article or review an offer in the [service catalog](../catalog.md). | Check the revision and choices before submitting. Track [fulfillment](../orders.md) in **My requests**. A [site purchase](../site-orders.md) has its own terms and approval. |

Only authorized provider staff and the original reporter can read a private case conversation. The reporter needs the same role and current access.

## Restore service and answer the reporter

1. **Technician.** Check the [delivery map](../service-map.md) and [monitor readings](../monitoring.md). One failed link can leave a branch on backup. Acknowledging an alert records a responder. Verify recovery with [fresh evidence](../impacts.md#prove-recovery) from every required input. Check whether the [monitoring case](../assurance.md#follow-the-case-and-recovery) still needs staff action.
2. **Investigator.** Check the [Related reading](../analysis.md) revision. If the library is too large to rank, [browse by type](../knowledge.md#try-a-search). Record a [suspected cause](../work.md#trace-a-suspected-cause) as a hypothesis. A [supplier change](../managed-changes.md) needs separate approval. Review the target and window. Stop retries and seek independent reconciliation if the outcome is uncertain.
3. **Provider staff.** Filter by **Needs a reply**. Open the private case and read the newest message before using **Send reply**. Earlier pages are read-only. Choose **Latest messages** to return, or **First page** on an empty later page. **Resolve case** separates the customer answer from internal evidence. If the ticket or conversation changes, refresh and review it before resubmitting.
4. **Customer.** Verify that payments work. Recovery of the monitored incident leaves your private report open. If the problem persists, choose **Open a follow-up** on a resolved private case or **Report a related problem** on a monitored incident.

Staff reopening an [ordinary incident](../workspace.md#work-an-incident-from-both-sides) should check who can read the reason. If it was blank, choose **Review draft**, add the explanation and reconfirm any new assignee outside the suggestions.

## Check the promise and the evidence

| Decision | Accountable check |
| --- | --- |
| What did the customer receive? | Operations traces the [installed unit](../assets.md) and checks a [replacement](../replacements.md) against the observed serials. After lead approval and customer [sign-off](../readiness.md), the customer separately accepts the [delivery assignment](../service-activation.md). |
| Was the promise met? | Compare [customer and supplier deadlines](../work-deadlines.md) separately. For a [period review](../service-decisions.md), match the activation ID to the purchased line. Challenge missing observations before agreeing to a remedy. |
| Can finance close the period? | The owner compares [site statements](../monthly-close.md) with the ledger. Leave a partial or unknown [transfer](../finance.md#compare-and-transfer) pending. Acceptance confirms import. Check payment with the receiving system. |
| Can work resume after a restore? | The auditor checks the [journal](../evidence.md). The database owner [verifies the local copy](../store-recovery.md). Keep [workers](../worker.md) paused while the responsible teams reconcile later writes, supplier actions, event deliveries and bills. |

In **Integrations**, a company administrator can select `TroubleTicketCreateEvent` for [ticket openings](../integrations.md#subscribe-to-events). Each active unfiltered ticket subscription queues two deliveries per new ordinary ticket. The local update includes the title. The creation notice omits it. [Deduplicate retries by delivery ID](service-apis.md#check-what-a-ticket-receiver-will-see). The company ticket feed excludes work linked to site orders or service cases. A queued event gives no evidence of receipt or repair.

## Review the handoffs

Use these questions with PeopleCert's public ITIL 4 practice descriptions.

- [Incident management and the service desk](https://www.peoplecert.org/en/browse-certifications/it-governance-and-service-management/itil-1/itil4-practices-monitor-support-and-fulfil-batch-1-3682/) — When did staff first answer the reporter? When could the branch take payments again?
- [Change and configuration](https://www.peoplecert.org/browse-certifications/it-governance-and-service-management/ITIL-1/itil-4-specialist-plan-implement-and-control-3804) — Did the approved change reach the intended target? Which revision is running now?
- [Service levels and continual improvement](https://www.peoplecert.org/browse-certifications/it-governance-and-service-management/ITIL-1/itil-4-specialist-collaborate-assure-and-improve-3875) — Which commitments did we meet or miss? Who will make the correction and check whether the interruption recurs?

Record customer confirmation separately. Silence leaves the outcome unknown. The [acceptance scenarios](../service-platform.md#acceptance-journeys) use synthetic data. The [software checks](../verification.md) cover individual decisions. Neither establishes customer satisfaction, capacity under your workload or supplier performance. This mapping makes no certification claim.
