# Purchases and physical assets

[Command reference](../reference.md) · [Receive and move equipment](../assets.md) · [Sites and access](organization.md#registersite)

Owners, administrators and operators manage the company's inventory. The `staff` route also admits clients at the command boundary, so the asset handler checks the narrower role list before returning commercial data, history or a saved write receipt. Clients and requesters can read selected installation details with a live `VIEW` grant and an explicit site. A keyed retry belongs to the original actor, role, company and operation. If a unit has moved since the write, the saved response also requires its current site to be active. The order and purchase receipts stay at the original site.

## PreviewAssetPurchase

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Supply `source`, `purchase_ref`, `supplier`, active `site_id`, `purchased_at`, `currency`, `amount_minor`, `evidence_reference`, `expected_quantity` and `expected_received_quantity`. Choose structured `lines` or a `csv` string in the [purchase format](../assets.md#purchase-format). Supply `received_at` exactly when receiving units. The company must never have recorded this source and reference pair.

Returns the projected `purchase`, incoming `units`, a `preview` of checked quantities and values, a SHA-256 source digest and a `review_token`. The preview creates no purchase, units, receipts or journal entries.

## ImportAssetPurchase

Write · Access `staff` · Scope `tenant` · Retry `require_key`

After checking [PreviewAssetPurchase](#previewassetpurchase), send its unchanged fields, returned `review_token` and an idempotency key. The server repeats the checks under the same actor and role at the same active site revision. Returns `purchase`, newly received `assets` and the immutable `receipt` for this order. No inventory is created for units that have yet to arrive.

## PreviewAssetDelivery

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Supply `purchase_id`, the original `site_id`, current `expected_version`, `received_at`, a new `evidence_reference` for this purchase and the `expected_quantity` in this delivery. Optionally supply `amount_minor` for this delivery alone. Choose `lines` or [delivery CSV](../assets.md#delivery-csv). Each structured line names one original `line_number` and supplies a nonempty `units` array. Each unit requires a `serial` and accepts an optional `asset_tag`.

Returns `purchase`, `units`, `preview` and `review_token`. Values use the original unit prices. A changed version, duplicate reference, duplicate identity or excess quantity prevents posting the batch.

## ReceiveAssetPurchase

Write · Access `staff` · Scope `tenant` · Retry `require_key`

Send the unchanged [PreviewAssetDelivery](#previewassetdelivery) input with `review_token` and an idempotency key. Returns the updated `purchase`, only the new `assets` and the delivery `receipt`. A rejected unit leaves the entire order, inventory and receipts unchanged. After a lost response, retry with the identical request and key.

## GetAssetPurchase

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Supply `purchase_id` and its original active `site_id`. Returns `purchase` with its lines, ordered and received amounts and quantities, status and version. The `receipts` are newest first and include source digest, controls, accepted asset IDs, evidence reference, operator and server recording time. The service verifies the original acquisition details independently of later custody moves. Use `ListAssets` with the same purchase ID to trace units.

## ListAssetPurchases

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Supply the original active `site_id`. Filter by `source`, `purchase_ref`, or `status` of `ORDERED`, `PARTIALLY_RECEIVED` or `RECEIVED`. Source and reference use the same case-insensitive matching as duplicate detection. Returns a page of `purchases`, newest first with ascending ID for ties.

## GetAsset

Read · Access `any` · Scope `tenant` · Retry `read_only`

Send `asset_id` and optionally `site_id` to read the `asset`. Clients and requesters must name an authorized site. They see only equipment installed there, in service or under maintenance, with its identity, model, status, company, site and version. For a unit in a [site space](../spaces.md), staff see `asset.space_path` as it was at placement and `current_space_path` with today's labels.

For staff, `asset.installation_version` identifies the installation that [handover](readiness.md#getsitereadiness) tracks across maintenance. When absent, the installation uses `asset.version`. Always use the current `asset.version` for movement or replacement.

## ListAssets

Read · Access `any` · Scope `tenant` · Retry `read_only`

Read a page of visible `assets` by ID. Filter on current `site_id`, `status`, `manufacturer` or `serial`. The same site and field restrictions apply as for `GetAsset`. Inventory staff can filter by `purchase_id` or by `site_id` and `under_space_id` to include a space and its descendants. The server filters before counting and paging.

## TransitionAsset

Write · Access `staff` · Scope `tenant` · Retry `require_key`

Send `asset_id`, current `site_id`, `expected_version`, `action`, `reason`, `evidence_reference` and the [fields for that action](../assets.md#move-one-unit). Returns the updated `asset`. For `INSTALL` or `RELOCATE`, include `location` and optionally `space_id` and `space_token` from [GetSiteSpace](organization.md#getsitespace). Explicitly set `unassign_space` to true when relocating from a space to a label alone. A move between sites requires an available unit and two active sites. Disposal requires a retired unit, method and certificate reference. [Detach linked equipment](../service-map.md#change-a-definition) before returning it to stock.

## SwapAssets

Write · Access `staff` · Scope `tenant` · Retry `require_key`

Supply `old_asset_id`, `site_id`, `expected_version`, `new_asset_id`, `new_asset_site_id`, `expected_new_version`, `reason` and `evidence_reference`. The replacement must be in stock and available for an immediate swap. Use a [reviewed plan](../replacements.md) for a signed site. A pending handover or an open plan also stops a direct swap. [Detach the outgoing unit](../service-map.md#change-a-definition) from any service resource before the swap. The outgoing unit goes to stock at the installation site or to the vendor if you supply `rma_reference`. The incoming unit inherits the location and any space assignment, using the current path labels. Returns `old_asset`, `new_asset` and one `swap_id` for both history entries.

## ListAssetHistory

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Supply `asset_id` and optionally the current `site_id` to read a page of `events` in ascending asset version order. The receipt establishes the first placement. Each later event includes both placements, the actor, reason and evidence reference. Substitutions include the `swap_id` and `counterpart_asset_id`.
