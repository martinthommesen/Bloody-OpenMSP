# Define a catalog offering

Publish a versioned contract with `ApplyBlueprint` as the provider owner. The catalog [example](orders.md) uses a local fulfillment step. Choose the delivery workflow and approved connector separately from the order inputs. Publish changes as a new revision. A published revision accepts the same contract again, including equivalent defaults and reordered object members, without a second write.

A key is 3–64 characters, begins with a lowercase ASCII letter and uses lowercase letters, digits, dots, underscores or hyphens. Surrounding whitespace is removed before validation, storage and revision ID construction. A key selects the latest visible published revision. An explicit revision ID selects that exact offering. Orders retain their effective specification and [provider plan](orders.md#connector-changes).

## Restrict tenant inputs

Use a JSON object schema. Properties can be strings, numbers, integers or booleans. Supply `required` to make declared fields mandatory. `additionalProperties: false` closes an object to every undeclared field. Supported checks include choices, character counts, patterns and inclusive or exclusive numeric limits. This is a bounded schema subset. Unsupported keywords do not establish a validation guarantee.

`ApplyTenantBlueprintOverride` selects `blueprint_key` and `compatible_major_version`. A `schema_subtype_patch_json` can narrow a declared field, require another field, limit an open property or close an open schema. It cannot introduce an undeclared field on a closed schema. Replace an override using its `expected_override_id` and `expected_override_version`. Inspect `ResolveEffectiveCatalog` before ordering.

[Numeric checks](../domains/catalog/numbers.blood) parse the original JSON number with Blood's [decimal package](https://github.com/anomalyco/blood/tree/v0.0.23/pkg/decimal). Comparisons are exact within a 96-bit mantissa and scale 0–28. A comparison that would lose precision fails. A numeric string is a string. Accepted order characteristics retain their original number tokens.

## Decide priority and team

`cel_rules` and tenant `cel_guard_extensions` accept a [limited expression language](../domains/rules.blood). For each decision the provider rule runs first, followed by the tenant rule. Explicit request values take priority.

1. Compute priority using `priority_calc_expr`.
2. Route using `team_routing_expr` and the final priority. A nonempty rule result names a team slug.
3. Evaluate both `transition_guard_expr` rules on a transition.

For example, `fields["environment"] == "production" ? 1 : 3` can select a priority and `priority == 1 ? "urgent" : "standard"` can route it. Both team slugs must exist when selected. Use `blood test tests/catalog_revision.blood tests/catalog_limits.blood tests/state/catalog_bounds.blood tests/state/catalog_revision.blood --engine native` to exercise order admission, comparisons and replay.
