# Compare published work, alarm and party role details

The [TMF reader](../../adapters/tmf/read.blood) passes a typed lookup alongside the collection command. The private PostgreSQL comparison checks the [saved row](../../application/details.blood) that the reader receives before rendering an HTTP response.

| Collection command | Required access | Expected result |
| --- | --- | --- |
| [ListWorkItems](../reference/workspace.md#listworkitems) | `any` | Resolve an exact ID or display key. Hidden work and a different work kind both return 404. |
| [ListAlarms](../reference/incidents.md#listalarms) | `operations` | Resolve the exact alarm ID. A client cannot read the alarm even when authorized to request work. |
| [ListPartyRoles](../reference/organization.md#listpartyroles) | `admin` | Return the exact current grant for a TMF669 detail. A manual grant and a SCIM group grant for the same subject can have different IDs. |

An empty ID in a typed detail returns 403 after authorization and consistency checks. A real collection request omits the lookup. Spaces are significant in a detail key. The [source transaction](../../adapters/database/transactions.blood) authorizes the caller before reading the detail and returns before loading time zones. This preserves saved timer values. [GetWorkItem](record-work-detail.md) projects running timers at the time of the request.

## Run the offline checks

```sh
blood test tests/postgres/published_detail.blood tests/state/record_published_detail.blood tests/postgres/order_progress.blood --engine native
blood test tests/postgres/party_detail.blood tests/state/record_party_detail.blood tests/tmf/party_detail.blood --engine native
```

The [scenario](../../tests/postgres/published_detail.blood) opens a trouble ticket, problem, change and service order. It checks both key forms against each requested kind. Eight of the 32 combinations must succeed.

Require an exhaustive `Proved` result for 50 states and 750 generated edges in the [model](../../tests/state/record_published_detail.blood). An operator, client, reporter, other requester and auditor can each retry any of ten references. Seven work references cover one public ticket by ID and display key, tenant and MSP visibility, a wrong kind, padding and an empty key. The three alarm references use an exact, padded or empty ID.

The model supplies selected rows from a frozen partition and compares the row or full fault with the authorized source. It checks the saved ticket two hours after opening, the directory, the sequence and the absence of new journal entries and receipts.

Run [PublishedWork](../../tests/state/record_published_detail.blood) once per saved work kind. Require exhaustive `Proved` with 16 states and 96 generated edges for **each** run. Select any of the four [published work collections](../../domains/integrations/resources.blood), including a repeat, switch between the original ID and display key, or switch between an operator and a worker. Across the four runs require eight exact rows, 24 wrong-kind faults (404) and 32 worker denials (403). A denied worker must load no work row. Check the requested key and kind, unchanged input, directory, sequence and journal head, and no new entries or receipts. Both models use frozen partitions and exclude SQL and provider shifts.

## Compare the private database

The fresh [Linux database exercise](postgres-runner.md#exercise-the-private-database) compares 14 reads on the alarm fixture. Check that an operator in another company cannot read the first company's ticket and that the same display key resolves to a different ticket under that operator's own support lease. A blank time zone on one internal detail request detects accidental [zone loading](../../adapters/clock/inputs.blood). The test compares [sealed records](../../tests/postgres/progress.blood) across all three company scopes before and after the reads.

### Check service orders, changes and problems

Run the [ordinary read controls](postgres-runner.md#check-the-temporary-comparisons). The [dispatch fixture](../../tests/postgres/order_progress.blood) creates a service order (TMF641), change (TMF655), problem (TMF656) and separate ticket through v25. It claims one dispatch without contacting the provider. Use the saved rows after that claim. The same transfer checks 17 dispatch progress requests, then [12 published work requests](../../tests/postgres/published_detail.blood) for the order, change and problem. The ticket is used only for the [write checks](record-commands.md#check-order-dispatch-progress) that follow.

For each work item the operator must receive the complete saved row by both ID and display key. Look up the order key as a change, the change key as a problem and the problem key as an order. Each must give 404. The dispatch worker must get 403 for the matching collection and ID. Compare all six rows and six complete faults with v25 using the [staged command](../../tests/postgres/inventory_detail.blood). Check the source snapshot, both owners’ records and memberships and all three progress rows before and after the work reads. Verify an empty target after rollback and recheck the original snapshot.

The timing controls omit this dispatch fixture. These checks exclude HTTP rendering, list pagination, concurrent changes and timing.

## Compare a party role

The [record handler](../../adapters/database/postgres/transactions.blood) pairs the role selector with `ListPartyRoles`. Without a selector, administrators can [page the company’s roles](record-company-lists.md). Role writes remain outside the comparison. A missing key gives 404. To distinguish a lost row from one that never existed, [reconcile the complete transfer](verify-stage.md).

Require exhaustive `Proved` for [RoleDetail](../../tests/state/record_party_detail.blood) over 150 states and 2,400 transitions. A company administrator, owner selecting that company, operator, client and another company's administrator each try six keys. Select a revised manual grant, a group grant, a revoked grant, a padded key, an empty key or an unknown key. Repeat each under current access, a suspended company, a future sequence, a wrong epoch or a malformed minimum. Each transition changes one choice or repeats it.

Compare the selected row or complete fault with the local handler. An authorized hit must return just the saved row. Rejections must load no role. Check the input, directory, sequence and journal head and require no new entries or receipts. The model simulates a point lookup on one frozen snapshot. It excludes support leases, SQL, revocation in flight and HTTP rendering.

Use the [HTTP test](../../tests/tmf/party_detail.blood) to check the local TMF669 response. The role name may be empty. Verify the public subject and role IDs, location and ETag. A matching conditional request must succeed with 304 only after checking access and finding the grant. A missing grant still returns 404 and a caller without access gets 403.

The [database comparison](../../tests/postgres/party_detail.blood) shares the [provisional inventory transfer](record-inventory-detail.md) in both ordinary and timing controls. Require two exact grants, two misses and three denials. An operator, an administrator from another company and an empty typed ID all receive 403. Check the sealed records and transfer markers before closing the session. The timing samples exclude this comparison.
