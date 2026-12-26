# Site readiness

[Command reference](../reference.md) · [Access and retries](../commands.md)

Use the [handover guide](../readiness.md) to prepare the support team, runbook, inventory and monitors. Every write requires a unique `idempotency_key`. Read current readiness again before relying on a previous decision.

## CheckSiteReadiness

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Preview a proposal with `site_id`, `expected_version` of the current handover (0 for the first), `support_summary` and `config`. Provide `team_id`, `runbook_id`, optional `minimum_responders` (1–256, default 1) and optional lists `monitor_ids` and `shared_resource_ids` (up to 128 distinct IDs each). Shared IDs identify accepted local resources at the same site. `shared_resources` counts those connections. Returns `readiness` with the current evidence and blockers. A preview cannot grant support.

## SubmitSiteReadiness

Write · Access `staff` · Scope `tenant` · Retry `require_key`

Send the same fields as `CheckSiteReadiness` with a fresh key. The current proposal must be absent, rejected or withdrawn. Returns the recorded `readiness` awaiting customer sign-off. Resolve every blocker before submission.

## GetSiteReadiness

Read · Access `any` · Scope `tenant` · Retry `read_only`

Provide `site_id` with active `VIEW` access. Returns current `readiness` including the status, `ready` flag and version. A persisted proposal also carries `recorded_status` so a blocked site can still distinguish a past acceptance from an outstanding decision. For a submitted proposal, check the support summary, counts and blockers. An independent customer signatory receives a `review_token` on a pending proposal. It binds the current actor and role to the terms. The proposer never receives one, even with another role. Staff can also see the current `team_name` and internal `runbook_title` when available, plus the last applied `replacement_id` for the scope. Internal details are limited to staff.

## DecideSiteReadiness

Write · Access `any` · Scope `tenant` · Retry `require_key`

Use `site_id`, `expected_version`, `review_token`, `decision` (`APPROVE` or `REJECT`), `reason` and `evidence_reference`. Only a company administrator or a scoped customer with `SIGN_OFF` can decide. The submitter cannot decide. Approval requires current, matching evidence. Returns `readiness`.

## WithdrawSiteReadiness

Write · Access `any` · Scope `tenant` · Retry `require_key`

Withdraw a pending proposal or an acceptance with `site_id`, `expected_version` and `reason`. Requires `SIGN_OFF`. Returns the withdrawn `readiness` and preserves earlier evidence. A new proposal needs a fresh decision.

## ListReadinessHistory

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Pass `site_id` and optional `page`. Returns `events` for the site, newest first. Inspect each saved record and the evidence available at that time. A history entry does not establish current readiness.
