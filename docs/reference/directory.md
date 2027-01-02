# Directory provisioning

[Command reference](../reference.md) · [Access and retries](../commands.md)

For standard SCIM 2.0 paths, attribute names, filter operators and PATCH examples use [the integration guide](../protocols.md#provision-people-and-groups). These commands use SCIM casing for resources and list results. A persisted [subject](organization.md#upsertsubject) and a directory login have different lifetimes. For a detail or list read, send either `attributes` (include) or `excludedAttributes` (omit) as comma-separated paths. The server retains `id` and `schemas` and applies any filter before selecting fields. Omit `filter` for an unrestricted list. An empty expression is invalid.

Spell RPC controls such as `tenant_id`, `consistency` and `replace` exactly. They are not SCIM attributes. For a user or group lookup, edit or deletion, copy the saved `id` without trimming it. An empty or non-string ID returns 400. An unknown string, including a padded copy of a saved ID, returns 404.

## GetScimServiceProviderConfig

Read · Access `scim` · Scope `tenant` · Retry `read_only`

Read service capabilities. The server advertises PATCH and filtering with at most 500 results. Bulk, password changes, sorting and ETags are unsupported.

## CreateScimToken

Write · Access `admin` · Scope `tenant` · Retry `omit_secret`

Set `ttl_seconds` between 1 and 31,536,000. An optional `description` identifies the integration. Capture `plaintext_bearer_token` privately on the first response. The service also returns `token_id`. Replaying the receipt cannot recover the credential.

## ListScimTokens

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Returns `tokens` with IDs, descriptions, creator, creation, expiration and revocation times. Token secrets and digests stay out of this response.

## RevokeScimToken

Write · Access `admin` · Scope `tenant` · Retry `replay`

Supply `token_id` to remove its stored digest and mark the token revoked. Subsequent requests using that credential fail.

## ProvisionUser

Write · Access `scim` · Scope `tenant` · Retry `no_receipt`

Omit `id` to create a user with a unique `userName` and optional `externalId`, `displayName`, `name`, `emails` and `active`. To edit, pass the exact saved `id`. An empty or non-string ID returns 400. An unknown ID returns 404.

Omit `replace` or set it to `false` to edit selected fields. Set it to `true` and supply `userName` for a full replacement. This clears omitted contacts and defaults `active` to `true`. An ordered `operations` array selects a patch and requires `id`. Any supplied `replace` must be a JSON boolean, including on a patch. A malformed control returns 400 without saving changes.

Returns the saved SCIM user. Repeating a name component in a patch preserves the current display label. A real component change recomposes the name. The external identity cannot change.

Provisioning resolves the subject by request identity. It uses an explicit `externalId` when present; otherwise it uses the login-derived identity. An explicit `externalId` matching a retained profile's stored SCIM external ID restores that retained subject for an authorized provisioning caller; old contacts are not restored. A login-derived identity that matches a retained subject without a matching `externalId` returns 409 with `scimType` set to `uniqueness`, and when the request identity resolves to a retained subject, a supplied `externalId` that does not match that profile's stored SCIM external ID returns the same status and `scimType` with a distinct detail. A live directory user row, including one with `active=false`, reserves its login and external identity until deletion; when both login and external identity collide with a live row, the login conflict is reported first. After deletion, a distinct identity can reuse the historical name: a new `externalId`, or a login whose identity does not resolve to a retained subject, creates an independent subject without the retained history or sealed profile fields. Renaming a live user never transfers another subject's history and still conflicts with any live row's login, including an inactive one. An administrator resolves a conflict by choosing a different login or new external identity for the new person, or by restoring a retained subject with its exact stored external ID when one exists.

On the [SCIM HTTP routes](../protocols.md#provision-people-and-groups), POST to the collection to create a resource and PUT to its URL to replace it. These operations ignore a body `id`.

## GetUser

Read · Access `scim` · Scope `tenant` · Retry `read_only`

Pass `id` to read one SCIM user, including the available profile fields and resource metadata.

## ListUsers

Read · Access `scim` · Scope `tenant` · Retry `read_only`

Supply an optional `filter`, one-based `startIndex` and `count` (default 100, maximum 500). Returns `Resources`, `totalResults`, `startIndex` and `itemsPerPage`. A zero count returns only the count and an empty result page.

## DeleteUser

Write · Access `scim` · Scope `tenant` · Retry `no_receipt`

Supply `id` to withdraw the login and remove the user from synchronized groups. The subject profile remains sealed and historical work, team, on-call and role references remain bound to the original subject. [UpsertSubject](organization.md#upsertsubject) can still update its display name and primary email. It preserves the SCIM external ID, login name, primary address type, secondary addresses and structured name. These edits do not restore the login or group membership.

After withdrawal, provisioning with a new `externalId` or a login whose identity does not resolve to a retained subject creates an independent subject even when it reuses the old login; an explicit matching `externalId` is the only supported `ProvisionUser` restoration. A login-derived identity that resolves to a retained login-only subject returns 409 with `scimType` set to `uniqueness` until a new `externalId` is supplied. An administrator resolves a conflict by choosing a different login or new external identity, or by restoring with the retained profile's exact stored external ID when one exists. Use [profile erasure](organization.md#erasesubjectpii) only for an authorized erasure request. Privileged retention still applies after login withdrawal. Erasure removes the external identity link. A fresh upsert or provisioning request with that identity and an available email creates a separate subject without the old directory attributes.

## ProvisionGroup

Write · Access `scim` · Scope `tenant` · Retry `no_receipt`

Omit `id` to create a group with `displayName` and optional `members` containing user IDs in `value`. To edit, pass the exact saved `id`. The [same control rules](#provisionuser) apply. An empty or non-string ID or a non-boolean `replace` returns 400 without changing the group, team or grants. An unknown ID returns 404.

Omit `replace` or set it to `false` to keep omitted fields. Set it to `true` with `displayName` for full replacement. Omitting `members` on replacement clears membership and removes the group's mapped grants. An ordered `operations` array selects a patch and requires `id`. A patch can remove `externalId` while keeping the members and label. Returns the saved SCIM group and synchronizes the associated team and mapped roles in the same transaction.

## GetGroup

Read · Access `scim` · Scope `tenant` · Retry `read_only`

Pass `id` for the group resource and its current membership.

## ListGroups

Read · Access `scim` · Scope `tenant` · Retry `read_only`

Use `filter`, one-based `startIndex` and `count` to page through groups. Returns `Resources` and `totalResults` with the same paging rules as `ListUsers`.

## DeleteGroup

Write · Access `scim` · Scope `tenant` · Retry `no_receipt`

Supply `id` without an idempotency key. Deleting the group removes its mapping and the roles it granted. User profiles, [local roles](organization.md#revokepartyrole) and grants from other groups remain.

If a work item, on-call schedule or escalation policy still references the team, the team keeps its ID and becomes locally managed with an empty roster. An administrator can read its new version with [ListTeams](organization.md#listteams) before [assigning responders](organization.md#setteammember). Without one of those three references, the team is deleted.

After a lost reply, check [GetGroup](#getgroup) before retrying. A deleted group returns 404.

## UpsertScimGroupRoleMapping

Write · Access `admin` · Scope `tenant` · Retry `replay`

Pass `group_id` and `spicedb_relation` for an existing group. The command returns `mapping` and updates the synchronized role assignments.

## ListScimGroupRoleMappings

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Returns all `mappings` for the tenant. Use a mapping's ID to withdraw it.

## DeleteScimGroupRoleMapping

Write · Access `admin` · Scope `tenant` · Retry `replay`

Pass `mapping_id` to remove the mapping and recompute the group's role assignments. The group remains.
