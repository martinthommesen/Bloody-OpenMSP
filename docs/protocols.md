# Service integrations

Use the same tenant, identity, transaction, audit and retry rules as a local command. Use `serve` for trusted loopback development or the [post-quantum gateway](transport.md) for provisioned remote peers. No external identity provider or live notification destination is required for the tests.

## Provision people and groups

Issue a scoped bearer once using `CreateScimToken` with `tenant_id`, `ttl_seconds` and an optional description. Keep the returned token private. Send it in the Authorization header. A bearer is bound to a single tenant. Use `RevokeScimToken` with the token id to withdraw it. For an owner operating locally, supply `tenant_id` in the query.

| Path | Operations |
| --- | --- |
| `/scim/v2/ServiceProviderConfig` | GET supported operations |
| `/scim/v2/Users`, `/scim/v2/Groups` | GET list, POST provision |
| `/scim/v2/Users/{id}`, `/scim/v2/Groups/{id}` | GET, PUT replacement, PATCH operations, DELETE |

The [directory adapter](../adapters/scim_http.blood) supports the SCIM 2.0 core user and group subset. User names are independent of primary email addresses. Only an explicit `emails` attribute supplies contact information. Omitting it in a PUT, replacing it with an empty list or removing `emails` with PATCH clears the address. Removing `userName` rejects the whole patch. A configuration probe validates a scoped token without opening individual profiles. Attribute names, including those inside PATCH values, ignore ASCII case. Submitting the same name twice with different capitalization is ambiguous and returns 400. External user identity is immutable. A group owns a team and optionally a role mapping. Only active users inherit membership and mapped roles. Adding a group member again preserves the member order, revision, team and `meta.lastModified` unless another change in the same request requires a write. Independent role grants survive a directory change. Deleting a user withdraws their directory link. Profile erasure is a separate retention-checked command.

The [PATCH interpreter](../domains/directory/patch.blood) checks each of up to 256 operations against the result of the previous one. If any step is invalid, no profile, role, team or journal change commits. Adding a secondary address with or without a path preserves the current primary. An explicit new primary demotes the old one. A replacement supplies the complete set. With no primary, the first address becomes primary. An exact repeat after case folding keeps its place. A user can have up to 64 addresses. Only the primary is indexed for subject lookups. Secondary addresses remain inside the encrypted profile and are visible through SCIM.

[Address edits](../domains/directory/email_paths.blood) accept `emails.value` for the primary, `emails[primary eq true].value` or `emails[type eq "home"].value` for one matching address. Filtered remove and replace require one match. An add can supply a new label. An ambiguous selector rejects the patch. Removing the selected primary promotes the first remaining address. Removing unfiltered `emails.value` clears the list.

A PATCH to `name.givenName`, `name.familyName` or the corresponding fields of a `name` object keeps omitted components. A component edit recomposes the display label, falling back to the login when both parts are gone. An explicit formatted name or display name can override the label. A PUT replaces the profile. Both components support string filters and remain inside the encrypted profile.

Lists use one-based `startIndex`, `count` capped at 500 and an optional `filter`. Negative counts request zero items. A start below one begins at one. The result count describes all matches before pagination. Compare `id` and `externalId` exactly, including letter case. Name and email filters ignore case. Each `emails.value` comparison, including `ne`, needs a matching element. To find people with no address use `not (emails.value pr)`. Invalid expressions return HTTP 400 with `scimType` set to `invalidFilter`. String comparisons support `eq`, `ne`, `sw`, `ew`, `co` and `pr`. Combine with `and`, `or`, `not` and parentheses. The [filter compiler](../domains/scim_filter.blood) rejects unsupported paths or operators, length above 4096 bytes and nesting beyond 32. There is no bulk endpoint, password storage, nested groups or general SCIM extension processing.

## Report an alarm

POST a structured CloudEvents 1.0 JSON object to `/ingest/v1/cloudevents`. For example, an authenticated ingestion worker for one tenant can send this event.

```json
{"specversion":"1.0","source":"urn:monitor:site-a","type":"network.unavailable","id":"event-42","subject":"sid:link-oslo","data":{"severity":"major","summary":"Link down"}}
```

Omitting `data.severity` selects warning. Explicit values must be known. In descending order the accepted labels are `critical|p1|page`, `major|high|error|p2`, `minor|medium|p3`, `warning|warn|low|p4|p5`, `indeterminate` and `cleared|ok|resolved`. Unknown values return 400 without an alarm or notification.

A successful ingestion returns 202 and an alarm ID. Use a nonempty string for `id`. Each character counts, including spaces at the beginning or end. The server stores that exact string as `external_alarm_id`. A retry from the same principal with the same source and event ID reuses its receipt. Changing the command under that ID returns 409.

To clear the condition, send a **new** event ID, retain the source and subject and set `data.cleared` to true. A missing `data.sidUri` selects the subject. Repeating that same value in `data.sidUri` identifies the [same condition](../tests/state/condition_identity.blood). For a distinct resource, send the same `data.sidUri` again when clearing. A supplied subject or resource must be a nonempty string. Without either, the event type distinguishes conditions at a source. The [state model](../tests/state/transport.blood) also checks the public alarm view and queued notifications.

