# Check detail selections after a PostgreSQL transfer

Use a fresh, empty [qualification schema](../../adapters/database/postgres/schema.sql) and a verified synthetic v25 source. Keep earlier databases intact. The `work.members` table accepts 15 families. Alarms, subscriptions, assets and [timeline entries](record-timeline.md) account for four and [company lists](record-company-lists.md) add six. The five detail families below give six kinds of selection because assertions have separate groups for node observations and outgoing relationships.

The `openmsp` role can read and insert memberships only for the selected tenant. It can update only the `revision` and `sealed` columns on that tenant’s `alarm`, `position`, `delivery`, `fact_count` and `timeline_count` rows in `work.records`.

## Compare candidates with the source

Run these checks from the checkout root with the [pinned toolchain](../toolchain.md).

```sh
blood test tests/postgres/detail_index.blood --engine native
blood test tests/state/record_detail_index.blood --engine native
```

The [index](../../adapters/database/postgres/detail_index.blood) groups rows within one owner. Each detail selection uses an encoded pair of family and key. Alarm filters use three fields, [site asset selections](../../adapters/database/postgres/asset_selection.blood) use four and the hub list uses a fixed name. The database sees an opaque selection ID, the member family and the position. It can observe group sizes.

| Family | Key | Limit per owner and key |
| --- | --- | --- |
| `subject` | Tenant-specific email hash | One profile. A missing email hash creates no selection. Refuse malformed or repeated hashes and an erased profile that still carries one. |
| `work_item` | Exact display key | One ticket. Reject a duplicate even if the source lookup points to the last ticket. |
| `node` | Digest of `sid_uri` | 500 stored nodes |
| `assertion` without a predicate | Digest of `subject_uri` | 500 node observations, including future facts and retirements |
| `assertion` with a predicate | `outgoing` and the digest of `subject_uri` encoded as two parts | 500 [outgoing observations](record-assertion-history.md), including withdrawals |
| `site_grant` | Encoded pair of subject and role | 64 grants, including company-wide, expired and revoked grants |

Keep the [v25 lookup rules](../../kernel/indexed_reads.blood). Resolve an exact work ID before looking up its display key. Preserve source order within each subject family and check the requested identity during projection. A digest only selects candidates. Apply [current authority](../../domains/sites/authority.blood) to grants, including the parent of a delegated grant. Membership alone grants no access.

## Verify and recover

Run the [private database comparison](postgres-runner.md#exercise-the-private-database) to exercise [import](../../adapters/database/postgres/bootstrap.blood) and [readback](record-order.md). Import seals a count for each populated detail selection and binds every position to its owner, selection and row. A key with no candidates has no detail selection. The [hub count](record-members.md) and [both asset counts for each site](record-asset-selection.md) remain mandatory even when zero.

The [verifier](../../adapters/database/postgres/verify_members.blood) derives the selections again from the restored rows. Require exact physical totals, authenticated counts and complete documents. Check detail candidates in source order and site assets in asset ID order. On a missing, substituted or surplus member, an invalid key or a list over its limit, abandon the transaction. Correct the synthetic source or use a fresh target and repeat the complete transfer. Never truncate a selection to qualify it.

The [model](../../tests/state/record_detail_index.blood) requires a nonempty exhaustive `Proved` result over 48 states and 384 transitions. Each of the six selections starts with one candidate and an unrelated row. Every state can retry with one candidate, a repeated or different key, a missing, blank, padded or non-text field, or a foreign owner. The production grouping must preserve the exact ordinals on success, reject invalid or ambiguous input and leave the partition unchanged.

The [native scenarios](../../tests/postgres/detail_index.blood) check each family limit and the next candidate, a corrected retry, reversed facts, separate node and outgoing selections and two roles for one subject. The finite model excludes SQL execution, concurrent writes, larger histories and authorization decisions. These checks establish no production capacity or timing bound.
