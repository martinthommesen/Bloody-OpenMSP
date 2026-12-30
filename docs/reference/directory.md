# Directory provisioning

[Command reference](../reference.md) · [Access and retries](../commands.md)

For standard SCIM 2.0 paths, attribute names, filter operators and PATCH examples use [the integration guide](../protocols.md#provision-people-and-groups). These commands use SCIM casing for resources and list results. A persisted [subject](organization.md#upsertsubject) and a directory login have different lifetimes. For a detail or list read, send either `attributes` (include) or `excludedAttributes` (omit) as comma-separated paths. The server retains `id` and `schemas` and applies any filter before selecting fields. Omit `filter` for an unrestricted list. An empty expression is invalid.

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

Create with a unique `userName` and, optionally, `externalId`, `displayName`, `name`, `emails` and `active`. Include `id` for edits and `replace` for a full replacement. For a patch, supply `id` and an ordered `operations` array. Returns the saved SCIM user. Repeating a name component preserves the current display label. A real component change recomposes the name. The external identity cannot change.

## GetUser

Read · Access `scim` · Scope `tenant` · Retry `read_only`

Pass `id` to read one SCIM user, including the available profile fields and resource metadata.

## ListUsers

Read · Access `scim` · Scope `tenant` · Retry `read_only`

Supply an optional `filter`, one-based `startIndex` and `count` (default 100, maximum 500). Returns `Resources`, `totalResults`, `startIndex` and `itemsPerPage`. A zero count returns only the count and an empty result page.

## DeleteUser

Write · Access `scim` · Scope `tenant` · Retry `no_receipt`

Supply `id` to withdraw the login and remove the user from synchronized groups. The subject profile remains sealed. [UpsertSubject](organization.md#upsertsubject) can still update its display name and primary email. It preserves the SCIM external ID, login name, primary address type, secondary addresses and structured name. These edits do not restore the login or group membership.

Use [profile erasure](organization.md#erasesubjectpii) only for an authorized erasure request. Privileged retention still applies after login withdrawal. Erasure removes the external identity link. A fresh upsert with that identity and an available email creates a separate subject without the old directory attributes.

## ProvisionGroup

Write · Access `scim` · Scope `tenant` · Retry `no_receipt`

Create with `displayName` and optional `members` containing user IDs in `value`. For an edit include `id`, with `replace` for full replacement or `operations` for an ordered patch. A patch can remove `externalId` while keeping the members and label. Saves the group and synchronizes the associated team and role mapping together. Returns the saved SCIM group.

## GetGroup

Read · Access `scim` · Scope `tenant` · Retry `read_only`

Pass `id` for the group resource and its current membership.

## ListGroups

Read · Access `scim` · Scope `tenant` · Retry `read_only`

Use `filter`, one-based `startIndex` and `count` to page through groups. Returns `Resources` and `totalResults` with the same paging rules as `ListUsers`.

## DeleteGroup

Write · Access `scim` · Scope `tenant` · Retry `no_receipt`

Supply `id` to withdraw the synchronized team and roles, remove the mapping and delete the group. User profiles remain.

## UpsertScimGroupRoleMapping

Write · Access `admin` · Scope `tenant` · Retry `replay`

Pass `group_id` and `spicedb_relation` for an existing group. The command returns `mapping` and updates the synchronized role assignments.

## ListScimGroupRoleMappings

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Returns all `mappings` for the tenant. Use a mapping's ID to withdraw it.

## DeleteScimGroupRoleMapping

Write · Access `admin` · Scope `tenant` · Retry `replay`

Pass `mapping_id` to remove the mapping and recompute the group's role assignments. The group remains.
