# Triage work across companies

Open **Organizations → Service operations** as a provider owner. Start with failed services and overdue deadlines. Open the company’s work queue to assign a responder, or use the links next to a count to review its evidence.

## Find a company

Search by name or ID. Select a company group to see its direct members. Select **Independent companies** for companies with no group. A group grants no access. For a long list, enter part of the group name or code and choose **Find options** before setting the filters. An existing selection outside this search stays selected. Each group in [Structure](administration.md#explore-a-reporting-line) also links to its direct members in operations.

The directory selects active companies, applies filters, orders by company ID and returns up to eight at a time. Within that page, companies with service failures come first, followed by breached commitments, unconfirmed actions or unresolved orders.

Read the coverage above the filters before triaging the list. **Checked** counts reports available on this page, including reports with unknown service health. **Reports unavailable** counts companies shown without a report. **Outside this page** counts matching companies on both earlier and later pages. With nine matches and one unavailable report on the first page, seven reports are checked and one company is outside the page. The last page shows one company and leaves eight outside. Use **Previous**, **Next** or a narrower filter to check for other urgent work.

Every company has its own observation time and authorization check. A name can remain visible in the directory while a suspension or missing temporary elevation prevents a read. An unavailable row has no operational counts. Refresh after an access change or when a deadline is near.

## Interpret the counts

| Column | What to check |
| --- | --- |
| Service health | Live [delivery assessments](overview.md) at active sites. A failed component can leave a redundant service running. Missing evidence leaves health unknown. Open cases and replies follow the same site and support rights as the overview. |
| Response | Recorded impacts, unclaimed investigations and checks on automatic response. Alert counts can outlast the observation or the site’s active status. Missing data counts enabled monitors with at least one absent or stale signal, once per monitor at an active site. Open [orders to check](orders.md#find-orders-that-need-a-check) for elapsed dispatches and orders awaiting independent verification. Reconcile any unconfirmed supplier or automation outcome before retrying. |
| Customer and supplier deadlines | Separate [contractual targets](work-deadlines.md). A single incident can contribute several clocks. Choose **Due within** from one second to seven days. One hour is the default. An outstanding target can be paused or already overdue. |
| Support readiness | Active sites that still meet the [sign-off conditions](readiness.md). A blocked site can have a historical approval. Open the handover to inspect the current evidence. |

The page performs reads only. It does not acknowledge alerts, assess new incidents, dispatch changes or advance a service clock in storage.

## Automate the same reads

1. Call [ListAuthorizedTenants](reference/organization.md#listauthorizedtenants) with `active_only: true`, optional `search` and optional `company_group_id`. Follow the directory’s page token.
2. For each company, call [GetCompanyOperations](reference/organization.md#getcompanyoperations) with a single `tenant_id` and optional `window_seconds`. Keep each `operations.as_of` time with its results. Handle denied or unavailable reads separately from zero counts.
3. Compare `operations.customer` and `operations.supplier` with [ListAgreementDeadlines](reference/agreements.md#listagreementdeadlines) using the same window. A later call can include newer observations and decisions.

Use [company metrics](operations-metrics.md) to collect the totals from one company over time. Its `operations.backlog` counts reflect recorded page and delivery states. Compare `journal_sequence` and `sealed_through` when scheduling a journal seal.

## Verify

Run `blood test tests/provider tests/state/provider --engine native`. The tests cover group membership, direct searches, paging, authorization, suspension, elevation, evidence ageing, deadline agreement and the browser route. They use synthetic companies and simulated or temporary storage.
