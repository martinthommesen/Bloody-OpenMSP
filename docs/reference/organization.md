# Organizations, teams and access

[Command reference](../reference.md) · [Access and retries](../commands.md)

A tenant isolates one company. [Sites](../sites.md) belong directly to that company. A team groups responders. A department groups work. [Administration](../administration.md) describes the workspace. [Directory provisioning](directory.md) owns synchronized membership. Membership, profiles and party roles do not by themselves create login credentials.

## GetProvider

Read · Access `any` · Scope `directory` · Retry `read_only`

Send an empty object to read `provider`. An unconfigured installation returns the name OpenMSP and version zero.

## UpdateProvider

Write · Access `owner` · Scope `directory` · Retry `replay`

Send `display_name` and the exact `expected_version`, including zero for the first change. Returns `provider`. Portals without a custom name inherit this name.

## CreateTenant

Write · Access `owner` · Scope `directory` · Retry `replay`

Supply a unique `slug` and `display_name`. A slug has 1 to 64 lowercase ASCII letters, digits or hyphens and cannot start or end with a hyphen. It becomes the permanent tenant ID. A new `tenant` defaults to `ACTIVE` with autonomy disabled. The owner can assign a `company_group_id` for reporting.

## ListAuthorizedTenants

Read · Access `any` · Scope `directory` · Retry `read_only`

Read a page of `tenants` ordered by slug. `as_of` is the directory snapshot time in Unix seconds. Set `active_only` to true to exclude suspended and offboarding companies. `search` matches the company name or slug without case sensitivity. Filters precede pagination. Owners can see all organizations. Provider operators see companies with active assignments and their own `assignment_starts_at` and `assignment_ends_at` in UTC. They cannot filter by company group. Other eligible roles see at most their own company. Settings depend on the caller and tenant status. Owners can filter direct members by `company_group_id` or pass an empty string for independent companies.

## GetTenant

Read · Access `any` · Scope `directory` · Retry `read_only`

Send `tenant_id` for `tenant` and `provider_name`. An owner or active tenant administrator can inspect configuration. Other eligible callers receive a summary with branding.

## UpdateTenant

Write · Access `admin` · Scope `directory` · Retry `replay`

Supply `tenant_id`, `expected_version` and the settings to change. Use `white_label_config` for branding, `default_autonomy_tier` and `autonomy_governance` for policy. If replacing governance, include `incident_recovery` to keep its mode. Omitting it from the replacement disables new [recovery plans](../recovery.md). Only owners may change `status` between `ACTIVE` and `SUSPENDED`. Returns the saved `tenant`. Suspension blocks tenant operations while existing browser sessions keep their original expiry. Only the owner can change `company_group_id`. Pass an empty string to remove the company from a group.

## InitiateTenantOffboarding

Write · Access `owner` · Scope `directory` · Retry `replay`

Send `tenant_id` and `expected_version` to enter `OFFBOARDING`. This closes normal tenant access and prevents later settings changes. The command does not destroy the store. Requests for external key shredding fail.

## UpsertTeam

Write · Access `admin` · Scope `tenant` · Retry `replay`

