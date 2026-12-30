# Compare ordered company lists

Use this check when changing access, pagination or import order for a whole company collection. The normal command path reads the local v25 store. The [private PostgreSQL comparison](../adr/0006-record-storage.md) reads the same synthetic data through an index. Neither path can use a collection count to grant access.

| Command | Required access | Stored family | Reply field |
| --- | --- | --- | --- |
| [ListConnectorBindings](../reference/delivery.md#listconnectorbindings) | Administrator | `binding` | `bindings` |
| [ListPartyRoles](../reference/organization.md#listpartyroles) | Administrator | `role` | `party_roles` |
| [ListSlaPolicies](../reference/coverage.md#listslapolicies) | Staff | `sla_policy` | `sla_policies` |
| [ListBusinessCalendars](../reference/coverage.md#listbusinesscalendars) | Staff | `calendar` | `calendars` |
| [ListAgreementParties](../reference/agreements.md#listagreementparties) | Owner with an explicit company | `agreement_party` | `parties` |
| [ListTenantBlueprintOverrides](../reference/fulfillment.md#listtenantblueprintoverrides) | Operations | `override` | `overrides` |

## Check the reply

Authorize the caller and check the requested consistency point before reading the list. Keep disabled records in their original positions. The [domain contract](../../domains/company_lists.blood) defines each family and reply field. Only `ListAgreementParties` rejects an undeclared field before decoding the page. A `name` field on the other five calls does not filter the result.

Expect the full `page.total_count` even beyond the last row. Resume with the returned `page.next_page_token` as `page.page_token`. A nonempty token takes precedence over `page.offset`. An empty token uses the offset. Check the reply’s `consistency` and confirm that neither a refusal nor a retry changes the store. A [TMF669 detail](record-published-detail.md#compare-a-party-role) still returns one authorized role.

## Check the index

Use a [fresh target](stage-lab.md) with `record-qualification/12`. Each owner, including the provider and a company with no local partition, gets six authenticated company counts and a separate [hub count](record-members.md). The importer records one ordinal per list row in source order. Replacing a row in place preserves its position. A missing count is a conflict even when no rows match.

After the common transaction checks, the [reader](../../adapters/database/postgres/company_lists.blood) fetches one count and, for a nonempty page, one range of at most 500 memberships. A sealed body larger than 16,384 bytes requires an extra lookup. A page may need one such lookup. If two or more bodies would need one, the reader rejects the page with 400 `request a smaller page for large records` before fetching any deferred body. Retry from the same position with `page.page_size` set to 1. [Full reconciliation](record-members.md) still checks every body.

## Run the checks

From the checkout root with the [pinned toolchain](../toolchain.md), run the offline checks first.

```sh
blood test tests/state/company_lists.blood tests/state/record_company_windows.blood tests/postgres/company_lists.blood --engine native
```

Require six passing tests without skips or refusals. Each model requires a nonempty exhaustive `Proved` result.

| Model | States | Transitions | Invariant and bounds |
| --- | ---: | ---: | --- |
| [CompanyListModel](../../tests/state/company_lists.blood) | 54 | 486 | For six commands and nine input shapes, check source order, reply fields, page controls and error precedence. Try every input after each attempt. |
| [CompanyWindowModel](../../tests/state/record_company_windows.blood) | 432 | 5,616 | For the same commands cross 0, 1 or 3 rows with four readers and six queries. Change one dimension at a time. Check access and compare the projected page, full count and position with v25. |
| [CompanyBodyModel](../../tests/state/record_company_windows.blood) | 9 | 54 | For each pair of inline, deferred or malformed rows, replace either row with any shape. Refuse damaged projections and a second deferred body. Permit a smaller retry. |

These models exclude SQL, transport, concurrent changes and authentication. Native controls also exercise the default of 100 and cap of 500 with 501 policies, a missing count, incorrect ordinals and a mismatched family.

Run the [ordinary private comparison](postgres-runner.md#exercise-the-private-database) on a disposable database. The [fixture](../../tests/postgres/company_lists.blood) compares 42 outcomes with v25, including 25 replies, eight invalid requests, eight denials and one conflict. A separate request at offset 1 returns both large bindings on v25. Require the PostgreSQL refusal for that page, then check each binding at page size 1. A mixed page with one inline and one deferred body must succeed. Both the source snapshot and staged progress must remain unchanged. The comparison rolls back before the durable alarm fixture starts.
