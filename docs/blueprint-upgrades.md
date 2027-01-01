# Review a blueprint upgrade

A supplier has fulfilled the VPN line of an order. The desk line still waits. Publishing a new desk revision changes what the next requester gets. It does **not** change either line of the accepted order. Moving the remaining work is a separate decision.

Use an owner account and an initialized, disposable store with synthetic data. An [offline plan](blueprint-releases.md#validate-and-preview) without that store cannot show existing companies. The [command and worker exercise](../tests/blueprints/upgrades.blood) sets up the entire example, including a synthetic supplier. It makes no network calls.

## Compare the companies

Use the [managed release commands](blueprint-releases.md#command-contracts). Submit `source_ref` and a proposed `manifest` to `PlanBlueprintRelease`. Do not send the plan output as a new manifest.

1. Check the owner, key, major and minor, `source.version` and `changes`. The changes compare normalized provider defaults with the latest revision in that series, which may be a draft. `target_changes` compares the exact target when different.
2. For each entry in `companies`, check `tenant_id`, `current`, `candidate` and `future`. The last shows the key selection after the proposed change, including a private offering or fallback to an older release. An empty selection means no published edition. Review `kind`, workflow, connector identity and version. `unavailable` means the current binding cannot fulfill that offering. Publication alone does not authorize a provider.
3. Compare the proposed major's `override` with `current_override` and `future_override`. An empty object means no override. Check `enabled` separately: a disabled offering remains disabled. `effective_changes` shows differences in schema, workflow, rules and autonomy after applying the policy. A field such as `seats.maximum` in `incompatibility` needs correction. Drafts can be saved for correction; an incompatible release cannot go live.
4. Check each open order's `display_key`, version, state and `lines`. A line shows its exact blueprint, dependency codes and plan, including override and connector revisions. `STAY_PINNED` applies even if an operation is waiting for a reply or the new contract would reject the old inputs. An outstanding operation has a separate `operation_phase` and `operation_version`: receiving a supplier reply invalidates the preview even before the parent order changes.

In the exercise, version 1.0 permits 20 seats. Acme limits it to 6 and North to 10. A proposed maximum of 8 preserves Acme's limit but North's override would widen the new range. Publication fails. North corrects the limit to 7, then changes it to 5 after review. The earlier digest fails even though 5 is compatible. A fresh review and publication lets a new desk order select 1.1 while the first still uses 1.0.

On a build supporting optional workflow graphs, the exercise also compares a proposed `RUNBOOK_WORKFLOW` draft at that key, using the shipped trial definition. Look for `/workflow_graph` and `candidate.workflow_version`. Its closed schema has no `seats`. It is not the orderable upgrade. The graph still requires separate draft and independent publication checks and can only be simulated. On a build without the graph contract, unknown graph metadata is rejected.

### Scope and cost

The owner cannot omit a company from review. Planning and fresh publication read company partitions one at a time in the same SQLite snapshot as the directory. A company-owned key is limited to that company. The report includes companies with a matching override or active order. A suspended affected company or a missing required elevation blocks review. Companies already in irreversible offboarding are excluded. More than 1 MiB of company reports stops the operation rather than returning a partial plan. Allow time for this scan while publishing; the writer holds the transaction throughout.

The digest covers the company reports as well as the manifest, source and stored revisions. Repeat the plan input with `expected_plan_digest` and a fresh key in `PublishBlueprintRelease`. If the report changes, plan again. For a lost response, retry the original request and key. `ApplyBlueprint` is for unmanaged keys and is not this review path.

## Move unstarted work

As the owner, open **Work queue**, select the first Acme order and check its **Order journal**. After one item finishes and before the next starts, choose **Review remaining work** under **Fulfillment**. Only ordinary orders with unstarted additions from the same accepted edition can move.

1. Check the company identifier, order number and both revisions. Two companies can use the same order number. Give a short reason and choose **Preview move**. Previewing leaves the order unchanged and does not pause the worker.
2. Check the **Pending additions** and the release source. Compare **Changes for this company** with the terms accepted for this order. A limit of 6 on both revisions produces no change for that field. If Acme has since lowered its limit to 4, the preview shows 6 and 4.
3. Under **Keep completed work**, match item codes and operation IDs to the order journal. Check the blueprint revisions shown in the preview. Each hash identifies the receipt stored by OpenMSP. Compare it with an earlier OpenMSP preview when available. Confirm the exact pending work and choose **Move remaining work**. Check **Moved remaining work** in the journal for the recorded reason and the codes moved.

If another owner acts, a limit changes or a worker advances the order, check the refreshed details before previewing again. A withdrawn accepted revision prevents the move. Follow the order journal for outstanding steps. If a response was lost, retry the same submission before starting another review.

The local database owner can instead inspect `GetOrderJournal` and use the [preview command](reference/fulfillment.md#previeworderupgrade) on the same example order.

```sh
move='{"tenant_id":"acme","order_work_item_id":"ORD-1","target_blueprint_id":":access.desk@1.1","reason":"Keep the supplier receipt and move the remaining desk addition."}'
review=$(./openmsp call PreviewOrderUpgrade "$move")
printf '%s\n' "$review" | jq '{reviewer,order_version,from_blueprint_id,target_blueprint_id,source,from_plan,to_plan,changes,completed,move_items}'
```

Check the retained operation IDs and receipt hashes, the exact revisions, the effective changes and the codes to move. This path supports ordinary `IN_PROGRESS` orders between confirmed steps. At least one line must have finished and all remaining lines must be unstarted `ADD`s on the parent's reviewed edition. The target must be the current published, source-managed newer minor of the same owner's key and major. The accepted inputs must still fit. Rules, autonomy, provider and connector version cannot change. Site purchases, changed reservations, outstanding receipts, cancellation and review holds do not qualify.

Only after approving that exact preview, as the same owner:

```sh
guard=$(printf '%s\n' "$review" | jq -er .plan_digest)
jq -c --arg guard "$guard" '. + {approved:true,expected_plan_digest:$guard,idempotency_key:"desk-move-1"}' <<<"$move" |
  ./openmsp call ApproveOrderUpgrade -
```

The transaction checks current authority, elevation, order, source, effective pins and reservations again. For the stale case, replace Acme's override between commands. Neither order moves. Review again before making another decision. On success, compare `GetOrderJournal.upgrades` with the earlier `steps`. The parent and pending plans advance together. Completed lines keep their original provider operations, receipts and reversal bindings. There is no dispatch in the approval transaction.

## Withdraw for future orders

Export the exact managed 1.1 edition. Change only its status to `DEPRECATED` and review a new plan. Confirm each `future` selection and override before publishing. The example falls back to 1.0, including for the next order. If there is no earlier published edition the offering disappears. Do not release the source lock as a substitute for withdrawal.

Active orders that accepted 1.1, including any explicitly moved to it, keep their pins. Inspect them separately. Deprecation can block automation; it does not recall a supplier request, erase a notification or undo access already used. Let safe work finish or follow [cancellation and reconciliation](orders.md#cancel-and-reconcile). Verify uncertain effects at the original supplier. A reversal is a separate operation and can fail. Do not replay a completed step or restore a database to undo external work.

## Verify

```sh
BLOOD_NO_VERDICT_CACHE=1 blood test tests/blueprints/upgrades.blood tests/state/blueprints/upgrades.blood --engine native
```

The [finite model](verification/orders.md#publish-and-fulfill-orders) checks a bounded set of approval, drift and retry cases. The worker exercise counts one submitted synthetic request through the initial receipt, rejected review, fresh move, withdrawal and completion.
