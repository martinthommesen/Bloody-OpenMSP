# Local model policy

[Command reference](../reference.md) · [Access and retries](../commands.md) · [Worked example](../model-policy.md)

## ForecastServiceRecurrence

Write · Access `operations` · Scope `tenant` · Retry `require_key`

Supply `site_id`, `service_id` and its active `objective_id`. Requires current staff access to the site and incidents, plus `service_recurrence` on `local-quote` version `2`. Freezes the [next UTC day's predictions](../preventive-analysis.md) and citations, returns `forecast_id`, `forecast` and simulated usage metadata, and consumes one shared unit. An authorized exact retry returns `already_charged` and the ID without the forecast. A second key cannot replace the trial.

## GetServiceRecurrenceForecast

Read · Access `operations` · Scope `tenant` · Retry `read_only`

Supply `forecast_id` and optionally `days` (1–31, default 1). Returns the original predictions and review state in `forecast`, the selected window’s `score` and both methods’ `comparison` over this delivery and the requested UTC days ending with that window. Checks current evidence permissions and policy. Reading after the shared ceiling is reached costs no units.

## ReviewServiceRecurrence

Write · Access `operations` · Scope `tenant` · Retry `require_key`

Supply `forecast_id`, `expected_version`, `decision` and a visible `reason`. Choose `DISMISS` or, before a warned window, `ACCEPT` with a reviewed `link_id`, `expected_problem_version` and `expected_target_version`. After that window the same owner can record `KEEP`, `REVISE` or `STOP` with `expected_problem_version` and `evidence_reference`. Returns `forecast_id`, `state` and `version`. This records decisions without changing work, links or service configuration.

## GetLocalModelPolicy

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Returns `approved_models`, policy `version`, `enabled`, `settings` if selected, `status`, `units_used` and `remaining_units`. No row means disabled at version zero. The simulation uses a separate lifetime counter, not token billing.

## PreviewLocalModelPolicy

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Supply the current `expected_version` and a `settings` object with `model_id`, `model_version`, `evidence_types` and `usage_ceiling`. Select a listed model and exact string version, distinct [evidence types](../model-policy.md#review-activate-and-stop) and a positive whole number of units. `incident_recovery` and `service_recurrence` are separate permissions. Each requires version `2` and selects no articles. Returns the proposed next version, evidence and budget effect, `max_citations`, `simulated:true` and a reviewer-bound `preview_token`. `budget_scope: company_lifetime` means all readers share the allowance, with no per-reader reservation.

## SetLocalModelPolicy

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Supply `expected_version` and `enabled`. Enabling requires the reviewed `settings` and `preview_token`. A stale review conflicts. Disabling requires an active policy and rejects both enable-only fields. Returns the committed policy view. Retrying returns the historical result, not the latest policy.

## AskLocalKnowledgeQuestion

Write · Access `any` · Scope `tenant` · Retry `require_key`

Send `question` (1–1,024 UTF-8 bytes, not blank). Returns `status: simulated`, `answer`, `citations`, `model_id`, `model_version`, `policy_version`, `usage_id` and `units: 1`. A permitted exact retry returns only `already_charged` and accounting metadata. A changed body conflicts. A fresh call can fail with 409 `policy_disabled`, `model_unavailable`, `usage_ceiling_reached`, `evidence_limit_exceeded` or `no_permitted_evidence`; none stores a receipt. A disabled policy or unavailable model also blocks receipt lookup results. A revoked assignment denies both new and repeated calls.

## DraftIncidentReply

Write · Access `operations` · Scope `tenant` · Retry `require_key`

Supply `work_item_id` (ID or display key) for a public, active incident. The [offline exercise](../incident-drafts.md) uses `incident_recovery` and the same lifetime ceiling. Success returns `status: simulated`, `staff_brief`, `customer_draft`, `review_token`, `usage_id`, `units: 1` and model and policy versions. Only accounting persists; an exact retry returns `already_charged` without the text or token, including after resolution or closure if the reader, policy and public ticket are still eligible. A fresh key or review on an ended incident cannot return text. Too many reports to cite together return 409 `evidence_limit_exceeded` without charging. No ticket change or dispatch is available.

## ReviewIncidentReply

Read · Access `operations` · Scope `tenant` · Retry `read_only`

Supply `work_item_id`, `usage_id` and `review_token` together before reuse. Optionally edit `follow_up` to `current_status` (default), `last_occurrence` or `affected_tasks`. Returns only the rechecked `customer_draft` and consistency position. This does not spend another unit. On any refusal, including a changed report, expired review or lost access, discard the local draft and token. Never use the prior text as a fallback.
