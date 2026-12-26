# Subscriptions and site billing

[Command reference](../reference.md) · [Site rights](../sites.md) · [Sell and bill a subscription](../subscriptions.md)

Use one active company per call. Every write requires an `idempotency_key`. Reuse the exact request after a lost reply. Each list supports [standard pagination](../reference.md#common-fields). Dates use whole-second RFC 3339 instants and each `billing_period` is a UTC calendar month written as `YYYY-MM`. Creating or changing a subscription, posting a charge or approving an adjustment fails before saving if any affected [running total](../subscriptions.md#keep-a-month-billable) would exceed the signed 64-bit range.

## ConfigureSubscriptionPlan

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Create a `plan` with unique lowercase `code`, `name`, `unit`, three uppercase letters in `currency` and a nonnegative `monthly_unit_minor`. Optional `activation_unit_minor` defaults to zero, `available` to true and `meters` to an empty array. Each meter needs a unique lowercase `code`, `unit` and nonnegative `unit_minor`. For an edit supply `plan_id`, `expected_version` and the changed fields. The code and currency are fixed. Editing a plan leaves existing subscriptions on their purchased rates.

## ListSubscriptionPlans

Read · Access `any` · Scope `tenant` · Retry `read_only`

Returns `plans`. Customers need `SUBSCRIPTIONS` at the supplied `site_id` and see available plans only. Only the provider owner may omit the site to review all plans, including unavailable ones. To compare alternatives, supply `site_id` and put the subscription ID in `alternatives_for`. This also requires `VIEW`. The server counts only available plans in the same currency whose totals fit the current quantity. It excludes the current revision before pagination.

## CreateSubscription

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Supply `site_id`, `plan_id`, `expected_plan_version` and positive integer `quantity`. Optional `starts_at` defaults to now. Only a provider owner can choose a start in the past. Optional `ends_at` is exclusive. Optional `external_order_ref` is unique within the company, even after cancellation. Returns `subscription` with the purchased plan revision, stable site, order reference and current effective state. A manual order reference cannot claim the server-owned `site_order_id` assigned by [site order fulfillment](site-orders.md).

## ChangeSubscription

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Send `site_id`, `subscription_id`, `expected_version` and `action`. Optional `effective_at` defaults to now. For `CHANGE` supply a new `quantity`, a new `plan_id` with `expected_plan_version`, or both. `RENEW` requires a later `ends_at` on a fixed term. `SUSPEND`, `RESUME` and `CANCEL` take no other terms. Returns the current `subscription`. Query the future instant to see a scheduled change.

## GetSubscription

Read · Access `any` · Scope `tenant` · Retry `read_only`

Requires `SUBSCRIPTIONS` for `site_id` and a matching `subscription_id`. Optional `at` selects the effective terms. Returns `subscription` with current record `version`, effective prices, quantity, status, `active` and the next scheduled change when present. A fulfilled site purchase also includes `site_order_id`.

## ListSubscriptions

Read · Access `any` · Scope `tenant` · Retry `read_only`

Requires `SUBSCRIPTIONS` for `site_id`. Returns `subscriptions` evaluated at optional `at` or now. Filter `status` by `PENDING`, `ACTIVE`, `SUSPENDED`, `EXPIRED` or `CANCELLED`.

## RecordSubscriptionCharge

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Supply `site_id`, `subscription_id`, current contract `expected_version`, `occurred_at`, positive integer `quantity`, company-unique `external_charge_ref` and `kind`. For `USAGE` give a `meter_code` from the purchased plan. For `ONE_TIME` supply `unit` and positive `unit_minor`. Returns the posted `charge`, rated at the occurrence instant.

## ListSubscriptionCharges

Read · Access `any` · Scope `tenant` · Retry `read_only`

Requires `BILLING` for `site_id`. Optional `subscription_id` and `billing_period` narrow the posted `charges`. Monthly and activation amounts appear in the bill. Use the charge `id` to match a statement line's `source_id`. Only provider finance can read `external_charge_ref` or [meter receipts](finance.md#getmeterimport).

## ProposeBillingAdjustment

Write · Access `any` · Scope `tenant` · Retry `require_key`

Requires `BILLING` at `site_id`. Send `subscription_id`, an open `billing_period` through the current month, `direction` of `CREDIT` or `DEBIT`, positive `amount_minor` and `reason`. Optional `related_bill_id` identifies a previous invoice containing the same subscription. Returns the proposed `adjustment`. Proposals cannot change a balance on their own.

## DecideBillingAdjustment

Write · Access `any` · Scope `tenant` · Retry `require_key`

Send `site_id`, `adjustment_id`, `expected_version`, `decision` and `reason`. A requester or client with `BILLING` and `APPROVE` can `ACCEPT` or `DISPUTE`. An independent provider owner may `APPROVE` an undisputed credit or an accepted debit. The provider owner may `REJECT` any unresolved proposal. Returns `adjustment` with the outcome.

## ListBillingAdjustments

Read · Access `any` · Scope `tenant` · Retry `read_only`

Requires `BILLING` for `site_id`. Optionally supply `subscription_id`, `billing_period` and `status` of `PROPOSED`, `ACCEPTED`, `DISPUTED`, `APPROVED` or `REJECTED`. Returns `adjustments` with customer-facing reasons. Customer responses omit actor identities.

## PreviewSiteBill

Read · Access `any` · Scope `tenant` · Retry `read_only`

Requires `BILLING` for `site_id`. Supply `currency` and `billing_period`. Returns a calculated `bill` with `lines`, signed `total_minor`, `pending_adjustment_count` and `digest`. An `earlier_open_period` indicates which month must close first. See [pricing and rounding](../subscriptions.md#check-the-amount).

## IssueSiteBill

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Send the same `site_id`, `currency` and `billing_period` as the preview. Copy its `bill.digest` to `expected_digest`. Returns the permanent `bill` with its ID and issuance time. Issuance requires the earliest unissued month, its exclusive end reached, all adjustments decided and an unchanged preview.

## ListSiteBills

Read · Access `any` · Scope `tenant` · Retry `read_only`

Requires `BILLING` for `site_id`. Optional `billing_period` and `currency` filter issued `bills`. Results show newest months first, then ascending currency and bill ID. Each summary includes ID, digest, issuance time, line count and total. Provider owners can see and filter `delivery_status` by `UNPREPARED`, `PENDING`, `REJECTED` or `ACCEPTED` for the [external billing system](finance.md). Use `GetSiteBill` to inspect the lines.

## GetSiteBill

Read · Access `any` · Scope `tenant` · Retry `read_only`

Requires `BILLING` at `site_id` and matching `bill_id`. Returns the stored `bill` including every line and source revision.

## ExportSiteBill

Read · Access `any` · Scope `tenant` · Retry `read_only`

Requires `BILLING` at `site_id` and matching `bill_id`. Choose `format` of `CSV` for a spreadsheet-safe line report or `JSON` for the complete issued record. Returns text `content`, its `sha256`, suggested `filename`, `content_type` and `bill_id`. The caller controls where the downloaded text goes. To transfer a bill to an accounting system with a tracked receipt, [reserve the file](finance.md#preparesitebilldelivery).
