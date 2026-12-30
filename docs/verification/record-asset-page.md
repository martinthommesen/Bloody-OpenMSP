# Check a page of equipment at one site

The private PostgreSQL comparison covers [ListAssets](../reference/assets.md#listassets) with one `site_id` and an optional `page`. The [transaction boundary](../../adapters/database/postgres/transactions.blood) rejects company-wide searches and filters on status, manufacturer, serial, purchase or space. Use the [full command](../../domains/assets/read.blood) for those searches.

## Which units count

The [reader](../../adapters/database/postgres/asset_page.blood) checks the site after current command authorization. Staff skip grant selection and can inspect all units, including stock at a suspended site. A client or requester needs a current [view grant](../../domains/sites/authority.blood) at an active site. For viewers, the reader checks a [required issuer](record-asset-detail.md#check-the-issuer-boundary) even on a request past the last page. It skips the issuer when the child has been revoked, has yet to start or has reached its end. Viewers receive summaries of installed, in-service and maintenance units.

Each site has separate sealed counts for staff and viewers, including zero for an empty selection. For staff, a missing site with no count gives an empty page. If the site and the selected count disagree about the site's existence, expect 409. A viewer without access receives 403 before the reader checks the count or page token.

The [page range](../../kernel/state.blood) uses the visible total. The default size is 100 and the maximum is 500. A nonempty page token takes precedence over the offset. An authorized reader who supplies a nonnumeric token such as `not-a-number` receives 400. The [membership query](../../adapters/database/postgres/membership.blood) fetches just that range. IDs must increase in the same order as the full list. If a member repeats, belongs elsewhere or fails visibility, discard the entire page.

## Verify the projection

Run the [model and scenarios](../../tests/state/record_asset_page.blood) from the checkout root.

```sh
blood test tests/state/record_asset_page.blood --engine native
```

Require an exhaustive `Proved` result for 168 states and 2,856 generated edges. Each state can retry or change one of three inputs.

| Input | Cases |
| --- | --- |
| Reader | Company operator, assigned provider operator, client with a direct grant, requester with delegated access |
| Access | Current, issuer revoked, child revoked, replacement scheduled for the next second, grants and assignment at exact expiry, populated site suspended |
| Page | First, continuation with conflicting offset, overlapping offset, past the end, malformed token, empty second site, nonexistent site |

The populated site has four units, three visible to a site viewer. The requester also has independent access at the empty site. Compare the complete response or fault with the full command, including continuation, consistency and field restrictions. Repeat with a fault at the issuer lookup. Only the delegated reader with a current child at the populated active site should reach that fault, including when the issuer itself has been revoked. Check that neither source partition changed.

Separate scenarios cover 500 and 501 synthetic units in reverse ID order, inconsistent counts, damaged pages and a corrected retry. The model substitutes source positions for SQL. Run the [asset trial](record-asset-trial.md) with the [private database exercise](postgres-runner.md#exercise-the-private-database) for SQL coverage.

The page limit bounds returned rows. These checks establish no limit on total site inventory, peak memory or query latency. They exclude concurrent edits and changes to asset membership after import.
