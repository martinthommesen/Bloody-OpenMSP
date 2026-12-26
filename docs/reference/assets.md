# Purchases and physical assets

[Command reference](../reference.md) · [Receive and move equipment](../assets.md) · [Sites and access](organization.md#registersite)

Owners, administrators and operators manage the company's inventory. The `staff` route also admits clients at the command boundary, so the asset handler checks the narrower role list before returning commercial data, history or a saved write receipt. Clients and requesters can read selected installation details with a live `VIEW` grant and an explicit site.

## ImportAssetPurchase

Write · Access `staff` · Scope `tenant` · Retry `require_key`

Supply `source`, `purchase_ref`, `supplier`, `site_id`, `purchased_at`, `currency`, `amount_minor` and `evidence_reference`. Choose structured `lines` or a `csv` string in the [purchase format](../assets.md#purchase-format). Optionally set `received_at` when importing delivered units. Returns `purchase` and the new `assets`. The source and reference pair must be unique within the company.

## ReceiveAssetPurchase

Write · Access `staff` · Scope `tenant` · Retry `require_key`

Supply `purchase_id`, `site_id`, `expected_version`, `received_at`, `evidence_reference` and `lines`. Each delivery line names one original `line_number` and supplies a nonempty `units` array. Each unit requires a `serial` and accepts an optional `asset_tag`. Returns the updated `purchase` and only the new `assets`. An invalid unit rejects the whole delivery.

## GetAssetPurchase

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Supply `purchase_id` to read the `purchase`, including its original lines, amounts, ordered and received quantities and current version. Use `ListAssets` with the same ID to trace individual units.

## ListAssetPurchases

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Read a page of `purchases` in reverse creation order. Filter by the original `site_id` or `status` of `ORDERED`, `PARTIALLY_RECEIVED` or `RECEIVED`.

## GetAsset

Read · Access `any` · Scope `tenant` · Retry `read_only`

Send `asset_id` and optionally `site_id` to read the `asset`. Clients and requesters must name an authorized site. They see only equipment installed there, in service or under maintenance, with its identity, model, status, company, site and version.

## ListAssets

Read · Access `any` · Scope `tenant` · Retry `read_only`

Read a page of visible `assets` by ID. Filter on current `site_id`, `status`, `manufacturer` or `serial`. The same site and field restrictions apply as for `GetAsset`. Only inventory staff can filter by `purchase_id`. The server filters before counting and paging.

## TransitionAsset

Write · Access `staff` · Scope `tenant` · Retry `require_key`

Send `asset_id`, current `site_id`, `expected_version`, `action`, `reason`, `evidence_reference` and the [fields for that action](../assets.md#move-one-unit). Returns the updated `asset`. A move between sites requires an available unit and two active sites. Disposal requires a retired unit, method and certificate reference. [Detach linked equipment](../service-map.md#change-a-definition) before returning it to stock.

## SwapAssets

Write · Access `staff` · Scope `tenant` · Retry `require_key`

Supply `old_asset_id`, `site_id`, `expected_version`, `new_asset_id`, `new_asset_site_id`, `expected_new_version`, `reason` and `evidence_reference`. The replacement must be in stock and available for an immediate swap. Use a [reviewed plan](../replacements.md) for a signed site. A pending handover or an open plan also stops a direct swap. [Detach the outgoing unit](../service-map.md#change-a-definition) from any service resource before the swap. The outgoing unit goes to stock at the installation site or to the vendor if you supply `rma_reference`. Returns `old_asset`, `new_asset` and one `swap_id` for both history entries.

## ListAssetHistory

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Supply `asset_id` and optionally the current `site_id` to read a page of `events` in ascending asset version order. The receipt establishes the first placement. Each later event includes both placements, the actor, reason and evidence reference. Substitutions include the `swap_id` and `counterpart_asset_id`.
