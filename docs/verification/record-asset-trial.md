# Compare inventory pages for one site

Run the [offline comparison](../../tests/postgres/asset_page.blood) from the checkout root with the [pinned compiler](../toolchain.md). This test uses an encrypted v25 store on a simulated disk.

```sh
blood test tests/postgres/asset_page.blood --engine native
```

The private record adapter accepts [ListAssets](../reference/assets.md#listassets) for a named site with an optional page. This trial uses the purchase and placement results to predict each visible row, its position and the page metadata before comparing the two databases.

## Check the inventory

The [asset fixture](../../tests/postgres/asset_detail.blood) starts with one installed unit and one spare. A second [purchase](../reference/assets.md#importassetpurchase) brings two more units, followed by [delivery](../reference/assets.md#receiveassetpurchase) of the last three. The trial installs three of the new units, puts one of those three into service and transfers a spare to the annex. Another spare sorts between visible units by asset ID.

| Site | Staff | Site viewer |
| --- | --- | --- |
| Studio | Six full records | Four summaries through a delegated grant |
| Annex | One spare | Zero visible units |
| Vacant | Zero units | Zero with company-wide access, 403 without a grant |
| Unregistered | Zero units | 403 |

Check the two-unit pages in ID order. The offset can overlap a previous page. Token `2` must override the largest possible offset. A past-end page retains the visible total and has no continuation. A client with a matching grant gets summaries too. Purchase references, costs and custody details must stay out of summaries.

The fixture compares 15 successful reads and eight refusals. The token `not-a-number` returns 400 for an authorized viewer. Changing the viewer's role defeats the grant and must return 403 before parsing that token. A different company and a grant at its exact one-hour expiry also receive 403. A sequence ahead of the store or a replaced epoch must return 409. The source snapshot must remain unchanged.

## Exercise PostgreSQL

Run the [private database exercise](postgres-runner.md#exercise-the-private-database) on Linux. Before installing the durable fixture, the [read controls](../../tests/postgres/read_controls.blood) import this source into a separate transaction. Require all 23 replies to match v25, including consistency or the exact fault. The seven staff memberships and four viewer memberships must be present. The visible sealed records and membership rows must stay unchanged across the reads.

The earlier [issuer comparison](record-asset-detail.md#check-the-issuer-boundary) uses its own smaller inventory and transaction. Its eight calls are separate from these 23 page comparisons.

The final control here inserts a sealed zero count for the unregistered site. The same staff read must now return 409 and the [membership check](../../adapters/database/postgres/verify_members.blood) must reject the surplus count. Closing the session rolls back the import and that control together.

See the [page model](record-asset-page.md) for the finite scope and page-size boundaries. This small comparison does not measure query time, simulate concurrent changes or exercise asset writes on PostgreSQL.
