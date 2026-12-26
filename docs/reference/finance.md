# Billing controls and external receipts

[Command reference](../reference.md) · [Finance workspace](../finance.md) · [Subscriptions and site billing](subscriptions.md)

Use one active company and site per call. All writes require an `idempotency_key`. Retry the original request unchanged after a lost response. If the receipt has advanced, read its current state before acting. Use [standard pagination](../reference.md#common-fields) for history.

## GetSiteBillingStatus

Read · Access `any` · Scope `tenant` · Retry `read_only`

Supply `site_id` with `BILLING`. Returns site name and code, the signed-in user's `customer_approval` authority and `currencies` with `earliest_open_period`, `month_ended` and `issued_count`. Only the provider owner sees `awaiting_delivery_count`, which counts every issued bill without an accepted external receipt.

## PreviewSubscriptionCharge

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Submit the [charge fields](subscriptions.md#recordsubscriptioncharge) without a retry key. Returns `charge` at the rate in force when usage occurred. It leaves the period, external reference and balance unchanged. Preview and recording both verify that the [monthly balance fits](../subscriptions.md#keep-a-month-billable).

## ReconcileSiteBill

Read · Access `any` · Scope `tenant` · Retry `read_only`

Supply `site_id` with `BILLING` and the issued `bill_id`. Optionally compare signed `expected_total_minor` and `expected_line_count`. The `reconciliation` includes the original `digest`, `line_count`, `total_minor`, `currency`, `billing_period` and checks for the snapshot, lines, recomputed sources and any supplied expectations. A failed comparison returns `reconciled` false. It does not modify the bill.

## GetSiteBillDelivery

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Supply `site_id` and `bill_id`. Returns `status`, `version` and newest-first paged `history`. `UNPREPARED` means no transfer and version zero. Other states include the current `delivery` with file name, SHA-256, size, destination, stable `transfer_reference`, attempt, operator, timestamps and any receipt evidence. Keep this data within provider finance.

## PrepareSiteBillDelivery

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Supply `site_id`, `bill_id`, the issued `expected_digest`, a lowercase `system_code`, `format` of `CSV` or `JSON` and `expected_version` from `GetSiteBillDelivery`. Version zero opens the first attempt. A `REJECTED` transfer permits another attempt with the same stable transfer reference. The server verifies the sources and statement and returns a `PENDING` `delivery`. The server does not contact the receiving system.

## DownloadSiteBillDelivery

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Send `site_id`, `bill_id` and `expected_version` of the pending transfer. Returns the reserved `content`, `content_type`, `filename`, `sha256`, `bill_id` and `transfer_reference` after verifying the exact bytes. Repeating this read leaves the reservation unchanged. Use the transfer reference as the receiving system's deduplication key.

## ConfirmSiteBillDelivery

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Send `site_id`, `bill_id`, `expected_version`, `system_code` and `expected_sha256` from the pending transfer. Supply external `received_at` in whole-second RFC 3339 form, a unique `external_reference` for this company and system, and `decision` of `ACCEPTED` or `REJECTED`. Include `reason` only for rejection, where it is required. The receipt must fall between preparation and the current time. Returns the updated `delivery`. An accepted bill cannot be prepared again.

## PreviewMeterImport

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Supply `site_id`, `billing_period`, `currency`, `source`, `batch_ref`, `expected_row_count` and a UTF-8 `csv` string in [meter format](../meter-import.md#file-format). Optionally supply `expected_total_minor` for the file. Returns the `preview` with exact file size, SHA-256, row count, priced total, current and projected monthly amounts, the ordered `charges` and a `review_token`. The full company source ledger and bill remain unchanged.

## ImportMeterUsage

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Resubmit the reviewed fields and exact CSV bytes from `PreviewMeterImport` with the operator's `review_token` and a fresh key. The same operator must still have authority. Checks the site revision, source batch, external references, current contract versions, plan rates, UTC month and existing bill before posting all charges. Returns `import` with its stable `id`, `charge_ids` in file order, the original evidence and `imported_by`. After a lost response retry the exact body and key, even after issue.

## GetMeterImport

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Supply `site_id` and `import_id`. Returns the immutable `import` receipt and its `charges` in source order after checking the count and stored charge digest. The original CSV stays with the source.

## ListMeterImports

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Supply `site_id`. Optional `source`, `billing_period` and `currency` narrow the paged `imports`. Each summary includes its `id`, `created_at`, `batch_ref`, `sha256`, period, currency, source, count and total. Results sort by creation time descending and ID ascending.
