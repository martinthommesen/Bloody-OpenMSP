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
| [Form values](../../tests/state/catalog_numbers.blood) and [choices](../../tests/state/catalog_choices.blood) | 42 states and 380 edges compare rendered controls, HTTP submission and direct orders for numeric bounds, exact tokens, missing choices and an explicit empty string. | Input locales and browser keyboard behavior |
| [Order confirmation](../../tests/state/catalog_receipts.blood) and [request authority](../../tests/state/catalog_request.blood) | 36 states and 316 edges. Check the form redirect and work count after an offering change, conflicting inputs, mixed command fields, suspension, principal permissions and tenant selection. | Real network loss and release-to-release receipt retention |
| [Catalog routing](../../tests/state/catalog_routing.blood) | 64 states and 704 edges for canonical and padded team creates and renames, duplicate detection, eight priority expressions and two ticket modes. | Additional CEL operators and concurrent writers |
| [Catalog availability](../../tests/state/catalog_availability.blood) | 32 states and 320 edges check typed availability on creation and replacement through catalog listing and order intake. | Concurrent publication |
| [Catalog](../../tests/state/catalog_revision.blood) | 32 states and 224 edges for defaults, replay, key normalization, override scope and routing. [Numeric limits](../../tests/state/catalog_bounds.blood) adds 32 states and 224 edges checking adjacent positive and negative values around 2⁵³ at all four bounds. | Arbitrary schemas, other decimal scales and external GitOps tooling |

## Publish and fulfill orders

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Cancellation holds](../../tests/state/order_automation.blood) | 40 states and 320 edges cover assessment and cancellation, five action stages, direct or reviewed access, and restart. [Encrypted reopen tests](../../tests/orders/automation.blood) check the audit chain and the effect of one in-flight provider result. | External delivery or a provider's account of the result |
| [Order settlement](../../tests/state/order_outcomes.blood) | All 121 pairs of line outcomes and 1,331 transitions. Settlement is independent of line order. Waiting siblings defer closure unless a rollback failed. | Provider receipts, authority and order scheduling |
| [Order dispatch](../../tests/state/orders/decision.blood) | 176 states and 2,640 transitions combine 11 points in a three-line order with two independent worker assignments and two provider changes. Forward work checks all pending lines. Cancellation reverses the last eligible change first. | Provider I/O, outstanding replies and lock acquisition |
| [Remaining providers](../../tests/state/later_binding.blood) | 32 states and 224 transitions cover three linked lines, two providers, four binding conditions, timing, restart and worker scope. The [dispatch and journal checks](../../tests/order_drift.blood) confirm that only the recorded change is reversed. | External completion after a missing reply |
| [Connector changes after dispatch](../../tests/state/order_drift.blood) | 56 states and 560 edges combine seven edits, cancellation timing, review outcome and worker selection. [Reopen encrypted orders](../../tests/orders/recovery.blood) to compare reservations, journal evidence and service visibility before cancellation and after undo or retention. | Provider records, independent confirmation and larger dependency graphs |
| [Reserved names](../../tests/state/target_aliases.blood) | 24 states and 144 edges vary alias creation, replacement and removal, a matching or unrelated reservation and a sibling edit. [Store reads](../../tests/orders/projection.blood) check addition, deletion, reversal and release. [Identity drift](../../tests/order_targets.blood) retains the provider result for review. | External provider state |
| [Order publication](../../tests/state/order_publication.blood) | 56 states and 560 edges cover ADD conflicts, discovery retirement, [subscription queues](../../tests/orders/events.blood) and rollback. [Provider restoration](../../tests/orders/restoration.blood) crosses MODIFY and DELETE with partial and applied outcomes, duplicate timing and expired reports. It checks conflicts, reservations, revision deltas, reopen and the next dispatch. [HTTP reads](../../tests/orders/projection.blood) compare service content and opaque validators after a rename, expiry and restoration. | Independent provider observation after reservation, event transport and client caches |
| [Order execution](../../tests/state/fulfillment.blood) | Seven states and 19 edges over one remote line. Reopen a serialized partition and test second claims, actor mismatch, expiry, missing responses, application, refusal and operator review. At most one dispatch, publication and target owner. | Remote provider behavior, actual outage timing and competing processes |
| [Order dependencies](../../tests/state/order_graph.blood) | 128 states and 896 edges cover all six directed links between three lines, with and without a malformed reference. Creation rejects invalid references before ordering and runs prerequisites first. [Direct and site orders](../../tests/orders/dependencies.blood) exercise the input boundaries. | Larger graphs, service authorization and remote execution |

## Review releases and handle delayed replies

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Blueprint releases](../blueprint-releases.md#verify-a-change) | [Six models](../../tests/state/blueprints/) cover 600 states and 7,904 edges across manifest validation, publication, source ownership, type checking, readers and workspace decisions. | External catalog imports and third-party rule engines |
| [Knowledge and catalog intent](../knowledge.md#verify-or-change-the-implementation) | [Nine models](../../tests/state/knowledge/) cover 570 states and 7,664 edges across visibility, reviewed publication and withdrawal, source links, spelling, passage selection, settings and confirmed catalog choices. | Real-world retrieval quality, arbitrary languages and identifying sensitive passages |
| [Delayed order replies](../orders.md#preserve-a-delayed-reply) | [168 states and 3,528 edges](../../tests/state/orders/delayed.blood) combine application or reversal, six dispatch timings and fourteen worker, revision or receipt choices. An owner with the original worker’s actor ID passes command authorization. Both the progress read and the delayed reply still return 403 without changing tenant or directory data. The model also rejects a malformed owner. The [worker, journal and workspace scenarios](../../tests/orders/delayed/) cover expiry, actor separation, queue age, stale decisions, reversal retention and restart. A [second model](../../tests/state/orders/references.blood) checks Unicode proof and decision inputs before and after delayed evidence across 28 states and 420 edges. A [worker race](../../tests/state/orders/competition.blood) explores four states and 16 transitions. At each state it tries three definitive outcomes after no change, a competing claim, a report or a human decision. | A provider’s actual state and lost replies before gateway commit |
| [Order review queue](../../tests/state/orders/queue.blood) | 110 states and 2,310 edges combine ten journal moments with eleven readers, including suspended access and missing elevation. Verify review rights, elapsed leases, closure, provider totals and unchanged storage. [Queue scenarios](../../tests/orders/queue) cover equal timestamps, protected purchases, retained reversals and session replacement. At 320px, check a 128-character item code wraps below the order and review status. | Provider truth, availability of an independent reviewer and concurrent pagination |
| [Order decisions](../../tests/state/workspace_orders.blood) | 51 states and 1,020 edges pair 17 attempts with a frozen application, reversal or partial reversal. Check administrator choices, worker independence, ownership, revision conflicts, guard rollback and replay. [Workspace HTTP scenarios](../../tests/workspace/orders.blood) follow order cancellation, recovery and time-boxed grants. | External provider truth, real browser behavior and simultaneous writers |
