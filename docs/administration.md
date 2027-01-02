# Administer an organization

To register a location or limit a customer's access, see [Company sites and delegated access](sites.md).

## Try two views of one portal

Run the [workspace demo](workspace.md) and sign in as Alex Kim. Open **Directory**, then **Organization**. Keep the organization name and set a portal name, **Indigo** and `help.northstar.example`. Save and sign out. As Casey Liu, open **My requests** and check the new header and link color. Open the account menu, choose **Dark** and **Compact**, save, then reload. Use **System** and **Comfortable** to restore the defaults.

The [preference cookie](../workspace/core/preferences.blood) lasts up to one year. It stores just those two choices and applies to anyone using the same browser profile on that host, including other local ports. Signing out removes the session and leaves appearance preferences intact. Invalid values restore both defaults. See the [session limits](workspace.md#use-a-private-local-store) before using a private store.

## Choose the organization

An owner signs in to **Organizations**. On a new installation, enter the first organization's name and permanent ID. Use up to 64 lowercase letters, numbers or hyphens. Start and end with a letter or number. If the ID is taken, change it and submit again. The original company keeps its name and settings.

Creating an organization opens its work queue. Choose **Add site** to register a [location](sites.md) or **Organization settings** to name the portal. Use the organization name in the navigation to return to the list.

Search by name or ID and choose **Open queue** or **Settings** on the matching row. **Create organization** at the top takes you straight to the form on any page. Open the **Provider** menu for **Service operations**, **Company groups** or **Structure**.

A [provider operator](#assign-a-provider-operator) starts at **Assigned companies** and can open any company with an active shift. Other interactive users have one assigned organization. Trying a different slug fails without selecting a substitute.

Only owners can change the provider name or suspend and restore a tenant. Expand **Suspend**, enter the exact organization ID and confirm. The tenant stays in the list with its status and a restore control. Access to its work pages stops. **Restore access** reopens the same tenant. Ordinary local sessions still within their lifetime can use the portal after restoration. [Company sign-in grants](#review-company-sign-in) and [provider shifts](#assign-a-provider-operator) need fresh approvals. Offboarding is a separate administrative command and cannot be undone from this view.

## Explore a reporting line

As an owner, open **Organizations**, then **Structure**. Choose **Explore** on a group to see its direct child groups and companies. Choose **All levels** to include nested entries. Use **Name or code** and **Show** to search the selected scope. The totals cover all matching entries. A group's direct and descendant counts still describe its whole branch.

Open **Manage company** to change the group or **Open company structure** to enter an active company. A company administrator starts at **Directory**, then **Structure**. Both routes enforce the company's current access policy.

A department can contain teams and other departments. The company root also shows company-wide teams and sites. On a department, select its site count to see the sites it uses. On a site, choose the department count to see the departments present there. Both counts describe direct associations. Use **Open team** or **Open site** for changes.

## Group companies and assign teams

Each organization represents one company and has its own tenant. Follow the [company structure](service-platform.md#company-structure) to keep reporting, service delivery and authority separate.

1. As provider owner, open **Organizations**, then **Company groups**. Give the group a unique lowercase code and a display name. Choose a parent if this is a subgroup. A group can have several children. Moving a parent under its descendant fails.
2. Return to **Organizations**, expand **Company group** for one company, choose the group and save. Choose **Independent company** to detach it. Each group's count covers direct members. Move those members and child groups before deleting a group.
3. As a company administrator, open **Directory**, then **Departments**. Add a department with an optional parent. The type describes its purpose. A department can be present at several [sites](sites.md). The company owns every site.
4. Open **Teams**. Choose a department when creating a team or use **Reporting line** on an existing team. **Company-wide** clears the reporting link. A move preserves membership, paging routes and historical assignments. SCIM still controls a managed team's name and membership.

For a long list, choose **Find options** before editing. Search by name or code and use **More options** and **Previous options** to page through matches. Changing the search reloads the page. It leaves the current assignment selected even if it falls outside the results. Open an editor from **Structure** to exclude that unit and every descendant from its parent choices. The server checks the current reporting line again at save time.

Joining a company group, reorganizing a department or moving a team never creates a site grant. A person who needs access to two companies must have separate authorization for each.

## Configure branding and policy

The [portal settings](../workspace/administration/branding.blood) and [automation policy](../workspace/administration/policy_input.blood) each submit a distinct, validated part of the same tenant revision. If another administrator saves first, reload and check the current values. Repeating an identical successful submission reuses its original receipt if the caller still has permission.

- Leave **Portal name** blank to inherit the provider name. The optional display domain uses at least two lowercase [DNS labels](../transport/policy/profile.blood) and cannot be a numeric address. It appears as text and does not configure a hostname, a link or a certificate.
- Choose **Teal**, **Indigo**, **Plum** or **Forest**. The [stylesheet](../workspace/components/styles/tokens.blood) defines the palette. [Branding validation](../domains/directory_branding.blood) rejects additional properties such as styles and image URLs.
- Set autonomy, approval, access and spending rules under **Directory**, then **Automation policy**. Choose an [incident recovery](recovery.md) mode. Disabled blocks recovery plans, supervised requires human review and automatic applies the tenant's approval rules and spending limits. Time values are seconds. Use the exact [tool identifiers](../domains/actions_tools.blood) and one protected resource URI per line. Read the [action policy](actions.md) before changing automatic dispatch or temporary access. Requiring just-in-time access means owners and operators need a current grant for tenant work.

## Local model policy

Open **Directory**, then **Local model** as a company administrator. Assistance starts disabled and never contacts an external provider, remote peer or fallback model. Choose an approved local model and version, permitted evidence types and a lifetime question ceiling, then **Preview settings** to see the engine, evidence scope and remaining units before confirming activation. The workspace binds the preview to the signed-in administrator and current policy revision; changing the settings or a stale preview fails without changing the policy.

When the policy is available, **Ask a knowledge question** returns a cited answer from the caller's current company and audience and records one unit. The question, answer and citation text are not stored. An exhausted ceiling, missing model or disabled policy shows an unavailable result without charging. **Disable local model policy** stops new questions while retaining the selected settings and recorded usage. See [local model policy](model-policy.md).

## Review company sign-in

For a company-bound test responder, open **Directory**, then **Company sign-in** on the [offline fixture](company-sign-in.md). Bind the issuer and subject to one operator, choose the MFA requirement and set the review interval. Record a reason to retain or revoke access. A review that reaches its deadline pauses access. This is distinct from provisioning a user or assigning a shared provider shift.

## Assign a provider operator

Use a company-bound `operator` for a responder working for one company. For a shared service desk, give each person a [separate credential](runtime.md#bind-an-identity) with role `provider_operator`, tenant `_provider` and a stable, unique actor ID. The credential alone grants no customer access. Reserve the wildcard for the provider owner. Never share a credential across responders.

Open **Directory**, then **Operator assignments** as the owner or a company administrator. Search for an operator and filter by status to find a shift. Open it to compare the period, proposer, reasons and recorded decision.

1. The owner selects **Send for company review**. This calls [ProposeOperatorAssignment](reference/organization.md#proposeoperatorassignment) for one company. Enter the operator's exact actor ID, start, end and reason. The interval includes the start and excludes the end.
2. A company administrator opens the proposal, verifies the identity and duty period and selects **Record decision** to approve or reject those terms. The workspace binds the returned token to the reviewer's session. The administrator must be independent of both the requester and the operator.
3. During the shift, the operator opens **Assigned companies** or calls `ListAuthorizedTenants` to find companies and shift times. Choose [Service operations](provider-operations.md) to rank urgent work across current assignments. Select a queue or overview to work in one company. Use the company name in the sidebar to return to the list. Pass one explicit `tenant_id` per company command. Each approval covers operations and support across that company's sites. It does not grant administration, raw ingestion, billing, provider ownership or access to another group member.
4. If policy requires temporary access, choose **Check ticket access** and follow the [ticket access workflow](actions.md#temporary-support-access). The lease and any pending review end no later than the shift. Even adjacent shifts need separate requests. A retry key from the previous assignment cannot replay a reply or perform the same write again.
5. Either the owner or the company administrator can expand **End assignment** to [revoke an assignment](reference/organization.md#revokeoperatorassignment). A suspension invalidates existing proposals and approvals. Reactivation requires a new proposal and company approval.

The directory stores a schedule for each assigned actor and company. Only the company stores the decision and reasons. An operation needs both records to agree at the same revision. A command that already acquired a snapshot can finish against it. Subsequent commands check the latest committed state.

## Organize responders and work

- **Teams** lists local teams and SCIM groups. Open a team to view a page of up to 25 responders sorted by pseudonymous ID. Local administrators can add, promote, demote and remove members. Team membership alone grants no login or role. A disabled, withdrawn or erased profile cannot be added or promoted. Remove obsolete assignments from local teams. Change managed groups through their source directory.
- **Departments** organize work under company units. Expand a department to rename it or change its type while keeping its ID. Creating a duplicate slug never replaces the existing unit.
- For deletion, provide the current slug as confirmation and the current revision: only team deletion requires the revision, while confirmation is optional on both and department deletion also treats the revision as optional. Work references prevent deletion. A department must also have no child departments, assigned teams or site associations. Check attached schedules and escalation policies before deleting a team.

## Command contract

The [organization command reference](reference/organization.md) covers command inputs, results, access and retries. These details are specific to administration:

- **Caller settings.** Only the owner or an active tenant administrator sees privileged tenant settings; other callers get identity, status, version, timestamps and public branding from [GetTenant](reference/organization.md#gettenant) and [ListAuthorizedTenants](reference/organization.md#listauthorizedtenants).
- **Tenant branding.** [UpdateTenant](reference/organization.md#updatetenant) accepts `brand_name`, `accent` and `custom_domain` in `white_label_config`; use a lowercase accent. A suspended tenant administrator cannot submit or replay a change.
- **Team roster.** Administrators may include `member_page` with `page_size` and `offset` on [ListTeams](reference/organization.md#listteams) to receive `roster.members` and `roster.page` instead of raw membership and paging configuration.
- **Team and department edits.** [UpsertTeam](reference/organization.md#upsertteam) still requires `team_id` and `expected_version` for a rename, and each accepted [SetTeamMember](reference/organization.md#setteammember) change advances the team version. For [department edits](commands.md#rename-a-tenant-department), use the stable ID and current revision.

Run `blood test tests/administration tests/state/administration --engine native` for the [HTTP paths](../tests/administration) and [bounded models](../tests/state/administration). The models exercise the production decisions. They cannot prove a browser's color rendering, directory availability, real-time freshness or arbitrary concurrent edits.

## Query the structure

[Provider owners](reference/organization.md#listproviderstructure) can read the group and company tree. [Company administrators](reference/organization.md#listcompanystructure) can read their own departments, teams and sites. When a provider owner opens one company's structure, the company access policy still applies. Neither view includes people, addresses, logins or grant details.

Choose the relationship before counting results.

| Question | `view` | `anchor_id` |
| --- | --- | --- |
| What reports here directly? | `CHILDREN` (default) | Group or department. Omit to list roots. |
| What falls under this unit, at any depth? | `DESCENDANTS` | Group or department. Omit to include every entry. |
| Which departments use this site? | `DEPARTMENTS_AT_SITE` | Site |
| Where does this department work? | `SITES_FOR_DEPARTMENT` | Department |

A reporting query excludes the anchor itself. Optionally supply `kind` and `exclude_branch_id`. Excluding a parent drops its entire subtree, useful when choosing a new parent. A company-wide team and every site appear at the company root. A department's presence at a site adds no reporting line. The two presence queries show only direct associations and take neither filter.

For example, find every team with "support" in its name or code under a division. Replace the sample ID with the department's `id`.

```json
{"view":"DESCENDANTS","anchor_id":"division-id","kind":"TEAM","search":"support","page":{"page_size":25}}
```

Both commands match `search` anywhere in a name or code, ignoring case. They order entries by kind, lowercased name, code and ID. `summary` counts each matching kind before [paging](commands.md). Each item in `entries` has an ID, kind, name, code and a `parent` label when applicable. `children` and `descendants` count all reporting relationships below that entry, including those outside the current filter. `presence_count` counts direct site associations. A supplied `anchor` has the same fields as an entry. Each request reads a fresh snapshot. Start over if the directory changes between pages.
