# Design and test an approval workflow

An owner can rehearse one request before deciding whether to save its blueprint. A second owner can publish that definition. **No workflow runs live.** A published definition does not create an orderable offering, grant access, call a supplier, start a clock or enable assistance. Use synthetic details on a [disposable store](../README.md#try-a-private-local-database).

## Describe a company workflow

The optional local fixture builds an editable company draft from a short English request. It uses a fixed grammar and makes no network calls. The manual editor remains available with assistance off.

1. Confirm that all readers, workers and recovery tools use the matching build. In the [company model policy](model-policy.md#review-activate-and-stop), preview and enable `local-quote` version `1` or `2` with `workflow_request` in `evidence_types`. This can be the only evidence type. Use an allowance of two units for this exercise. An article-only policy leaves the manual editor unchanged.
2. As the owner, open **Service catalog**, then **Design workflow**, then **Describe a company workflow**. Use the starter title, company key, source and version. Enter **get manager approval**. The editor asks for an independent team and a deadline. A clarification charges nothing.
3. Use the example below and choose **Open proposal**. Check the assumptions and the comparison of approval authority, simulated operation and recovery routes. The company draft starts in the diagram. In another tab, choose the same company under **Owner** and use the manual starter. Compare the four outcomes and manifest digests after **Review and test all paths**.
4. Select **Discard proposal**. No blueprint exists yet. A generated proposal consumes one unit even if discarded. The service retains an accounting receipt without the request, proposal or token. A retry of that key cannot reopen the proposal.
5. Generate a second proposal. Edit the deadline, team or paths. Review and save as described below. Alternatively, save a change to the same key in the manual tab first. The previous proposal now conflicts, even before its first review. Changing the company, owner, model policy or source also invalidates a proposal. Start afresh from the latest revision.
6. Reopen a saved draft for ordinary independent release review. After saving, the workflow uses the same release rules as any manual draft. Assistance can be turned off.

> If environment is production, ask service managers to approve within 1 hour, then record inventory. On timeout or failure, verify access and notify the requester.

Keep the commas and sentence breaks as shown, on one line. Use one lowercase field name and one text value made of letters, digits or internal hyphens. Matching preserves case. These are the supported choices.

| Clause | Choices |
| --- | --- |
| Condition | `If` or `When`, then a field, `is` or `equals`, then a value |
| Independent approval | `ask service managers to approve` or `ask the change board to approve`. You can also use `get approval from` followed by the same team. These are synthetic team labels. |
| Deadline | `within` followed by a positive whole number of seconds, minutes, hours or days, up to 30 days |
| Operation after `then` | `record inventory`, `update inventory`, `create a webhook`, `grant a temporary role`, `create a namespace` or `provision an application`. Every operation is simulated. |
| Recovery after `On timeout or failure,` | `verify access and notify the requester` or `ask support to check the request` |

The [three proposal commands](reference/model-policy.md#draftblueprintworkflow) also work through the CLI and authenticated RPC. The first returns the ordinary typed manifest. Carry the proposal token and usage ID only through review and draft save. Keep them out of shared logs. No model or prompt can select a live binding, supply an approval or publish.

## Try both views

1. As a provider owner, open a company, then **Service catalog**, then **Design workflow**. Choose **Provider** or the current company. Use a fresh key for a new definition. The starting example matches [access.trial.json](../catalog/access.trial.json).
2. Tab through the numbered steps. Use arrow keys in the selectors and Enter on a button. A matching request goes to an approver other than the requester. Set the team slug, deadline in seconds, refusal and timeout destinations, simulated operation and recovery instruction. **Use structured view** presents the same fields in a linear form. Switching views keeps the edits but discards any prior confirmation.
3. Set **Example field value** to `production` and choose **Review and test all paths**. Compare the four lists with the table below. The numbered summary describes every branch in words. Expand **Manifest, source changes and company impacts** to inspect the normalized input, differences and affected companies. An assisted proposal shows **Manifest and source changes**. The release plan checks company overrides. Only a different owner can publish the saved draft. Use `staging` to check the non-matching branch. None of those examples should reach approval.
4. With **Review as** set to **Draft**, confirm and choose **Save reviewed draft**. Follow the exact revision under **Saved workflows**. Reopening restores the saved graph; the disposable example value defaults to the condition value. Review in the other view and compare paths and manifest SHA-256.
5. In a separate session as a **different owner**, open the saved draft, set **Review as** to **Published**, run the examples and inspect the plan. Leave that review open. As the author, change the approver and save a new draft at the same key and version. The earlier publication must now return a conflict. Reopen to see the author's latest draft and unchanged source version since that save. Review that draft afresh and choose **Publish reviewed workflow**.

| Example | Steps visited in the starter definition | Outcome |
| --- | --- | --- |
| Approved | Check, then Approve, then Fulfill, then Close | `FULFILLED` |
| Refused | Check, then Approve, then Decline | `REFUSED` |
| Deadline reached | Check, then Approve, then Recover, then Decline | `TIMED_OUT` |
| Fulfillment failed | Check, then Approve, then Fulfill, then Recover, then Decline | `FULFILLMENT_FAILED` |
| Wrong environment | Check, then Decline | `NOT_ELIGIBLE` |

**Remove decline step** redirects its incoming paths to Close. **Add decline step** routes refusal to the new sixth step. Choose the other destinations again if needed. Step seven is rejected, never truncated. Keep the timeout path populated and at least one path to Decline when present. For an invalid step, follow **Go to step**, correct the named field and review again. The form cannot save an invalid draft.

## Versioned handoff

Use the [release commands](blueprint-releases.md#command-contracts) with `owner_tenant_id` inside the manifest or export lookup. `workflow_graph` is optional and absent for ordinary blueprints. Version **1** requires `kind: RUNBOOK_WORKFLOW`, `max_autonomy_tier: DISABLED`, no live binding, layout sections or rules, and `entry: check`. `version` inside the graph is independent of the blueprint's major/minor pair. Both views use the same [validation](../domains/blueprints_workflow.blood).

Use visible, single-line labels, instructions and comparison strings without control characters. Spaces in a comparison string count, including leading and trailing spaces. Enter `true` or `false` for a boolean condition and its example. Only a published workflow can be deprecated. To list just these workflows, pass `kind: RUNBOOK_WORKFLOW` and `has_workflow_graph: true` to [ListBlueprints](reference/fulfillment.md#listblueprints).

| Ordered step ID | Required meaning |
| --- | --- |
| `check` | Equality against the sole required field of a closed schema. Use `string`, `boolean` (`true`/`false`), `integer` or `number`. The scalar `equals` and example must be typed. Exact catalog numbers are compared without floating-point conversion. A match requires approval. |
| `approve` | `independent: true`, team slug and `deadline_seconds` from 1 to 2,592,000. Only `on_approved` can reach Fulfill. Non-match, refusal and timeout choose Recover, Close or Decline. These are labels and example decisions, not directory membership checks. |
| `fulfill` | A [registered operation](../domains/shared/orders_types.blood) by name only. Success goes to Close and failure to Recover. |
| `recover` | A one-line instruction and an exit to Close or Decline. Recovery does not erase the reason the path stopped. |
| `close`, optionally `decline` | Terminal labels. All destinations must exist, move forward and be reachable. |

To compare revisions, use `ExportBlueprintManifest` with exact owner, key, major and minor, then compare `manifest.workflow_graph`, `manifest_sha256` and the returned source lock. `PlanBlueprintRelease` reports the ordered `steps` array as a single change. An absent graph differs from a graph-bearing revision. Do not infer an order migration or supplier authorization from this metadata.

For any proposed draft, pass its ordinary manifest to `ValidateBlueprintManifest`. Use the returned manifest and `manifest_sha256` for [SimulateBlueprintWorkflow](reference/fulfillment.md#simulateblueprintworkflow). This binds the offline example to content, not to current ownership. Only a fresh release plan checks the live source and revision set. The editor signs the reviewed form for its session; publication rechecks the owner, actor, exact saved draft except status, source and plan in the command transaction. The local CLI always acts as `local`, so two CLI invocations cannot substitute for two identities. Do not use `ApplyBlueprint` to publish workflow metadata.

## Verify

```sh
blood test tests/model_policy/workflow.blood tests/model_policy/workflow_release.blood tests/state/workflow_proposals.blood tests/workspace/workflow_proposals.blood tests/blueprints/workflow.blood tests/state/blueprints/workflow.blood tests/workspace/workflows.blood tests/state/workspace_commands.blood tests/state/review_protocol.blood --engine native
```

The [proposal model](../tests/state/workflow_proposals.blood) requires `Proved` over 16 cases and 144 edges across content, owner, company, policy and source changes before and after review. The [finite model](verification/orders.md#review-releases-and-handle-delayed-replies) requires `Proved` with 120 states and 2,400 edges. The [command scenarios](../tests/blueprints/workflow.blood) also compare the shipped JSON to both views, reject ordering the workflow itself, and run the same permitted input through a separate inventory-only offering on a synthetic tenant. That independent [order](orders.md) checks existing fulfillment, not execution of the graph. The tests do not establish real-world approval, delivery or recovery.
