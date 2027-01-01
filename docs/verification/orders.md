# Knowledge, catalog and fulfillment

Review publication, reservation, dependency and supplier outcomes.

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

Check the next provider action and which changes need to be reversed. Run this command from the checkout root.

```sh
blood test tests/state/orders/decision.blood --engine native
```

## Help a requester choose a service

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Offline questions](../model-policy.md) | [Company policy model](../../tests/state/model_policy.blood): 64 cases and 640 generated edges across four policy states, four article conditions, two audiences and two company selectors. Successful paths check the last unit, metadata-only replay and conflicts. Refusals compare both partitions. [Two native writers](../../tests/model_policy/concurrency.blood) exercise the real local transaction separately. | Arbitrary schedules, live local inference, remote integration and output quality |
| [Form values](../../tests/state/catalog_numbers.blood) and [choices](../../tests/state/catalog_choices.blood) | Compare rendered controls, HTTP submission and direct orders for numeric bounds, exact tokens, missing choices and an explicit empty string. | Input locales and browser keyboard behavior |
| [Catalog entry](../../tests/state/catalog_parity.blood) | 44 states and 572 transitions compare direct orders with HTTP forms for open and closed schemas, placeholders, empty strings, command names, excess extensions and retries. [Command scenarios](../../tests/catalog/forms.blood) also verify replacement at the 128-field limit. | Arbitrary schemas, parallel writers and live browsers |
| [Order confirmation](../../tests/state/catalog_receipts.blood) and [request authority](../../tests/state/catalog_request.blood) | Check the form redirect and work count after an offering change, conflicting inputs, mixed command fields, suspension, principal permissions and tenant selection. | Real network loss and release-to-release receipt retention |
| [Catalog routing](../../tests/state/catalog_routing.blood) | Cover canonical and padded team creates and renames, duplicate detection, eight priority expressions and two ticket modes. | Additional CEL operators and concurrent writers |
| [Catalog availability](../../tests/state/catalog_availability.blood) | Check typed availability on creation and replacement through catalog listing and order intake. | Concurrent publication |
| [Catalog](../../tests/state/catalog_revision.blood) | Cover defaults, replay, key normalization, override scope and routing. [Numeric limits](../../tests/state/catalog_bounds.blood) adds checks covering adjacent positive and negative values around 2⁵³ at all four bounds. | Arbitrary schemas, other decimal scales and external GitOps tooling |

## Publish and fulfill orders

The [order entry model](../../tests/state/catalog_parity.blood) compares direct and form submissions on open and closed schemas, including extra fields, reserved names, placeholders and explicit empty strings. The [guard model](../../tests/state/catalog/guards.blood) checks policy edits, effective visibility and existing orders across replacement, removal and retry. These checks use bounded synthetic catalogs and exclude external fulfillment and simultaneous edits.

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Cancellation holds](../../tests/state/order_automation.blood) | Cover assessment and cancellation, five action stages, direct or reviewed access, and restart. [Encrypted reopen tests](../../tests/orders/automation.blood) check the audit chain and the effect of one in-flight provider result. | External delivery or a provider's account of the result |
| [Order settlement](../../tests/state/order_outcomes.blood) | All pairs of line outcomes. Settlement is independent of line order. Waiting siblings defer closure unless a rollback failed. | Provider receipts, authority and order scheduling |
| [Order dispatch](../../tests/state/orders/decision.blood) | Combine 11 points in a three-line order with two independent worker assignments and two provider changes. Forward work checks all pending lines. Cancellation reverses the last eligible change first. | Provider I/O, outstanding replies and lock acquisition |
| [Remaining providers](../../tests/state/later_binding.blood) | Cover three linked lines, two providers, four binding conditions, timing, restart and worker scope. The [dispatch and journal checks](../../tests/order_drift.blood) confirm that only the recorded change is reversed. | External completion after a missing reply |
| [Connector changes after dispatch](../../tests/state/order_drift.blood) | Combine seven edits, cancellation timing, review outcome and worker selection. [Reopen encrypted orders](../../tests/orders/recovery.blood) to compare reservations, journal evidence and service visibility before cancellation and after undo or retention. | Provider records, independent confirmation and larger dependency graphs |
| [Reserved names](../../tests/state/target_aliases.blood) | Vary alias creation, replacement and removal, a matching or unrelated reservation and a sibling edit. [Store reads](../../tests/orders/projection.blood) check addition, deletion, reversal and release. [Identity drift](../../tests/order_targets.blood) retains the provider result for review. | External provider state |
| [Order publication](../../tests/state/order_publication.blood) | Cover ADD conflicts, discovery retirement, [subscription queues](../../tests/orders/events.blood) and rollback. [Provider restoration](../../tests/orders/restoration.blood) crosses MODIFY/DELETE, partial/applied outcomes, duplicate timing and expired reports, checking conflicts, reservations, revision deltas, reopen and next dispatch; [HTTP reads](../../tests/orders/projection.blood) compare service content and validators after rename, expiry and restoration. | Independent provider observation after reservation, event transport and client caches |
| [Order execution](../../tests/state/fulfillment.blood) | Seven states and 19 edges over one remote line test serialized recovery, second claims, missing responses, application, refusal and operator review. Expiry (409), another actor and self-review (403) must leave both partitions unchanged. At most one dispatch, publication and target owner. | Remote provider behavior, actual outage timing and competing processes |
| [Order dependencies](../../tests/state/order_graph.blood) | Cover all six directed links between three lines, with and without a malformed reference. Creation rejects invalid references before ordering and runs prerequisites first. [Direct and site orders](../../tests/orders/dependencies.blood) exercise the input boundaries. | Larger graphs, service authorization and remote execution |

