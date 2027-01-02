# Define a catalog offering

As the provider owner, [validate and review a structured blueprint release](blueprint-releases.md) or use `ApplyBlueprint` for an unmanaged key. Source ownership covers every major version of that key for the selected owner. The catalog [example](orders.md) uses a local fulfillment step. Choose the delivery workflow and approved connector separately from the order inputs. Publish changes as a new revision. Equivalent defaults and reordered object members leave the stored blueprint revision unchanged.

A key is 3 to 64 characters, begins with a lowercase ASCII letter and uses lowercase letters, digits, dots, underscores or hyphens. Surrounding whitespace is removed before validation, storage and revision ID construction. A key selects the newest published revision in scope. Orders retain their effective specification and [provider plan](orders.md#connector-changes).

## Choose a catalog view

All three views include shared definitions and those owned by the selected company. An assigned provider operator needs a current assignment.

| Command | Requester or client | Owner, administrator or operator |
| --- | --- | --- |
| `ResolveEffectiveCatalog` | Current offers for this reader | Current offers for this reader |
| `ListBlueprints` | Same effective offers, filterable by `kind` | Original definitions including drafts, deprecated editions, workflows and disabled services |
| `GetBlueprint` | An effective offer by key or current ID. Hidden and older IDs return 404. | Original definition by exact ID or newest published definition by key |
| `GetTenantBlueprintOverride`, `ListTenantBlueprintOverrides` | 403 | Current settings including disabled series. An absent override returns 404 on lookup. |

An offer must be a published `CATALOG_SPEC`, enabled after tenant overrides and visible under its role rule. Site reservations exclude it from this list. The [catalog reader](../domains/blueprints/commands.blood) checks eligibility before filters, counts and paging. A customer can use the displayed revision and effective digest directly in the [request form](#submit-a-catalog-form). Fulfillment can still reference an earlier published revision by exact ID under the [order rules](orders.md).

Publishing a [site offer](site-orders.md) reserves every selected key for site orders throughout the company. The generic catalog hides those keys. Use the owner's `ListSiteOfferings` catalog view to inspect current revisions and digests.

## Restrict tenant inputs

Use a JSON object schema. Properties can be strings, numbers, integers or booleans. Supply `required` to make declared fields mandatory. `additionalProperties: false` closes an object to every undeclared field. Supported checks include choices, character counts, patterns and inclusive or exclusive numeric limits. This is a bounded schema subset. Unsupported keywords do not establish a validation guarantee.

`ApplyTenantBlueprintOverride` selects the latest published revision matching `blueprint_key` and a positive `compatible_major_version`. Supply the canonical key, such as `access.desk`, with no surrounding whitespace or revision ID, even when an order references a specific revision. The service rejects malformed keys, non-positive or non-integer majors, revision IDs, missing targets and unpublished major series before saving the override. A valid selector chooses the newest published edition in that major series and ignores drafts, deprecated editions and other majors. A `schema_subtype_patch_json` can narrow a declared field, require another field, limit an open property or close an open schema. It cannot introduce an undeclared field on a closed schema. Set `enabled` to the JSON boolean `false` to hide the offering from the catalog and stop new orders. Send `true` to restore it. Each write defaults to `true` when the field is absent. A string or `null` fails validation. `expected_override_id` and `expected_override_version` are optional exact controls: when present they must be a non-padded string and unsigned 64-bit integer matching the current override, and malformed values return 400 instead of being ignored. Replace an override using those controls. Inspect `ResolveEffectiveCatalog` before ordering.

Send the patch as JSON text. A `required` array adds to the provider's requirements. Omitting the keyword preserves those requirements. A scalar, `null`, a mixed array or an unknown name fails the entire write. A failed replacement leaves the prior version, effective digest and orderability in force.

Send `cel_guard_extensions` as an object of [rule names and expression strings](blueprint-releases.md#write-a-manifest). The extension itself must be a JSON object; `null`, an encoded string or an array fails validation. An empty object supplies no extensions. For example, `{"transition_guard_expr":"to_state != \"HELD\""}` prevents placing an order on hold. A JSON boolean in place of the expression string fails validation. The service checks every branch against the schema after applying the patch, even when `enabled` is false. You can refer to a field the same patch declares. Include that declaration again on replacement if the rule still uses it.

If an edition's effective schema lacks a field used by a tenant rule, that edition drops out of the catalog. New orders cannot select it until you correct or [remove the override](reference/fulfillment.md#deletetenantblueprintoverride).

Accepted orders keep the schema and transition rules in their pinned edition. Requiring a new field or adding a rule for it affects new orders. Automation on earlier orders still checks the current autonomy cap and whether the series is enabled, while the pinned edition's autonomy cap remains an upper bound: a later higher cap clamps to the pinned limit instead of failing the earlier order. Disabling the series blocks new executions and cancels queued actions when a worker tries to claim them. Deprecating the pinned edition also blocks new automation executions and cancels queued actions when a worker tries to claim them; the accepted order, its pinned specification, its receipt and other commercial history remain readable and unchanged.

[Numeric checks](../domains/catalog/numbers.blood) parse the original JSON number with Blood's [decimal package](https://github.com/anomalyco/blood/tree/v0.0.30/pkg/decimal). Comparisons are exact within a 96-bit mantissa and scale 0 to 28. A comparison that would lose precision fails. A numeric string is a string. Accepted order characteristics retain their original number tokens.

A time-boxed role grant accepts exactly 1 through 24 whole hours. `2`, `2.0` and `2e0` yield the same expiry, 7,200 seconds after the worker claims the step. [Intake and dispatch](../domains/orders/intake.blood) enforce this limit even if the offering has a more permissive schema.

## Submit a catalog form

The [workspace](../workspace/catalog/catalog.blood) submits a single `catalog_request` object to `CreateWorkItem`. It contains the selected `blueprint_id`, `expected_spec_digest`, a `values` map from field names to text and optional `description_md`. The workspace sets `"value_mode": "browser_form"` for rendered controls. The hidden `revision` field holds the digest, the hex SHA-256 of the [ordered JSON](../kernel/record_json.blood) for the effective specification. A control named `field.quantity` contributes the key `quantity` to `values`.

A JSON `catalog_request` defaults to `"explicit"` mode. [Confirmed selections](knowledge.md#confirm-a-recommendation) always use explicit values and reject a `value_mode` field. Every supplied value must satisfy the field schema. An empty string stays present if valid. Omit a field to leave it unset. Only `"browser_form"` interprets a **Choose…** placeholder or an unfilled text control as absent.

The only other allowed command fields are `tenant_id`, `consistency` and `idempotency_key`. For multi-line orders, use the [expanded order contract](orders.md).

On first submission, the [catalog handler](../domains/catalog/submission.blood) checks that the revision is still listed and its effective digest still matches. It parses exact JSON numbers from text and converts each submitted value according to the schema. A string choice labeled **Empty string** submits a present, empty value. **Choose…** omits the property. The placeholder always uses a value outside the declared choices.

A schema with `additionalProperties` omitted or `true` is open: declared fields still obey their types, choices, lengths and numeric limits, while undeclared fields are accepted as text strings from the workspace catalog and guided review forms, confirmed selections, and JSON catalog requests, and as exact JSON values from expanded orders. An open object accepts up to 128 undeclared extension fields in addition to its declared properties. Undeclared extension names must be non-empty, non-padded names of at most 128 bytes and cannot be command, control, scope, assignment, identity or retry fields such as `tenant_id`, `assigned_team_id`, `assignee_pseudonym_id`, `requester_pseudonym_id`, `idempotency_key`, `action_key`, `blueprint_id`, `work_item_id`, `catalog_request`, `kind`, `priority`, `visibility`, `consistency`, supplied pagination, consistency and audit controls (`page`, `page_size`, `page_token`, `offset`, `min_jetstream_seq`, `expected_store_epoch_id`, `max_batch_entries`, `expected_from_seq`), `expected_revision`, expected version/override controls, or expectation controls such as `expected_sequence`, `expected_quantity` and `expected_received_quantity`; a schema may declare any of those names as an explicit property, in which case its declared type and constraints apply. A schema with `additionalProperties: false` rejects undeclared fields with the same required-before-unknown validation precedence and diagnostic text across the workspace form, JSON catalog request and expanded order paths. Guided review validates supplied fields while omitted required fields remain pending: it reports remaining requirements separately and may reject an invalid supplied extension before a missing required field. Browser form placeholders omit only declared fields; an explicit empty string stays present, including for an open-schema extension field. Guided review preserves and displays valid open-schema extension fields through edit and order submission, including schemas with no declared properties and schemas at the declared and extension limits. Closed, reserved, empty or excess extensions are rejected and are not retained as hidden controls, so a corrected workspace submission succeeds. Existing stored work characteristics remain editable when a later policy reserves an extension name or lowers the allowance; only newly supplied extensions must satisfy the current name and count policy. All paths select the same effective revision and digest and retain the same stored values on first submission and retry.

A [matching retry](commands.md#retry-a-command) returns the original confirmation even if the offering is now retired. The session, tenant, authority and work visibility checks still apply. Changing the revision, values or description requires a new action key.

## Decide priority and team

`cel_rules` and tenant `cel_guard_extensions` accept a [limited expression language](../domains/blueprints/rules.blood). For each decision the provider rule runs first, followed by the tenant rule. Explicit request values take priority.

1. Compute priority using `priority_calc_expr`.
2. Route using `team_routing_expr` and the final priority. A nonempty rule result names a team slug.
3. Evaluate both `transition_guard_expr` rules on a transition.

For example, `fields["environment"] == "production" ? 1 : 3` can select a priority and `priority == 1 ? "urgent" : "standard"` can route it. Both team slugs must exist when selected. `UpsertTeam` trims the slug on creation and rename. A second team cannot claim the same trimmed slug. Return that exact slug from the routing rule.

Comparisons group from left to right. `fields["mode"] == "prod" == true` evaluates the same way as `(fields["mode"] == "prod") == true`. Parenthesize the right operand to change the grouping. The interpreter limits expressions to 2,048 UTF-8 bytes and 24 nested evaluations.

See the [verification guide](verification.md) for the scope of the catalog, routing and role grant models.
