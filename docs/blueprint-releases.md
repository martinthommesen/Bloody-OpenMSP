# Review and publish a blueprint

A [blueprint](../GLOSSARY.md) defines a catalog offering or process. Identify a revision by its owner, key and version pair, such as 1.2. A source lock names the team or repository controlling every revision of that owner's key. The lock has its own version number.

Review a structured JSON file, compare it with the current catalog and publish exactly the reviewed change. OpenMSP never fetches a repository or executes the file.

This workflow uses five owner-only directory commands. The [local CLI](../README.md#try-a-private-local-database), authenticated loopback RPC and [post-quantum gateway](transport.md) all use the same command handlers. Use `./openmsp methods --json` to discover the deployed access and retry policies.

## Try a release

[Build OpenMSP](../README.md#build) and follow [private setup](../README.md#try-a-private-local-database) through `status` for a fresh catalog. Run the example from the package root. The shell commands use `jq` for previewing and copying response fields. Use synthetic content. A source label, title, schema or description must never contain credentials.

### Validate and preview

```sh
spec=catalog/k8s.namespace.provision.json
./openmsp call ValidateBlueprintManifest - < "$spec" | jq .manifest_sha256
plan=$(./openmsp call PlanBlueprintRelease - < "$spec")
printf '%s\n' "$plan" | jq '{action,can_publish,source,changes}'
```

Validation checks the file without consulting the active catalog. Planning checks any specified owner and reads the existing releases. With a fresh catalog, a new key should show `CREATE` with `can_publish` true and an inactive source at version zero. Inspect the paths and values in `changes` before continuing.

For an offline preview, set `OPENMSP_SECRET` and leave `OPENMSP_DB` unset or select an unused absolute filename. These two local commands use an empty catalog without creating a file. The plan depends on the key. If you expect existing releases and the store is missing, stop and check the path. Before publishing, select an initialized store and repeat the plan against it.

### Publish the reviewed input

```sh
guard=$(printf '%s\n' "$plan" | jq -er 'select(.can_publish) | .plan_digest')
publish=$(jq -c --arg guard "$guard" '. + {expected_plan_digest:$guard,idempotency_key:"namespace-release-1"}' "$spec")
printf '%s\n' "$publish" | ./openmsp call PublishBlueprintRelease - | jq '{action,source,manifest_sha256}'
./openmsp call PlanBlueprintRelease - < "$spec" | jq '{action,in_sync,changes}'
exported=$(./openmsp call ExportBlueprintManifest '{"key":"k8s.namespace.provision","major_version":1}')
printf '%s\n' "$exported" | jq '{source,manifest_sha256}'
```

The first publication returns an active source at version one. The second preview should show `UNCHANGED`, `in_sync` true and an empty list of changes. The exported manifest has the same digest as validation. Publication changes the catalog. Ordering the service still requires the named routing teams and a suitable [fulfillment binding](orders.md).

Keep `publish` for a [matching retry](commands.md#retry-a-command) if the reply is lost. A fresh request with a stale digest returns a conflict. Review a new plan whenever the input, ownership or any stored revision of this key changes. Use a fresh idempotency key for each decision.

### Release source ownership

This step is optional. Only run it when handing control back to manual publication or changing source. Review the `source` in the export first.

```sh
release=$(printf '%s\n' "$exported" | jq -c '{expected_source:.source,idempotency_key:"namespace-release-source-1"}')
printf '%s\n' "$release" | ./openmsp call ReleaseBlueprintSource - | jq .source
```

The result should show an inactive source at version two. The lock version continues to increase on each change. Previously approved plans remain stale even if the same source claims the same content again. Existing blueprint revisions, pinned orders and historical receipts remain intact.

## Command contracts

| Command | Input | Outcome |
| --- | --- | --- |
| `ValidateBlueprintManifest` | `manifest` and optionally `source_ref` | Normalized `manifest` and `manifest_sha256` without a write |
| `PlanBlueprintRelease` | `manifest`, `source_ref` | Read-only comparison, decision and `plan_digest` |
| `PublishBlueprintRelease` | The plan input plus `expected_plan_digest` | The accepted revision and current source, committed together |
| `ExportBlueprintManifest` | `key`, optional `owner_tenant_id`, `major_version` and `minor_version` | Normalized manifest, digest and current source for that owner and key |
| `ReleaseBlueprintSource` | `expected_source` copied from a recent export or plan | Clears ownership if the active source still matches |

An omitted `owner_tenant_id` identifies a provider offering. Set it to a tenant slug for a private offering. These five commands take that selector inside the manifest, export lookup or source record. They reject a separate `tenant_id` selector. Export defaults to major 1 and the highest minor within it, including draft or deprecated revisions. Supply both version numbers for an exact lookup. An unmanaged export can contain schema constraints that you must change before validating the file for a managed release.

A plan compares with the highest stored minor under the requested major. `current_blueprint_id` identifies that entry when present. `target_blueprint_id` identifies the requested revision. Inspect `changes` for the previous and proposed values at each JSON Pointer path. If the requested revision already exists below a newer minor, `target_changes` also compares with the exact revision you would modify. Objects compare by sorted member names and arrays compare as ordered units.

| Plan action | Result of publication |
| --- | --- |
| `CREATE` | Save a new revision. |
| `REVISE_DRAFT` | Edit a draft or publish it. |
| `DEPRECATE` | Retire a published revision without changing its contract. |
| `ADOPT` | Take source ownership of an equivalent unmanaged revision. |
| `UNCHANGED` | Return the existing revision. If the target is older than the current minor, `in_sync` can still be false. |
| `SOURCE_CONFLICT` | Another source owns the key. Resolve ownership before proceeding. |
| `IMMUTABLE` | Choose a new version for the changed contract. |

The manifest digest uses SHA-256 over [ordered Blood JSON](../kernel/record_json.blood) after applying defaults. It preserves exact numeric spellings, including numbers larger than the floating-point integer range. If a tool changes a number token after review, plan again. The opaque plan digest also covers the source label, lock version, action and every revision of the same owner and key, including other major versions. The publishing transaction validates the manifest again and recomputes this digest before saving anything.

The source label is a stable name such as `platform/catalog`. Use one or more slash-separated segments. Start each with an ASCII letter or digit, followed by ASCII letters, digits, dots, underscores or hyphens. The full label can be up to 256 bytes. Store credentials elsewhere. The server checks ownership against the supplied label under the authenticated owner's authority. It does not contact or attest a Git host.

The [direct catalog command](catalog.md) can publish unmanaged keys. Once a source owns a key, that command is blocked across all its major versions. Caller-supplied lock flags and release flags are rejected. Release requires the matching `owner_tenant_id`, `key`, `source_ref`, `version` and active marker. A lost response can be recovered with the same idempotency key and the original request.

## Write a manifest

Use the [namespace](../catalog/k8s.namespace.provision.json), [temporary role](../catalog/iam.zitadel.jit-group.json) or [rollback](../catalog/gitops.argocd.rollback.json) examples as a starting point. A manifest is a JSON object with `key`, `title` and `schema`. Include `ui_form_layout` and `cel_rules` as objects. Unknown members, duplicate names and wrong types fail validation.

- Use a [catalog key](catalog.md) and a positive major version. The default is 1.0 with `CATALOG_SPEC`, `PUBLISHED` and `TIER_2_CATALOG_AUTOPILOT`. Other kinds are `RESOURCE_SPEC`, `WORK_ITEM_EXTENSION`, `GRAPH_NODE_CLASS` and `RUNBOOK_WORKFLOW`. A title can contain up to 1,024 UTF-8 bytes. The normalized manifest can occupy up to 256 KiB.
- Use the supported [schema constraints](catalog.md#restrict-tenant-inputs). A release schema can contain up to 128 named scalar fields and 64 KiB of ordered JSON. It accepts `title` and `description` annotations and up to 64 distinct choices per field. The release validator rejects unsupported constraints and checks that each choice satisfies its field. This is a subset of JSON Schema.
- Each of up to 32 form sections needs a nonempty `title` and `fields` list. An optional `description` appears under the heading. Each declared field can appear at most once across all sections. The workspace adds ungrouped and tenant-defined controls after the sections. It escapes the labels as text.
- Supply a [registered workflow](../domains/orders/types.blood) for an orderable catalog service. A workflow name alone cannot authorize a connector. Provider and tenant requirements still apply.

Rules use the [bounded catalog expression language](catalog.md#decide-priority-and-team). Validation checks both branches even when a condition is constant. Evaluation short-circuits. An omitted rule makes no decision.

| Rule | Context and result |
| --- | --- |
| `ui_visibility_expr` | Boolean using `role` and `tenant_id`. Both provider and tenant rules must allow the listing. A false result hides the offering in the catalog, its form and recommendation lookup. |
| `priority_calc_expr` | Priority 1–5. Use whole-number literals, `priority` or conditionals whose alternatives are valid priorities. |
| `team_routing_expr` | Team slug as text. An empty string leaves routing unchanged. |
| `transition_guard_expr` | Boolean tested when work changes state. |

Work rules can read `kind`, `priority`, `severity`, `environment`, `from_state`, `to_state` and declared `fields["name"]`. An optional field may be absent at runtime. Evaluate its reference only when that value is available. A missing value fails the operation. A visibility rule controls presentation. Direct reads by ID and explicitly pinned order lines retain their own authorization checks.

## Verify a change

Start with [manifest preparation](../domains/blueprints/manifest.blood), [type checking](../domains/blueprints/rule_types.blood) and the [shared rule parser](../domains/rules.blood). Follow [release planning](../domains/blueprints/release.blood) to [source ownership](../domains/blueprints/source.blood) and [revision storage](../domains/blueprints/revisions.blood). The [workspace](../workspace/catalog.blood) renders the typed sections. All five operations use the existing [command boundary](commands.md).

```sh
blood check --all-errors
blood lint
blood test tests/blueprints tests/state/blueprints tests/catalog.blood tests/catalog_revision.blood tests/state/access.blood tests/operations.blood --engine native
```

Each [finite model](verification.md) invokes the implementation, requires an exhaustive `Proved` result and asserts exact state and edge counts.

| Model | Finite scope and invariant | States | Edges |
| --- | --- | ---: | ---: |
| [ManifestCheck](../tests/state/blueprints/validation.blood) | Twenty manifest shapes × two read commands × two ownership scopes. Rejections and valid previews leave data unchanged. | 80 | 1,760 |
| [ReleasePlan](../tests/state/blueprints/release.blood) | Ten publication paths × post-review edit × retry. Only a matching plan can publish a permitted revision. | 40 | 480 |
| [BlueprintSource](../tests/state/blueprints/source.blood) | Ten release cases × two ownership scopes × retry. Wrong, stale and previously released sources cannot take control. | 40 | 480 |
| [BlueprintRules](../tests/state/blueprints/rules.blood) | Ten expressions × priority × environment. Static checks and runtime values agree for the admitted cases. | 40 | 480 |
| [BlueprintReaders](../tests/state/blueprints/readers.blood) | Three publication states × two scopes × four roles × kind × enablement × site reservation × visibility rule. List, key, revision, effective and override reads enforce the [role matrix](catalog.md#choose-a-catalog-view). | 384 | 4,608 |
| [BlueprintPresentation](../tests/state/blueprints/workspace.blood) | Four tenant configurations × grouping × reader role. The page and catalog agree on visibility, and the order retains grouped and ungrouped values. | 16 | 96 |

The models cover the declared combinations. They do not prove every possible expression, every interleaving of concurrent database writers or correctness of a remote fulfillment service.
