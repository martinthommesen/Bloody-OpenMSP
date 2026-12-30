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

Omit `id` to create a user with a unique `userName` and optional `externalId`, `displayName`, `name`, `emails` and `active`. To edit, pass the exact saved `id`. An empty or non-string ID returns 400. An unknown ID returns 404.

Omit `replace` or set it to `false` to edit selected fields. Set it to `true` and supply `userName` for a full replacement. This clears omitted contacts and defaults `active` to `true`. An ordered `operations` array selects a patch and requires `id`. Any supplied `replace` must be a JSON boolean, including on a patch. A malformed control returns 400 without saving changes.

Returns the saved SCIM user. Repeating a name component in a patch preserves the current display label. A real component change recomposes the name. The external identity cannot change.

On the [SCIM HTTP routes](../protocols.md#provision-people-and-groups), POST to the collection to create a resource and PUT to its URL to replace it. These operations ignore a body `id`.

## GetUser

Read · Access `scim` · Scope `tenant` · Retry `read_only`

Pass `id` to read one SCIM user, including the available profile fields and resource metadata.

## ListUsers

Read · Access `scim` · Scope `tenant` · Retry `read_only`

Use an optional [SCIM filter expression](../protocols.md#filter-and-page-a-collection) to search. For a direct command such as `POST /rpc/ListUsers`, you can also supply `userName`, `displayName`, `externalId` and `id`. Each selector must match the exact string, including case and spaces. Omit a selector or send `""` to leave it unrestricted. A non-string returns 400 even for an empty directory. The SCIM HTTP collection routes use `filter` for searches.

All selectors and the expression must match the full resource before paging and field selection. For example, `{"userName":"ana","attributes":"id"}` selects the exact login and returns only the required `id` and `schemas` fields in each resource.

`startIndex` is one-based. Omit it or supply a value below one to start at the first match. `count` defaults to 100 and is capped at 500. A zero or negative count returns an empty `Resources` array. `totalResults` counts every match and `itemsPerPage` counts the returned rows. If the requested start is past the end, the response gives `totalResults` plus one as its `startIndex`.

Both paging fields accept JSON integers or strings of ASCII digits with an optional leading sign, such as `"+1"`, `"-1"` or `"02"`. SCIM HTTP query parameters allow a leading minus sign and reject a plus sign. Null, other types, empty or padded strings, fractions, exponents and positive values above 18,446,744,073,709,551,615 return 400.

## DeleteUser

Write · Access `scim` · Scope `tenant` · Retry `no_receipt`

Supply `id` to withdraw the login and update synchronized groups. This leaves the separate subject profile. Use [profile erasure](organization.md#erasesubjectpii) only for an authorized erasure request.

## ProvisionGroup

Write · Access `scim` · Scope `tenant` · Retry `no_receipt`

Omit `id` to create a group with `displayName` and optional `members` containing user IDs in `value`. To edit, pass the exact saved `id`. The [same control rules](#provisionuser) apply. An empty or non-string ID or a non-boolean `replace` returns 400 without changing the group, team or grants. An unknown ID returns 404.

Omit `replace` or set it to `false` to keep omitted fields. Set it to `true` with `displayName` for full replacement. Omitting `members` on replacement clears membership and removes the group's mapped grants. An ordered `operations` array selects a patch and requires `id`. A patch can remove `externalId` while keeping the members and label. Returns the saved SCIM group and synchronizes the associated team and mapped roles in the same transaction.

## GetGroup

Read · Access `scim` · Scope `tenant` · Retry `read_only`

Pass `id` for the group resource and its current membership.

## ListGroups

Read · Access `scim` · Scope `tenant` · Retry `read_only`

Use `filter`, `startIndex` and `count` with the [same paging and matching rules as ListUsers](#listusers). Direct commands can select by `displayName`, `externalId` and `id`. Groups have no login, so a nonempty direct `userName` matches no groups.

A group `filter` expression can compare `id`, `externalId` or `displayName`. A comparison on `userName` or `members.value` returns 400. You can request `members.value` in `attributes` to see membership for the groups that match.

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