Send `slug` and `display_name` for a local team. To change an existing team include `team_id` and `expected_version`. The command returns `team`. For creation omit both the ID and the revision. A duplicate slug never selects an existing team. You can pass `create_only` to reject any supplied team ID. Use the provisioning source for a managed group. An optional `department_id` sets the reporting line. Set `paging_webhook` to an HTTPS URL of at most 2,048 UTF-8 bytes or clear it with an empty string. Read the [queue replacement rules](../on-call.md#send-a-page-outside-the-workspace) before changing it.

## ListTeams

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Read a page of `teams`. Pass `team_id` to select one. Administrators can include `member_page` with pagination fields to read the nested `roster` of responders and their availability. For a list without roster paging, filter by `department_id` or an empty string for company-wide teams.

For an assignment picker, set `responders_only` to Boolean `true` instead of supplying a team, department or member filter. The page of `responders` lists distinct, available `subject_pseudonym_id` values in name order: the caller and members of teams whose membership they may see. This read does not reserve the responder. Use [the assignment guard](workspace.md#updateworkitem) when saving.

## SetTeamMember

Write · Access `admin` · Scope `tenant` · Retry `replay`

Send `team_id`, `expected_version` and `subject_pseudonym_id`. Set `is_lead` to true for a lead, `create_only` to reject duplicates or `remove` to withdraw an assignment. All three flags are booleans and default to false. Removing an absent member returns 404. Returns the revised `team`. Unavailable responders can be removed.

## DeleteTeam

Write · Access `admin` · Scope `tenant` · Retry `replay`

Supply a local `team_id` and `expected_version`. Optional `confirmation` must match the current slug. Work or on-call references block removal.

## UpsertDepartment

Write · Access `admin` · Scope `tenant` · Retry `replay`

Supply `slug` and `name` with an optional `unit_kind`. Set `create_only` to reject a duplicate slug. Without `create_only` or `department_id`, a matching slug selects the existing row. A supplied ID always takes precedence. If another department already uses the requested slug the change fails. To rename safely pass `department_id` and `expected_version`. Returns `department`. Use `parent_department_id` to nest a department, or an empty string to detach it. Parent changes require the current revision of an existing department.

## ListDepartments

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Returns a page of `departments`. Select one with `department_id`. Use a saved ID and version when changing or removing one. Filter by `parent_department_id` for direct children or an empty string for top-level departments.

## DeleteDepartment

Write · Access `admin` · Scope `tenant` · Retry `replay`

Supply `department_id`. Include `expected_version` and `confirmation` with the current slug to guard the removal. A reference from work prevents it. Teams, site links and child departments must also be moved first.

## UpsertSubject

Write · Access `admin` · Scope `tenant` · Retry `replay`

Pass `external_idp_subject` and a unique `email`. Optional fields include `display_name`, `is_external_guest` and `is_privileged_nis2_role`. The external identity selects the profile. Updating a profile preserves its SCIM fields even after [login withdrawal](directory.md#deleteuser). Returns `subject_pseudonym_id` and `profile_version`. When the external identity selects an existing profile, this command updates that subject; a fresh external identity creates a separate subject, as documented under [DeleteUser](directory.md#deleteuser). Neither restores a withdrawn login. Provisioning follows the documented [ProvisionUser](directory.md#provisionuser) identity rules. [Storage](../architecture.md) protects the profile separately.

## BatchResolveSubjects

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Send up to 128 `subject_pseudonym_ids`, a primary email in `lookup_by_email` or both. Each ID must occupy one line of 1 to 512 UTF-8 bytes without surrounding whitespace or control characters. Duplicate IDs count toward the limit. The lookup trims surrounding ASCII whitespace and compares primary addresses in lowercase. A supplied email must be nonempty after trimming. An empty request returns no matches.

[Subject resolution](../verification/subject-resolution.md) returns each matching profile once in directory order in `subjects`. Use [standard pagination](../reference.md#common-fields) with a default and maximum page size of 100. Treat profile versions and contact details as personal data.

## EraseSubjectPii

Write · Access `admin` · Scope `tenant` · Retry `replay`

Send `subject_pseudonym_id`, `expected_profile_version` and `gdpr_request_reference`. Retained privileged profiles cannot be erased. Otherwise the service withdraws the identity, replaces the profile with an erasure marker and returns `profile_erased`. This does not erase historical backups or all free text.

## UpsertPartyRole

Write · Access `admin` · Scope `tenant` · Retry `replay`

Pass `engaged_subject_id` and `spicedb_relation` with an optional `role_name`. The service trims surrounding whitespace from the subject and relation before identifying and saving the assignment. Set `create_only` to reject a repeat. Returns `party_role_id`.

## ListPartyRoles

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Read a page of `party_roles`. A `scim_group_id` marks an assignment managed through directory provisioning.

## RevokePartyRole

Write · Access `admin` · Scope `tenant` · Retry `replay`

Remove a local assignment by `party_role_id`. Other grants of the same role remain. An assignment with `scim_group_id` returns 409. To withdraw that group's grants for all members, [remove its mapping](directory.md#deletescimgrouprolemapping).

## GetSupportAccess

Read · Access `operations` · Scope `tenant` · Retry `read_only`

Provider owners, local operators and assigned provider operators can check their own access before opening company records. Send no actor or ticket. The response contains `state` (`STANDARD`, `REQUIRED`, `PENDING` or `ACTIVE`), `may_read`, `requires_ticket`, `mode`, `max_duration_seconds` and `policy_token`. A pending or active request also has `expires_at` and a `withdrawal_token`. An assigned operator sees `assignment_ends_at`. A positive `may_read` only describes this ticket requirement. Every command still enforces its own permissions.

## RequestJitElevation

Write · Access `operations` · Scope `tenant` · Retry `require_key`

Use the current `policy_token` from [GetSupportAccess](#getsupportaccess), an active `verified_work_item_id`, a `justification`, a positive `duration_seconds` within the limit and a new `idempotency_key`. The internal ID or display key can use up to 128 UTF-8 bytes. The justification can use up to 1,000 UTF-8 bytes. Surrounding spaces count in both fields before trimming. The reason must still fit after the service replaces each token containing `@` with `[redacted]`. Access requests never look up a profile for those tokens. Remove personal data and shorten the field named in a 400 response. No text is truncated.

One role can have one current request. Read `state` and `expires_at` to distinguish a review deadline from the end of an active lease. A pending response includes `pending_approval_request_id` for an [independent decision](automation.md#decideapprovalrequest). Check the current state after a conflict.

## RevokeJitElevation

Write · Access `operations` · Scope `tenant` · Retry `require_key`

Use the `withdrawal_token` from [GetSupportAccess](#getsupportaccess) and a new `idempotency_key`. Withdraw your pending request or end your active lease for this company. A form prepared while the request was pending cannot end a subsequently approved lease.

## RegisterSite

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Supply a company-unique `code` and a `name`. An `address`, `iana_timezone` and `department_ids` are optional. The time zone defaults to UTC. Returns the new active `site`.

## UpdateSite

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Supply `site_id` and `expected_version`. Change the name, address, time zone or entire department list. To set `status` to `ACTIVE` or `SUSPENDED`, include a brief `reason`. The site code and company stay fixed.

## GetSite

Read · Access `any` · Scope `tenant` · Retry `read_only`

Send `site_id` to read `site` with your effective `rights`. A caller with no site access receives the same denial for a missing site and a hidden one.

## ListSites

Read · Access `any` · Scope `tenant` · Retry `read_only`

Read a page of visible `sites`. Optionally `search` by a fragment of the name, address or site code, ignoring case. Company administrators and operators can filter by `department_id`. Supply `required_right` to restrict the list to sites where you have that right, such as `BILLING`. Set `active_only` to true to exclude suspended sites. The server applies access checks before counting and paging.

## GrantSiteAccess

Write · Access `any` · Scope `tenant` · Retry `require_key`

For customer access choose `site_id` or `company_wide: true`. Supply an exact `subject`, a `subject_role` of `requester` or `client`, a `rights` array including `VIEW`, and `starts_at` and `ends_at` in RFC 3339. A delegated administrator must give a `parent_grant_id` and one site. Returns the `grant`.

For a [site onboarding appointment](../sites.md#designate-an-onboarding-lead), the provider owner or company administrator supplies a single `site_id`, a different `subject`, `subject_role` of `operator` or `provider_operator`, the same interval fields and exactly `VIEW` and `ONBOARDING_LEAD`. Overlapping appointments, company-wide scope, delegation and additional rights fail. The interval includes its start and excludes its end.

## ListSiteAccess

Read · Access `any` · Scope `tenant` · Retry `read_only`

Read a page of `grants`, optionally by `site_id`. Administrators can see issued grants including their status. Recipients see current rights. Delegates see grants they still manage.

## RevokeSiteAccess

Write · Access `any` · Scope `tenant` · Retry `require_key`

Supply `grant_id`, `expected_version` and `reason`. Returns the revoked `grant`. Child grants immediately lose effect.

## CreateCompanyGroup

Write · Access `owner` · Scope `directory` · Retry `require_key`

Provide a unique `slug` and a `name`. Set `parent_group_id` for a reporting subgroup. Returns `group`. Use the provider directory without a tenant selector.

## ListCompanyGroups

Read · Access `owner` · Scope `directory` · Retry `read_only`

Read a page of `groups` with their direct `company_count`. Select one with `group_id`. Limit to one `parent_group_id` or pass an empty string for top-level groups.

## UpdateCompanyGroup

Write · Access `owner` · Scope `directory` · Retry `require_key`

Pass `group_id`, `expected_version` and a new `name` or `parent_group_id`. An empty parent moves the group to the top level. Cyclic links fail. Returns `group`.

## DeleteCompanyGroup

Write · Access `owner` · Scope `directory` · Retry `require_key`

Pass `group_id` and `expected_version`. Move all companies and child groups out first. Optional `confirmation` must match the current slug. Returns `deleted`.

## AssignTeamDepartment

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Pass `team_id`, `expected_version` and `department_id` or the empty string for a company-wide team. Returns the updated `team`. This command can move a SCIM-managed team without modifying its name or roster.

## GetCompanyOverview

Read · Access `any` · Scope `tenant` · Retry `read_only`

Read current service health, open cases, replies, unread notices and pending reviews at accessible active sites. Optionally select one exact `site_id`, search names and codes with `search` or filter by `focus` and `page`. See the [scope and count rules](../overview.md#what-the-counts-mean).

## GetCompanyOperations

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Select one active company by `tenant_id`. Supply optional `window_seconds` from 1 to 604800 for upcoming customer and supplier deadlines. Defaults to 3600. The [service operations report](../provider-operations.md) returns `operations` with totals and an `as_of` time. Access requires the current company's elevation if configured. The `operations.fulfillment` counts `eligible`, `needs_peer`, `expired` and `retained` match [ListOrderReviews](fulfillment.md#listorderreviews) for the same actor and snapshot. Sum the first three for the unresolved total. `operations.backlog` reports ready, delayed, leased, expired and dead-letter events, oldest due age, unresolved pages and recorded journal boundaries. See [gauge definitions](../operations-metrics.md#interpret-the-gauges).

## GetCompanyOperationsSummary

Read · Access `operations` · Scope `tenant` · Retry `read_only`

As the provider owner or a provider operator with a current assignment, supply one active `tenant_id` and optional `window_seconds` (1 to 604800, default 3600). Returns the [service operations](../provider-operations.md) counts for that caller and `operations.as_of` in Unix seconds. Unlike [GetCompanyOperations](#getcompanyoperations), this read omits `operations.backlog`. A company-bound administrator or operator cannot read the summary. Suspension, an expired or revoked assignment and missing required ticket access also return 403. The counts confer no access to the underlying records.

## ListProviderStructure

Read · Access `owner` · Scope `directory` · Retry `read_only`

Browse company groups and companies in the provider directory. Omit `anchor_id` to start at the provider or give a company group ID. Filter by `kind` of `COMPANY_GROUP` or `COMPANY`. The [structure query](../administration.md#query-the-structure) returns labels and direct reporting links for the matching page. It never opens company partitions.

## ListCompanyStructure

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Browse departments, teams and sites in one company. Use a department as `anchor_id` for reporting lines. Filter by `kind` of `DEPARTMENT`, `TEAM` or `SITE`. To see direct presence, choose `DEPARTMENTS_AT_SITE` with a site ID or `SITES_FOR_DEPARTMENT` with a department ID. See the [structure query](../administration.md#query-the-structure) for paging, search and exclusions.

## ConfigureCompanySignIn

Write · Access `admin` · Scope `directory` · Retry `require_key`

Send `tenant_id`, `expected_version` (zero for the first grant), `issuer`, `subject`, `operator_actor`, `required_mfa` (`MFA` or `SECURITY_KEY`), `review_days` (1 to 365) and an `idempotency_key`. The [offline provider](../company-sign-in.md) uses exact slug IDs, not email. The company has one enrolled operator. Choose an actor distinct from the administrator or owner making the grant. `local` is reserved for owner recovery. The server chooses role `operator` and audience `openmsp:<tenant_id>`. The operator's static key cannot substitute for provider sign-in, even after revocation. Revoke before replacing a grant; the enrolled operator ID stays fixed. Returns `policy`.

## GetCompanySignIn

Read · Access `admin` · Scope `directory` · Retry `read_only`

Supply `tenant_id` and optionally `page`. `policy` is absent until enrollment. Its computed `status` is `ACTIVE`, `DUE` (access paused), `REVOKED` or `CHANGED` (company suspended and restored). The `reviews` page lists the company's decisions in descending order by `reviewed_version`, including who decided, when and why. Read this command after a retry to see current authority rather than the original receipt.

## ReviewCompanyAccess

Write · Access `admin` · Scope `directory` · Retry `require_key`

Supply `tenant_id`, the exact `expected_version` of the policy, `decision` (`RETAIN` or `REVOKE`), `reason` and an `idempotency_key`. The server records the signed-in reviewer, who cannot be the operator. `RETAIN` starts the next interval at the decision time. A late retain requires a fresh sign-in. `REVOKE` ends access on the next authorization check and cannot be undone by a retain. A suspension invalidates the grant; after restoration only revocation is allowed. Returns `review` and `policy`. All three commands require an active company.

## ProposeOperatorAssignment

Write · Access `owner` · Scope `tenant` · Retry `require_key`

As the provider owner, specify the `tenant_id`, exact `operator_actor`, `starts_at`, `ends_at` and `reason`. Times are UTC instants at whole seconds. The end must be in the future and later than the start. Two open shifts for the same company and actor may touch but cannot overlap. Returns a proposed `assignment`. It grants no access until an independent administrator accepts it.

## GetOperatorAssignment

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Supply `assignment_id`. Read the operator, period, reasons and recorded decisions in `assignment`. Only an eligible administrator reviewing an open proposal receives `review_token`. Owners can inspect or revoke assignments.

## DecideOperatorAssignment

Write · Access `admin` · Scope `tenant` · Retry `require_key`

An administrator for the company supplies `assignment_id`, `expected_version`, the exact `review_token`, `decision` of `APPROVE` or `REJECT`, and `reason`. The administrator, operator and proposer must be different actors. The token binds the reviewer, role, company and terms. Approval schedules access for this interval only.

## ListOperatorAssignments

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Read a page of `assignments` ordered by descending start time. Use `search` for an operator name and `status` for `PROPOSED`, `SCHEDULED`, `ACTIVE`, `EXPIRED`, `REVOKED`, `REJECTED` or `CHANGED`. The last status identifies assignments invalidated by a company suspension. An expired interval cannot be reopened.

## RevokeOperatorAssignment

Write · Access `admin` · Scope `tenant` · Retry `require_key`

As the company administrator or provider owner, send `assignment_id`, `expected_version` and `reason` on an open proposal, scheduled shift or active assignment. New requests and receipt lookups immediately recheck the directory. A later shift needs its own approval. See [provider operator access](../administration.md#assign-a-provider-operator).

## RegisterSiteSpace

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Send `site_id`, `expected_site_version`, an immutable site-unique `code`, `name`, `kind` and `reason`. To nest the space, add `parent_space_id` and the parent's `path_token` as `parent_token`. Returns `space`. The [layout rules](../spaces.md#keep-the-layout-consistent) apply to the whole subtree.

## UpdateSiteSpace

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Send `site_id`, `space_id`, `expected_version`, `path_token` and `reason`. Change `name` or `kind`. Move an unoccupied subtree with `parent_space_id` and `parent_token`, or `top_level` set to true. To retire a space, use `status` set to `RETIRED` with no other changes. Returns `space`. The existing code remains reserved.

## GetSiteSpace

Read · Access `operations` · Scope `tenant` · Retry `read_only`

Send `site_id` and `space_id`. Returns `space`, the current root-to-leaf `path`, direct `active_children`, the `installed_assets` count for the subtree and a page of `changes` in reverse revision order. For an active space, use `path_token` to [review a placement](../spaces.md#install-or-relocate-equipment) or layout change. Reload it after a site or ancestor revision.

## ListSiteSpaces

Read · Access `operations` · Scope `tenant` · Retry `read_only`

Send `site_id` to page through `spaces` by code. Optionally filter by `status` (`ACTIVE` or `RETIRED`) or `q` for a case-insensitive substring in the name, code or kind. Use `parent_space_id` for direct children or `top_level` set to true for roots.
