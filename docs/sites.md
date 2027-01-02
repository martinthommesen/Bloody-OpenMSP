# Company sites and delegated access

A company owns a warehouse. Finance and operations both work there. When finance moves to a different building, the warehouse keeps its identity, service history and access grants. Each company owns its own site record even if two companies occupy the same building. Use one tenant per company. See the [organization design](service-platform.md#company-structure).

For [commercial orders](site-orders.md), grant the buyer `VIEW` and `ORDER`. A different actor with `VIEW`, `APPROVE` and `SUBSCRIPTIONS` must inspect and decide the exact terms at that site.

## In the workspace

For a new company, [start with a handover template](first-site.md). For an existing location, choose **Setup** on that site instead of registering it again.

1. Open **Sites**. Search by name, code or address. The count and pages cover only sites you can view.
2. As an owner or administrator, choose **Add site**. Check the company name. Choose a permanent site code such as `north-dock`. Use up to 64 lowercase letters, digits or interior hyphens. Enter a time zone such as `Europe/Oslo` or `UTC`. If **Check the time zone** appears, correct the highlighted field and choose **Create site** again. Editing a site in **Settings** keeps the submitted name, address, department choices and time zone when the time zone is invalid or unavailable; correct the highlighted field and choose **Save site** again.

   Associate departments if useful. Change those links later in **Settings**. For a long list, search by name or code with **Find options** before editing. Existing departments stay visible and checked outside the results. The edit form accepts up to 256 checked departments together with its search and identity fields. Save each set of additions before changing the search. Use [Structure](administration.md#explore-a-reporting-line) to see every site a department uses.
3. Open the site and select **Access**. Use **Grant site access** for a customer account. Choose an account ID and role, permissions and a UTC interval. To let the recipient grant a subset to someone else, include **Delegate site access**. The recipient expands **Delegate from this grant** under their own grant. Use the separate **Designate an onboarding lead** form to appoint the operator who reviews the [installation](readiness.md).
4. For company-wide access use **Sites**, then **Company access**. Type the exact company ID to confirm. Review the scope on the grant before revoking it. Revoking a company-wide grant affects every site, even when you reach the control through one site.

Open **View assets**, then **Site spaces** to [locate installed units](spaces.md) within the site. Only provider staff and company administrators can see spaces.

**Overview** shows equipment health from the [site's monitors](monitoring.md). An empty site has no readings to report. Suspended sites pause collection. A failed monitor can have a working backup path.

## Register a site

Use an owner or company administrator. Send [RegisterSite](reference/organization.md#registersite) with a unique lowercase site code, a display name and a fresh idempotency key. A code permits letters, digits and interior hyphens, up to 64 bytes. A department is optional. Choose an IANA time zone installed on the host or omit it for UTC.

```json
{
  "tenant_id": "acme",
  "code": "north-dock",
  "name": "North dock",
  "iana_timezone": "Europe/Oslo",
  "address": "Warehouse 2",
  "idempotency_key": "north-dock-registration"
}
```

For each new [UpdateSite](reference/organization.md#updatesite) request, send `site.id` as `site_id`, the current `site.version` as `expected_version` and a fresh `idempotency_key`. To [retry the same update](commands.md#retry-a-command), reuse the original key and request body. Replace all associations with `department_ids` containing up to 256 distinct department IDs. Use an empty array to clear the associations. A department cannot be removed until all site links are gone. Site codes and owners are fixed. Suspend a site with `status` set to `SUSPENDED` and a short `reason`. Restore it with `ACTIVE` and another reason.

## Give a customer access

Select a specific principal by its exact actor and role in the [access key map](runtime.md). For customer access, the subject must have the requester or client role. Issuing a grant does not create an account. Keep these identities stable and revoke grants before retiring an account. Never reassign an actor ID to a different person.

Send [GrantSiteAccess](reference/organization.md#grantsiteaccess) with the returned site ID and a future end time. Use RFC 3339 whole seconds. Access begins at the start instant and ends just before the end instant.

```json
{
  "tenant_id": "acme",
  "site_id": "replace-with-the-returned-id",
  "subject": "shift-manager",
  "subject_role": "requester",
  "rights": ["VIEW", "SUPPORT", "ADMINISTER"],
  "starts_at": "2030-01-01T00:00:00Z",
  "ends_at": "2030-04-01T00:00:00Z",
  "idempotency_key": "north-dock-first-quarter"
}
```

Every grant includes `VIEW`. The other rights designate separate activities. Choose `SUPPORT`, `ORDER`, `APPROVE`, `SIGN_OFF`, `SUBSCRIPTIONS` and `BILLING` individually as needed. A right applies only to operations that check it. It cannot change the principal's role or override an approval, a separate audience rule or a contract.

- An owner or company administrator can grant `ADMINISTER` and can explicitly choose `company_wide: true` instead of `site_id`. This covers **all current and future sites** in that company.
- A delegate names a single site and a live `parent_grant_id` that includes `ADMINISTER` and every requested right. The new interval must fit within that grant. The delegate cannot grant administration, pass authority back to the issuer or issue a grant to themselves.
- The recipient sees active grants through `ListSiteAccess`. A delegate sees grants they still manage. A company administrator can inspect revoked grants and reasons. `RevokeSiteAccess` takes the grant ID, expected version, reason and a fresh idempotency key. Revoking the parent immediately disables each dependent grant, including on retries.

Use `SIGN_OFF` to [accept or withdraw a handover](readiness.md). Use `APPROVE` for operational approvals. Neither right confers the other.

## Designate an onboarding lead

As provider owner or company administrator, open the site's **Access** tab. Under **Designate an onboarding lead**, enter another operator's exact account ID, role and UTC interval. Choose **Designate lead**. Only one lead can hold the site at a time. Revoke an overlapping appointment or start the next one when it ends.

For [GrantSiteAccess](reference/organization.md#grantsiteaccess), use the same interval fields as above with `site_id`, `subject_role` set to `operator` or `provider_operator` and exactly `["VIEW", "ONBOARDING_LEAD"]`. A provider operator also needs a current [company assignment](administration.md#assign-a-provider-operator). The designation is site-specific and cannot be delegated. Ownership, team leadership and customer permissions alone never authorize [lead approval](readiness.md#obtain-lead-approval).

## Check effective access

Use `ListSites` to see authorized sites and `GetSite` to check one. Both return effective `rights`. Access is checked before paging. A customer cannot filter by department or see internal department links. Staff can still inspect a suspended site. Suspension hides it from customers until restoration, when any unexpired, unrevoked grants take effect again. Revoke a grant if it must stay withdrawn.

The [authority model](../tests/state/site_access.blood) checks direct, company-wide and delegated grants against suspension, expiry, revocation, role and tenant. The [presence model](../tests/state/site_departments.blood) checks department changes independently. See [working scenarios](../tests/sites/) for retry and revision behavior.
