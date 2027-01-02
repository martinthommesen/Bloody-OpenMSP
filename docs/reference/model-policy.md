# Local model policy

[Command reference](../reference.md) · [Access and retries](../commands.md) · [Worked example](../model-policy.md)

## GetLocalModelPolicy

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Returns `approved_models`, policy `version`, `enabled`, `settings` if selected, `status`, `units_used` and `remaining_units`. No row means disabled at version zero. Both local engines share one lifetime counter. There is no token billing.

## PreviewLocalModelPolicy

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Supply the current `expected_version` and a `settings` object with `model_id`, `model_version`, `evidence_types` and `usage_ceiling`. Select a listed model and exact string version, distinct [evidence types](../model-policy.md#review-activate-and-stop) and a positive whole number of units. Choose only article types for `local-passage`. The separate `incident_recovery` permission requires `local-quote` version `2` and never selects an article. Returns the proposed next version, evidence and budget effect, `engine`, `max_candidates`, `max_citations`, `simulated` and a reviewer-bound `preview_token`. `budget_scope: company_lifetime` means all readers share the allowance, with no per-reader reservation.

The separate `workflow_request` permission enables workflow proposals on `local-quote` version `1` or `2`. It grants no article access. Article permissions alone do not enable workflow proposals.

The separate `service_report` permission enables report questions on `local-quote` version `1` or `2`. It grants no article access. Article permissions alone do not enable report questions.

The separate `service_recurrence` permission enables service recurrence on `local-quote` version `2`. It grants no article access. Article permissions alone do not enable service recurrence.

## SetLocalModelPolicy

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Supply `expected_version` and `enabled`. Enabling requires the reviewed `settings` and `preview_token`. A stale review conflicts. Disabling requires an active policy and rejects both enable-only fields. Returns the committed policy view. Retrying returns the historical result, not the latest policy.

## AskLocalKnowledgeQuestion

Write · Access `any` · Scope `tenant` · Retry `require_key`

Send `question` (1 to 1,024 UTF-8 bytes, not blank). Returns `status: answered` for `local-passage` version `1` or `status: simulated` for `local-quote` versions `1` and `2`, plus `answer`, `citations`, `model_id`, `model_version`, `policy_version`, `usage_id` and `units: 1`. The passage ranker requires at least one filtered question term in the cited text. For this ranker, a title-only match leaves usage unchanged. An exact retry with current access and an active, available model returns only `already_charged` and accounting metadata. A changed body conflicts. A fresh call can fail with 409 `policy_disabled`, `model_unavailable`, `usage_ceiling_reached`, `evidence_limit_exceeded`, `ambiguous_evidence` or `no_permitted_evidence`; none stores a receipt. A disabled policy or unavailable model also blocks receipt lookup results. A revoked assignment denies both new and repeated calls.

## DraftIncidentReply

Write · Access `operations` · Scope `tenant` · Retry `require_key`

Supply `work_item_id` (ID or display key) for a public, active incident. The [offline exercise](../incident-drafts.md) uses `incident_recovery` and the same lifetime ceiling. Success returns `status: simulated`, `staff_brief`, `customer_draft`, `review_token`, `usage_id`, `units: 1` and model and policy versions. Only accounting persists; an exact retry returns `already_charged` without the text or token, including after resolution or closure if the reader, policy and public ticket are still eligible. A fresh key or review on an ended incident cannot return text. Too many reports to cite together return 409 `evidence_limit_exceeded` without charging. No ticket change or dispatch is available.

## ReviewIncidentReply

Read · Access `operations` · Scope `tenant` · Retry `read_only`

Supply `work_item_id`, `usage_id` and `review_token` together before reuse. Optionally edit `follow_up` to `current_status` (default), `last_occurrence` or `affected_tasks`. Returns only the rechecked `customer_draft` and consistency position. This does not spend another unit. On any refusal, including a changed report, expired review or lost access, discard the local draft and token. Never use the prior text as a fallback.

## DraftBlueprintWorkflow

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Supply `tenant_id`, `key`, `title`, `major_version`, `minor_version`, `source_ref`, one `request` line of up to 1,024 UTF-8 bytes and a new `idempotency_key`. The [supported phrases](../service-workflows.md#describe-a-company-workflow) require the `workflow_request` scope on `local-quote`. A complete proposal costs one company unit. It returns `usage_id`, model and policy metadata, `proposal_token`, `manifest`, `manifest_sha256`, `source_ref`, source and differences, `assumptions` and a `comparison` with the current revision. There is no save or publish token yet. A clarification returns 400 `workflow_clarification` without a charge. An exact retry returns accounting metadata only.

## ReviewBlueprintWorkflow

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Pass `tenant_id`, `usage_id`, `proposal_token`, `source_ref` and the possibly edited `manifest`. Review rechecks author, company, policy, source and every revision under the key. It returns the normalized manifest, differences, comparison and a draft-only `plan_digest`. Use `manifest_sha256` in the four [workflow simulations](fulfillment.md#simulateblueprintworkflow). Review consumes no units.

## SaveBlueprintWorkflowDraft

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Repeat the reviewed input with `expected_plan_digest` and a new `idempotency_key`. The writer repeats the checks and saves only the reviewed company draft. Stale reviews conflict. Returns `blueprint_id`, `action`, `status`, `manifest_sha256` and `live_effects: false`. A retry returns that original result while authorized. Use [independent release review](../service-workflows.md#try-both-views) for publication.

## AskServiceReport

Write · Access `any` · Scope `tenant` · Retry `require_key`

Send one [supported question](../service-reports.md) in `question` with a fresh `idempotency_key`. Give an unambiguous month in the question or `billing_period`. Optional filters are `site_id` and one of `service_name` or `service_id`. Only the provider owner can ask for one delivery's realized margin with the issued bill's `currency`. For "What was its margin?" send that currency and one unmodified `follow_up` instead of the period and filters. Inspect `interpretation`, `report` and `citations` before relying on `answer`. Each successful simulation uses one unit. An exact authorized retry returns accounting only. Clarifications, denied access and unsupported requests consume no unit.

Named retries require a unique match to the original delivery and site. A follow-up rechecks the selected delivery even if the list covered the whole company. A lost or ambiguous match returns 403 without a new charge.

## ForecastServiceRecurrence

Write · Access `operations` · Scope `tenant` · Retry `require_key`

Supply `site_id`, `service_id` and its active `objective_id`. Requires current staff access to the site and incidents, plus `service_recurrence` on `local-quote` version `2`. Freezes the [next UTC day's predictions](../preventive-analysis.md) and citations, returns `forecast_id`, `forecast` and simulated usage metadata, and consumes one shared unit. An authorized exact retry returns `already_charged` and the ID without the forecast. A second key cannot replace the trial.

## GetServiceRecurrenceForecast

Read · Access `operations` · Scope `tenant` · Retry `read_only`

Supply `forecast_id` and optionally `days` (1 to 31, default 1). Returns the original predictions and review state in `forecast`, the selected window's `score` and both methods' `comparison` over this delivery and the requested UTC days ending with that window. Checks current evidence permissions and policy. Reading after the shared ceiling is reached costs no units.

## ReviewServiceRecurrence

Write · Access `operations` · Scope `tenant` · Retry `require_key`

Supply `forecast_id`, `expected_version`, `decision` and a visible `reason`. Choose `DISMISS` or, before a warned window, `ACCEPT` with a reviewed `link_id`, `expected_problem_version` and `expected_target_version`. `ACCEPT` requires `model_warning` to be `true`; a frequency-only warning (`frequency_warning` is `true` and `model_warning` is `false`) cannot be accepted. Use the [ordinary problem workflow](../work.md#trace-a-suspected-cause) for manual review in that case. After that window the same owner can record `KEEP`, `REVISE` or `STOP` with `expected_problem_version` and `evidence_reference`; the follow-up records the window's `coverage` and `reported_recurrences`. Returns `forecast_id`, `state` and `version`. This records decisions without changing work, links or service configuration, and recurrence counts do not establish causation.
