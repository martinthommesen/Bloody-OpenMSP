# Receive and move equipment

Follow one physical unit from a purchase to a site and eventually to disposal. An order for two temperature probes can arrive in two boxes. Register one order and receive only the serials in hand. A stockroom counts as a [site](reference/organization.md#registersite) owned by the company. Moving a probe preserves its identity and purchase.

Use [inventory reconciliation](inventory.md) to compare an installation with equipment reports.

The [asset commands](reference/assets.md) use the same [local and authenticated remote interface](runtime.md). The [handler](../domains/assets.blood) allows owners, administrators and operators to manage inventory for an active company. Every write needs an idempotency key and active sites. A stale version returns a conflict. Check the latest placement and evidence before proposing a new move. To recover from a lost response, resend the original request and key. The server checks the original and current sites before releasing the saved result.

## In the workspace

Open **Assets** and choose a company site, or follow **View assets** on a site. A customer with access can check installed equipment by serial number and status. The page shows the manufacturer, model, serial number, site and current state. Only authorized staff can see procurement, stock, placement and movement evidence.

- **Record purchase** enters an order for one product. Use whole amounts in the currency's smallest unit. The total must match quantity times unit cost. Use the [structured import](reference/assets.md#importassetpurchase) for multiple undelivered products on the same purchase.
- **Purchases → Receive units** records all or part of one outstanding line. Enter a serial on each line. When pasting an asset tag from a spreadsheet, separate it from the serial with one tab. A bad line rejects the entire delivery.
- **Import CSV** receives the delivered units on a new purchase. Paste the [delivery format](#purchase-format) with the exact header, one unit per line and distinct line references. Enter dates and times in UTC.
- Open a unit to check its history or choose a permitted move. **Transfer** changes the site of a stocked unit in this company. The purchase stays with the receiving site. **Replace unit** takes a spare from local stock. A signed installation needs a [reviewed replacement plan](replacements.md#use-the-workspace).
- To retire deployed equipment, finish maintenance, deactivate the unit, remove any service bindings and return the unit to stock. **Dispose** requires a method and a certificate reference. The record and reserved identifiers remain.

## Try a partial delivery

Start with a [fresh local store](../README.md#try-a-private-local-database) through `CreateTenant`. Use the same shell for both examples. These commands use `jq` and synthetic equipment. Each check prints `true`.

```sh
site=$(./openmsp call RegisterSite '{
  "tenant_id":"acme","idempotency_key":"room","code":"cold-room","name":"Cold store"
}' | jq -er '.site.id')

request=$(jq -cn --arg site "$site" '{
  tenant_id:"acme", site_id:$site, idempotency_key:"order-42",
  source:"warehouse", supplier:"Example Supplies", purchase_ref:"PO-42",
  purchased_at:"2026-01-02T03:04:05Z", evidence_reference:"invoice/42",
  currency:"NOK", amount_minor:24000,
  lines:[{line_ref:"10", manufacturer:"Polar", model:"Probe 1", sku:"P1",
    quantity:2, unit_amount_minor:12000, warranty_ends_at:"2028-01-01T00:00:00Z",
    units:[{serial:"N-101",asset_tag:"B-12"}]}]
}')
intake=$(printf '%s\n' "$request" | ./openmsp call ImportAssetPurchase -)
printf '%s\n' "$intake" | jq -e '.purchase.status == "PARTIALLY_RECEIVED" and (.assets | length) == 1'

delivery=$(printf '%s\n' "$intake" | jq -c '.purchase | {
  tenant_id, site_id, purchase_id:.id, expected_version:.version,
  idempotency_key:"box-2", evidence_reference:"packing-slip/2",
  received_at:"2026-01-06T12:34:00Z",
  lines:[{line_number:1, units:[{serial:"N-102",asset_tag:"B-13"}]}]
}')
balance=$(printf '%s\n' "$delivery" | ./openmsp call ReceiveAssetPurchase -)
printf '%s\n' "$balance" | jq -e '.purchase.status == "RECEIVED" and .assets[0].serial == "N-102"'
```

The second response includes the new probe only. Use `ListAssets` with the original `purchase_id` to find both.

## Purchase format

- **Order.** Provide a unique pair of `source` and `purchase_ref` within this company. Name the `supplier`, destination `site_id`, `purchased_at`, `currency`, `amount_minor` and `evidence_reference`. Keep references to invoices or delivery records, never embedded credentials. The server stores the source identifiers, evidence and importer.
- **Prices.** Enter one currency as three uppercase ASCII letters. Use nonnegative integer minor units. The amount must equal the sum of quantity times unit price across all ordered lines, even before delivery. Values and totals must fit an unsigned 64-bit integer. Check the currency and scale with the supplier. OpenMSP does no exchange, rounding, tax or currency lookup.
- **Lines.** Each structured line requires `manufacturer`, `model`, `sku`, `quantity` and `unit_amount_minor`. Supply distinct `line_ref` values or use the default decimal line numbers. A line's optional `units` array names delivered serials and optional asset tags. The purchase status moves from `ORDERED` through `PARTIALLY_RECEIVED` to `RECEIVED` according to the total delivered. Each later delivery lists original one-based line numbers once and cannot exceed the open quantities.
- **Time.** Use RFC 3339 timestamps on exact seconds since the Unix epoch. A receipt must fall between purchase and the current time, inclusive. On initial import with units, `received_at` defaults to now. Supply it explicitly for later deliveries. Optional `warranty_ends_at` applies to the whole line and must follow purchase. Expired historical warranties are allowed.
- **Identity.** A manufacturer and serial identify one physical asset in a company, including after disposal. Asset tags must also stay unique in that company. The [matching rules](../domains/assets/identity.blood) remove ordinary outer spaces, compare each Unicode scalar by simple case folding and preserve the trimmed display spelling. Internal spaces, punctuation, leading zeros and Unicode normalization forms remain significant. The same comparison applies to source, purchase and line references.
- **Limits.** An import or delivery accepts up to 256 KiB of canonical JSON. Order 1–256 units total, in 1–256 lines. Labels and references use 1–128 Unicode scalars after trimming ordinary spaces. Other outer whitespace, C0 and C1 controls, DEL and Unicode line and paragraph separators are invalid.

### CSV with all units delivered

Use a UTF-8 string in `csv` in place of `lines`. Keep this header and order. One row describes one physical unit. Leave the optional reference, tag and warranty cells empty if unknown. Use doubled quotes inside a quoted field. Each CSV field is limited to 1,024 bytes and decoded labels still follow the limits above.

```csv
line_ref,manufacturer,model,sku,serial,asset_tag,unit_amount_minor,warranty_ends_at
10,"Fjord, East","Edge ""Lite""",SW-4,N-201,B-31,12000,2028-01-01T00:00:00Z
20,Valley,Power 7,P-7,0001,,12000,
```

Both forms share [one order plan](../domains/assets/order.blood) and [one delivery check](../domains/assets/delivery.blood). A collision on the last serial rejects the entire submission. Use the structured form when equipment is still on order.

## Move one unit

Supply `asset_id`, its current `site_id`, `expected_version`, `action`, a one-line `reason` of up to 128 characters and an `evidence_reference`. Include only the extra fields required for the [transition](../domains/assets/movement.blood).

| Action | Allowed starting status | Result and extra fields |
| --- | --- | --- |
| `TRANSFER` | `IN_STOCK` | Remains in stock at another active `target_site_id` |
| `ASSIGN` | `IN_STOCK` | `ASSIGNED` to `custodian_ref` |
| `INSTALL` | `IN_STOCK`, `ASSIGNED` | `INSTALLED` at `location`, retaining any custodian |
| `ACTIVATE` | `INSTALLED` | `IN_SERVICE` |
| `DEACTIVATE` | `IN_SERVICE` | `INSTALLED` |
| `START_MAINTENANCE` | `INSTALLED`, `IN_SERVICE` | `MAINTENANCE`, recording the prior status |
| `COMPLETE_MAINTENANCE` | `MAINTENANCE` | Restores the prior status |
| `RETURN_TO_STOCK` | `ASSIGNED`, `INSTALLED` | `IN_STOCK`, clearing custodian and installation |
| `SEND_RMA` | `IN_STOCK` | `RMA` with the supplier's return authorization in `rma_reference` |
| `RECEIVE_RMA` | `RMA` | Same serial back `IN_STOCK` at its home site |
| `RETIRE` | `IN_STOCK`, `RMA` | `RETIRED` with the actor, reason and time |
| `DISPOSE` | `RETIRED` | Terminal `DISPOSED`. Supply `certificate_reference` and a `disposal_method` of `RECYCLED`, `DESTROYED`, `RETURNED`, `RESOLD` or `DONATED` |

## Replace an installed unit

For a signed installation follow the [replacement guide](replacements.md). If a handover still awaits a decision, resolve it first. A direct swap is available only outside those handovers with no active plan. It cannot move a [mapped resource](service-map.md#change-a-definition) or take a spare reserved for a plan at another site.

If the supplier sends a different serial, receive it as a separate unit. [SwapAssets](../domains/assets/swap.blood) checks both current versions and both sites before recording either change. The spare takes over the site, location, custodian and operating status. A unit under maintenance passes on its prior status. The original returns to local stock unless you supply a return authorization. Neither unit changes its acquisition details.

```sh
mount_request=$(printf '%s\n' "$intake" | jq -c '.assets[0] | {
  tenant_id, site_id, asset_id:.id, expected_version:.version,
  action:"INSTALL", location:"Bay 3", idempotency_key:"mount-1",
  reason:"Monitor loading bay", evidence_reference:"work/13"
}')
installed=$(printf '%s\n' "$mount_request" | ./openmsp call TransitionAsset -)
replacement=$(jq -cn --argjson old "$installed" --argjson spare "$balance" '
  $old.asset as $a | $spare.assets[0] as $b | {
    tenant_id:$a.tenant_id, site_id:$a.site_id, expected_version:$a.version,
    old_asset_id:$a.id, new_asset_id:$b.id, new_asset_site_id:$b.site_id,
    expected_new_version:$b.version, idempotency_key:"replace-1",
    reason:"Calibration issue", evidence_reference:"work/14", rma_reference:"supplier/99"
  }')
swapped=$(printf '%s\n' "$replacement" | ./openmsp call SwapAssets -)
printf '%s\n' "$swapped" | jq -e '.old_asset.status == "RMA" and .new_asset.location == "Bay 3"'
printf '%s\n' "$swapped" | jq -c '.old_asset | {tenant_id, asset_id:.id}' |
  ./openmsp call ListAssetHistory - | jq -r '.events[].action'
```

Expect `true`, then `RECEIVE`, `INSTALL` and `SWAP_OUT`. Both histories include the actor, timestamp, reason, evidence reference and the other unit's ID for the swap. Join the events on `swap_id`, even if the same two units exchange places again.

## Visibility and limits

Clients and requesters must name one active site with a live `VIEW` grant. They can see only installed, active and maintained units there. The response contains ID, company, site, version, manufacturer, model, serial and status. A department or team gives no access. Staff can inspect history and reconcile suspended sites. A transfer never crosses companies. Keep provider-owned equipment in the provider's company.

These commands record physical inventory. They do not contact suppliers, verify the contents of an invoice or certificate, authorize changes to a dependent service or infer an installation from discovery. Custodian and document references are operator-supplied identifiers. The [local store](architecture.md) loads a company partition, and delivery scans existing identities. Measure capacity with representative synthetic data before using large inventories.

Run `BLOOD_NO_VERDICT_CACHE=1 blood test tests/assets tests/state/assets tests/workspace/assets tests/state/equipment_ui.blood tests/state/reference.blood --engine native` from the package root. See the [verification scope](verification.md) for the model boundaries.