## Review releases and handle delayed replies

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Blueprint releases](../blueprint-releases.md#verify-a-change) | [Models](../../tests/state/blueprints/) cover manifest validation, publication, source ownership, type checking, readers and workspace decisions. | External catalog imports and third-party rule engines |
| [Approval workflow](../../tests/state/blueprints/workflow.blood) | 120 states and 2,400 edges: 15 graph shapes × four scenario choices × two eligibility values. Check [paths, type and release guards](../../tests/blueprints/workflow.blood) and [two-owner browser submissions](../../tests/workspace/workflows.blood) separately. | Arbitrary graphs, actual timers, provider calls, human independence and assistive technology |
| [Knowledge and catalog intent](../knowledge.md#verify-or-change-the-implementation) | [Ten models](../../tests/state/knowledge/) cover visibility, [workspace type filters](workspace.md#send-files-and-browse-records), reviewed publication and withdrawal, source links, spelling, passage selection, settings and confirmed catalog choices. | Real-world retrieval quality, arbitrary languages and identifying sensitive passages |
| [Delayed order replies](../orders.md#preserve-a-delayed-reply) | The [delayed reply model](../../tests/state/orders/delayed.blood) covers application/reversal, dispatch timing and worker/revision/receipt choices; [worker, journal and workspace scenarios](../../tests/orders/delayed/) cover expiry, actor separation, queue age, stale decisions, reversal retention and restart. A [second model](../../tests/state/orders/references.blood) checks Unicode proof and decision inputs around delayed evidence; a [worker race](../../tests/state/orders/competition.blood) tries definitive outcomes after no change, competing claim, report or human decision. | A provider’s actual state and lost replies before gateway commit |
| [Order review queue](../../tests/state/orders/queue.blood) | Combine journal moments with readers, including suspended access and missing elevation. Verify review rights, elapsed leases, closure, provider totals and unchanged storage. [Queue scenarios](../../tests/orders/queue) cover equal timestamps, protected purchases, retained reversals and session replacement. At 320px, check a 128-character item code wraps below the order and review status. | Provider truth, availability of an independent reviewer and concurrent pagination |
| [Order decisions](../../tests/state/workspace_orders.blood) | Pair attempts with a frozen application, reversal or partial reversal. Check administrator choices, worker independence, ownership, revision conflicts, guard rollback and replay. [Workspace HTTP scenarios](../../tests/workspace/orders.blood) follow order cancellation, recovery and time-boxed grants. | External provider truth, real browser behavior and simultaneous writers |
