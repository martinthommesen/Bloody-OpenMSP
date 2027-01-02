# Knowledge and intent

[Command reference](../reference.md) · [Access and retries](../commands.md)

Follow [the knowledge guide](../knowledge.md) for working examples. Search and service recommendations use local records. A citation names the version used. Check it against the current article before relying on the content.

## SearchKnowledgeEntries

Read · Access `any` · Scope `tenant` · Retry `read_only`

Optionally supply `query_text` of up to 1,024 bytes. `top_k` defaults to 20 and is capped at 50. An omitted or empty query finds recent articles. Optional `entry_kind` and `retrieval` narrow or tune the search. Returns visible `results` with citations.

## ListKnowledgeEntries

Read · Access `any` · Scope `tenant` · Retry `read_only`

Read a page of `entries` by most recent update. Optional `entry_kind` selects a single kind. Results can include approved provider copies for eligible readers. `review_due_at` is the earliest due date among private proposals the caller may review for that article.

## GetKnowledgeEntry

Read · Access `any` · Scope `tenant` · Retry `read_only`

Send `knowledge_entry_id` for `entry`. A link to source work is hidden if the caller cannot read that work. An owner reading a shareable local article also receives an editable `provider_draft`. Customer-facing titles and bodies are projected without raw addresses or directory subject links, including stored rows and approved provider copies.

