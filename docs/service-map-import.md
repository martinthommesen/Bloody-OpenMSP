# Import a site layout

Use this workflow when the installer gives you a list of resources and the services they support. A company owner, administrator or operator can add all the rows in a single transaction. Use [individual changes](service-map.md#change-a-definition) to revise existing records.

## Prepare the layout

In one company, create sites with codes `shop` and `plant`. Register an enabled monitor named by code `grid` at `plant`. It needs an availability or performance measure. In this example a cold room at the shop depends on cooling at the plant. The cooling system in turn needs power.

Upload this JSON unchanged in the workspace, without `tenant_id`. When you run [`openmsp call`](runtime.md#choose-a-process) locally, include the same company's `tenant_id` at the top level of both requests. `PreviewServiceMapImport` checks the layout without saving it. `ImportServiceMap` saves the reviewed layout.

```json
{
  "source_reference": "commissioning/42",
  "reason": "Install the approved cold store",
  "expected_count": 3,
  "nodes": [
    {
      "kind": "SERVICE", "site_code": "shop",
      "code": "food", "name": "Food storage", "category": "storage",
      "requirements": [
        {"name": "Refrigeration", "minimum": 1, "members": ["cooling"]}
      ]
    },
    {
      "kind": "RESOURCE", "site_code": "plant",
      "code": "cooling", "name": "Cold water", "category": "cooling",
      "requirements": [
        {"name": "Power", "minimum": 1, "members": ["electricity"]}
      ]
    },
    {
      "kind": "RESOURCE", "site_code": "plant",
      "code": "electricity", "name": "Power", "category": "supply",
      "monitor_code": "grid"
    }
  ]
}
```

Members refer to exact company codes. They can point to earlier or later rows, or existing nodes. To reuse an existing power supply, omit the electricity row and set `expected_count` to 2. The preview then identifies the existing supply and its revision in `review.external`.

A physical resource can also include `asset_id`. Choose an installed, in-service or maintenance unit at that site. Each monitor and asset can have one direct owner. For redundancy, put multiple distinct member codes in a requirement and choose how many must work. See [how requirements affect health](service-map.md#interpret-the-evidence).

Send 1 to 128 new rows, at most 2,048 member references and at most 256 KiB of normalized JSON per import. The combined company must stay within the [topology limits](topology.md#bounds-and-verification). For larger installations, import independent sources first. Give each batch its own source reference.

## Import from the workspace

1. Open **Services** in the right company and choose **Import map**. The import can include several sites in that company.
2. Select a UTF-8 JSON file of at most 256 KiB. Enter the total number of new records from the installer's work order. Choose **Review map**. The file's declared count, actual number of rows and your count must agree.
3. Check the sites, equipment, monitors and requirements for every row. Review any existing dependencies and their revisions. Choose **Cancel** to leave without saving.
4. Confirm the review and choose **Import service map** within 15 minutes. If a site or dependency changed, start a new review. The receipt links each new record to its current details. **All imports** opens the company's previous receipts.

## Check and commit with the client

1. Compare the planned names, codes, requirements and counts in `review.nodes` with the installer's list. Check the resolved site, monitor revision, resource identity and serial number in `review.bindings`. Review each existing dependency once in `review.external`.
2. With the same identity, role and company, send the original input to `ImportServiceMap` within 15 minutes. Include the returned `review_token` and `reviewed_at` and a new `idempotency_key`. Keep optional fields exactly as submitted. Do not substitute the normalized review for the input.
3. Save `import.id` and the code-to-ID mapping in `import.entries`. Confirm health from fresh readings. Importing a map cannot sign off a site, activate a contract or establish that a device is healthy.

A changed input, a stale revision, a cycle or even a single invalid binding rejects the whole batch. Refresh the preview after correcting the source. An unrelated journal entry or a new reading does not cancel the review.

## Recover a missing reply

Retry the same request with its original key. To find a receipt, call `ListServiceMapImports` and pass its ID to `GetServiceMapImport` as `import_id`. The receipt captures the reviewed layout at import time. A suspended site or inaccessible link can hide it. A second key cannot import the same source reference again.

[Command reference](reference/service-map.md) · [Native import tests](../tests/service_map/import.blood) · [Review model](../tests/state/service_map/import.blood) · [Input model](../tests/state/service_map/manifest.blood)
