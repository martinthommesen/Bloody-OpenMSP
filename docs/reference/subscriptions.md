# Subscriptions and site billing

[Command reference](../reference.md) · [Site rights](../sites.md) · [Sell and bill a subscription](../subscriptions.md) · [Included use and customer changes](../entitlements.md)

Use one active company per call. Every write requires an `idempotency_key`. Reuse the exact request after a lost reply. Each list supports [standard pagination](../reference.md#common-fields). Dates use whole-second RFC 3339 instants and each `billing_period` is a UTC calendar month written as `YYYY-MM`. Creating or changing a subscription, posting a charge or approving an adjustment fails before saving if any affected [running total](../subscriptions.md#keep-a-month-billable) would exceed the signed 64-bit range.

## PreviewSubscriptionPlan

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Send the plan fields below without `review_token`. The response includes `review.before` for edits, `review.after`, every affected site offer with its revision, site status and current availability, and the number of pending approvals and plan change requests. Even a withdrawn offer keeps its published terms. The preview makes no writes. Keep the returned `review_token` for the same actor, company, inputs and impact. See the [walkthrough](../publication.md#review-the-company-plan).

## ConfigureSubscriptionPlan

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Create a `plan` with unique lowercase `code`, `name`, `unit`, three uppercase letters in `currency` and a nonnegative `monthly_unit_minor`. Optional `activation_unit_minor` defaults to zero, `available` to true and `meters` to an empty array. Each meter needs a unique lowercase `code`, `unit` and nonnegative `unit_minor`. Optional `initial_term_days` defaults to zero for an open term. Optional `entitlements` defaults to an empty array. Each of up to 32 rules needs a unique lowercase `code`, `name`, `unit`, `kind` of `MONTHLY_ALLOWANCE` or `CAPACITY`, and positive `units_per_quantity`. For an edit supply `plan_id`, `expected_version` and the changed fields. The code and currency are fixed. Editing a plan leaves existing subscriptions on their purchased rates.

Send the original fields with the `review_token` from [PreviewSubscriptionPlan](#previewsubscriptionplan) and a write key. Review is required when creating, editing or withdrawing a plan. If a linked site, offer revision or pending purchase changes the reviewed impact, review it again. A successful retry with the same key and content returns the original result after an access check.

## ListSubscriptionPlans

Read · Access `any` · Scope `tenant` · Retry `read_only`

Returns `plans`. Customers need `SUBSCRIPTIONS` at the supplied `site_id` and see available plans only. Only the provider owner may omit the site to review all plans, including unavailable ones. To compare alternatives, supply `site_id` and put the subscription ID in `alternatives_for`. This also requires `VIEW`. The server counts only available plans in the same currency whose totals fit the current quantity. It excludes the current revision, incompatible units for previously used entitlement codes and capacity reductions below outstanding allocations before pagination.

The provider owner can search by `q` across plan names and codes or choose one exact `plan_id`. Use at most one of `q`, `plan_id` and `alternatives_for`.

## CreateSubscription

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Supply `site_id`, `plan_id`, `expected_plan_version` and positive integer `quantity`. Optional `starts_at` defaults to now. Only a provider owner can choose a start in the past. Optional `ends_at` is exclusive. A plan with positive `initial_term_days` supplies the exact end from the start. Omit `ends_at` or match that end. Optional `external_order_ref` is unique within the company, even after cancellation. Returns `subscription` with the purchased plan revision, stable site, order reference and current effective state. A manual order reference cannot claim the server-owned `site_order_id` assigned by [site order fulfillment](site-orders.md).

## ChangeSubscription

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Send `site_id`, `subscription_id`, `expected_version` and `action`. Optional `effective_at` defaults to now. For `CHANGE` supply a new `quantity`, a new `plan_id` with `expected_plan_version`, or both. `RENEW` on a fixed term requires either a later `ends_at` or positive `extend_days`. Days extend from the later of the current end and the effective time. `SUSPEND`, `RESUME` and `CANCEL` take no other terms. Returns the current `subscription`. Query the future instant to see a scheduled change. The change must follow any posted use. Release any capacity that would exceed the new terms before changing them.

## GetSubscription

Read · Access `any` · Scope `tenant` · Retry `read_only`

Requires `SUBSCRIPTIONS` for `site_id` and a matching `subscription_id`. Optional `at` selects the effective terms. Returns `subscription` with current record `version`, zero-based `term_index`, effective prices, quantity, status, `active`, included `entitlements` and the next scheduled change when present. A fulfilled site purchase also includes `site_order_id`.

## ListSubscriptions

Read · Access `any` · Scope `tenant` · Retry `read_only`

Requires `SUBSCRIPTIONS` for `site_id`. Returns `subscriptions` evaluated at optional `at` or now. Filter `status` by `PENDING`, `ACTIVE`, `SUSPENDED`, `EXPIRED` or `CANCELLED`.

## GetSubscriptionEntitlements

Read · Access `any` · Scope `tenant` · Retry `read_only`

Requires `VIEW` and `SUBSCRIPTIONS` at `site_id`. Send `subscription_id` and optional `at` to get `entitlements` with `status`, `subscription_version`, `term_index`, `usage_version` and `balances`. Each balance includes its `code`, `kind`, `name`, `unit`, `units_per_quantity`, `limit`, `used` and `available`. A monthly allowance also has `reset_at`. When revisions share an effective instant, only the last revision at that instant affects [availability](../entitlements.md#check-availability).

## RecordEntitlementUsage

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Supply `site_id`, `subscription_id`, `expected_version`, `expected_term_index`, `expected_usage_version`, company-unique `external_usage_ref` and `kind`. To `CONSUME` a monthly allowance or `ALLOCATE` capacity send `entitlement_code` and positive `units`. A scheduled reduction that lasts even one second limits how much capacity you can reserve now. For `CONSUME` also copy the balance's `reset_at` to `expected_reset_at`. To `RELEASE` or `REVOKE` a whole allocation send `allocation_id`. Revocation also requires `reason`. Returns one `event` at server time. This operation never posts a charge.

## ListEntitlementUsage

Read · Access `any` · Scope `tenant` · Retry `read_only`

Requires `VIEW` and `SUBSCRIPTIONS` at `site_id`. Supply `subscription_id` and optional `open_only` to restrict `events` to outstanding allocations. Newest events come first. Each event shows the time, action, units, code and whether it remains open. Only the provider owner sees the source reference, actor, reason and plan identifiers.

## PreviewSubscriptionChange

Read · Access `any` · Scope `tenant` · Retry `read_only`

A company administrator, client or requester with `VIEW`, `ORDER` and `SUBSCRIPTIONS` at the active `site_id` supplies `subscription_id`, `expected_version`, `expected_term_index`, `action`, the corresponding [change fields](#changesubscription), future `effective_at` and `reason`. Optional `respond_by` defaults to the effective instant. Returns a `change` with `before`, `after`, `activation_effect`, decision deadline and `request_token`. A late renewal also returns `lapse_at`, the start of the gap before the effective date. This preview reserves nothing.

## RequestSubscriptionChange

Write · Access `any` · Scope `tenant` · Retry `require_key`

Send the [preview request](#previewsubscriptionchange) as the same customer with its exact `request_token` and a new `idempotency_key`. A valid proposal becomes a `PENDING` change. Only one current request can await a decision per subscription. A stale or expired one no longer blocks another attempt.

## GetSubscriptionChange

Read · Access `any` · Scope `tenant` · Retry `read_only`

Supply `site_id` and `change_id`. The requester needs current `VIEW`, `ORDER` and `SUBSCRIPTIONS` at that site to read their own `change`. The provider owner can read all requests there. Customers see decision times and reasons without the provider's internal actor IDs. A pending request can include `can_withdraw` for its requester. An independent owner receives `review_token` only when a decision or reversal is available.

## ListSubscriptionChanges

Read · Access `any` · Scope `tenant` · Retry `read_only`

Supply `site_id` and optional `subscription_id` and `status`. A requester with current `VIEW`, `ORDER` and `SUBSCRIPTIONS` sees only their own `changes`. A provider owner sees all for the site. The server computes [review status](../entitlements.md#follow-a-request) before filtering and pagination. Open the detail before a decision.

## WithdrawSubscriptionChange

Write · Access `any` · Scope `tenant` · Retry `require_key`

The customer who made the request sends `site_id`, `change_id`, `expected_version` and `reason` while the request is still `PENDING`. Requires current `VIEW`, `ORDER` and `SUBSCRIPTIONS`. Returns a `WITHDRAWN` change. The subscription stays unchanged.

## DecideSubscriptionChange

Write · Access `owner` · Scope `tenant` · Retry `require_key`

An independent provider owner sends `site_id`, `change_id`, `expected_version` from the change, its `review_token`, a `decision` of `APPROVE` or `REJECT` and `reason`. The server checks the customer's current authority, the quoted terms, the deadline and the activation again. Approval appends the reviewed term and returns a `SCHEDULED` change with `scheduled_version`. Rejection closes the request.

## RevokeSubscriptionChange

Write · Access `owner` · Scope `tenant` · Retry `require_key`

An independent provider owner sends `site_id`, `change_id`, `expected_version`, `expected_subscription_version` equal to the change's `scheduled_version`, the current `review_token` and `reason`. The scheduled term must be the latest one and must still be in the future. Returns a `REVOKED` change. The previous terms continue under a new subscription revision.

## RecordSubscriptionCharge

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Supply `site_id`, `subscription_id`, current contract `expected_version`, `occurred_at`, positive integer `quantity`, company-unique `external_charge_ref` and `kind`. For `USAGE` give a `meter_code` from the purchased plan. For `ONE_TIME` supply `unit` and positive `unit_minor`. Returns the posted `charge`, rated at the occurrence instant. Its zero-based `term_index` and `term_effective_at` identify the historical term even if the sale now uses a different plan.

## ListSubscriptionCharges

Read · Access `any` · Scope `tenant` · Retry `read_only`

Requires `BILLING` for `site_id`. Optional `subscription_id` and `billing_period` narrow the posted `charges`. Monthly and activation amounts appear in the bill. Use the charge `id` to match a statement line's `source_id`. Only provider finance can read `external_charge_ref` or [meter receipts](finance.md#getmeterimport).

## ProposeBillingAdjustment

Write · Access `any` · Scope `tenant` · Retry `require_key`

Requires `BILLING` at `site_id`. Send `subscription_id`, an open `billing_period` through the current UTC month, `purpose`, `adjustment_ref`, positive `amount_minor` and `reason`. The reference is visible to both parties and on exports. It must be unique per site even after rejection, ignoring case and surrounding spaces. The `reason` is visible to both parties: before saving, each token delimited by ASCII controls (bytes 0 to 32) or Unicode White_Space and containing `@` or a case-insensitive marker from `[subject:`, `{{subject:`, `[pii:` or `{{pii:` is replaced with `[redacted]`, independent of the directory; the original delimiter bytes and ordinary punctuation or multibyte text outside those tokens are preserved. Use the same request and key to retry. Returns the proposed `adjustment` with its calculated `direction`.

| Purpose | Additional fields | Effect after approval |
| --- | --- | --- |
| `REVERSAL` | Copy the [issued line](#getsitebillline) selectors as `related_bill_id`, `related_bill_digest`, `related_line_number` and `expected_remaining_minor` | Offsets that line in a later month of the same site, subscription and currency. A charge produces a credit. A credit produces a debit. |
| `GOODWILL` | None | Independent credit that may exceed the service price. |
| `UNBILLED` | None | Independent debit for a previously omitted item. |

## DecideBillingAdjustment

Write · Access `any` · Scope `tenant` · Retry `require_key`

Send `site_id`, `adjustment_id`, `expected_version`, `decision` and `reason`. A requester or client with `BILLING` and `APPROVE` can `ACCEPT` or `DISPUTE`. An independent provider owner may `APPROVE` an undisputed credit or an accepted debit. The provider owner may `REJECT` any unresolved proposal. The decision `reason` uses the same customer-facing redaction as the proposal. Returns `adjustment` with the outcome. A reversal rechecks the original line and remaining amount on acceptance and approval. Reject a stale proposal and submit a fresh one with a new reference.

## ListBillingAdjustments

Read · Access `any` · Scope `tenant` · Retry `read_only`

Requires `BILLING` for `site_id`. Optionally supply `subscription_id`, `billing_period` and `status` of `PROPOSED`, `ACCEPTED`, `DISPUTED`, `APPROVED` or `REJECTED`. Returns `adjustments` with customer-facing reasons projected under the same redaction, including stored rows and saved replies. Customer responses omit actor identities; provider responses retain authorized attribution. Statement exports omit free-text reasons.

## PreviewSiteBill

Read · Access `any` · Scope `tenant` · Retry `read_only`

Requires `BILLING` for `site_id`. Supply `currency` and `billing_period`. Returns a calculated `bill` with `lines`, signed `total_minor`, `pending_adjustment_count` and `digest`. An `earlier_open_period` identifies the month required for individual issue. In that case `statement_digest` identifies the proposed statement, while `digest` also covers the open-period warning. After permanent cancellation, a provider can [review the interval](finance.md#previewcompanyclose) for omission. See [pricing and rounding](../subscriptions.md#check-the-amount).

## IssueSiteBill

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Send the same `site_id`, `currency` and `billing_period` as the preview. Copy its `bill.digest` to `expected_digest`. Returns the permanent `bill` with its ID and issuance time. Issuance requires the earliest unissued month, its exclusive end reached, all adjustments decided and an unchanged preview.

## ListSiteBills

Read · Access `any` · Scope `tenant` · Retry `read_only`

Requires `BILLING` for `site_id`. Optional `billing_period` and `currency` filter issued `bills`. Results show newest months first, then ascending currency and bill ID. Each summary includes ID, digest, issuance time, line count and total. Provider owners can see and filter `delivery_status` by `UNPREPARED`, `PENDING`, `REJECTED` or `ACCEPTED` for the [external billing system](finance.md). Use `GetSiteBill` to inspect the lines.

## GetSiteBill

Read · Access `any` · Scope `tenant` · Retry `read_only`

Requires `BILLING` at `site_id` and matching `bill_id`. Returns the stored `bill` including every line and source revision.

## GetSiteBillLine

Read · Access `any` · Scope `tenant` · Retry `read_only`

Requires `BILLING` at `site_id`. Supply `bill_id` and a one-based `line_number` in the issued bill. The result contains `line`, `digest`, `billing_period`, `currency`, `reversed_minor`, `decision_reserved_minor`, `remaining_minor`, `pending_count` and paginated `corrections`. Amounts cover the full history. A [service credit](decision-finance.md#authorizedecisionexport) reserves part of the line separately from approved reversals. Both reduce the remaining amount. Each approved correction acquires `issued_bill_id` when posted. The statement must reconcile with its sources. A line that reverses another carries the immediate predecessor in `line.origin`.

## ExportSiteBill

Read · Access `any` · Scope `tenant` · Retry `read_only`

Requires `BILLING` at `site_id` and matching `bill_id`. Choose `format` of `CSV` for a spreadsheet-safe line report or `JSON` for the complete issued record. Returns text `content`, its `sha256`, suggested `filename`, `content_type` and `bill_id`. CSV includes one-based `line_number`, `bill_digest`, correction reference and purpose, with `related_` columns for the original entry. JSON gives the same original evidence in `origin`. The caller controls where the downloaded text goes. To transfer a bill to an accounting system with a tracked receipt, [reserve the file](finance.md#preparesitebilldelivery).
