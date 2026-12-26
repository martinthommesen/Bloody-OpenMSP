# Administer an organization

To register a location or limit a customer's access, see [Company sites and delegated access](sites.md).

## Try two views of one portal

Run the [workspace demo](workspace.md) and sign in as Alex Kim. Open **Directory → Organization**, keep the organization name and set a portal name, **Indigo** and `help.northstar.example`. Save and sign out. As Casey Liu, open **My requests** and check the new header and link color. Open the account menu, choose **Dark** and **Compact**, save, then reload. Use **System** and **Comfortable** to restore the defaults.

The [preference cookie](../workspace/preferences.blood) lasts up to one year. It stores just those two choices and applies to anyone using the same browser profile on that host, including other local ports. Signing out removes the session and leaves appearance preferences intact. Invalid values restore both defaults. See the [session limits](workspace.md#use-a-private-local-store) before using a private store.

## Choose the organization

An owner signs in to **Organizations**. Open a queue, select **Settings** for an active tenant or create an organization with a unique, permanent slug. The organization name above the navigation returns owners to the list. Other interactive users have one assigned organization. Trying a different slug fails without selecting a substitute.

Only owners can change the provider name or suspend and restore a tenant. Expand **Suspend**, enter the exact organization ID and confirm. The tenant stays in the list with its status and a restore control. Access to its work pages stops. **Restore access** reopens the same tenant. Suspension does not sign members out. A session still within its lifetime can use the portal after restoration. Offboarding is a separate administrative command and cannot be undone from this view.

## Group companies and assign teams

Each organization represents one company and has its own tenant. Follow the [company structure](service-platform.md#company-structure) to keep reporting, service delivery and authority separate.

1. As provider owner, open **Organizations → Company groups**. Give the group a unique lowercase code and a display name. Choose a parent if this is a subgroup. A group can have several children. Moving a parent under its descendant fails.
2. Return to **Organizations**, expand **Company group** for one company, choose the group and save. Choose **Independent company** to detach it. Each group's count covers direct members. Move those members and child groups before deleting a group.
3. As a company administrator, open **Directory → Departments**. Add a department with an optional parent. The type describes its purpose. A department can be present at several [sites](sites.md). The company owns every site.
4. Open **Teams**. Choose a department when creating a team or use **Reporting line** on an existing team. **Company-wide** clears the reporting link. A move preserves membership, paging routes and historical assignments. SCIM still controls a managed team's name and membership.

A selector with more than 80 options asks for an exact ID. Copy the ID from the department or group editor. Joining a company group, reorganizing a department or moving a team never creates a site grant. A person who needs access to two companies must have separate authorization for each.

## Configure branding and policy

The [portal settings](../workspace/administration/branding.blood) and [automation policy](../workspace/administration/policy.blood) each submit a distinct, validated part of the same tenant revision. If another administrator saves first, reload and check the current values. Repeating an identical successful submission reuses its original receipt if the caller still has permission.

- Leave **Portal name** blank to inherit the provider name. The optional display domain uses at least two lowercase [DNS labels](../transport/profile.blood) and cannot be a numeric address. It appears as text and does not configure a hostname, a link or a certificate.
- Choose **Teal**, **Indigo**, **Plum** or **Forest**. The [stylesheet](../workspace/palette.blood) defines the palette. [Branding validation](../domains/directory/branding.blood) rejects additional properties such as styles and image URLs.
- Set autonomy, approval, access and spending rules under **Directory → Automation policy**. Choose an [incident recovery](recovery.md) mode. Disabled blocks recovery plans, supervised requires human review and automatic applies the tenant’s approval rules and spending limits. Time values are seconds. Use the exact [tool identifiers](../domains/actions/tools.blood) and one protected resource URI per line. Read the [action policy](actions.md) before changing automatic dispatch or temporary access. Requiring just-in-time access means owners and operators need a current grant for tenant work.

## Organize responders and work

- **Teams** lists local teams and SCIM groups. Open a team to view a page of up to 25 responders sorted by pseudonymous ID. Local administrators can add, promote, demote and remove members. Team membership alone grants no login or role. A disabled, withdrawn or erased profile cannot be added or promoted. Remove obsolete assignments from local teams. Change managed groups through their source directory.
- **Departments** organize work under company units. Expand a department to rename it or change its type while keeping its ID. Creating a duplicate slug never replaces the existing unit.
- Deleting a team or department requires the current slug and revision. Work references prevent deletion. A department must also have no child departments, assigned teams or site associations. Check attached schedules and escalation policies before deleting a team.

## Command contract

| Command | Relevant input and result |
| --- | --- |
| `GetProvider`, `UpdateProvider` | Supply `display_name` and the current numeric `expected_version` for a write. A provider that still uses the initial name has revision zero. |
| `GetTenant`, `ListAuthorizedTenants` | Only the owner and the active tenant's administrators see privileged settings. Other users receive the tenant identity, status, version, timestamps and public branding. Single reads also return `provider_name`. |
| `UpdateTenant` | Supply `tenant_id` and `expected_version`. The typed `white_label_config` contains `brand_name`, `accent` and `custom_domain`. Use a lowercase accent. A suspended tenant administrator cannot submit or replay a change. |
| `ListTeams` | Filter by `team_id`. Administrators may include `member_page` with `page_size` and `offset` to receive the team's `roster.members` and `roster.page` in place of raw membership and paging configuration. |
| `UpsertTeam` | Create with `slug` and `display_name`. For an edit, include both `team_id` and its `expected_version`, even when renaming the team. |
| `UpsertPartyRole` | The stored `engaged_subject_id` and `spicedb_relation` drop surrounding whitespace. Set `create_only` to `true` to reject a duplicate pair. |
| `SetTeamMember` | Supply `team_id`, `subject_pseudonym_id` and the team's `expected_version`. Use Boolean `is_lead`, `remove` or `create_only`. Omitted flags default to `false`. Removing an absent member returns 404. Each accepted change advances the team version. |
| `UpsertDepartment` | Send `create_only: true` on the first write to reject an occupied slug. Use the stable ID and current revision for [edits](commands.md#rename-a-tenant-department). |

Run `blood test tests/administration tests/state/administration --engine native` for the [HTTP paths](../tests/administration) and [bounded models](../tests/state/administration). The models exercise the production decisions. They cannot prove a browser's color rendering, directory availability, real-time freshness or arbitrary concurrent edits.