Use `UpsertMaintenanceWindow` to schedule suppression or a change freeze. Provide a positive interval ending in the future. A window includes its start and excludes its end. For an edit, include `maintenance_window_id` and the current `expected_version` before the stored start. To end a scheduled or active window early, call `CancelMaintenanceWindow` with those fields. Expiry and cancellation close the record permanently. A retry with the original idempotency key returns the original result. Schedule a new window for later maintenance.

To narrow `ListAlarms`, pass `states` as an array of strings. For example, `["RAISED","UPDATED"]` selects active alarms. An empty array or an omitted field includes every visible state. A scalar, `null` or a non-string list element returns 400.

For direct `IngestAlarm` calls, an active fingerprint is scoped to its source. Keep its resource and connector fixed until it clears. Use a different fingerprint for an independent condition. A known resource alias and its canonical name select the same maintenance window and active incident. Clear all linked alarms before retargeting a ticket.

To acknowledge an active alarm, send `AcknowledgeAlarm` with `alarm_id`, `expected_version` and `acknowledged` set to true. Repeating the acknowledgement with the current version preserves the first responder and time. Set it to false to release the alarm. A repeated release leaves the alarm unchanged. A stale version or a cleared alarm returns 409. Incident pages have a [separate acknowledgement](on-call.md).

`ClearAlarm`, a report of state `CLEARED` and a report of severity `CLEARED` set both alarm fields to `CLEARED` and resolve its open pages. The incident retains its own severity and lifecycle. To change either, review and edit the ticket itself.

## Integrate a service client

Read `/openapi/tmf/TMF621.json` for the trouble ticket contract. Substitute a code from [the resource registry](../kernel/tmf.blood) to discover any of the eleven v5 projections. These are explicit subsets. No claim of TM Forum certification is implied. Collections use `tenantId`, `limit`, `offset` and optional comma-separated `fields`. A page starts at zero-based `offset`. The default and maximum `limit` are 500. A limit of zero returns count headers and an empty array. A selection such as `fields=name,status` always includes `id`, `href` and `@type`. Follow the response's `href` using the same tenant.

Send the last detail `ETag` as `If-None-Match` on GET. Only an authorized read can return a bodyless 304. Use a strong or weak equivalent, a comma-separated list in one field, or `*` for any visible representation. When the representation changes, the response includes the current validator.

Use an `Idempotency-Key` for a creation retry. For an editable ticket, problem or change, include the current strong `ETag` in `If-Match`. A list such as `"prior", "1"` accepts revision 1 in either position. A weak tag such as `W/"1"` can validate a GET but cannot authorize an edit. This API requires a named revision for writes, so `*` is read-only. A missing `If-Match` returns 428. A malformed list or a list without the current strong tag returns 412. A concurrent commit can still fail the command's version check. Refetch before resubmitting. Patches accept top-level merge fields or ordered [JSON Patch](../adapters/tmf/patch.blood) operations. Each operation sees earlier edits in the same array. A successful test-only patch preserves the revision. Testing, replacing or removing a missing field fails with 409 and discards the entire patch. Use `add` for a new field.

Clear `description`, or a change's `changeType` or `riskLevel`, with a JSON Patch `remove` or a merge patch `null`. Subsequent reads omit the property. An explicit empty string stays present. Required properties cannot be removed. To reopen a resolved or closed ticket, include both `status` and `statusChangeReason` in the patch, for example `{"status":"acknowledged","statusChangeReason":"Link flapping"}`. The reason is public to readers of the ticket.

A supported hub registration trims the API code and HTTPS callback and queues matching deliveries transactionally. The resource registry supplies the filter for both reads and events. TMF638 includes `CUSTOMER_FACING_SERVICE` and TMF639 includes `RESOURCE`. Neither publishes `RESOURCE_FACING_SERVICE`. A registration alone does not authorize a network request. Approve a destination in the [worker profile](worker.md#approve-a-destination) and follow the [encryption policy](../SECURITY.md). Use `/livez` for process liveness and `/readyz` for the provider read check.

## Track service link changes

The TMF638 hub sends `io.openmsp.v1.service.removed` with `deleted: true`, `tenant_id`, `sid_uri` and `sid_layer` in the `event` object when a managed service link is removed. The enclosing `eventId` is the removal's audit hash. The same transaction commits both the order transition and the queued event. Use the ID to deduplicate delivery attempts. A reversed addition also removes a link. A confirmed restoration publishes the service again with a fresh revision.

For read-only TMF638 and TMF639 detail responses, keep the entire `ETag` as an opaque validator. Its value includes a digest of the representation because changes in the contributing records or their freshness can change the response between order revisions.

## Interpret assertion history

Use `IngestAssertions` to report a node or relationship. Send `NODE_UPSERT` or `NODE_RETIRE` for a node. Send `EDGE_UPSERT` or `EDGE_RETIRE` for a relationship and repeat the predicate and both endpoints. An unsupported kind rejects the entire batch.

The [projection](../domains/assertions.blood) and [usage reader](../domains/usage/resources.blood) interpret each kind after trimming surrounding whitespace. `ListNodeAssertions` retains the exact spelling for audit, including earlier accepted rows. A retirement withdraws only the reporting source's contribution. Use `GetNode` and `GetServiceSubgraph` to see which facts remain after combining sources.
