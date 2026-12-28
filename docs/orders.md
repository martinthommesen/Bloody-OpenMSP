# Order fulfillment

An order requests one or more changes. Each line has its own [catalog offering](catalog.md), inputs and dependencies. OpenMSP admits at most one provider submission for each line and direction. A human checks uncertain effects before work can continue. Remote providers must keep their own durable operation records.

Use [site orders](site-orders.md) for a purchase that needs an explicit location, reviewed prices and a subscription. The same worker handles those orders. Staff can select **Cancel order** on the protected work page. The server checks the purchase and work revisions. Site-specific work stays out of company-wide order callbacks and service links.

## Run an order without an external account

Follow the [private database setup](../README.md#try-a-private-local-database) through `CreateTenant`. Stay in that shell and skip the sample ticket so this order is the first work item in `acme` (`ORD-1`). This `ADD` assigns a new service reference and runs locally without a connector.

```sh
./openmsp call ApplyBlueprint '{"key":"access.demo","title":"Trial access","json_schema":"{\"type\":\"object\",\"properties\":{}}","fulfillment_workflow_name":"recordInventoryWorkflow"}'
./openmsp call CreateWorkItem '{"tenant_id":"acme","title":"Start a trial","kind":"SERVICE_ORDER","order_items":[{"item_code":"trial","blueprint_id":"access.demo","order_action":"ADD"}]}'
./openmsp call ClaimOrderStep '{"tenant_id":"acme","order_work_item_id":"ORD-1"}'
./openmsp call GetWorkItem '{"tenant_id":"acme","id_or_display_key":"ORD-1"}'
./openmsp call GetOrderJournal '{"tenant_id":"acme","order_work_item_id":"ORD-1"}'
```

Use the display key from creation if this tenant already has work. The order should be `COMPLETED`, the line should be `COMPLETED` and its single step should be `published`.

## Submit and route

- Send 1 to 128 lines. Give each line a unique `item_code` of 1–128 ASCII letters, digits, dots, underscores or hyphens. Start with a letter or digit. Omitting the field in a direct order generates `item-1`, `item-2` and so on by submission position. An empty string fails validation.
- List prerequisite codes in `relies_on_item_codes` using the same syntax and exact case. Each must name a different line. OpenMSP rejects malformed names before checking for unknown references or cycles. It never trims or invents references. Repeated dependencies and duplicate destinations also reject the order.
- Supply a published `blueprint_id` or key on each line. The first submitted line selects the parent rules. A top-level `blueprint_id` may select another offering in this submission. If several lines match, the first submitted match supplies the rule inputs. Execution order can differ. Deletion and verification rules evaluate the stored characteristics of the selected target. The request carries no new fields for those actions.
- `service_characteristics_json` is an object encoded as text, up to 64 KiB before normalization. Each line pins its offering revision, effective specification digest, override identity, provisioner and connector version. A request can include an `expected_spec_digest` from its form.
- Requesters order an `ADD` with an assigned destination. Provider staff may specify the target or use `MODIFY`, `DELETE` or `NO_CHANGE` for a service previously established by that offering and binding. Verification checks existence. Role, namespace and GitOps requests support additions only.
- The first reservation takes all destinations in the tenant transaction. A second order waits while conflicting work is active. For additions, both submission and reservation check existing service links, active assertions and aliases. The target must still match the accepted snapshot after waiting.

## Check the current service name

A reservation protects each `target_cfs_uri` until the order releases it, including the gap between a deletion and its possible reversal. An alias edit that would redirect a reserved name rejects the whole batch. Retry unrelated edits separately. After release, check the latest alias revision and whether recorded services or assertions still use the name.

Before dispatch and publication, OpenMSP rechecks the reservation and canonical SID. If the identity no longer matches, inspect `GetOrderJournal` and reconcile with the service owner. The order holds its reservation and any received provider evidence for review. Do not send another provider request.

A published order link keeps a service eligible for the portal even without a current subscription. A discovered customer-facing service appears while a `SUBSCRIBES_TO` relationship is active. `ListPortalServices` returns each eligible SID once with only `sid_uri` and `display_name`.

After a rename, compare the label with `GetNode` and the TMF638 detail at the returned [service link](protocols.md#track-service-link-changes). Adding or retiring a subscription leaves the current name intact. The order line retains the item code originally submitted.

## Connector changes

A binding records the first revision of its current provider identity in `provider_since`. A new order for a managed service may use a later revision of the same provider and offering. Descriptions, labels, display names, notes, metadata and catalog selection can change without altering that identity. The current connector must still opt into the offering. An endpoint, account, credential reference or other operational change starts a new identity. The check is conservative even if someone later restores the old values.

An existing order pins an exact revision for each provider. Before a forward dispatch, the worker checks every unstarted line, including providers outside its own assignment. For example, a change to the third provider stops the second operation even when the second binding is unchanged. If that revision becomes unavailable before work starts, the worker rejects the order. If a pending line loses authorization after work has begun, the worker stops unstarted lines and starts cancellation. The worker can still publish a previously recorded result. A changed or removed connector required for reversal creates a review step with no dispatch lease, even when no worker advertises that connector.

When tracing a claim, check the [active operation](../domains/orders.blood) first. The worker uses the [dispatch rules](../domains/orders/decision.blood) to pick a new line only when no operation is active. Only a forward step can start a [new reservation](../domains/orders/targets.blood). During cancellation the worker undoes changes in reverse order and skips lines marked `NO_CHANGE`.

## Process one step

```text
ClaimOrderStep
  progress → local step or recorded outcome committed
  dispatch → send the supplied operation once → ReportOrderStep
  review   → keep locks and ask for independent evidence
  blocked  → inspect the named order and its guard or binding
  idle     → no eligible step
```

The [operations worker](worker.md) handles this loop. For a separate integration, use a worker principal. Include an `order_work_item_id` to inspect one request or omit it to find eligible work. Provide the IDs of permitted connectors in `connector_binding_ids`. The default permits only local actions. Local actions, including a verification, commit in one transaction. An active reservation blocks a second claim. A recorded receipt lets any worker finish publication without sending the external request again.

A dispatch response is confidential. Keep the lease in memory. Send only the `payload` to the approved provider, with its stable `operation_id`. Use the [required transport](transport.md). Require the same operation ID in the response. Do not redirect, retry an uncertain change or print credentials. The lease belongs to one worker actor for 120 seconds.

Report `lease` and a `receipt` containing `operation_id`, `outcome` and, for applied or partial changes, an opaque `reference`. The outcomes are `applied`, `partial`, `rejected` (confirmed no change) and `unknown`. For a time-boxed role, include the observed `requester_pseudonym_id` and `expires_at`. Use one visible line for each supplied identifier, resource field and grant value. Omit an optional namespace when none applies. A provider reference can use up to 512 bytes. Unicode and internal spaces are supported. Remove surrounding whitespace and omit control characters. The expiry must identify the same instant as the approved whole-second value. Equivalent time zone offsets and zero fractional seconds are valid. A different requester, any nonzero fraction or an invalid timestamp initiates reversal of an applied grant. The journal keeps the provider's timestamp spelling. After reporting, claim again to publish the result. The system stores references and receipts separately from requester-visible records.

## Preserve a delayed reply

A provider can act before its reply reaches the worker. Once the 120-second deadline passes, the lease cannot authorize a report. Keep any definitive answer for review. The [operations worker](worker.md) handles this while it still has the response in memory.

1. Use the same worker identity that reserved the operation. Only a worker dispatch supports a later report. Keep the original `operation_id`, `connector_binding_id`, `connector_binding_version` and `payload_digest` from the dispatch. Keep these values private. Do not forward them to a new connector or recover an expired lease.
2. Call [GetOrderDispatchProgress](reference/fulfillment.md#getorderdispatchprogress) with those four fields. Only the original worker can read the two revisions. A missing or changed dispatch, a previous decision or another provider result stops the flow. A changed endpoint cannot replace the original reservation.
3. Call [RecordDelayedOrderReceipt](reference/fulfillment.md#recorddelayedorderreceipt) with the same identifiers, `expected_order_version`, `expected_version` and the provider’s typed `receipt`. Omit the lease and any idempotency key. An exact retry returns the original review acknowledgement while both revisions still match. A stale version requires a new check. Never repeat the provider operation.
4. Open **Work queue → Order reviews**. The **Delayed reply** label leads to a protected journal with the provider’s report and arrival time. Compare the operation, original connector, target, grant terms and resource identities against an independent source. Obtain a separate evidence reference. The person who dispatched the operation cannot reconcile it. A reversal also excludes the worker who dispatched the original change.
5. If the evidence is missing or contradictory, keep the order under review and escalate privately to the provider and service owner. When verified, follow [the decision rules](#cancel-and-reconcile). A late report cannot publish an order, start a dependent line, retain a failed reversal or release reservations.

The journal accepts one late report for an elapsed dispatch or a step already frozen without a definitive result. A bare timeout has no receipt. The normal worker pass still opens review. A reversal blocked before dispatch has no provider report channel. If the worker crashes before saving an answer or the gateway is unavailable, recover the evidence independently. There is no durable worker outbox for late replies.

## Find orders that need a check

As a company administrator or provider owner, open **Work queue** and select **Order reviews**. The [provider report](provider-operations.md) links directly to each company's unresolved orders. Search by order number or title. Open a row to read its protected journal. A list entry never authorizes a decision or sends another request.

| View | What it means | Next action |
| --- | --- | --- |
| For you · `ELIGIBLE` | The current actor may review a stopped dispatch. | Verify the actual outcome independently. Refresh the journal before recording a decision. |
| Another reviewer · `NEEDS_PEER` | You dispatched this step or the change it reverses. | Find an independent, currently authorized administrator or owner. This view makes no claim that a peer is assigned or available. |
| Worker check · `EXPIRED` | The 120-second dispatch deadline passed without a definitive receipt. | Check the worker. Its next claim stops the existing step for review. Avoid repeating the provider change. |
| Retained · `RETAINED` | A reviewer confirmed refusal to undo a published change. The order ended with that effect still in place. | Inspect the journal and plan remediation separately. This history stays out of the unresolved total. |

[ListOrderReviews](reference/fulfillment.md#listorderreviews) orders results by waiting time, oldest first, then by immutable order ID. Waiting begins at the missed deadline, the step's recorded review time or the retention decision. Each order appears once. Both standard requests and protected site purchases use the same journal. A recorded decision leaves this queue before a later worker pass publishes the result. Follow the order status until the desired change is verified.

Every read checks company access again. The server computes eligibility for the signed-in actor from the same dispatch records used by the decision command. Counts and pages can change as time passes or workers and reviewers act. Refresh from the first page after a change. Queue reads scan visible service orders and inspect their active or retained steps. The provider report reuses the count pass and omits individual records.

## Cancel and reconcile

Assessment and pending cancellation immediately end the order's agent executions and temporary access. Pending approvals and queued actions are cancelled in the same transaction. Workers with an outstanding lease must stop and leave the outcome for independent review. Completed receipts stay in the journal. Starting another execution or requesting access against this order requires active work.

Assessment pauses new dispatch while the provider result is recorded. Pending cancellation also allows the worker to reverse confirmed changes. Neither state marks the work resolved. A stale version or repeated cancellation leaves the order and its dependent records unchanged.

`CancelServiceOrder` takes `order_work_item_id`, `expected_version` and a public [reason](actions.md#reasons-and-independent-evidence) of up to 750 UTF-8 bytes. An unstarted order stops immediately. Active work waits for any pending observation, stops unstarted lines and reverses confirmed changes in reverse dependency order. No provider request is repeated just because the response deadline expired.

Use `GetOrderJournal` as an administrator. Compare the operation ID and the pinned connector revision with the record and current state at that provider. A changed connector can block a reversal before a worker sends anything. Confirm the result at the original provider in that case.

Only an administrator independent of the dispatching worker can submit `ReconcileOrderStep`. A reversal also excludes the original worker. The journal's `review_rights` field describes the viewer’s current options. The command checks the actor, active operation, phase and both revisions in one transaction. Include all of the following fields.

| Field | Source |
| --- | --- |
| `order_work_item_id` | ID or display key of the order you reviewed |
| `expected_order_version` | Journal's top-level `order_version` |
| `expected_version` | Reviewed step's `version` |
| `evidence_reference` | Non-sensitive provider case or audit ID, up to 512 bytes |
| `decision_reason` | What you verified and how it supports your conclusion, up to 750 bytes |
| `receipt` | Confirmed operation ID, outcome and applicable result fields described above |

Enter a visible reference and reason, each on one line without surrounding whitespace. After a delayed reply, cite an independent record. Copying the provider's earlier reference and changing only Unicode spacing, blank cells, soft hyphens or zero-width marks will fail. The service preserves the submitted spelling. It cannot establish whether a cited record is authentic. Check it before recording a decision.

Leave uncertain effects under review. A confirmed result waits for the next worker pass before publication. An applied role grant requires the observed requester and expiry. A mismatch starts reversal. A restored service keeps its creation time, identity, prior ownership and accepted inputs. The next provider operation uses the reference from the successful reversal receipt.

For a partial modification or deletion, the service stays at its previous revision during recovery. Publishing the reversal advances that revision once, even when the public attributes look unchanged. If the reserved service has changed locally, publication stops with the order still reserved. Inspect the order journal and the current service before proceeding. Replaying the same valid receipt never publishes twice.

If the original change was fully published and reversal was refused, the journal can offer `reverse_or_retain`. An administrator who confirmed the original effect remains may submit a rejected reversal receipt with `retain_applied: true`. This ends recovery immediately as `COMPENSATION_FAILED` and releases the reservations. The original effect remains visible. A partial effect cannot be retained.

Refresh the order after a version conflict and verify the provider state again before deciding. Reuse an idempotency key only when retrying an identical submission. The [workspace](workspace.md#manage-a-service-order) handles these fields for you.

## Code map

[Input and planning](../domains/orders/intake.blood) → [selection](../domains/orders.blood) → [dispatch](../domains/orders/dispatch.blood) → [observation](../domains/orders/observations.blood) → [publication and reversal](../domains/orders/settle.blood). [The journal](../domains/orders/journal.blood) defines typed receipts. [Evidence validation](../domains/orders/evidence.blood) applies to both workers and reviewers. [Its administrator view](../domains/orders/history.blood) shares [the review policy](../domains/orders/review.blood) with the command handler. [Target ownership](../domains/orders/targets.blood) isolates the existing service link from private provider data. Start with [the scenarios](../tests/fulfillment.blood) and [finite model](../tests/state/fulfillment.blood).
