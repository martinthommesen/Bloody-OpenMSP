# Receive and move equipment

Follow one physical unit from a purchase to a site and eventually to disposal. An order for two temperature probes can arrive in two boxes. Register one order and receive only the serials in hand. A stockroom counts as a [site](reference/organization.md#registersite) owned by the company. Moving a probe preserves its identity and purchase.

Organize equipment in optional [site spaces](spaces.md). Use [inventory reconciliation](inventory.md) to compare an installation with equipment reports.

The [asset commands](reference/assets.md) use the same [local and authenticated remote interface](runtime.md). The [handler](../domains/assets_commands.blood) allows owners, administrators and operators to manage inventory for an active company. Every write needs an idempotency key and active sites. A stale version returns a conflict. Check the latest placement and evidence before proposing a new move. To recover from a lost response, resend the original request and key. The server checks the original and current sites before releasing the saved result.

## In the workspace

Open **Assets** and choose a company site, or follow **View assets** on a site. A customer with access can check installed equipment by serial number and status. The page shows the manufacturer, model, serial number, site and current state. Only authorized staff can see procurement, stock, placement and movement evidence.

- **Record purchase** prepares an order for one product. Check the total against the supplier's order before you confirm.
- **Import CSV** accepts a UTF-8 [purchase file](#purchase-csv) or pasted data. Enter ordered quantity and order total from the purchase order, plus the number of units in hand from the delivery note. Use zero arrivals for an undelivered order. Review all products, serials, amounts and the exact file digest before confirming.
- **Purchases** finds an existing order by source, reference or status. A duplicate import offers its existing order at the selected site. No duplicate creates new inventory.
- Open **Purchases**, then choose **Receive units** to record a later delivery against the outstanding quantities. Enter one serial per line, optionally separated from its tag by one tab, or upload a [delivery CSV](#delivery-csv) spanning multiple order lines. Enter the delivery count, time and distinct document reference. Include the expected delivery value when available.
- **Receipt history** shows each committed order or shipment with its evidence reference, operator, server timestamp and SHA-256 source digest. A transfer preserves the original purchase site. Keep the original source documents in your records.
- Open a unit to check its history or choose a permitted move. **Transfer** changes the site of a stocked unit in this company. The purchase stays with the receiving site. **Replace unit** takes a spare from local stock. A signed installation needs a [reviewed replacement plan](replacements.md#use-the-workspace).
- To retire deployed equipment, finish maintenance, deactivate the unit, remove any service bindings and return the unit to stock. **Dispose** requires a method and a certificate reference. The record and reserved identifiers remain.

Use a fresh evaluation store for the reviewed workflow. Older trial purchases have no signed review and no complete receipt history. Keep the originals as historical evidence. The [store setup](../README.md#try-a-private-local-database) shows how to choose a new path without replacing existing data.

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
  currency:"NOK", amount_minor:24000, expected_quantity:2,
  received_at:"2026-01-03T08:00:00Z", expected_received_quantity:1,
  lines:[{line_ref:"10", manufacturer:"Polar", model:"Probe 1", sku:"P1",
    quantity:2, unit_amount_minor:12000, warranty_ends_at:"2028-01-01T00:00:00Z",
    units:[{serial:"N-101",asset_tag:"B-12"}]}]
}')
preview=$(printf '%s\n' "$request" | ./openmsp call PreviewAssetPurchase -)
printf '%s\n' "$preview" | jq -e '.preview.remaining_amount_minor == 12000 and .units[0].serial == "N-101"'
token=$(printf '%s\n' "$preview" | jq -er '.review_token')
request=$(printf '%s\n' "$request" | jq -c --arg token "$token" '. + {review_token:$token}')
intake=$(printf '%s\n' "$request" | ./openmsp call ImportAssetPurchase -)
printf '%s\n' "$intake" | jq -e '.purchase.status == "PARTIALLY_RECEIVED" and (.assets | length) == 1'

delivery=$(printf '%s\n' "$intake" | jq -c '.purchase | {
  tenant_id, site_id, purchase_id:.id, expected_version:.version,
  idempotency_key:"box-2", evidence_reference:"packing-slip/2",
  received_at:"2026-01-06T12:34:00Z", expected_quantity:1, amount_minor:12000,
  lines:[{line_number:1, units:[{serial:"N-102",asset_tag:"B-13"}]}]
}')
review=$(printf '%s\n' "$delivery" | ./openmsp call PreviewAssetDelivery -)
printf '%s\n' "$review" | jq -e '.preview.batch_amount_minor == 12000 and .preview.remaining_quantity == 0'
token=$(printf '%s\n' "$review" | jq -er '.review_token')
delivery=$(printf '%s\n' "$delivery" | jq -c --arg token "$token" '. + {review_token:$token}')
balance=$(printf '%s\n' "$delivery" | ./openmsp call ReceiveAssetPurchase -)
printf '%s\n' "$balance" | jq -e '.purchase.status == "RECEIVED" and .assets[0].serial == "N-102"'
```

The delivery response includes the new probe only. Call `GetAssetPurchase` with `purchase_id` and the original `site_id` to check the two immutable receipts, newest first. Use `ListAssets` with the original `purchase_id` to find both.

## Purchase format

- **Identify the order** by a `source` and `purchase_ref` pair unique to this company. Supply `supplier`, active destination `site_id`, `purchased_at`, `currency`, `amount_minor` and `evidence_reference`. Enter `expected_quantity` for the entire purchase and `expected_received_quantity` for this shipment. Use references without secrets or personal information. These records never contact a supplier.
- **Check prices** in one currency with a three-letter uppercase code. Every price and total is an unsigned 64-bit integer in the smallest currency unit. The order amount must equal the sum of all ordered quantities times their unit prices. Check the scale and tax treatment with the supplier. OpenMSP applies no rounding, conversion or automatic tax.
- **Describe each product** with `manufacturer`, `model`, `sku`, `quantity` and `unit_amount_minor`. Set a distinct `line_ref` or use the default decimal line number. Include delivered serials with optional asset tags in `units`. A later delivery supplies `line_number` and `units`, once per affected line.
- **Receive later arrivals** at the active purchase site using the current order version. Set `expected_quantity` to the delivery count and optionally `amount_minor` to this shipment's value. Give every drop a distinct `evidence_reference` on the same order. Receipt values always use the original line prices. The order can move from `ORDERED` through `PARTIALLY_RECEIVED` to `RECEIVED`.
- **Record times** as RFC 3339 timestamps on exact seconds since the Unix epoch. Supply `received_at` exactly when a shipment includes units. Arrival must fall between purchase and server time, inclusive. Optional `warranty_ends_at` applies to a whole line and must follow purchase. Expired historical warranties are allowed. Recording time comes from the server at commit.
- **Identify a physical unit** by manufacturer and serial. The company reserves that pair even after disposal. Asset tags also stay unique. The [matching rules](../domains/assets_identity.blood) remove ordinary outer spaces, compare each Unicode scalar by simple case folding and preserve trimmed display spelling. Internal spaces, punctuation, leading zeros and Unicode normalization remain significant. Use the same rules for source, purchase, delivery and line references.
- **Limit each order** to 256 total units and 256 lines. Each label or reference takes one to 128 Unicode scalars. Other outer whitespace, C0 and C1 controls, DEL and Unicode line and paragraph separators are invalid. The input limit is 256 KiB of UTF-8 CSV or canonical JSON containing the `lines` member.

### Purchase CSV

Upload a file or supply its contents as `csv` in place of `lines`. Use this exact header. The optional leading UTF-8 BOM and line endings count toward the digest. Browsers may normalize pasted line endings. Upload the original file to compare its byte-for-byte digest. Each decoded cell has a 1,024-byte limit. Double any quotation mark within a quoted field. Use one to 256 data rows and enter quantities and costs as unsigned decimal digits.

```csv
line_ref,manufacturer,model,sku,quantity,serial,asset_tag,unit_amount_minor,warranty_ends_at
A,"Fjord, East","Edge ""Lite""",SW-4,3,0001,Tag-1,1200,2028-01-01T00:00:00Z
B,Ice,Cold room,Therm,2,,,300,
A,"Fjord, East","Edge ""Lite""",SW-4,3,0002,Tag-2,1200,2028-01-01T00:00:00Z
```

Repeat the same `line_ref` and product details for each delivered serial on a shared line. Keep the original quantity on every row. A product awaiting its first delivery has one row with empty serial and tag. Here the order contains five units costing 4200 minor units. Two switches arrived, worth 2400. One switch and both temperature probes remain, worth 1800.

### Delivery CSV

The shipping note for the outstanding three units can use the same line references.

```csv
line_ref,serial,asset_tag
B,0001,Tag-3
A,0003,Tag-4
B,0002,Tag-5
```

The two manufacturers can reuse a serial. A repeated manufacturer and serial or asset tag on the last row rejects the entire shipment. Unknown lines, overdelivery, a repeated document reference and a stale version also leave the order and journal untouched.

### Verify before posting

The [intake review](../domains/assets_purchase.blood) runs on preview and again on commit. It applies the same [checked totals](../domains/assets_totals.blood) and [identity checks](../domains/assets_delivery.blood) to both formats. Compare the displayed counts and values against an independent source. Keep original files because the service records their SHA-256 digest and normalized data without retaining the uploaded bytes or filename. For structured input the digest covers the canonical JSON object containing only `lines`.

A review belongs to one company, site revision, actor, role, operation, source and order state. Changes require a fresh preview. Confirm once with the review token and an idempotency key. On an uncertain response retry the identical payload and key, then inspect [receipts](../domains/assets_receipts.blood). A new key cannot add a duplicate purchase or repeat the same delivery reference.

## Move one unit

Supply `asset_id`, its current `site_id`, `expected_version`, `action`, a one-line `reason` of up to 128 characters and an `evidence_reference`. Include only the extra fields required for the [transition](../domains/assets_movement.blood).

| Action | Allowed starting status | Result and extra fields |
| --- | --- | --- |
| `TRANSFER` | `IN_STOCK` | Remains in stock at another active `target_site_id` |
| `ASSIGN` | `IN_STOCK` | `ASSIGNED` to `custodian_ref` |
| `INSTALL` | `IN_STOCK`, `ASSIGNED` | `INSTALLED` at `location`, retaining any custodian. Optionally choose a [space](spaces.md#install-or-relocate-equipment). |
| `RELOCATE` | `INSTALLED`, `MAINTENANCE` | Change the location or space at the same site. Keeps the current state and any maintenance return state. |
| `ACTIVATE` | `INSTALLED` | `IN_SERVICE` |
| `DEACTIVATE` | `IN_SERVICE` | `INSTALLED` |
| `START_MAINTENANCE` | `INSTALLED`, `IN_SERVICE` | `MAINTENANCE`, recording the prior status |
| `COMPLETE_MAINTENANCE` | `MAINTENANCE` | Restores the prior status |
| `RETURN_TO_STOCK` | `ASSIGNED`, `INSTALLED` | `IN_STOCK`, clearing custodian and installation |
| `SEND_RMA` | `IN_STOCK` | `RMA` with the supplier's return authorization in `rma_reference` |
| `RECEIVE_RMA` | `RMA` | Same serial back `IN_STOCK` at its home site |
| `RETIRE` | `IN_STOCK`, `RMA` | `RETIRED` with the actor, reason and time |
| `DISPOSE` | `RETIRED` | Terminal `DISPOSED`. Supply `certificate_reference` and a `disposal_method` of `RECYCLED`, `DESTROYED`, `RETURNED`, `RESOLD` or `DONATED` |

## Put a purchased unit into service

A clinic receives two probes. It wants one monitoring service and a spare. The equipment purchase records two arrivals. The [site order](site-orders.md) buys one service.

1. Leave the spare in stock. Use `INSTALL` and then `ACTIVATE` on the working probe. Copy its current ID and version after the second change.
2. In [Inventory checks](inventory-workspace.md), map the probe to its installed position. Collect a fresh observation and check that it matches the [expected inventory](inventory.md#establish-the-expected-equipment).
3. [Register a resource](reference/service-map.md#registerserviceresource) with the probe and its [monitor](monitoring.md). Make the room's [service](service-map.md) depend on that resource. Collect a healthy reading after the installation, bindings and service order are complete.
4. Have the customer approve the [support handover](readiness.md). To propose [service activation](service-activation.md), use the completed site order's current `activation_basis` from the staff view. The customer checks and signs this assignment separately.

A customer with site `VIEW` can inspect the probe as soon as it is installed. Procurement staff can also trace its spare and the original purchase receipts.

## Replace an installed unit

For a signed installation follow the [replacement guide](replacements.md). If a handover still awaits a decision, resolve it first. A direct swap is available only outside those handovers with no active plan. It cannot move a [mapped resource](service-map.md#change-a-definition) or take a spare reserved for a plan at another site.

If the supplier sends a different serial, receive it as a separate unit. [SwapAssets](../domains/assets_swap.blood) checks both current versions and both sites before recording either change. The spare takes over the site, location, custodian and operating status. A unit under maintenance passes on its prior status. The original returns to local stock unless you supply a return authorization. Neither unit changes its acquisition details.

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

Clients and requesters must name one active site with a live `VIEW` grant. They can see only installed, active and maintained units there. [GetAsset and ListAssets](../domains/assets_read.blood) return the same eight fields for each visible unit. They are the ID, company, site, version, manufacturer, model, serial and status. A department or team gives no access.

Staff can search across the company and inspect equipment history at suspended sites. Only staff can filter by purchase or [space](spaces.md), inspect custody and location details or retrieve purchase receipts. On a history request, an optional `site_id` must match the unit's current site. The history includes movements at earlier sites.

A transfer moves equipment within one company. The order and receipts stay at the original site. To inspect them or post another delivery, staff need that site to be active. Retrying a write also requires access to each affected unit's current site. If your role changes, confirm the order's status with an authorized colleague before taking further action. Keep provider-owned equipment in the provider's company.

These commands record physical inventory. They do not contact suppliers, verify the contents of an invoice or certificate, authorize changes to a dependent service or infer an installation from discovery. Custodian and document references are operator-supplied identifiers. The [local store](architecture.md) loads a company partition, and delivery scans existing identities. Measure capacity with representative synthetic data before using large inventories.

Run `blood test tests/asset_amounts.blood --engine vm` for generated arithmetic checks and `blood test tests/assets tests/state/assets tests/workspace/assets tests/state/equipment_ui.blood tests/state/reference.blood --engine native` from the package root. See the [verification scope](verification.md) for the model boundaries.
