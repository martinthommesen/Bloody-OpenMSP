# Service integrations

Use the same tenant, identity, transaction, audit and retry rules as a local command. Use `serve` for trusted loopback development or the [post-quantum gateway](transport.md) for provisioned remote peers. No external identity provider or live notification destination is required for the tests.

## Provision people and groups

Issue a scoped bearer once using `CreateScimToken` with `tenant_id`, `ttl_seconds` and an optional description. Keep the returned token private. Send it in the Authorization header. A bearer is bound to a single tenant. Use `RevokeScimToken` with the token ID to withdraw it. For an owner operating locally, supply `tenant_id` in the query.

Keep the public `token_id` with your rotation record. For each write, including derived membership, team and role changes, [ListAuditEntries](reference/evidence.md#listauditentries) reports that ID as `seal.actor` with `seal.provisioning_role` set to `scim`. A tenant administrator can match it to `ListScimTokens` after revocation or expiry. An auditor can compare it with the rotation record. Another credential issued by the same administrator has its own ID. A retry of a keyed issuance omits the bearer. If you lost the first reply, revoke the credential and issue another.

| Path | Operations |
| --- | --- |
| `/scim/v2/ServiceProviderConfig` | GET supported operations |
| `/scim/v2/Users`, `/scim/v2/Groups` | GET list, POST provision |
| `/scim/v2/Users/{id}`, `/scim/v2/Groups/{id}` | GET, PUT replacement, PATCH operations, DELETE |

On a successful POST, the `Location` header and `meta.location` in the body contain the same path. Use it for subsequent requests. For example, a POST to `/scim/v2/USERS` returns a path under `/scim/v2/Users/`. Preserve the ID exactly. An owner must still include `tenant_id` in each query.

### Read only the fields you need

For either a detail or a collection GET, use one of the following query parameters. Omitting both returns the full [core representation](../domains/scim.blood). Combining them returns HTTP 400.

| Example | Fields in each resource |
| --- | --- |
| `GET /scim/v2/Users?attributes=userName,name.givenName` | `id`, `schemas`, login and given name when present |
| `GET /scim/v2/Users?excludedAttributes=emails` | Default user fields except email addresses |
| `GET /scim/v2/Groups?attributes=displayName` | `id`, `schemas` and the group label |
| `GET /scim/v2/Groups?excludedAttributes=members` | Default group fields except members |

The [field selector](../domains/directory/read.blood) accepts comma-separated core paths up to 4,096 UTF-8 bytes. Names ignore ASCII case. You can qualify a path with its core User or Group schema. An empty or unsupported path returns 400. Every resource includes `id` and `schemas`, even if excluded. Select `emails.type` to receive the address type without its value. Select `name` to receive all stored name parts. Empty projected objects and arrays are omitted.

### Filter and page a collection

Lists use one-based `startIndex`, `count` capped at 500 and an optional `filter`. Negative counts request zero items. A start below one begins at one. Filtering sees the complete resource even when you omit the comparison field from the response. `totalResults` counts every match before pagination. Field selection affects only the returned resources.

Omit `filter` for an unfiltered list. An empty, blank or malformed expression returns HTTP 400 with `scimType` set to `invalidFilter`, even for an empty collection. The [filter compiler](../domains/scim_filter.blood) limits the decoded expression to 4,096 UTF-8 bytes including whitespace. Parentheses and negation consume up to 32 nesting levels. A chain of `and` or `or` terms consumes none. Negation binds first, then `and`, then `or`.

Compare `id` and `externalId` exactly, including letter case. Name and email filters ignore case. String comparisons support `eq`, `ne`, `sw`, `ew`, `co` and `pr`. Each `emails.value` comparison, including `ne`, needs a matching element. To find people without an address use `not (emails.value pr)`.

### Document limits

For every user and group POST, PUT or PATCH, the [JSON reader](../adapters/document_limits.blood) measures the whole document before decoding a resource. A limit includes its endpoint.

| Limit | What counts |
| --- | --- |
| 16 levels | The root is level one. Each array element and field value adds one level, including a scalar. |
| 16,384 values | Every object, array, string, number, boolean and null counts once. Siblings share the same allowance. |
| 4,096 fields | Count the keys in each object separately. Keys do not count as values. |
| 4,096 items | Count the elements of each array separately. |
| 256 bytes | Count the UTF-8 bytes of each decoded key, including any schema prefix. |

The reader counts nested edits, metadata and ignored extension data. The adapter accepts core attribute names without regard to ASCII case and rejects duplicate names after normalization. It skips top-level `urn:` extension data and read-only fields such as `id` and `meta` on resource writes. A PATCH envelope carries `Operations` and optional `schemas`. An unsupported top-level attribute or an exceeded limit returns HTTP 400 with a SCIM error and leaves the directory unchanged.

### Provision or edit a profile

The [directory adapter](../adapters/scim_http.blood) supports the SCIM 2.0 core user and group subset. There is no bulk endpoint, password storage, nested groups or general extension processing. A configuration probe validates a scoped token without opening profiles.

The [PATCH interpreter](../domains/directory/patch.blood) checks each of up to 256 operations against the result of the previous one. If any step is invalid, no profile, role, team or journal change commits. Attribute names, including those inside PATCH values, ignore ASCII case. Submitting the same name twice with different capitalization returns 400.

A PATCH to `name.givenName`, `name.familyName` or the corresponding fields of a `name` object keeps omitted components. Adding the stored value again preserves the label, `name.formatted`, profile version and modification time. A genuine change recomposes the label, falling back to the login when both parts are gone. An explicit formatted name or display name can override the label. A PUT replaces the profile. Both components support string filters and remain inside the encrypted profile.

A user’s external identity is immutable. Creating a duplicate login or external identity returns 409 with `scimType` set to `uniqueness`. Removing `userName` rejects the whole patch. Deleting a user withdraws their directory link. Profile erasure is a separate retention-checked command.

### Manage email addresses

User names are independent of primary email addresses. Only an explicit `emails` attribute supplies contact information. Omitting it in a PUT, replacing it with an empty list or removing `emails` with PATCH clears the address. Adding a secondary address with or without a path preserves the current primary. An explicit new primary demotes the old one. A replacement supplies the complete set. With no primary, the first address becomes primary. An exact repeat after case folding keeps its place. A user can have up to 64 addresses. Only the primary is indexed for subject lookups. Secondary addresses remain inside the encrypted profile and are visible through SCIM.

[Address edits](../domains/directory/email_paths.blood) accept `emails.value` for the primary, `emails[primary eq true].value` or `emails[type eq "home"].value` for one matching address. Filtered remove and replace require one match. A valid selector with no match returns 400 with `scimType` set to `noTarget`. A malformed or ambiguous selector rejects the patch. An add can supply a new label. Removing the selected primary promotes the first remaining address. Removing unfiltered `emails.value` clears the list.

### Maintain groups

Each request can supply **4,096 member references** across all operations. A repeated member counts every time, even when a later operation replaces the whole list. An add, replace or removal list costs one per entry. A removal by filter costs one and takes no value. Clearing all members costs zero. The rule applies equally to bare, schema-qualified and pathless changes and to direct `ProvisionGroup` calls.

A PATCH can contain 1–256 operations. Each step can produce up to 4,096 distinct members. Rechecking the staged group uses no additional references. Only the final membership updates the team and its mapped roles.

If a batch exceeds a limit, read the current group and send smaller ordered additions and removals. Retry a failed batch after correcting it. Each successful request commits independently. Keep an atomic replacement in a single request because a later replacement discards the earlier list.

A group owns a team and optionally a role mapping. Only active users inherit membership and mapped roles. Independent role grants survive a directory change. Adding a group member again preserves member order, revision, team and `meta.lastModified` unless another operation in the same request requires a write.

To clear a group’s optional external ID, PATCH its `meta.location` with `{"Operations":[{"op":"remove","path":"externalId"}]}`. The group ID, display name and membership remain intact. You can assign another external ID later in the same PATCH. Removing the required `displayName` rejects the entire batch.

The [resource table](../domains/directory/resource.blood) maps each collection to its commands. The [route checks](../tests/scim/routes.blood) compare it with the command registry. The [HTTP model](../tests/state/scim/routing.blood) follows creation, search, retrieval, replacement, partial edits and deletion through simulated storage.

```sh
blood test domains/scim_filter.blood tests/scim tests/state/scim tests/state/directory.blood tests/transport.blood --engine native
```

## Report an alarm

For local comparisons with earlier builds, select a [fresh database](architecture.md#storage-protection) before starting the server.

POST a structured CloudEvents 1.0 JSON object to `/ingest/v1/cloudevents`. For example, an authenticated ingestion worker for one tenant can send this event.

```json
{"specversion":"1.0","source":"urn:monitor:site-a","type":"network.unavailable","id":"event-42","subject":"sid:link-oslo","data":{"severity":"major","summary":"Link down"}}
```

The following fields are optional strings. Sending `null`, a number, a Boolean, an array or an object returns 400 and names the field. Nothing is recorded. Correct the event and resend it with the same source and ID.

| Field | When omitted |
| --- | --- |
| `tenantid` | Use `data.tenantId` if supplied. Otherwise use the authenticated worker’s tenant. Nonempty tenant fields must agree with each other and the worker’s scope. |
| `data.probableCause` | Use the event type. |
| `data.summary` | Use the event type followed by `from` and the source, for example `network.unavailable from urn:monitor:site-a`. |

Supplied causes and summaries keep their exact text, including leading and trailing spaces.

Omitting `data.severity` selects warning. Explicit values must be known. In descending order the accepted labels are `critical|p1|page`, `major|high|error|p2`, `minor|medium|p3`, `warning|warn|low|p4|p5`, `indeterminate` and `cleared|ok|resolved`. Unknown values return 400 without an alarm or notification.

A successful ingestion returns 202 and an alarm ID. Use a nonempty string for `id`. Each character counts, including spaces at the beginning or end. The server stores that exact string as `external_alarm_id`. A retry from the same principal with the same source and event ID reuses its receipt. Changing the command under that ID returns 409.

To update or clear an [active condition](../tests/state/condition_identity.blood), send a **new** event ID and retain the source and subject. Set `data.cleared` to true to clear it. The server resolves `data.sidUri` against the reporting tenant’s current aliases. An alias and its canonical SID select the same resource. Omit `data.sidUri` to use the subject itself. Supplied subjects and resource names must be nonempty strings. If neither is present, the event type distinguishes conditions at the source.

For example, an administrator [registers](reference/context.md#upsertentityaliases) `meter:floor/2` as an alias of `sid:link-oslo`. This event clears the alarm raised above.

```json
{"specversion":"1.0","source":"urn:monitor:site-a","type":"network.unavailable","id":"event-43","subject":"sid:link-oslo","data":{"sidUri":"meter:floor/2","cleared":true}}
```

Retry a delivery with its **original resource spelling**, even after an alias changes. Switching from alias to SID under a previously used event ID returns 409. Omitting `data.sidUri` and repeating the exact subject are equivalent. The [HTTP checks](../tests/state/transport.blood) cover the alarm view, queued notifications, correction and replay.

Use `PreviewMaintenanceWindow` and `UpsertMaintenanceWindow` to [review the scope and schedule](maintenance.md) of a suppression or change freeze. Choose a start at or after the current server time and a later end. A window includes its start and excludes its end. For an edit, include `maintenance_window_id` and the current `expected_version` before the stored start. To end a scheduled or active window early, call `CancelMaintenanceWindow` with those fields. Expiry and cancellation close the record permanently. A retry with the original idempotency key returns the original result. Schedule a new window for later maintenance.

To narrow `ListAlarms`, pass `states` as an array of strings. For example, `["RAISED","UPDATED"]` selects active alarms. An empty array or an omitted field includes every visible state. A scalar, `null` or a non-string list element returns 400.

For direct `IngestAlarm` calls, an active fingerprint is scoped to its source. Keep its resource and connector fixed until it clears. Use a different fingerprint for an independent condition. A known resource alias and its canonical name select the same maintenance window and active incident. Clear all linked alarms before retargeting a ticket.

To acknowledge an active alarm, send `AcknowledgeAlarm` with `alarm_id`, `expected_version` and `acknowledged` set to true. Repeating the acknowledgement with the current version preserves the first responder and time. Set it to false to release the alarm. A repeated release leaves the alarm unchanged. A stale version or a cleared alarm returns 409. Incident pages have a [separate acknowledgement](on-call.md).

`ClearAlarm`, a report of state `CLEARED` and a report of severity `CLEARED` set both alarm fields to `CLEARED` and resolve its open pages. The incident retains its own severity and lifecycle. To change either, review and edit the ticket itself.

## Integrate a service client

For a saved platform usage revision or every revision in one UTC month, follow the [TMF635 export guide](usage.md#tmf635). CSV uses a dedicated, verified response. The page and field selectors below apply to JSON.

Read `/openapi/tmf/TMF621.json` for the trouble ticket contract. Substitute any code below for `TMF621`. Each [resource](../domains/integrations/resources.blood) supports GET on the collection and a single item. The [write rules](../adapters/tmf/resources.blood) apply to POST on the collection and PATCH on an item. A hub supports subscriptions to that resource’s events. These projections implement part of the TM Forum contracts. They make no certification claim.

[Compare the supported resources, event types and ODA dependencies](standards/service-apis.md).

| API code | Collection path after `/tmf-api/` | Writes | Hub |
| --- | --- | --- | --- |
| `TMF621` | `troubleTicket/v5/troubleTicket` | POST, PATCH | Yes |
| `TMF632` | `partyManagement/v5/organization` | Read only | No |
| `TMF633` | `serviceCatalogManagement/v5/serviceSpecification` | Read only | No |
| `TMF635` | `usageManagement/v5/usage` | POST | Yes |
| `TMF638` | `serviceInventory/v5/service` | Read only | Yes |
| `TMF639` | `resourceInventory/v5/resource` | Read only | Yes |
| `TMF641` | `serviceOrdering/v5/serviceOrder` | POST | Yes |
| `TMF642` | `alarmManagement/v5/alarm` | Read only | Yes |
| `TMF655` | `changeManagement/v5/changeRequest` | POST, PATCH | Yes |
| `TMF656` | `serviceProblemManagement/v5/serviceProblem` | POST, PATCH | Yes |
| `TMF669` | `partyRoleManagement/v5/partyRole` | Read only | No |

[Request handling](../adapters/tmf/http.blood) still checks the caller’s role and company. A requester cannot read or change service problems or change requests. Hub registration has [its own requirements](#subscribe-to-events).

When the resource or hub handler rejects a request, it returns an [error object](verification/tmf-errors.md) with `@type`, `code`, `reason`, `message` and a string `status`. Use the HTTP status and OpenMSP `code` to choose a recovery action. Errors before dispatch can have a different format.

### Read a collection or item

Collections use `tenantId`, `limit` and `offset`. A page starts at zero-based `offset`. The default and maximum `limit` are 500. A limit of zero returns count headers and an empty array.

For a JSON collection or item, select top-level fields by name. For example, append `?tenantId=acme&fields=name,status` to a ticket’s `href`. The result includes `id`, `href` and `@type` along with the selected public fields. Names are case-sensitive. Unknown names and nested paths contribute nothing. Select `relatedParty` to get the whole public array. An empty `fields=` keeps only the three identity fields. Omit `fields` for the full response. [Field selection](verification/tmf-fields.md) applies to the resources in the table above. Hub operations have a separate contract and usage CSV rejects `fields`.

For [service and resource inventory](../tests/tmf/read.blood), follow the complete `href` and append `?tenantId=acme` for company `acme`. The `id` field remains the exact SID. A selector starting with `~` stands for a SID that starts with `~`, cannot fit safely in one route segment or exceeds 4,096 bytes after URL encoding. This keeps room for the route, tenant, authorization and validator in Blood’s 8,192-byte request head. Keep the selector intact. A literal percent sign already has its own encoding. An ambiguous link returns 409 without an item or validator. A plain alias resolves to the canonical SID in the same company. The response uses the canonical link.

Each JSON detail GET uses one authorized snapshot, including a miss. Use an internal ID or display key for work and the returned link for other resources. The adapter uses [secondary indexes](../kernel/lookups.blood) and checks the resource kind, current visibility and any billing period before evaluating validators. Inventory reads project only facts and stored nodes in the requested SID's bucket. The cost still includes opening the encrypted partitions and processing that subject's history. A collection's offset and page size do not affect a detail request.

On a detail GET, send the last `ETag` for the same company, item, format and field selection as `If-None-Match`. Only an authorized read can return a bodyless 304. Use a strong or weak equivalent, a comma-separated list in one field, or `*` for any visible representation. Switching from `fields=name` to `fields=status` with just the name tag returns 200 and a new tag, even at the same revision.

### Write a resource

Creation, hub registration, merge patch and ordered JSON Patch share the [document limits](#document-limits). The complete input counts, including discarded creation fields, nested service characteristics and all patch operations. A size error returns 400 before a write. A rejected creation leaves the retry key available for the corrected request.

On creation, the adapter ignores unrecognized fields. An edit to an unknown field returns 400. Each add or replace must supply the field’s expected type even if a later edit overwrites it. Use a priority from 1 through 5. A JSON Patch array takes 1–100 operations. A failed test returns 409. Service characteristics retain array order and exact JSON numbers until the catalog validates the selected schema.

When [creating a ticket](#select-the-customer-for-a-trouble-ticket), retry the same request with the same `Idempotency-Key` header. If you also send `idempotencyKey` in the body, it must match or creation returns 400.

For an editable ticket, problem or change, read the full item without `fields` and send its current strong `ETag` in `If-Match`. A tag from a partial GET alone returns 412. A list such as `"prior", "1"` accepts revision 1 in either position. A weak tag such as `W/"1"` can validate a GET but cannot authorize an edit. This API requires a named revision for writes, so `*` is read-only. A missing `If-Match` returns 428. A malformed list or a list without the current strong tag returns 412. A concurrent commit can still fail the command's version check. Refetch before resubmitting.

Patches accept top-level merge fields or ordered [JSON Patch](../adapters/tmf/patch.blood) operations. Each operation sees earlier edits in the same array. A successful test-only patch preserves the revision. Testing, replacing or removing a missing field fails with 409 and discards the entire patch. Use `add` for a new field.

Send `status` on a trouble ticket only to request a change. A target that maps to the current public status returns 409 and discards the entire patch. For example, a ticket waiting for its vendor displays `pending`. Sending either `pending` or `WAITING_CUSTOMER` preserves the vendor wait and the service clock. Use `TransitionWorkItem` for a deliberate move between two local waits. Omit `status` when editing another field. To check it without changing it, use a JSON Patch `test` operation.

Clear `description`, or a change's `changeType` or `riskLevel`, with a JSON Patch `remove` or a merge patch `null`. Subsequent reads omit the property. An explicit empty string stays present. Required properties cannot be removed. To reopen a resolved or closed ticket, include both `status` and `statusChangeReason` in the patch, for example `{"status":"acknowledged","statusChangeReason":"Link flapping"}`. The reason is public to readers of the ticket.

### Select the customer for a trouble ticket

An owner can select a company on `POST /tmf-api/troubleTicket/v5/troubleTicket` with the following body. Use the company slug as the organization ID. A successful request returns 201 and the ticket’s `href`.

```json
{
  "@type": "TroubleTicket",
  "name": "Restore cooling",
  "description": "Cold room alarm",
  "severity": "major",
  "ticketType": "incident",
  "relatedParty": [
    {
      "@type": "RelatedPartyRefOrPartyRoleRef",
      "role": "customer",
      "partyOrPartyRole": {
        "@type": "PartyRef",
        "@referredType": "Organization",
        "id": "acme"
      }
    }
  ]
}
```

The [TMF621 v5.0.1 related party](https://github.com/tmforum-apis/TMF621_TroubleTicket/blob/main/TMF621-Trouble_Ticket-v5.0.1.oas.yaml#L2880-L2919) allows [party or role references](https://github.com/tmforum-apis/TMF621_TroubleTicket/blob/main/TMF621-Trouble_Ticket-v5.0.1.oas.yaml#L2698-L2728). OpenMSP supports an organization as the ticket customer. Each entry needs a role. For `customer` (case-insensitive), supply both `@type` values exactly as shown and include `@referredType` set to `Organization` to identify the kind of party. A `PartyRoleRef`, a person, a flat customer `id` or a malformed reference returns 400. Other roles do not select a company.

OpenMSP requires `name`. It accepts `description`, `severity` and [`ticketType`](verification/ticket-type.md) as optional fields. The [TMF621 v5.0.1 creation schema](https://github.com/tmforum-apis/TMF621_TroubleTicket/blob/main/TMF621-Trouble_Ticket-v5.0.1.oas.yaml#L3709-L3812) requires those three fields. Use `/openapi/tmf/TMF621.json` for the local schema and the [tested example](../tests/tmf/customer.blood).

Use `ticketType` for a public business label such as `Bill Dispute`. Supply one visible line of up to 128 Unicode characters without padding. The label stays with the ticket and cannot be edited. The label leaves work assignment, priority and work kind unchanged. Authorized readers and subscribed receivers can see it. A `contains` filter on a local work event can match the label or the field name `ticket_type`. Earlier versions ignored this field on creation. A retry with the old key and a newly recognized label can return 409. Check the original ticket before sending a new request.

You can omit `relatedParty` when the company is already selected. A company credential defaults to its own tenant. An owner must select one through the query, body or customer. An assigned provider operator must use the `tenantId` query and have current access. The [creation checks](../tests/tmf/creation.blood) require the query and body `tenantId` and **every** supplied customer to agree. Conflicting companies return 403. A customer reference grants no access.

When upgrading a client, move the customer ID to `partyOrPartyRole.id` and refresh cached tickets once without `If-None-Match`. Full revision tags on existing tickets stay the same. The [ticket responses](../tests/tmf/customer.blood) derive one customer from the saved company and omit caller-supplied party metadata. PATCH cannot change the customer. Service orders, problems and changes keep their flat customer ID.

### Subscribe to events

An owner must include the company slug in the `tenantId` query parameter on each hub request. Omitting it returns 400. A company administrator can omit `tenantId` for their own company and receives 403 if they select another.

Register with `POST /tmf-api/troubleTicket/v5/hub?tenantId=acme` and a fresh `Idempotency-Key` header. If you lose the reply, repeat the same request with the same key to recover the subscription ID. Repeating an unkeyed request can create a second subscription. To unsubscribe, use the returned `id` in `DELETE /tmf-api/troubleTicket/v5/hub/{id}?tenantId=acme`.

Only the trouble ticket hub supports [TMF621 v5.0.1 `hubGet`](https://github.com/tmforum-apis/TMF621_TroubleTicket/blob/main/TMF621-Trouble_Ticket-v5.0.1.oas.yaml#L40-L54). To check the current registration, call `GET /tmf-api/troubleTicket/v5/hub/{id}?tenantId=acme` with the exact returned ID. An active subscription returns 200 with `@type` set to `Hub`, `id`, the saved `callback` and the original `query` if supplied. A missing, retired or unrelated subscription returns 404. A keyed POST retry can still return the original ID after cancellation. Use [GetHubSubscription](reference/delivery.md#gethubsubscription) to inspect the inactive record.

A supported hub registration trims the API code and HTTPS callback and queues matching deliveries transactionally. Supply an exact [HTTPS destination and optional string filter](worker.md#event-contract). Use `callback` and `query` on the TMF hub or `callback_url` and `query_filter` on `RegisterHubSubscription`. An invalid host or filter returns 400 and leaves the tenant journal unchanged.

Choose the TMF621 filter that matches what the receiver can process.

| `query` | When the hub queues a delivery | What the receiver gets |
| --- | --- | --- |
| `eventType=TroubleTicketCreateEvent` | A new ticket opens, including a new ticket for an alarm. | Ticket ID, link, type, opening status and creation date under `event.troubleTicket`. |
| `eventType=TroubleTicketStatusChangeEvent` | A transition changes the [public status](verification/ticket-status-events.md#compare-the-visible-status). | The same reference with the new status and change date. |
| `eventType=io.openmsp.v1.work_item.upserted` | The ticket is created or saved. | The local work record under `event`, including its title. |

Without a filter, opening a ticket queues both the local update and the creation notice. A public status change queues both a status notice and a local update. Each counts toward the delivery backlog. [Compare the payloads and event IDs](verification/ticket-status-events.md) before enabling the worker.

Reads and events use the same work kind or inventory layer. Company-wide hub callbacks exclude work tied to a site order or a service case. TMF638 includes `CUSTOMER_FACING_SERVICE` and TMF639 includes `RESOURCE`. Neither publishes `RESOURCE_FACING_SERVICE`. A registration alone does not authorize a network request. Approve a destination in the [worker profile](worker.md#approve-a-destination) and follow the [encryption policy](../SECURITY.md). Use `/livez` for process liveness and `/readyz` for the [provider read check](runtime.md#check-readiness).

## Track service link changes

The TMF638 hub sends `io.openmsp.v1.service.removed` with `deleted: true`, `tenant_id`, `sid_uri` and `sid_layer` in the `event` object when a managed service link is removed. The enclosing `eventId` is the removal's audit hash. The same transaction commits both the order transition and the queued event. Use the ID to deduplicate delivery attempts. A reversed addition also removes a link. A confirmed restoration publishes the service again with a fresh revision.

For read-only TMF638 and TMF639 detail responses, keep the entire `ETag` as an opaque validator. Its value includes a digest of the representation because changes in the contributing records or their freshness can change the response between order revisions.

## Interpret assertion history

Use `IngestAssertions` to report a node or relationship. Send `NODE_UPSERT` or `NODE_RETIRE` for a node. Send `EDGE_UPSERT` or `EDGE_RETIRE` for a relationship and repeat the predicate and both endpoints. An unsupported kind rejects the entire batch.

The [graph projection](../domains/assertions/projection.blood) and [usage reader](../domains/usage/resources.blood) interpret each kind after trimming surrounding whitespace. `ListNodeAssertions` retains the exact spelling for audit, including earlier accepted rows. A retirement withdraws only the reporting source's contribution. Use `GetNode` and `GetServiceSubgraph` to see which facts remain after combining sources.

Use the [registered layers and predicates](../domains/assertions.blood) with the exact uppercase spelling. For example, a shop can report that its checkout service depends on a payment terminal. If you already registered the service, this [command](reference/context.md#ingestassertions) adds the terminal and its relationship. The example uses a local owner and a company named `acme`.

```json
{
  "tenant_id": "acme",
  "idempotency_key": "checkout-terminal-7",
  "assertions": [
    {
      "assertion_kind": "NODE_UPSERT",
      "subject_layer": "RESOURCE",
      "subject_uri": "urn:shop:terminal-7",
      "ttl_seconds": 900
    },
    {
      "assertion_kind": "EDGE_UPSERT",
      "subject_layer": "CUSTOMER_FACING_SERVICE",
      "subject_uri": "urn:shop:checkout",
      "predicate": "DEPENDS_ON",
      "object_layer": "RESOURCE",
      "object_uri": "urn:shop:terminal-7",
      "ttl_seconds": 900
    }
  ]
}
```

Two clocks affect the result.

- **Validity** begins at `valid_from`, which defaults to receipt. An optional `valid_to` must come later and excludes the end instant. A future observation waits for its start. For a given subject, relationship and source, the most recent eligible start wins. The last recorded assertion wins a tie. An expired or retired assertion cannot revive a superseded value.
- **Freshness** starts at receipt. In the example, the terminal and relationship become stale after 900 seconds and remain in the graph. A current contribution from another source can keep a shared relationship fresh. Omitted or zero `ttl_seconds` selects one hour. For `HUMAN_ATTESTED` observations, a lifetime shorter than 30 days becomes 90 days. An explicit 30 days stays 30 days. The upper limit is 315,360,000 seconds.

An invalid assertion rejects the batch, including its webhook deliveries. Check the [validity model](../tests/state/assertion_validity.blood) and [multi-source scenarios](../tests/state/observation_sources.blood) before changing how observations combine.
