# Check a single asset in the record store

Run the offline checks from the checkout root with the [pinned toolchain](../toolchain.md).

```sh
blood test tests/postgres/asset_detail.blood --engine native
blood test tests/state/record_asset_detail.blood --engine native
```

## Compare the two views

The [asset reader](../../adapters/database/postgres/asset_detail.blood) prepares a single `GetAsset` after command authorization and zone loading. Staff can omit the site. Starting at the asset's current space, the reader follows up to 16 distinct space IDs. A renamed floor must appear under its new name in `current_space_path`. The installation record must keep the original name.

A site viewer must name a site. The reader loads that site, the indexed grants for the exact actor and role, and any issuing grants referenced by matching rows. It accepts at most 64 grants per actor and role in one company, including expired and revoked grants, with at most one parent lookup per grant. A missing selection gives no rights. The reader skips space lookups for viewers.

The reader and [asset handler](../../domains/assets/read.blood) check site access, declared fields and the required `asset_id` in that order before selecting the asset. The [site authority rules](../../domains/sites/authority.blood) check the period and issuing grant. If preparation stops early, the handler still runs and returns the original fault. For a selected asset, a storage failure aborts the read. The handler checks visibility before returning either view. A viewer cannot distinguish a missing asset from an inaccessible one.

## Check the evidence

The [native fixture](../../tests/postgres/asset_detail.blood) compares 21 responses with a fresh v25 store. It checks complete replies including consistency, or the exact fault, for staff, an assigned and an unassigned provider operator, requesters, clients and a different company. It includes a renamed location, stock, padded IDs, missing fields, unexpected input, site mismatches and stale sequence and epoch requests. Separate examples check grant identity, duplicates and the 64 to 65 boundary. Generated batches use seed `7641` for 32 trials with shared and distinct parent IDs.

The [state check](../../tests/state/record_asset_detail.blood) requires exhaustive `Proved` with 44 states and 528 generated edges. Each of two readers, a staff member and a delegated viewer, can add or remove an unexpected `details` field, retry or select any of 11 snapshots. The snapshots cover the original, revocation, exact expiry, suspension, a missing issuing grant, a missing room, retirement, a cycle, a different site and paths of 16 and 17 spaces. Returning to the original checks recovery. The prepared read and complete command must agree, preserve both partitions and meet the expected access or error outcome.

The model substitutes rows from memory. It repeats each request with a fault at the asset lookup. Earlier refusals must stay unchanged. A valid lookup must surface that fault even if the room is also damaged. The model excludes SQL, changing assignments during a read, simultaneous writers and import of damaged snapshots.

Run the [private database exercise](postgres-runner.md#exercise-the-private-database) on Linux for real storage evidence. The fixture stages the source in a fresh transaction, repeats the 21 comparisons against PostgreSQL and checks that the visible sealed records stay unchanged.

In the same transaction the fixture writes an asset with `tenant_id` set to `west` at a new address owned by `acme`. Check five calls against this unreadable asset. With `details` present, staff and the delegated viewer must receive 400 for the unexpected field. A client without the grant must receive 403 first. Removing `details` must expose the owner mismatch as 409 for both authorized readers. Compare the records and memberships of `_provider` and `acme` and all transfer progress rows before and after the five calls. The check covers no West partition.

Closing the session rolls back the transfer and the extra row before the next fixture. The [site page trial](record-asset-trial.md) checks `ListAssets` separately. Neither exercise enables PostgreSQL for the local application or covers asset history or writes.
