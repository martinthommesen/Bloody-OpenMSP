# Check a single asset in the record store

Run the offline checks from the checkout root with the [pinned toolchain](../toolchain.md).

```sh
blood test tests/postgres/asset_detail.blood --engine native
blood test tests/state/record_asset_detail.blood --engine native
```

## Compare the two views

The [asset reader](../../adapters/database/postgres/asset_detail.blood) prepares a single `GetAsset` after command authorization and zone loading. Staff can omit the site. Starting at the asset's current space, the reader follows up to 16 distinct space IDs. A renamed floor must appear under its new name in `current_space_path`. The installation record must keep the original name.

A site viewer must name a site. The reader loads that site, the indexed grants for the exact actor and role, and any issuing grants referenced by matching rows. It accepts at most 64 grants per actor and role in one company, including expired and revoked grants, with at most one parent lookup per grant. A missing selection gives no rights. The reader skips space lookups for viewers.

The [asset handler](../../domains/assets/read.blood) checks the site, input, visibility and projection on the prepared records. An early stop in preparation still runs the handler. A storage failure aborts the read. The [site authority rules](../../domains/sites/authority.blood) check the period and issuing grant. A viewer cannot distinguish a missing asset from an inaccessible one.

## Check the evidence

The [native fixture](../../tests/postgres/asset_detail.blood) compares 21 responses with a fresh v25 store. It checks complete replies including consistency, or the exact fault, for staff, an assigned and an unassigned provider operator, requesters, clients and a different company. It includes a renamed location, stock, padded IDs, missing fields, unexpected input, site mismatches and stale sequence and epoch requests. Separate examples check grant identity, duplicates and the 64 to 65 boundary. Generated batches use seed `7641` for 32 trials with shared and distinct parent IDs.

The [state check](../../tests/state/record_asset_detail.blood) requires exhaustive `Proved` with 22 states and 242 generated edges. Each of two readers, a staff member and a delegated viewer, can retry or replace the private snapshot with any of 11 cases. The cases cover the original, revocation, exact expiry, suspension, a missing issuing grant, a missing room, retirement, a cycle, a different site and paths of 16 and 17 spaces. Returning to the original checks recovery. The prepared read and complete command must agree, preserve both partitions and meet the expected access or error outcome.

The model substitutes rows from memory. It excludes SQL, changing assignments during a read, simultaneous writers and import of damaged snapshots. Its altered layouts exercise command behavior on private copies only.

Run the [private database exercise](postgres-runner.md#exercise-the-private-database) on Linux for real storage evidence. The fixture stages the source in a fresh transaction, repeats the 21 comparisons against PostgreSQL and checks that the visible sealed records stay unchanged. Closing the session rolls back the transfer before the next fixture. The [site page trial](record-asset-trial.md) checks `ListAssets` separately. Neither exercise enables PostgreSQL for the local application or covers asset history or writes.
