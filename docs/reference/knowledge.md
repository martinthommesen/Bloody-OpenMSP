# Knowledge and intent

[Command reference](../reference.md) · [Access and retries](../commands.md)

Follow [the knowledge guide](../knowledge.md) for working examples. Search and service recommendations use local records. A citation names the version used. Check it against the current article before relying on the content.

## SearchKnowledgeEntries

Read · Access `any` · Scope `tenant` · Retry `read_only`

Optionally supply `query_text` of up to 1,024 bytes. `top_k` defaults to 20 and is capped at 50. An omitted or empty query finds recent articles. Optional `entry_kind` and `retrieval` narrow or tune the search. Returns visible `results` with citations.

## ListKnowledgeEntries

Read · Access `any` · Scope `tenant` · Retry `read_only`

Read a page of `entries` by most recent update. Optional `entry_kind` selects a single kind. Results can include approved provider copies for eligible readers.

## GetKnowledgeEntry

Read · Access `any` · Scope `tenant` · Retry `read_only`

Send `knowledge_entry_id` for `entry`. A link to source work is hidden if the caller cannot read that work. An owner reading a shareable local article also receives an editable `provider_draft`. Customer-facing titles and bodies are projected without raw addresses or directory subject links, including stored rows and approved provider copies.

## UpsertKnowledgeEntry

Write · Access `staff` · Scope `tenant` · Retry `replay`

Pass `entry_kind` (`runbook`, `known_error`, `faq` or `postmortem`), `title` and `body_markdown`. New entries default to `TENANT_INTERNAL`. Include `knowledge_entry_id` and `expected_version` for an edit. Omitting `source_work_item_id` keeps the existing link. Send JSON `null` to remove it. Clear service links separately with `related_cfs_uris` set to `[]`. `PUBLIC_REQUESTER` and `TENANT_INTERNAL` titles and bodies are customer-facing: before saving, each token delimited by ASCII controls (bytes 0–32) or Unicode White_Space and containing `@` or a case-insensitive marker from `[subject:`, `{{subject:`, `[pii:` or `{{pii:` is replaced with `[redacted]`, independent of the directory; the original delimiter bytes and ordinary punctuation or multibyte text outside those tokens are preserved. `MSP_INTERNAL` content may still link a registered contact as `[subject:<id>]`. Returns `knowledge_entry_id` and `version`.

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
