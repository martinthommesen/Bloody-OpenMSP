# Service outcomes and proposed fees

[Command reference](../reference.md) · [Verification and synthetic departure](../verification/decision-outcome.md) · [Site rights](../sites.md)

Use a disposable company and synthetic data. One agreement-bound incident identifies an outcome through every attempt and reopening. A customer approves its fee and required effects, reviews independent observations, then accepts the outcome or requests rework. Finance handles export, accounting receipts and subsequent adjustments separately. These commands never run a workflow, contact a supplier, edit an invoice or move money.

Every write takes `site_id`, a fresh `idempotency_key` and the command's `input` object. Supply `scope_token` from `ListServiceDecisionScopes` for creation. Set `kind` to `OUTCOME` on that read to include the eligible incident keys and revisions in `outcome_work`. For every later edit, read `GetServiceDecision` as the acting person and supply `decision_id`, `expected_version` and `review_token`. Retry a lost response with the original request and key. A committed response identifies the decision, site, kind and new version. Use `ListServiceDecisionHistory` for immutable revisions.

Provider operations require an owner, operator or assigned provider operator. Customer readers need `VIEW`, `SIGN_OFF` and `BILLING`. Both customer decisions also require `APPROVE`. The reviewer must be independent of the proposer, performers and witnesses. A replacement grant cannot revive prior consent. Only the provider sees incident identifiers, private costs, source references, attempt records and drafts.

If the purchase or agreement changes, `GetServiceDecision` shows `current: false` and an empty `details.actions` list. The outcome and its checks remain readable. Finance can still reconcile an earlier export or review a reduction against an acknowledged fee.

## ProposeServiceOutcome

Write · Access `operations` · Scope `tenant` · Retry `require_key`

Select an active `TROUBLE_TICKET` by ID or display key. Use [CreateWorkItem](workspace.md#createworkitem) and [BindWorkAgreement](agreements.md#bindworkagreement) first. The binding must belong to the approved site's service, duty, agreement revision and customer clause during the effective purchase. This path accepts manually bound incidents. A related customer case cannot open another fee. Reusing the incident under a different display key or unit code conflicts.

Example `input` for a fictional GBP 45 departure. Replace the key and initial revision with the selected incident.

```json
{
  "work_item_id": "INC-2",
  "work_version": 1,
  "unit": "departure",
  "effects": ["handover", "assignment-returned"],
  "amount_minor": 4500,
  "finality_secs": 60,
  "freshness_secs": 300
}
```

Choose one to eight distinct effects. Unit, effect and source codes use 1 to 64 lowercase letters, digits or hyphens with no leading or trailing hyphen. Set a positive fee in the purchase currency. Amounts and total attempt costs must fit a signed 64-bit integer. Use whole seconds with `0 < finality_secs < freshness_secs <= 7776000`.

## DecideOutcomeScope

Write · Access `any` · Scope `tenant` · Retry `require_key`

Send `decision` as `APPROVE` or `WITHHOLD` with a visible single-line `reason`. Approval covers the named effects, timing and price. Withholding prevents attempts from counting until approval. After a grant expires or changes, request rework where needed and obtain a fresh scope decision before continuing.

## RecordOutcomeAttempt

Write · Access `operations` · Scope `tenant` · Retry `require_key`

Send `kind`, a unique `source_id`, positive `source_version`, nonnegative `cost_minor` and the current `work_version` from `decision.details`. Each submission starts a new attempt and supersedes previous checks. Report costs in the purchase currency, including zero. They never increase or offset the unit fee.

`AI_HANDOFF`, `AI_ASSERTION` and `RETRY` only record activity. A `MANUAL` or `WORKFLOW` completion candidate requires `RESOLVED` or `CLOSED` work through [TransitionWorkItem](workspace.md#transitionworkitem). Either path still requires independent observations. A local synthetic assistant provides a private draft and source links on read. It cannot decide, authorize or submit anything.

## RecordOutcomeProof

Write · Access `operations` · Scope `tenant` · Retry `require_key`

A second operator supplies `effect`, `result`, `source_id`, `source_version`, `observed_at` and `work_version`. The witness cannot have proposed the unit, performed an attempt or resolved the incident. Use independent sources for each effect. The observation must fall between the candidate record and submission, inclusive, at a whole RFC 3339 second. The work revision must still match, even after same-second reopening and resolution.

A `VERIFIED` observation counts while its age is strictly below `freshness_secs`. `UNKNOWN`, missing and expired observations hold the outcome for review. Supply a later observation with a new source or a higher revision of the same source for the same effect. `CONTRADICTED` requires another completion attempt. The rework window starts again when fresh evidence is recorded. A provider operator's witness assignment must remain current. Request a fresh observation if the assignment ends.

## DecideServiceOutcome

Write · Access `any` · Scope `tenant` · Retry `require_key`

Send `decision` as `ACCEPT` or `REWORK` and a single-line `reason`. Acceptance requires live consent, the unchanged completed work revision, all effects verified and the full rework window elapsed. Silence leaves the decision pending. Rework keeps the same unit, invalidates prior proof and acceptance and withdraws an outstanding fee proposal. Once finance authorizes export, use the separate adjustment process.

If proof expires after acceptance and before authorization, the customer must request rework before staff can record a new attempt and observations. An accounting rejection closes the export without a settlement. Only an acknowledged or settled fee can receive a reduction.

## ProposeOutcomeCharge

Write · Access `operations` · Scope `tenant` · Retry `require_key`

Send only a private `reason` in `input`. The command rechecks both customer decisions, the linked work and proof freshness. It proposes the exact approved unit amount once. Price overrides and duplicate proposals fail. Finance must recheck eligibility before authorizing export. An accounting receipt records processing separately from settlement.
