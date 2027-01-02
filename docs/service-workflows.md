# Design and test an approval workflow

An owner can rehearse one request before deciding whether to save its blueprint. A second owner can publish that definition. **No workflow runs live.** A published definition does not create an orderable offering, grant access, call a supplier, start a clock or enable assistance. Use synthetic details on a [disposable store](../README.md#try-a-private-local-database).

## Try both views

1. As a provider owner, open a company, then **Service catalog → Design workflow**. Choose **Provider** or the current company. Use a fresh key for a new definition. The starting example matches [access.trial.json](../catalog/access.trial.json).
2. Tab through the numbered steps. Use arrow keys in the selectors and Enter on a button. A matching request goes to an approver other than the requester. Set the team slug, deadline in seconds, refusal and timeout destinations, simulated operation and recovery instruction. **Use structured view** presents the same fields in a linear form. Switching views keeps the edits but discards any prior confirmation.
3. Set **Example field value** to `production` and choose **Review and test all paths**. Compare the four lists with the table below. The numbered release summary describes every branch in words. Expand **Manifest, source changes and company impacts** to inspect the normalized input and differences. If the key is already in use, [check which revision future orders would select](blueprint-upgrades.md#compare-the-companies). Open orders keep their accepted revisions. Use `staging` to check that none of the non-matching examples reach approval.
4. With **Review as** set to **Draft**, confirm and choose **Save reviewed draft**. Follow the exact revision under **Saved workflows**. Reopening restores the saved graph; the disposable example value defaults to the condition value. Review in the other view and compare paths and manifest SHA-256.
5. In a separate session as a **different owner**, open the saved draft, set **Review as** to **Published**, run the examples and inspect the plan. Leave that review open. As the author, change the approver and save a new draft at the same key and version. The earlier publication must now return a conflict. Reopen to see the author's latest draft and unchanged source version since that save. Review that draft afresh and choose **Publish reviewed workflow**.

| Example | Steps visited in the starter definition | Outcome |
| --- | --- | --- |
| Approved | Check → Approve → Fulfill → Close | `FULFILLED` |
| Refused | Check → Approve → Decline | `REFUSED` |
| Deadline reached | Check → Approve → Recover → Decline | `TIMED_OUT` |
| Fulfillment failed | Check → Approve → Fulfill → Recover → Decline | `FULFILLMENT_FAILED` |
| Wrong environment | Check → Decline | `NOT_ELIGIBLE` |

**Remove decline step** redirects its incoming paths to Close. **Add decline step** routes refusal to the new sixth step. Choose the other destinations again if needed. Step seven is rejected, never truncated. Keep the timeout path populated and at least one path to Decline when present. For an invalid step, follow **Go to step**, correct the named field and review again. The form cannot save an invalid draft.

## Versioned handoff

Use the [release commands](blueprint-releases.md#command-contracts) with `owner_tenant_id` inside the manifest or export lookup. `workflow_graph` is optional and absent for ordinary blueprints. Version **1** requires `kind: RUNBOOK_WORKFLOW`, `max_autonomy_tier: DISABLED`, no live binding, layout sections or rules, and `entry: check`. `version` inside the graph is independent of the blueprint's major/minor pair. Both views use the same [validation](../domains/blueprints/workflow.blood).

Use visible, single-line labels, instructions and comparison strings without control characters. Spaces in a comparison string count, including leading and trailing spaces. Enter `true` or `false` for a boolean condition and its example. Only a published workflow can be deprecated. To list just these workflows, pass `kind: RUNBOOK_WORKFLOW` and `has_workflow_graph: true` to [ListBlueprints](reference/fulfillment.md#listblueprints).

| Ordered step ID | Required meaning |
| --- | --- |
| `check` | Equality against the sole required field of a closed schema. Use `string`, `boolean` (`true`/`false`), `integer` or `number`. The scalar `equals` and example must be typed. Exact catalog numbers are compared without floating-point conversion. A match requires approval. |
| `approve` | `independent: true`, team slug and `deadline_seconds` from 1 to 2,592,000. Only `on_approved` can reach Fulfill. Non-match, refusal and timeout choose Recover, Close or Decline. These are labels and example decisions, not directory membership checks. |
| `fulfill` | A [registered operation](../domains/orders/types.blood) by name only. Success goes to Close and failure to Recover. |
| `recover` | A one-line instruction and an exit to Close or Decline. Recovery does not erase the reason the path stopped. |
| `close`, optionally `decline` | Terminal labels. All destinations must exist, move forward and be reachable. |

To compare revisions, use `ExportBlueprintManifest` with exact owner, key, major and minor, then compare `manifest.workflow_graph`, `manifest_sha256` and the returned source lock. `PlanBlueprintRelease` reports the ordered `steps` array as a single change. An absent graph differs from a graph-bearing revision. Do not infer an order migration or supplier authorization from this metadata.

For any future proposed draft, pass its ordinary manifest to `ValidateBlueprintManifest`. Use the returned manifest and `manifest_sha256` for [SimulateBlueprintWorkflow](reference/fulfillment.md#simulateblueprintworkflow). This binds the offline example to content, not to current ownership. Only a fresh release plan checks the live source and revision set. The editor signs the reviewed form for its session; publication rechecks the owner, actor, exact saved draft except status, source and plan in the command transaction. The local CLI always acts as `local`, so two CLI invocations cannot substitute for two identities. Do not use `ApplyBlueprint` to publish workflow metadata.

## Verify

```sh
blood test tests/blueprints/workflow.blood tests/state/blueprints/workflow.blood tests/workspace/workflows.blood tests/state/workspace_commands.blood tests/state/review_protocol.blood --engine native
```

The [finite model](verification/orders.md#review-releases-and-handle-delayed-replies) requires `Proved` with 120 states and 2,400 edges. The [command scenarios](../tests/blueprints/workflow.blood) also compare the shipped JSON to both views, reject ordering the workflow itself, and run the same permitted input through a separate inventory-only offering on a synthetic tenant. That independent [order](orders.md) checks existing fulfillment, not execution of the graph. The tests do not establish real-world approval, delivery or recovery.
