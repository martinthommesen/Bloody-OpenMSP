# Billing controls and external receipts

[Command reference](../reference.md) · [Finance workspace](../finance.md) · [Subscriptions and site billing](subscriptions.md)

Use one active company per call. Site billing selects one site; a [renewal review](#importrenewalreview) can cover two deliveries at different active sites in that company. All writes require an `idempotency_key`. Retry the original request unchanged after a lost response. If the receipt has advanced, read its current state before acting. Use [standard pagination](../reference.md#common-fields) for history.

## GetSiteBillingStatus

Read · Access `any` · Scope `tenant` · Retry `read_only`

Supply `site_id` with `BILLING`. Returns site name and code, the signed-in user's `customer_approval` authority and `currencies` with `earliest_open_period`, `month_ended` and `issued_count`. Only the provider owner sees `awaiting_delivery_count`, which counts every issued bill without an accepted external receipt.

## PreviewSubscriptionCharge

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Submit the [charge fields](subscriptions.md#recordsubscriptioncharge) without a retry key. Returns `charge` at the rate in force when usage occurred. It leaves the period, external reference and balance unchanged. Preview and recording both verify that the [monthly balance fits](../subscriptions.md#keep-a-month-billable).

## ReconcileSiteBill

Read · Access `any` · Scope `tenant` · Retry `read_only`

Supply `site_id` with `BILLING` and the issued `bill_id`. Optionally compare signed `expected_total_minor` and `expected_line_count`. The `reconciliation` includes the original `digest`, `line_count`, `total_minor`, `currency`, `billing_period` and checks for the snapshot, lines, recomputed sources and any supplied expectations. A failed comparison returns `reconciled` false. It does not modify the bill. If the original data reconciles, the separate `credit` summary reports recorded applications and refunds without exposing provider receipts.

## ImportDeliveryMargin

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Import one **replacement snapshot**, not a delta, for the active company's `service_id` (a delivery), `billing_period` (`YYYY-MM` UTC) and uppercase `currency`. The month must have ended and the site statement must reconcile. Use `source_version: 1` initially. For a correction, include the entire revised `facts` list, the next integer `source_version`, `supersedes` set to the last `import.id`, and a new retry key. The response contains `import` with its ID, source version, creation time, basis digest and any predecessor. A stale replacement or duplicate version conflicts. An exact same-key retry rechecks site access, statement and original basis without posting again.

Every fact needs `kind`, the report `currency` and a stable `source_reference` identifying the **individual ledger line**, including its system and period where necessary. Use 1–160 ASCII letters, digits, `.`, `-`, `_` or `/`, starting with a letter or digit. Source and collection references are unique ignoring ASCII case across the company's active snapshots, even for different sites, currencies or months. Superseded snapshots are not active. Do not alias a line under different references: the importer cannot establish that two external identifiers describe the same event.

| Kind | Other fields |
| --- | --- |
| `LABOR` | `hours_millis` (thousandths of an hour), positive full hourly `cost_rate_minor`. Each line rounds half up to the nearest minor unit. |
| `INCLUDED` | Contract allowance in `hours_millis`. |
| `SUPPLIER_CHARGE` | `amount_minor` from the supplier line. |
| `SUPPLIER_CLAIM` | Positive `amount_minor` and `status`: `PROPOSED`, `DISPUTED`, `UNCOLLECTED` or `COLLECTED`. Only `COLLECTED` requires and permits a separate `receipt_reference`. |

Use nonnegative integer quantities and amounts. A sourced zero is different from a missing line. Missing labor, allowance or supplier charge leaves the report incomplete. Do not import statement lines or customer credits as costs. Mixed fact currencies and out-of-range totals fail with 400; duplicate sources, inconsistent statements, incompatible purchase currency and unresolved purchase allocation prevent posting with 409. No bill is changed.

## GetDeliveryMargin

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Supply `service_id`, `billing_period`, `currency` and optionally `import_id` for an earlier snapshot in the same scope. The `margin` includes company, site, UTC window, bill ID and digest, assigned purchases, original numbered statement lines, private `facts`, selected `basis`, revision `history`, totals, `complete` and `missing_inputs`. An incomplete result omits `realized_margin_minor`. The [calculation and worked example](../finance.md#reconcile-delivery-margin) distinguish gross supplier forecasts from realized margin. A skipped month is not a zero bill. A missing or inconsistent statement fails before any line or cost is returned.

To stay within v25, the report uses scans, not new indexes. Limits per company: 500 imports including corrections, 1,000 rows each for activations and activation events, 10,000 site bills and 10,000 service decisions (on import). There are at most 500 lines per selected statement and 500 facts per snapshot. These limits do not bound the underlying statement reassessment or total company data scanned. An unrelated site can exhaust a company limit. Stop and reconcile rather than dropping evidence.

## ExportDeliveryMargin

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Use the same selectors as [GetDeliveryMargin](#getdeliverymargin). Returns the same report as a JSON file with `filename`, `content_type`, `content` and `sha256` of the exact content. The export rechecks current finance access and evidence. Keep it private; customer statement downloads use a separate projection.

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

## GetSiteBillCredit

Read · Access `any` · Scope `tenant` · Retry `read_only`

Supply `site_id` with `BILLING` and `bill_id`. Returns the signed `total_minor`, positive magnitudes `remaining_minor`, `applied_minor` and `refunded_minor`, the posting count `version`, `status` and the newest-first page of `events`. Totals include all pages. Each event records one external outcome. On a positive bill the remaining amount measures capacity for credits, independent of any payment. See [credit states](../finance.md#reconcile-credits).

Only the provider owner receives private receipt details, recording identities and the `acceptance` of a verified delivery. For a credit without a verified acceptance, complete the [accounting handoff](#preparesitebilldelivery) first.

## ListSiteCreditTargets

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Supply `site_id` and the negative `bill_id`. Returns the page of `targets` with remaining capacity and acceptance evidence. The source must be accepted and have an outstanding balance. Targets are accepted positive bills for the same site, currency and accounting system. Results sort by newest billing month and then ascending ID.

## RecordSiteBillCredit

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Record external evidence on an accepted negative bill. Supply `site_id`, `bill_id`, `currency`, `expected_version` and `expected_remaining_minor` from [GetSiteBillCredit](#getsitebillcredit). Copy `acceptance.system_code` to `system_code` and `acceptance.sha256` to `expected_sha256`. Include a positive integer `amount_minor`, a new `external_reference` and the whole-second RFC 3339 `occurred_at` on the external receipt. The time must fall between the latest involved acceptance and server time.

| `kind` | Other required fields |
| --- | --- |
| `REFUNDED` | None. Omit all target fields. |
| `APPLIED` | Copy `target_bill_id`, `expected_target_version`, `expected_target_remaining_minor` and `expected_target_sha256` from the [selected target](#listsitecredittargets). |

Returns the original immutable `event` on both the first success and exact retries. A different request must supply a new key and a receipt unique across imports and credit outcomes for the company and accounting system. Uniqueness ignores case and surrounding spaces. Read the current balance before recording another receipt. This command never initiates an external payment.

## ImportRenewalReview

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Start a [private software renewal review](../finance.md#review-a-software-renewal) before the renewal date. The authenticated provider owner becomes `service_owner` for this review. Supply `tenant_id`, `idempotency_key` and three fields:

| Field | Required evidence |
| --- | --- |
| `statement` | `vendor`, `product`, `statement_ref`, three uppercase letters in `currency`, `issued_at` no later than now, future `renewal_at`, integer `purchased_seats` (1–100), positive `seat_price_minor` and their exact product `seat_total_minor`. |
| `cloud` | `charge_ref`, the same `currency`, nonnegative `amount_minor`, a `driver` such as `core-hours` and `deliveries`: two distinct `{service_id, units}` entries. Use an existing company delivery and 0–1,000,000,000 whole units for each. |
| `seats` | One entry per purchased seat: unique `seat_id`, one of those `service_id` values, Boolean `exempt`, and `usage`. For `VACANT` omit `subject_pseudonym_id`; otherwise supply an existing, non-erased company subject. `LAST_USED` requires `last_used_at` strictly after `1970-01-01T00:00:00Z` and no later than issue. `NEVER`, `UNKNOWN` and `VACANT` forbid that field. |

Use whole-second RFC 3339 times, whole minor units within the signed 64-bit range and lowercase slugs (letters, digits and internal hyphens, 1–64 bytes) for vendor, product, references, driver and seat IDs. Statement references, cloud charge references and the vendor/product/renewal instant are each unique within company reviews. The import checks these against retained reviews. It does not post charges or allocate costs into another ledger.

Every renewal write returns `review_id` and `version`. Exact retries return the original receipt after current owner and delivery access checks. Read the latest review before making another decision. All later writes require `review_id`, a current integer `expected_version` and a fresh key; stale versions conflict without changing the review.

## GetRenewalReview

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Supply `review_id` to read `review` including `statement`, `service_owner`, `assigned_seats`, `vacant_seats`, `seats`, `cloud` and separate `estimated_savings_minor` and `confirmed_savings_minor`. The original seat classification prioritizes `EXEMPT`, `UNKNOWN`, `DUPLICATE` (a subject has more than one seat), `UNUSED` and `ACTIVE`, in that order. The independent `duplicate` and `unused` flags preserve overlaps. Vacant, never used and last used at least 30 days before issue count as unused. Later evidence is in `observation`; check the decision `status`, not just the initial flags.

Each cloud share includes `floor_minor`, `remainder_numerator` over `total_units`, `rounding_minor` and `allocated_minor`. The larger fractional remainder gets the spare minor unit; the smaller service ID wins ties. For positive activity `unit_cost` is `whole_minor` plus `remainder_minor` divided by `units`. With zero total units the whole charge is `unallocated_minor`, not a zero price.

## DecideRenewalSeat

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Supply the [review controls](#importrenewalreview), `seat_id` and `decision` before renewal. The importing owner may `RETAIN` a seat or `PROPOSE` an open, unused, non-exempt seat. Any provider owner, including the importing owner, may `APPROVE` a proposed seat with a [later check](#recordrenewalusage) no more than 24 hours old. Approval records the actor, time and evidence. It does not execute a reclaim. Only proposed and approved seats contribute to the open estimate.

## RecordRenewalUsage

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Compare the current assignee with the seat’s original `subject_pseudonym_id`. If another person holds the seat or you cannot verify the assignment, report `usage` as `UNKNOWN`. The command records use and vacancy. It cannot detect a change from one person to another.

For a proposed or approved `seat_id`, supply the [review controls](#importrenewalreview), `observed_at`, `usage` and, only for `LAST_USED`, `last_used_at` strictly after `1970-01-01T00:00:00Z` and no later than observation. Observe strictly after proposal and any earlier check, not in the future. Prior known use cannot move backwards. A newer use, changed vacancy or unknown usage sets `BLOCKED` and removes the estimate, even after approval. Submit new evidence before comparing the next bill.

## ReconcileRenewalStatement

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Submit the [review controls and statement fields](#importrenewalreview) with a fresh `statement_ref`, the same vendor, product, currency, rate and renewal instant, and `issued_at` between renewal and now. Supply `remaining_seat_ids`, a distinct subset of the original IDs matching the later `purchased_seats` (zero allowed). Repricing and replacement seats need separate investigation.

The comparison closes the review. Each approved seat absent from the later bill contributes its price once to `confirmed_savings_minor`. Other reductions are `comparison.unattributed_reduction_minor`. The open estimate becomes zero; each original `proposal` keeps its estimate. The statement and cloud allocation stay intact. No subscription, agreement or account changes.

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

## ListCompanyBilling

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Supply `billing_period` in UTC `YYYY-MM` and a three-letter uppercase `currency`. Optionally pass `page` and a [closing status](../monthly-close.md#read-the-site-list) in `status`. Returns a page of `sites` sorted by site code and ID, plus `suspended_site_count`. The list covers sites with a subscription in this currency that started before the end of the chosen month. Each issued row includes its transfer status and remaining credit information. Grouped and skipped rows link to their governing `close_id`. While any site in the group is inaccessible, they return `close_restricted: true` instead. An inconsistent close record is ignored for skipped links and cannot block independent sites; its skipped month is shown as `INVESTIGATE` and its receipt still refuses with `409` on direct read. Unfiltered pages validate only close rows for that page's sites and month; a status filter evaluates all eligible sites, and there is no fixed row cap. The v25 cost is linear in relevant close rows, their statements and scanned source rows.

## PreviewCompanyClose

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Send `billing_period`, `currency` and 1 to 50 distinct active `site_ids`. Only `READY` and `GAP_REVIEW` qualify. Returns a `preview` with `statements`, `site_count`, `skipped_site_count`, signed `total_minor` and a `review_token` bound to the provider and selection. Inspect each statement digest and any interval from `skipped_from` inclusive to `skipped_before` exclusive. The preview reserves nothing.

## IssueCompanyBills

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Repeat the selection from [PreviewCompanyClose](#previewcompanyclose) with its `review_token`, `expected_site_count`, `expected_skipped_site_count` and signed `expected_total_minor`. The server checks all sites, amounts and any omitted periods again. Success permanently closes all selected calendars through that month and returns a `close` receipt with the issued `bill_id` of each site. A failed review closes none. Skipped evidence must match the current site, period, currency, statement, cancellation time and source digest with canonical endpoints from the immediately preceding open period as of the window, no issued bill inside the gap and no later activity in the gap; later legitimate bills and contract history after the window do not invalidate the historical receipt. An inconsistent close record is refused with `409` without changing either site; caller denial remains `403`. Retry the exact request with its original key. Each statement still needs its own [accounting transfer](#preparesitebilldelivery).

## GetCompanyClose

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Supply `close_id` to retrieve the original `close` after verifying every site's current authority, issued statement and totals. It records the operator, time, source and statement digests, billed sites and [reviewed gaps](../monthly-close.md#handle-a-cancelled-subscription). A malformed or inconsistent close record, including a missing or mismatched bill, subscription or charge, is refused with `409` and leaves both the affected and unrelated sites unchanged; a caller without finance authority receives `403`. A suspended site prevents access to the grouped receipt. Remaining active sites retain their individual statements.

## ReconcileCompanyBills

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Send `billing_period`, `currency`, 1 to 50 distinct active `site_ids` with issued statements, the UTF-8 [accounting report](../monthly-close.md#compare-an-accounting-report) as `csv`, `expected_row_count` and signed `expected_total_minor`. Returns `comparison` with the file `sha256`, count and amount checks, `unexpected_count` and each selected statement's status. Only complete, unique matches against verified accepted transfers can produce `reconciled` true. Close evidence is validated only for the selected sites and month; unrelated historical close rows are not deeply scanned, with no fixed row cap. This read neither saves the file nor changes a transfer or credit.
