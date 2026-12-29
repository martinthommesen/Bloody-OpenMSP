# Verify site inventory after a record transfer

A [ListAssets](../reference/assets.md#listassets) page needs the total visible to its caller before pagination. For the named-site [PostgreSQL comparison](../adr/0006-record-storage.md), use a fresh disposable database with [`record-qualification/7`](../../adapters/database/postgres/records.blood). Keep previous fixtures intact and import the verified synthetic v25 source again. The [schema](../../adapters/database/postgres/schema.sql) keeps asset memberships and their counts immutable. Only [node assertion counts](record-fact-counts.md) can change after import.

## Check both audiences

The [importer](../../adapters/database/postgres/bootstrap.blood) preserves the source's row order separately. The [site selections](../../adapters/database/postgres/asset_selection.blood) sort source ordinals by exact asset ID. For each site, require two sealed counts, including an explicit zero for each empty group.

| Group | Members in ascending ID order |
| --- | --- |
| Staff | Every asset assigned to the site |
| Viewer | Only assets in `INSTALLED`, `IN_SERVICE` or `MAINTENANCE` status |

A suspended site retains both groups. Membership alone grants no access. For a viewer, the [domain](../../domains/assets/read.blood) requires current access to an active site and limits the fields shown. An asset referencing an absent site, a padded site reference, an invalid status or an inconsistent owner or ID must stop the transfer.

The selection key encodes four fields together, `asset`, `site`, the exact site ID and the audience. Only the opaque selection address reaches SQL. Each asset adds one or two memberships. The database operator can observe member families, group sizes and repeated row identifiers. Allow memory for the source partition, the sorted ordinal list and the audience memberships during import.

## Check readback

The [verifier](../../adapters/database/postgres/verify_members.blood) derives the same groups from restored rows. Check every sealed count, the physical totals and the exact rows in order. Verification reads up to 500 members per page. A site can have more than 500 assets. A missing count differs from a sealed zero. On missing, reordered, substituted or surplus evidence, abandon the transaction. Correct the synthetic fixture and repeat the full transfer to a fresh target.

Run these checks from the checkout root. Let Blood select the engine for generated cases and keep the replay token on failure.

```sh
blood test tests/postgres/asset_selection.blood
blood test tests/state/record_asset_selection.blood --engine native
```

The [scenarios](../../tests/postgres/asset_selection.blood) check empty counts, shuffled IDs, page substitutions, malformed source records and correction without altering the original row order.

Require an exhaustive `Proved` verdict for [RecordAssetSelections](../../tests/state/record_asset_selection.blood) over 48 states and 576 transitions. One installed unit stays at the active site. Vary the second unit across eight statuses, the active site, a suspended site or an absent site, and both source orders. Change either input, repeat a choice or reverse the order. Compare both audiences with independently specified ordinals, reject an absent site and preserve the source on every check.

The model excludes SQL, authorization, concurrent edits, recovery and timing. Use the [private database exercise](postgres-runner.md#exercise-the-private-database) for storage evidence. These selections cover a frozen inventory. A future writer that moves a unit or changes its status must maintain the affected memberships and counts in the same transaction.
