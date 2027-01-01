# Site readiness

[Command reference](../reference.md) · [Access and retries](../commands.md)

Use the [handover guide](../readiness.md) to prepare the team, runbook, inventory and signals. Each write requires a fresh `idempotency_key`. Reuse the original key and unchanged input only to retry that action. A retry rechecks current access and the saved revision. Superseded decisions cannot restore an earlier approval.

## CheckSiteReadiness

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Preview a proposal with `site_id`, `expected_version` of the current customer handover (0 for the first), `support_summary` and `config`. Provide `team_id`, `runbook_id`, optional `minimum_responders` (1–256, default 1) and optional lists `monitor_ids` and `shared_resource_ids` (up to 128 distinct IDs each). Shared IDs identify accepted local resources at the same site. Returns `readiness` with current evidence, blockers and the current `onboarding_version`. The preview saves nothing.

## PrepareSiteOnboarding

Write · Access `staff` · Scope `tenant` · Retry `require_key`

Send the checked fields and `onboarding_version` from the preview (0 before the first draft). The customer handover must be absent, rejected or withdrawn. Clear all blockers first. Saves a private `PROVISIONAL` scope and its evidence and returns `onboarding`. Preparing again replaces the previous scope and requires another lead decision.

## GetSiteOnboarding

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Supply `site_id`. Returns `onboarding` with a separate `version`, current `status` and the available `lead` if appointed. Version 0 means no draft. A saved scope includes `handover_version`, the preparer, terms, evidence, blockers and `recorded_status`. Compare these with the current status (`PROVISIONAL`, `APPROVED`, `REJECTED` or `SUPERSEDED`). Only the [designated operator](organization.md#grantsiteaccess) receives a `review_token` for a provisional draft.

For the [first-site guide](../first-site.md), add `template` (`managed_network` or `cold_storage`) and optionally a `service_id` from this site. A delivery selector without a template is invalid. The separate `guide` object reports current `handover`, readiness `blockers` and counts for all units at this site (`equipment`), units in stock or assigned (`installable`) and deployed units (`installed`). Without a delivery, `service_id` is empty and `repair` is `MISSING` (not assessed). With one, `repair` uses the [support coverage](agreements.md#getsupportcoverage) outcome.

For a blocking inventory review, `discrepancy` describes the issue at `review_position`. Use `review_source_id` and `review_id` to open that exact review. The guide prefers unexpected equipment and skips reviews covered by a current approved exception. The review identifiers and position are empty when no review blocks handover.

`next` suggests one action from `APPOINT`, `IMPORT`, `RECEIVE`, `INSTALL`, `MAP`, `DELIVERY`, `COVERAGE`, `PREPARE`, `LEAD_REVIEW`, `SUBMIT`, `RESTORE`, `WITHDRAW`, `SIGN_OFF`, `INPUTS`, `ACTIVATION`, `CLOCKS` or `REQUEST`. Reading the guide saves no template, contact or review.

When a managed site has no installed or usable units, `RECEIVE` directs the lead to an existing order awaiting delivery at this site. Before suggesting `REQUEST`, the guide checks whether the repair clocks can be set. `CLOCKS` asks the provider owner to review the calendars, even if the repair duty is allowed. The guide omits the private clock details.

`lead` identifies the appointed operator. Only owners, company administrators and that lead can see suggested `signatory` and `requester` actor IDs. These are individual current site or company grant contacts, not a directory or proof of an account. Empty fields mean no suggestion is available to this reader. The case and decision commands check live authority independently.

A saved draft also returns `onboarding.installation_comparison`. It pairs the evidence retained for this exact onboarding revision with the current assessment in the same authorized read. The additional field is absent at version 0, in write replies and retries, in history and in customer readiness.

When `state` is `COMPLETE`, compare `recorded_version`, `recorded_checked_at` and `current_checked_at`. Times are UTC seconds. The `rows` array lists the union of sources in ascending `source_id` order. A site with no installations returns an empty array.

- Each row has a `binding` of `SAME`, `CHANGED`, `ADDED`, `REMOVED` or `UNRESOLVED`. A known source or manifest revision change remains visible even without a reading. With the same source and manifest, a missing reading leaves the match unresolved. Added and removed describe membership in the assessment.
- The `observation` is `SAME`, `LATER`, `RECORDED_ONLY`, `CURRENT_ONLY` or `NEITHER`. For example, `SAME` binding and `LATER` observation means a new poll confirmed the same installation. Reopen a pending review before voting. The existing status and blockers determine whether approval applies.
- Each present side, `recorded` or `current`, has `source_version`, `manifest_version` and `evidence_revision`. A reading adds `sequence` and `observed_at`. Without one, the evidence revision is 0 and both reading fields are absent. A later return to an earlier equipment value still has a new revision.

Otherwise the comparison contains only `state`. `UNAVAILABLE` means no exact event was found. `INCONSISTENT` covers ambiguous or contradictory evidence. `CLOCK_CONFLICT` covers a check preceding its reading or a live assessment preceding the saved check. `OVER_LIMIT` means a side exceeded 128 sources or observations. There is no partial list. These results leave the current determination and review token rules unchanged. The comparison provides no independent assurance of freshness or authorization.

## DecideSiteOnboarding

Write · Access `staff` · Scope `tenant` · Retry `require_key`

As the current site lead, send `site_id`, the draft version as `expected_version`, the lead’s `review_token`, `decision` (`APPROVE` or `REJECT`), `reason` and `evidence_reference`. The server checks the actor, role, grant, any provider assignment, exact scope and latest installation observations. Reopen the review after a newer report. Approval requires no blockers. Returns `onboarding` including the recorded `decision`. Only approval can verify matching equipment. The customer still has no proposal to sign.

## SubmitSiteReadiness

Write · Access `staff` · Scope `tenant` · Retry `require_key`

Send `site_id`, the approved `onboarding.version` as `onboarding_version` and its `handover_version` as `expected_version`. The server takes the summary and requirements from the approved scope. Sending edits here fails. The lead appointment, evidence and approval must still be current. Returns `readiness` awaiting customer sign-off.

## GetSiteReadiness

Read · Access `any` · Scope `tenant` · Retry `read_only`

Provide `site_id` with active `VIEW` access. Returns current `readiness` including the status, `ready` flag and customer handover version. A submitted proposal also carries `recorded_status` so a blocked site can distinguish an acceptance from an outstanding decision. Check the summary, coverage counts, exceptions and blockers. An independent customer signatory receives a `review_token` on a pending proposal. Staff can also see `onboarding_status`, the linked decision, team, internal runbook, technical evidence and any applied `replacement_id`. Customer accounts cannot read an onboarding draft or private evidence.

For staff, `evidence.bindings.units` records each installed asset ID and its installation version. Starting and completing maintenance advance the asset’s custody history while preserving its installation version. Use the current [asset version](assets.md#getasset) for movement and replacement commands.

## DecideSiteReadiness

Write · Access `any` · Scope `tenant` · Retry `require_key`

Send `site_id`, `expected_version`, the customer’s `review_token`, `decision` (`APPROVE` or `REJECT`), `reason` and `evidence_reference`. Only a company administrator or scoped customer with `SIGN_OFF` can decide. The preparer, lead and submitter cannot decide even under a different role. Approval requires current evidence and a matching lead decision. Returns `readiness`.

## WithdrawSiteReadiness

Write · Access `any` · Scope `tenant` · Retry `require_key`

Withdraw a pending proposal or an acceptance with `site_id`, `expected_version` and `reason`. Requires `SIGN_OFF`. Returns the withdrawn `readiness` and preserves earlier evidence. A new proposal needs fresh onboarding and customer decisions.

## ListOnboardingHistory

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Pass `site_id` and optional `page`. Returns private `events`, newest first. Each includes the actor, role, prepared or decided `record`, evidence at the time and `current_status`. A superseded approval retains its original vote, authority, reason and reference.

## ListReadinessHistory

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Pass `site_id` and optional `page`. Returns `events` for the site, newest first. Each customer handover record links to its lead decision and includes evidence at the time. Use `GetSiteReadiness` to check current support.