Only the requester who confirmed the current revision receives `self_service_confirmed: true`. Removed articles still return 404. Use the [outcome summary](#getrunbookoutcomesummary) for authorized historical references.

## ConfirmKnowledgeSelfService

Write · Access `any` · Scope `tenant` · Retry `require_key`

Only a requester may submit this action. Pass `knowledge_entry_id`, positive integer `cited_version` and a fresh `idempotency_key`. Returns the article ID, revision and `confirmed: true`. Both a new submission and a retry require the current visible revision. Search, intent and article reads do not record confirmations.

## RecordRunbookOutcome

Write · Access `staff` · Scope `tenant` · Retry `replay`

Send a visible incident's `work_item_id` (ID or display key), `knowledge_entry_id`, current positive integer `cited_version` and `outcome` (`HELPED`, `FAILED` or `NEEDS_CORRECTION`). For a private correction send `NEEDS_CORRECTION` and all four of `correction_title`, `correction_body_markdown`, `review_owner` (one exact line, up to 150 UTF-8 bytes) and `due_at` (UTC whole second, after now and at most 90 days ahead). The article text limits and [private-reference checks](../knowledge.md#share-a-reviewed-copy) apply. No incident transition is performed.

Returns `outcome_id`, canonical `work_item_id`, `work_display_key`, article ID, cited revision and outcome, plus `revision_id` and `revision_version` for a draft. Use separate keys for independent reports. A keyed retry checks current incident access, the saved audiences and the current article revision. A stale version conflicts without writing.

## ListIncidentRunbookCitations

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Send `work_item_id` and optional `page`. Returns `citations` newest first and `page`. Each citation includes `knowledge_entry_id`, `cited_version`, `outcome`, `created_at` and `retired`. Only a still-current article revision includes its title. Both the recorded audiences and current incident and article access must permit the reference. Removed articles require operations access.

## GetRunbookOutcomeSummary

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Supply `knowledge_entry_id`. Optional `cited_version` selects a single revision; omit it for all revisions. `window_days` accepts integers 1 to 90, default 30. `summary.since` and `through` are inclusive UTC timestamps. The selected organization alone contributes evidence, including for a shared copy.

- `explicit_outcomes` counts visible reports. `reuse`, `reported_success`, `failed` and `needs_correction` count distinct visible incidents per category. `resolved`, `reopens` and `linked_repeat_requests` count visible incidents with a subsequent resolution, reopen or duplicate link respectively. `recent_outcomes` contains up to 16 of the counted reports, newest first. `confirmed_self_service` counts distinct confirming requesters, not views or searches. `outcomes_limited` is true when more than the first 1,024 reports or 1,024 confirming requesters match.
- `pending_revision_count`, `pending_revisions` and `revision_page` describe proposals this caller can review, independent of the time window. Pass `page` to read up to eight at a time by due date and ID. These private rows include the proposal text, requester of the review, cited revision, incident reference, review owner, deadline and overdue flag.
- A retired article requires operations access, a trusted retirement record and a matching citation to work still visible. A missing or foreign article or an unreferenced retired revision returns 404. `retired: true` includes the last visible citation in posting order even outside the window. Reports dated after `through` stay out of the counts and recent outcomes. The removed article and withdrawal reason remain private. `article_version` is the current version for review, including the last local version or the provider withdrawal marker version.

## ReviewRunbookRevision

Write · Access `operations` · Scope `tenant` · Retry `replay`

Send `knowledge_entry_id`, `revision_id`, the proposal's `expected_version`, `expected_article_version` and `decision` (`publish` or `reject`). A local proposal is available to the assigned operator, administrator or owner. A shared proposal requires the owner. Publication requires a live article still at the cited revision. It checks the replacement text and retains the article's audience and links. A withdrawn or stale draft can be rejected at the trusted current version, never published.

Returns `revision_id`, the new proposal `version`, `status` (`PUBLISHED` or `REJECTED`), article ID, `article_version`, `cited_version` and `retired`. A keyed retry requires current review and work access and the saved versions and state. A stale decision cannot overwrite a newer article.

## UpsertKnowledgeEntry

Write · Access `staff` · Scope `tenant` · Retry `replay`

Pass `entry_kind` (`runbook`, `known_error`, `faq` or `postmortem`), `title` and `body_markdown`. New entries default to `TENANT_INTERNAL`. Include `knowledge_entry_id` and `expected_version` for an edit. Omitting `source_work_item_id` keeps the existing link. Send JSON `null` to remove it. Clear service links separately with `related_cfs_uris` set to `[]`. `PUBLIC_REQUESTER` and `TENANT_INTERNAL` titles and bodies are customer-facing: before saving, each token delimited by ASCII controls (bytes 0 to 32) or Unicode White_Space and containing `@` or a case-insensitive marker from `[subject:`, `{{subject:`, `[pii:` or `{{pii:` is replaced with `[redacted]`, independent of the directory; the original delimiter bytes and ordinary punctuation or multibyte text outside those tokens are preserved. `MSP_INTERNAL` content may still link a registered contact as `[subject:<id>]`. Returns `knowledge_entry_id` and `version`.

On retry, the current article must still be visible to the caller, along with any work item it currently cites. A successful retry returns the saved ID and version, even after a later visible edit.

## DeleteKnowledgeEntry

Write · Access `staff` · Scope `tenant` · Retry `replay`

Supply a local `knowledge_entry_id` and `expected_version`. Deletes the tenant article. A previously promoted provider copy has its own lifecycle.

For a keyed deletion the caller must be able to read any linked source work. A retry checks the original audience and canonical source work ID retained privately in the encrypted receipt. The article must still be absent. Missing removal evidence prevents replay.

## PromoteKnowledgeEntry

Write · Access `owner` · Scope `tenant` · Retry `replay`

Review a local runbook or postmortem, remove private material, then supply `knowledge_entry_id`, `expected_source_version`, `sanitized_title` and `sanitized_body_markdown`. The provider gets a separate staff-only copy. The result names its `knowledge_entry_id` and `version`. Automatic checks cannot replace human review.

Retrying a promotion requires the same shared publication and version to remain available.

## RouteConversationalIntent

Read · Access `any` · Scope `tenant` · Retry `read_only`

Send a nonempty `user_utterance` of at most 1,024 bytes. Returns `cited_knowledge` and a recommended kind. For a suggested service, confirm `blueprint_id`, `expected_spec_digest` and `values` in `confirmed_selection`. Omit unselected optional fields. Empty strings and dashes are explicit values and must match the field schema. Check `remaining_required_fields`. A complete valid selection yields a draft `catalog_request` for a separate [work submission](workspace.md#createworkitem).

## WithdrawSharedKnowledgeEntry

Write · Access `owner` · Scope `directory` · Retry `require_key`

Pass the shared `knowledge_entry_id`, its `expected_version`, a private-data-free `reason` of up to 512 UTF-8 bytes and an idempotency key. Omit the tenant. Returns `withdrawn`, the committed version and the ID. [Withdrawal](../knowledge.md) stops future use of the shared copy. The source and other publications retain their own state.

Only the original owner can replay the withdrawal. The source article may already have been deleted.
