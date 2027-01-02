# Triage work across companies

As a provider owner, open **Organizations**, then **Service operations**. As a [provider operator](administration.md#assign-a-provider-operator), open **Assigned companies**, then **Service operations** under **Shift**. Start with failed services and overdue deadlines. Open the company's overview or work queue to investigate. Operators see counts for deadlines, unconfirmed actions and orders, but need an owner to review those details.

## Find a company

Search by name or ID. Owners can select a company group to see its direct members or **Independent companies** for companies with no group. For a long list, enter part of the group name or code and choose **Find options** before setting the filters. An existing selection outside this search stays selected. Each group in [Structure](administration.md#explore-a-reporting-line) also links to its direct members in operations. A group grants no access. Operators see only active assignments, without group controls.

The workspace filters active companies, ranks the entire matching selection and then shows eight rows at a time. Ties use ascending company ID. With eight healthy companies and a failure in the ninth, the ninth appears first and the last healthy company moves to page two. The same order applies inside a group.

The first matching condition sets a company's position:

1. Failed service.
2. Breached deadline, unconfirmed action or unresolved order review.
3. Impaired service, unclaimed investigation or response needing attention.
4. Deadline needing attention or unacknowledged alert.
5. Unknown health, reduced backup, missing monitor data or blocked handover.
6. Reply, order approval or handover sign-off needed.
7. Report unavailable.
8. No urgent condition reported.

**Previous** and **Next** repeat the reads. The links carry a digest of the caller, filters, IDs in rank order, priorities and freshness, not a saved list of company details. If that selection changes or a page link is invalid, the workspace shows the first page of the current results with a notice. Start again there rather than appending it to the previous list.

## Check coverage

The counts above the filters cover **all matches**, including rows outside the visible page. They add up to the number of matching companies:

- **Checked.** A fresh report, even if the underlying monitor evidence is missing or stale.
- **Stale.** A report observed more than 300 seconds before the final directory check. Its counts still determine urgency. Refresh before acting.
- **Unavailable.** No report, for example because temporary ticket access is required. The row has no service counts. Check access rather than assuming the company is healthy.
- **Still unchecked.** More than 64 companies matched. The workspace reads no company reports and shows no ranking or pager. Narrow the selection by name or ID, or by group as an owner.

**Outside this page** is a separate count of matching companies not shown here. With nine fresh reports, both pages say nine checked. The first leaves one outside the page and the second leaves eight.

Each report shows its own observation time in UTC. These reads are not one simultaneous snapshot. The workspace rechecks the directory after collecting reports. If the matching entries change during the read, it withholds the list and asks you to refresh. Every refresh and company link checks current access. A suspended company or expired or revoked assignment drops out of the selection. The workspace retains no report cache and sends `Cache-Control: no-store`. Refresh an already open page to see changes.

## Interpret the counts

| Column | What to check |
| --- | --- |
| Service health | Live [delivery assessments](overview.md) at active sites. A failed component can leave a redundant service running. Missing evidence leaves health unknown. Open cases and replies follow the same site and support rights as the overview. |
| Response | Recorded impacts, unclaimed investigations and checks on automatic response. Alert counts can outlast the observation or the site's active status. Missing data counts enabled monitors with at least one absent or stale signal, once per monitor at an active site. Open [orders to check](orders.md#find-orders-that-need-a-check) for elapsed dispatches and orders awaiting independent verification. Reconcile any unconfirmed supplier or automation outcome before retrying. |
| Customer and supplier deadlines | Separate [contractual targets](work-deadlines.md). A single incident can contribute several clocks. Choose **Due within** from one second to seven days. One hour is the default. An outstanding target can be paused or already overdue. |
| Support readiness | Active sites that still meet the [sign-off conditions](readiness.md). A blocked site can have a historical approval. Open the handover to inspect the current evidence. |

The page performs reads only. It does not acknowledge alerts, assess new incidents, dispatch changes or advance a service clock in storage.

## Automate the same reads

1. Call [ListAuthorizedTenants](reference/organization.md#listauthorizedtenants) with `active_only: true`, `page.page_size: 64`, optional `search` and, for owners only, optional `company_group_id`. Narrow the filters if `page.total_count` exceeds 64.
2. For each match, call [GetCompanyOperationsSummary](reference/organization.md#getcompanyoperationssummary) with one `tenant_id` and optional `window_seconds`. Keep each `operations.as_of` time. Treat 403, 404 and 409 as unavailable. A busy store or an inconsistent selection stops the page.
3. Repeat the directory read. Discard the results if the entries or total changed. Compare each observation with the final directory's `as_of` before ranking. The report budget limits company reads, not the number of records in the directory or any one company.
4. Owners can compare `operations.customer` and `operations.supplier` with [ListAgreementDeadlines](reference/agreements.md#listagreementdeadlines) using the same window. A later call can include newer observations and decisions.

Use [company metrics](operations-metrics.md) to collect the totals from one company over time. The owner-only [GetCompanyOperations](reference/organization.md#getcompanyoperations) includes `operations.backlog` for recorded page and delivery states. Compare `journal_sequence` and `sealed_through` when scheduling a journal seal.

## Verify

Run `blood test tests/provider tests/state/provider tests/operator_assignments tests/state/operator_assignments tests/workspace/operator_assignments --engine native`. The [nine-company scenario](../tests/provider/ranking.blood) checks the tie across pages, direct group filter, assigned and unassigned sessions, exact shift end, saved links and unchanged partitions. See the [finite models and their limits](verification/organization.md#delegate-support).
