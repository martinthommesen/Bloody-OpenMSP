# Check a single asset in the record store

Run the offline checks from the checkout root with the [pinned toolchain](../toolchain.md).

```sh
blood test tests/postgres/asset_detail.blood tests/postgres/asset_issuers.blood --engine native
blood test tests/state/record_asset_detail.blood --engine native
```

## Compare the two views

The [asset reader](../../adapters/database/postgres/asset_detail.blood) prepares a single `GetAsset` after command authorization and zone loading. Staff skip grant lookups and can omit the site. Starting at the asset's current space, the reader follows up to 16 distinct space IDs. A renamed floor must appear under its new name in `current_space_path`. The installation record must keep the original name.

A site viewer must name an active site. The [grant reader](../../adapters/database/postgres/site_grants.blood) checks the indexed grants for the exact actor and role in order. It accepts at most 64 grants for that subject in one company, including expired and revoked grants. A missing selection gives no rights. The reader skips space lookups for viewers.

Check the issuer only if the delegation matches this site, has started and has neither expired nor been revoked. Fetch each distinct issuer at most once. A required missing issuer gives 404. A revoked or expired issuer contributes no rights. Validate each live grant's rights before fetching a later issuer so the first error survives.

The reader and [asset handler](../../domains/assets/read.blood) check site access, declared fields and the required `asset_id` in that order before selecting the asset. The [site authority rules](../../domains/sites/authority.blood) check the period and issuing grant. When the asset plan returns `Done`, the handler still runs. A failure loading a required grant or asset aborts the read. The handler checks visibility before returning either view. A viewer cannot distinguish a missing asset from an inaccessible one.

## Check the evidence

The [native fixture](../../tests/postgres/asset_detail.blood) compares 21 responses with a fresh v25 store. It checks complete replies including consistency, or the exact fault, for staff, an assigned and an unassigned provider operator, requesters, clients and a different company. It includes a renamed location, stock, padded IDs, missing fields, unexpected input, site mismatches and stale sequence and epoch requests. Separate examples check grant identity, duplicates and 0, 1, 64 and 65 grants with shared and distinct issuer IDs. Count issuer lookups in 32 more generated trials with seed `7641`.

The [state check](../../tests/state/record_asset_detail.blood) requires exhaustive `Proved` with 52 states and 728 generated edges. Each of two readers, a staff member and a delegated viewer, can add or remove an unexpected `details` field, retry or select any of 13 snapshots. The snapshots cover the original, revocation of the issuer or child, a replacement starting the next second, exact expiry, suspension, a missing issuing grant, a missing room, retirement, a cycle, a different site and paths of 16 and 17 spaces. Returning to the original checks recovery. The prepared read and complete command must agree, preserve both partitions and meet the expected access or error outcome.

The model substitutes rows from memory. Repeat every request with a failure at the issuer lookup and again with one at the asset lookup. Only a current delegation on the active site may expose the issuer failure, including when the issuer itself has been revoked. Earlier refusals must stay unchanged. A valid asset lookup must surface its failure even if the room is also damaged. The model excludes SQL, changing assignments during a read, simultaneous writers and import of damaged snapshots.

Run the [private database exercise](postgres-runner.md#exercise-the-private-database) on Linux for real storage evidence. The fixture stages the source in a fresh transaction, repeats the 21 comparisons against PostgreSQL and checks that the visible sealed records stay unchanged.

In the same transaction the fixture writes an asset with `tenant_id` set to `west` at a new address owned by `acme`. Check five calls against this unreadable asset. With `details` present, staff and the delegated viewer must receive 400 for the unexpected field. A client without the grant must receive 403 first. Removing `details` must expose the owner mismatch as 409 for both authorized readers. Compare the records and memberships of `_provider` and `acme` and all transfer progress rows before and after the five calls. The check covers no West partition.

## Check the issuer boundary

The [issuer comparison](../../tests/postgres/asset_issuers.blood) also runs in this transaction. Require four complete v25 comparisons and four calls from a second viewer. The second viewer has a new delegated grant, authenticated membership and sealed count. Its new issuer record carries `west` inside an `acme` address. The fixture inserts new records without revising any imported grant.

| Request time | Original viewer | Second viewer |
| --- | --- | --- |
| Last second of the grant | `GetAsset` returns the summary. `ListAssets` returns one visible unit. | Both commands reach the issuer and return 409. |
| Exact end of the grant | Both commands return 403. | Both commands return 403 without fetching the issuer. |

The offline check separately requires an earlier malformed grant to produce its own 400 before a later issuer failure, an unexpected detail field or an invalid page token.

Compare both owners' records and memberships and all transfer progress rows across the eight calls. Close without committing. Check for an empty target on a fresh connection and verify the original source pin. The [site page trial](record-asset-trial.md) checks `ListAssets` separately. Neither exercise enables PostgreSQL for the local application or covers asset history or writes.
