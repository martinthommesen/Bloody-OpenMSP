# Local model policy

[Command reference](../reference.md) · [Access and retries](../commands.md) · [Worked example](../model-policy.md)

## GetLocalModelPolicy

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Returns `approved_models`, policy `version`, `enabled`, `settings` if selected, `status`, `units_used` and `remaining_units`. No row means disabled at version zero. The simulation uses a separate lifetime counter, not token billing.

## PreviewLocalModelPolicy

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Supply the current `expected_version` and a `settings` object with `model_id`, `model_version`, `evidence_types` and `usage_ceiling`. Select a listed model and exact string version, distinct evidence types and a positive unsigned unit count. Returns the proposed next version, evidence and budget effect, `max_citations`, `simulated:true` and a reviewer-bound `preview_token`. `budget_scope: company_lifetime` means all readers share the allowance, with no per-reader reservation.

## SetLocalModelPolicy

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Supply `expected_version` and `enabled`. Enabling requires the reviewed `settings` and `preview_token`. A stale review conflicts. Disabling requires an active policy and rejects both enable-only fields. Returns the committed policy view. Retrying returns the historical result, not the latest policy.

## AskLocalKnowledgeQuestion

Write · Access `any` · Scope `tenant` · Retry `require_key`

Send `question` (1–1,024 UTF-8 bytes, not blank). Returns `status: simulated`, `answer`, `citations`, `model_id`, `model_version`, `policy_version`, `usage_id` and `units: 1`. A permitted exact retry returns only `already_charged` and accounting metadata. A changed body conflicts. A fresh call can fail with 409 `policy_disabled`, `model_unavailable`, `usage_ceiling_reached`, `evidence_limit_exceeded` or `no_permitted_evidence`; none stores a receipt. A disabled policy or unavailable model also blocks receipt lookup results. A revoked assignment denies both new and repeated calls.

## DraftBlueprintWorkflow

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Supply `tenant_id`, `key`, `title`, `major_version`, `minor_version`, `source_ref`, one `request` line of up to 1,024 UTF-8 bytes and a new `idempotency_key`. The [supported phrases](../service-workflows.md#describe-a-company-workflow) require the `workflow_request` scope on `local-quote`. A complete proposal costs one company unit. It returns `usage_id`, model and policy metadata, `proposal_token`, `manifest`, `manifest_sha256`, `source_ref`, source and differences, `assumptions` and a `comparison` with the current revision. There is no save or publish token yet. A clarification returns 400 `workflow_clarification` without a charge. An exact retry returns accounting metadata only.

## ReviewBlueprintWorkflow

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Pass `tenant_id`, `usage_id`, `proposal_token`, `source_ref` and the possibly edited `manifest`. Review rechecks author, company, policy, source and every revision under the key. It returns the normalized manifest, differences, comparison and a draft-only `plan_digest`. Use `manifest_sha256` in the four [workflow simulations](fulfillment.md#simulateblueprintworkflow). Review consumes no units.

## SaveBlueprintWorkflowDraft

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Repeat the reviewed input with `expected_plan_digest` and a new `idempotency_key`. The writer repeats the checks and saves only the reviewed company draft. Stale reviews conflict. Returns `blueprint_id`, `action`, `status`, `manifest_sha256` and `live_effects: false`. A retry returns that original result while authorized. Use [independent release review](../service-workflows.md#try-both-views) for publication.
