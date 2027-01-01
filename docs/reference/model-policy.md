# Local model policy

[Command reference](../reference.md) · [Access and retries](../commands.md) · [Worked example](../model-policy.md)

## GetLocalModelPolicy

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Returns `approved_models`, policy `version`, `enabled`, `settings` if selected, `status`, `units_used` and `remaining_units`. No row means disabled at version zero. Both local engines share one lifetime counter. There is no token billing.

## PreviewLocalModelPolicy

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Supply the current `expected_version` and a `settings` object with `model_id`, `model_version`, `evidence_types` and `usage_ceiling`. Select a listed model and exact string version, distinct article kinds and a positive unsigned question count. Returns the proposed next version, evidence and budget effect, `engine`, `max_candidates`, `max_citations`, `simulated` and a reviewer-bound `preview_token`. `budget_scope: company_lifetime` means all readers share the allowance, with no per-reader reservation.

## SetLocalModelPolicy

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Supply `expected_version` and `enabled`. Enabling requires the reviewed `settings` and `preview_token`. A stale review conflicts. Disabling requires an active policy and rejects both enable-only fields. Returns the committed policy view. Retrying returns the historical result, not the latest policy.

## AskLocalKnowledgeQuestion

Write · Access `any` · Scope `tenant` · Retry `require_key`

Send `question` (1–1,024 UTF-8 bytes, not blank). Returns `status: answered` for `local-passage` version `1` or `status: simulated` for `local-quote` versions `1` and `2`, plus `answer`, `citations`, `model_id`, `model_version`, `policy_version`, `usage_id` and `units: 1`. The passage ranker requires at least one filtered question term in the cited text. A title-only match leaves usage unchanged. A permitted exact retry returns only `already_charged` and accounting metadata. A changed body conflicts. A fresh call can fail with 409 `policy_disabled`, `model_unavailable`, `usage_ceiling_reached`, `evidence_limit_exceeded`, `ambiguous_evidence` or `no_permitted_evidence`; none stores a receipt. A disabled policy or unavailable model also blocks receipt lookup results. A revoked assignment denies both new and repeated calls.
