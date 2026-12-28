# Review a company's services

Choose **Overview** in the workspace. Requesters and client staff start here. Operators and company administrators start in the work queue. A provider owner selects a company first. See [company structure](service-platform.md#company-structure) for the relationship between a site and a department.

The overview answers three questions.

- **Which sites need attention?** Look first for unavailable or impaired services. Choose a health label to see the affected services at that site. A failed input can leave a redundant service available. Open the [service view](service-map.md) to understand the difference.
- **Who is waiting?** Open the site's case list. Provider staff see customer reports awaiting a response. Customers can follow their own reports and shared incidents. A reader with view access alone can open [notices](support.md) without seeing conversation counts.
- **What needs my decision?** Follow a link to the pending [orders](site-orders.md) or [handover](handover-workspace.md) at the site. Check the current terms and evidence there. The overview never issues an approval token.

Enter a **Site name or code** to narrow the service counts and site list. Choose a **Site activity**, such as **Unread notices**, and select **Filter**. Activity changes the rows below the counts. A site can qualify for several activities. For example, a site with a service outage but no pending reviews disappears from the review list while its unavailable service still counts above.

If no site matches your search, try another name or code. **Clear filters** returns to all active sites you can view. If the current page has emptied, **First page** keeps the selected site, search and activity. Check the displayed time and refresh before responding to changing conditions.

With no search or site selected, **No sites to show** means you have no visible active sites. The workspace checks the work queue separately and lists up to three visible open items in priority order. Follow the queue link for the full list. Owners and company administrators can choose **Add site** to [register a location](sites.md).

## What the counts mean

[GetCompanyOverview](reference/organization.md#getcompanyoverview) includes only active sites where you have `VIEW`. A company group or department link cannot grant access. Omit `site_id` to include all such sites. If none qualify, an authorized company request succeeds with an empty `sites` array, zero totals and `page.total_count` of 0. An explicit, well-formed `site_id` for a missing, suspended or inaccessible site returns 403.

`totals` covers the authorized sites matching `site_id` and `search` before focus and pagination. Each result in `sites` has its own `counts` and a `support` flag. `page.total_count` counts sites matching the focus. `as_of` is the read time in Unix seconds. Each page is a fresh read, so live changes can move a site across a page boundary. Rows with the same priority sort by name and then permanent code.

| `focus` | Counts that qualify |
| --- | --- |
| `ALL` | Every selected site, including those without an enrolled service. |
| `INTERRUPTED` | At least one `failed` or `impaired` service. |
| `WATCH` | Reduced backup capacity (`reduced`) or insufficient current evidence (`unknown`). |
| `CASES` | Visible `open_cases`. Staff can follow all reports. A customer needs support access and sees monitoring cases plus their own reports under the same actor and role. |
| `REPLIES` | `needs_reply` counts open customer reports waiting for staff or explicitly awaiting this customer's reply. Follow the reply link for the same selection in the [case inbox](support.md). |
| `NOTICES` | `unread` counts publication receipts still outstanding for the individual reader. |
| `REVIEWS` | `orders` counts pending orders for an eligible reviewer other than the buyer. `handovers` counts sign-offs with current evidence for an independent signatory. |

A visible site without deliveries still counts as a site and contributes no health reading. Each delivery contributes once to `services` and one [health category](topology.md#interpret-the-result). If the evidence cannot establish a single outcome, the delivery counts as `unknown`. A service with healthy capacity and a degraded or unconfirmed backup counts as `reduced`. Only fresh, healthy readings throughout the dependency tree count as `unaffected`.

A zero case count with `support` set to false says nothing about the presence of private cases. The report omits customer messages, equipment identifiers, prices and upstream company details.

## Verify the report

Run `blood test tests/overview tests/state/overview tests/workspace/overview.blood --engine native`. The [access model](../tests/state/overview/access.blood) covers 32 states and 320 edges. [Handover](../tests/state/overview/handover.blood) covers 16 states and 144 edges. [Filter checks](../tests/state/overview/focus.blood) cover 22 states and 264 edges. These finite scopes include recovery, role changes, loss of access, competing signatories, stale evidence and serialized reload. They do not bound query time or guarantee a consistent snapshot across separate requests.
