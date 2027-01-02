# Work, updates and files

[Command reference](../reference.md) · [Access and retries](../commands.md)

Use a work item ID or display key such as `INC-1` for a work reference. Assign `visibility` as `PUBLIC_REQUESTER`, `TENANT_INTERNAL` or `MSP_INTERNAL` within your access. The record and its notes and files have separate audience checks. See [work states](../work.md), [the queue](../../domains/work_queue.blood) and [file transfer limits](../attachments.md).

## PreviewIncidentQueue

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Rehearse [one synthetic incident queue](../incident-queue.md) with an explicit `tenant_id`, source `manifest`, company and team `mapping`, independent `control_totals` and `csv`. The `preview` lists accepted mappings, holds and remedies, the excluded row count, missing source IDs and reconciliation totals. Activation stays blocked. The command creates no tickets, starts no timers and sends no notifications.

Each entry in `preview.held` gives the one-based data `row`, first `reason` and suggested `action`. It includes `source_id` only for an exact match in the manifest. Repeated IDs and incident numbers hold every copy. Use `row` in the current export to distinguish copies or locate a hold without an ID.

## ReviewIncidentQueueImport

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Check the [synthetic export and content](../incident-queue.md#transfer-a-synthetic-queue) with the preview fields plus `content`. `review` includes current teams, accepted mappings, archived count, holds, exclusions, reconciliation, unmatched content and verified byte count. Only a reconciled selection returns a `selection_digest`. Neither a review nor a preview imports a ticket.

## StageIncidentQueueImport

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Resubmit the complete reviewed input, its `queue_id`, `selection_digest` and `expected_version` (0 for a new queue). Each call stores the next `batch_size` incidents privately (1 to 16, default 16). Check `queue.stage.staged`, `ready` and `queue.version` before resuming. `restart: true` explicitly replaces pending content after a fresh review, never active work.

## ConfirmIncidentQueueImport

Write · Access `admin` · Scope `tenant` · Retry `require_key`

After freezing the synthetic source, supply `source_frozen: true`, the complete reviewed input, `queue_id`, `selection_digest` and the ready queue's `expected_version`. The command rechecks the selection, team versions and stored content and publishes the complete batch or nothing. `queue.active` reports applied and repeated incidents, transferred totals, cutover position and actor. [Later exports](../incident-queue.md#apply-a-later-export-or-return-the-queue) use the same review, stage and confirm steps.

## GetIncidentQueueImport

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Supply `tenant_id` and `queue_id` (`source/company/queue`). Read `queue.writer`, `version`, `checkpoint`, any pending `stage`, the `active` or `returned` transfer and `bindings`. Source history is read-only. Match `bindings[].source.files` to `attachment_ids` by position; use [ListAttachments](#listattachments) for authorized local files. Returned bindings are historical, not live file links. Pending bodies are never in the response.

For an enrolled queue, `run` adds `site_id`, `site_version`, `site_current`, `source_ids`, the original cutover, `updates`, `source_position`, `confirmed`, `last_reconciled`, `lag`, `unresolved`, `local_edits`, any `conflict` and the last actor and boundary for each [parallel-run step](../incident-parallel.md). Pending updates that add files include `reserved` with the `work_item_id`, file `count` and `bytes` held for delivery. `active` is the last transfer to OpenMSP, not a claim that it still owns the queue. Read `writer` afresh.

## RollbackIncidentQueueImport

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Supply `tenant_id`, `queue_id`, `expected_version`, the **active** `selection_digest` and `source_ready: true`. Only an unchanged cutover can return to the original service. Removes this queue's local tickets and file bytes, retains the read-only source record and records `returned_by` and `returned_at`. No external writer is contacted or changed.

## ResolveIncidentLink

Read · Access `operations` · Scope `tenant` · Retry `read_only`

Supply `source_link` as `source/company/queue/source-id`. For an active visible ticket, `incident` identifies the canonical work ID, display key, source number and ID, reconciled revision, current work version and `writer`. `write_at` is the source link or local work ID. It is absent while frozen.

## ResumeIncidentQueueSource

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Start a [parallel run](../incident-parallel.md) or return an unchanged queue. Supply the complete reviewed source export, `source_ready: true`, `source_ids` in binding order and the active digest. All six parallel writes require `tenant_id`, `queue_id`, `expected_version`, `cutover_seq` from `active`, `site_id`, `site_version`, `selection_digest` and `idempotency_key`. Site membership, the active import and local work must match. The original desk now writes; existing OpenMSP tickets become read-only. Import staging, confirmation and rollback no longer apply to this queue.

## RecordIncidentQueueUpdate

Write · Access `admin` · Scope `tenant` · Retry `require_key`

On the source side, supply the [parallel controls](#resumeincidentqueuesource), next one-based `position`, complete later export and its reviewed digest. Change exactly one incident by one revision. The encrypted offline peer keeps the export until delivery. New files reserve their work-item and company capacity until delivery; a position that would exceed either limit returns 409 without changing the queue, so freeze and transfer remain possible at the previous position. A competing edit can return `progress.conflict` instead of advancing: stop and review. A repeated position with identical content returns `duplicate: true`.

## DeliverIncidentQueueUpdate

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Use the [parallel controls](#resumeincidentqueuesource) with `position` and digest from `run.updates`. Only `confirmed + 1` can advance the read-only copy. A gap or wrong digest fails without advancing. Delivery consumes the pending position's reserved file capacity as it creates the local files. Redelivery of an already applied position returns `duplicate: true` without reapplying it. A retry with the same key and body returns its original receipt.

## ResolveIncidentQueueConflict

Write · Access `admin` · Scope `tenant` · Retry `require_key`

After inspection, reject a competing edit using the [parallel controls](#resumeincidentqueuesource), the `position` and `selection_digest` of `run.conflict`, and a one-line `reason`. This retains the accepted record. Read `run.rejected` for the review decision. Submit any correction as a new revision, not a rewritten update.

## FreezeIncidentQueue

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Supply the [parallel controls](#resumeincidentqueuesource), latest source `position` and its digest (position zero uses the active digest). `writer: frozen` blocks ordinary edits on both sides while the remaining confirmed deliveries drain. A conflict blocks the freeze.

## TransferIncidentQueue

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Submit the [parallel controls](#resumeincidentqueuesource), complete final export, frozen `position` and digest after all updates are confirmed. Rechecks totals, evidence, membership and local versions before changing `writer` to `openmsp` and recording a new `active.cutover_seq`. Use the new boundary for a possible return.

## PreviewProblemLink

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Supply visible `source_work_item_id` (a problem) and `target_work_item_id` (an incident or change), each as an ID or display key. In one tenant snapshot the command returns only `source` (`id`, `display_key`, `version`), `target` (`id`, `display_key`, `title`, `lifecycle_state`, `version`), `link_kind` (`suspected_cause_of` or `mitigated_by`), and `primary_resource_uri` (the current canonical change resource for `mitigated_by`, or the stored incident resource for `suspected_cause_of`, empty when absent), plus the standard command `consistency` field. It resolves current resource aliases for scoped changes, preserves the optional problem scope and blank-resource rules, and rejects a mismatched change resource. Missing, blank, whitespace-only or non-text endpoint fields, a non-problem source, an unsupported target kind, a self-link, a blank change resource or a mismatched resource return 400. A foreign tenant or Requester caller returns 403; hidden or unknown endpoints return 404. Preview takes endpoints only; `LinkWorkItems` revision checks and explicit `link_kind` requirements do not apply. The workspace binds the returned revisions to its review form and displays the returned target resource escaped. Preview creates no link, journal entry or receipt; use [LinkWorkItems](#linkworkitems) to revalidate the current versions and aliases and commit the link.

## CreateWorkItem

Write · Access `any` · Scope `tenant` · Retry `replay`

Pass `kind` and `title` for a new item. An incident uses `TROUBLE_TICKET`. Priority defaults to 2 (an explicit 0 on creation also uses 2), severity to `MINOR` and visibility to `PUBLIC_REQUESTER`. For a [catalog order](../catalog.md), use `catalog_request` instead. Supply selected fields as text in `catalog_request.values`. Leave out unselected fields. The [workspace form](../catalog.md) uses `value_mode` set to `browser_form` for placeholders. Returns `work_item` with an ID, display key and version.

Supply priority as a whole number from 1 through 5. Omit it or send `0` on creation to use the configured default. Use RFC 3339 text or epoch seconds for timestamps, a string array for `impacted_cfs_uris` and strings for text fields, including `blueprint_id` and `requester_pseudonym_id`. Only `change_type`, `risk_level` and `description_md` accept `null` to clear the field. Invalid types return 400 without a write.

Requesters can submit incidents and orders. They always receive their own `requester_pseudonym_id`. Omit assignments, department and SLA policy or send empty strings for those fields. Nonempty strings return 403 and malformed values return 400. Only staff can call `UpdateWorkItem` and `TransitionWorkItem`.

## GetWorkItem

Read · Access `any` · Scope `tenant` · Retry `read_only`

Pass `id_or_display_key` to read one visible `work_item`. Running timers reflect the read time. This call does not record deadline events.

## GetIncidentProcessView

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Pass `window_from` and `window_to` for a half-open period of up to 365 days. Supply both `compare_from` and `compare_to` for a second period. Optional `assigned_team_id` (current team) and `work_item_id` (ID or display key) apply to both. Returns `window`, `filters`, `summary`, up to ten ranked `incidents`, `paths_truncated` and optional `comparison`. Only visible incidents and authorized evidence contribute. Narrow a selection over 256 incidents. See [Incident delays](../incident-process.md) for wall-time buckets, local service clocks, incomplete histories and evidence limits.

## ListWorkItems

Read · Access `any` · Scope `tenant` · Retry `read_only`

Returns a page of visible `work_items`. Use `assigned_team_id`, `assignee_pseudonym_id` or `requester_pseudonym_id` for an exact match. `impacted_cfs_uri` must match a stored service URI. `search_query` searches the display key, title and description without regard to case. Omit any of these string filters or send an empty string to leave it open. The ID and URI filters compare literally: surrounding whitespace, control characters or nonbreaking spaces are not trimmed or normalized and select no rows; a valid exact ID or URI matches its stored value.

Set `only_sla_breached` to Boolean `true` to show only items with a breach as of this read. It defaults to `false`. Use arrays for `kinds` and `lifecycle_states`. Omission and empty arrays leave that filter open. Supplying the wrong type for these filters, including `null`, returns 400 even on an empty list. Unknown classification names are valid strings and select no rows rather than widening the list.

To filter by `priority`, use a whole number from 1 through 5. Omission and `0` select all priorities. The command validates priority before the other work filters, even on an empty list. For queue counts choose `queue` from `open`, `mine`, `unassigned` and `closed`. Then `sort` accepts `priority` (default), `newest`, `updated` or `deadline`.

## UpdateWorkItem

Write · Access `staff` · Scope `tenant` · Retry `replay`

Pass `work_item_id`, `expected_version` and the fields to edit, such as `title`, `description_md`, `priority` or `assigned_team_id`. Set `update_impacted_cfs_uris` to Boolean `true` and provide `replace_impacted_cfs_uris` as a string array to replace the service list. The replacement list is validated whenever supplied, even when the flag is omitted or `false`; it is applied only with a `true` flag, which also requires the list. Returns the revised `work_item`. Accepted order inputs are immutable.

Set `require_available_assignee` to Boolean `true` with `assignee_pseudonym_id` to require a current choice from [ListTeams](organization.md#listteams) in the writer transaction. An unavailable responder returns 409 without changing the ticket. This guard applies to new assignments, not authorized replay of an existing receipt. Omit it for ordinary edits.

Changing an incident's team, assignee or SLA policy here or in `TransitionWorkItem` records a single `work_handoff` timeline entry in the same commit. It is for staff and remains provider-only if either work revision is provider-only. Unchanged assignments, rejected edits and exact retries do not create another handoff.

Each supplied work field uses the same typed rules as creation and is validated before permissions, version conflicts and storage; malformed `update_impacted_cfs_uris`, missing or wrong-typed replacement lists, malformed `description_md`, mixed valid/invalid edits, and requester-restricted values return 400/403 before any field, revision, journal, notification or delivery changes. Type errors return 400 before requester restrictions or stale-version conflicts. Requester field restrictions apply on edit as well as creation; authorized operator changes and valid requester edits remain allowed. A rejected keyed edit does not consume its key: the corrected request can reuse it once and exact replay returns the saved reply.

## TransitionWorkItem

Write · Access `staff` · Scope `tenant` · Retry `replay`

Supply `work_item_id`, `expected_version` and `target_lifecycle_state`. Include `status_change_reason` where required. Edits and the state change commit as one revision. Returns the updated `work_item`. A disallowed transition leaves the original record and history intact.

## AppendTimelineEntry

Write · Access `any` · Scope `tenant` · Retry `replay`

Pass `work_item_id`, `body_md` and `visibility`. The service assigns the author, tokenizes the body and returns `entry`. For incident comments it records the ticket's current `work_version` at posting, independent of any version in the text or request. Optional `email_message_id`, `email_in_reply_to` and `external_chat_thread_id` preserve thread references.

## ListTimelineEntries

Read · Access `any` · Scope `tenant` · Retry `read_only`

Pass `work_item_id` for a page of visible `entries`, newest first. The service filters notes by audience before pagination and preserves reverse posting order for equal timestamps. Supply the optional exact `entry_id` to select a particular source without relying on its page. A nonexistent entry, a different parent or a hidden entry returns 404.

## LinkWorkItems

Write · Access `staff` · Scope `tenant` · Retry `replay`

Supply distinct, visible `source_work_item_id` and `target_work_item_id` in one tenant. Each accepts an ID or display key. The directed `link` stores stable IDs and display keys. Repeating a valid relationship returns the existing link.

For [problem follow-up](../work.md#trace-a-suspected-cause), if you supply either `expected_problem_version` or `expected_target_version`, supply both as positive integers. A stale revision returns 409. A missing required revision, invalid revision, incorrect work type or mismatched change resource returns 400.

- `suspected_cause_of` requires both revisions. The source is a problem and the target is an incident. A hypothesis can span resources.
- `mitigated_by` links a problem to a change with a nonblank `primary_resource_uri`. If the problem names a primary resource, the change must name the same one. You may omit both revisions. The command still checks the current work types and resources.

General links without these revision fields accept `caused_by`, `duplicate_of`, `known_error_for` or `blocks`. Linking leaves work versions and states unchanged. It neither confirms causation nor approves a change.

## ListWorkItemLinks

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Pass `work_item_id` for `links` in both directions. The caller must be able to view both endpoints to see a relationship.

## UnlinkWorkItems

Write · Access `staff` · Scope `tenant` · Retry `replay`

Remove one relationship by `link_id`. The operation checks both work items and preserves them. No link record is returned.

A matching retry requires current access to **both** original work items. The encrypted receipt retains their canonical IDs. A missing endpoint, a change in access or a reappearing link prevents replay.

## AssignFieldVisit

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Supply the canonical `work_item_id`, `expected_work_version`, `site_id`, `expected_site_version`, `asset_id`, `asset_version`, active provider `assignment_id` and `expected_version` (0 initially, otherwise the current visit revision). The [visit](../field-visits.md) takes the existing technician from the incident. Returns `work_item_id` and the new `version`. A fresh assignment replaces the current visit, never its earlier evidence or decision.

## GetFieldVisit

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Send the canonical `work_item_id`. Administrators get only `work_item_id` and `version` for dispatch, including when a replacement needs review. The assigned provider operator gets the live `unit` with `identifier`, `display_key`, `version`, `visibility`, `review_token` and, before sync, `capture_until` (exclusive Unix second). After sync the operator and eligible client can read `summary`, `attachment_id`, `photo_digest`, `filename`, `byte_size`, a temporary download URL and any `decision` and `reviewed_version`. Clients do not see the inventory tag. The work detail command returns `has_field_visit: true` for eligible participants; opening it rechecks the current visit.

## SyncFieldVisit

Write · Access `operations` · Scope `tenant` · Retry `require_key`

As the assigned provider operator, send `work_item_id`, `expected_version`, `review_token`, `capture_until`, the exact `identifier`, `summary` (up to 512 bytes), `filename`, `content_type` and standard base64 `data` for one PNG, JPEG or WebP. The server derives the `TENANT_INTERNAL` audience. Returns `work_item_id`, `attachment_id` and `version`. Reuse the exact body and key after a lost response. A new key cannot add a second photo to this assignment.

## DecideFieldVisit

Write · Access `staff` · Scope `tenant` · Retry `require_key`

As an independent `client` with active `VIEW` and `SIGN_OFF` at this site, supply `work_item_id`, `expected_version`, the client's own `review_token` and `decision` (`ACCEPT` or `DECLINE`). The reviewed visit, photo, grant and current assignment must still agree. Returns `work_item_id`, `version`, `decision_id`, `decision`, `reviewed_version` and `attachment_id`. A decision does not sign off the installation or close the ticket.

## UploadAttachment

Write · Access `any` · Scope `tenant` · Retry `replay`

Owners, admins, operators, provider operators, clients and requesters can upload files to work they may access.

Both upload paths share the [file limits](../attachments.md#space-for-uploads): 32 files and 8 MiB per item, 512 files and 24 MiB per company. A staged declaration reserves the entire size. SQLite also limits the sealed partition including remaining reservations to 60 MiB. A quota refusal returns 409 without consuming space or a request key.

Supply `work_item_id`, `filename`, `visibility` and standard base64 `data`. Add `content_type` if known. Use `MSP_INTERNAL` for a provider ticket linked to a service case. The server checks size, file format and any supplied digest before saving. For a `BMC` controller log, send UTF-8 text as `.log` or `.txt`; the service stores it as `text/plain`. Returns `attachment_id` and the verified `upload_status`.

## CreateAttachmentUploadUrl

Write · Access `any` · Scope `tenant` · Retry `replay`

To stage a file, pass `work_item_id`, `filename`, `visibility`, `byte_size` and the hexadecimal `sha256_digest`. A ticket linked to a service case accepts `MSP_INTERNAL` files only. Returns `attachment_id`, `presigned_put_url` and `upload_expires_at`. The attachment privately stores the uploader's complete principal binding (tenant, role and actor); use that exact same principal to upload raw bytes, list or remove the pending file and confirm before the five-minute window closes. Another role or tenant with the same actor name is not the uploader. A deadline or grant expiry that would overflow an unsigned 64-bit value is refused with 409 and no state change; an atomic upload has no upload window.

## PutAttachment

Write · Access `any` · Scope `tenant` · Retry `replay`

The authenticated PUT route supplies `attachment_id`, `expires` and `signature` from the upload URL and encodes the bytes as base64 `data`; the raw HTTP PUT carries no command key, so each raw PUT is a fresh request. A fresh `PutAttachment` returns `stored` after checking the pending file's format, size and digest. Before the deadline, the uploader may send another fresh `PutAttachment` to replace staged bytes with the exact declared bytes; invalid bytes return 400 and leave prior staged bytes unchanged. An invalid or expired grant, an already-verified upload, or a pending upload past its deadline returns 403 `access denied`. A keyed `PutAttachment` replay with the same key and input returns its saved receipt after current attachment, work visibility, audience and exact uploader checks and cannot rewrite bytes; an expired pending retry returns 409 `upload window ended`. Use a fresh PUT or new command key before expiry to correct staged bytes. Confirmation must follow before readers can download it.

## ConfirmAttachmentUpload

Write · Access `any` · Scope `tenant` · Retry `replay`

As the exact uploader principal (tenant, role and actor), supply `attachment_id` after the PUT finishes. Before the five-minute deadline, the first confirmation of a pending upload verifies the stored file against its declaration and returns the verified `attachment` with public metadata (the display pseudonym only). Missing bytes return 404 `blob not found`; a mismatch returns 409 `stored file does not match its attachment` and leaves the upload pending for a corrected `PutAttachment` before the deadline. An expired pending upload returns 409 `upload window ended`. An already-verified confirmation returns saved public metadata; a keyed retry repeats current attachment lookup, work visibility, audience and exact uploader checks and replays the projected saved receipt. Neither rechecks the body. Pending uploads are hidden from non-uploaders with 404 `attachment not found`; a verified non-uploader confirmation returns 403 `access denied` after prechecks. See the [remediation matrix](../verification/attachment-evidence.md#rejections-and-remediation).

## ListAttachments

Read · Access `any` · Scope `tenant` · Retry `read_only`

Pass `work_item_id` to get visible `attachments`, `deletable_attachment_ids`, `upload_visibilities` and `max_upload_bytes`. Public rows keep the v25 shape: the display pseudonym is in `uploaded_by_pseudonym_id` and the private `uploaded_by` binding is never returned. The stored row still requires the full principal binding; old or partial rows without it fail closed. Only the exact uploader principal (tenant, role and actor) sees pending files; other roles or tenants using the same actor name do not. Verified entries carry short-lived download links and remain visible under the documented work/audience policy, with separate verified-file staff removal permission.

Files appear in creation order. Send `{"work_item_id":"INC-1","page":{"page_size":2}}` for two at a time. Omit `page` or set `page_size` to zero for eight; larger sizes are capped at eight. `page.total_count` counts visible entries. For the next page send `page.next_page_token` as `page.page_token` with the same size. Stop when the next token is absent. For the previous page use `previous_page_token`; an empty string selects the first page. Numeric offsets are unsupported. A token is a visible attachment ID, so a deleted or hidden anchor returns 400. Restart without a token. Authorization is checked on every page.

To find an upload, supply its saved ID as `page.containing` and omit `page.page_token`. This selects the page containing that visible file. A hidden or deleted target returns the same 400 as an unavailable anchor. On later pages `page.current_page_token` identifies the last visible file before this page. Use it as `page.page_token` to return to this position after deleting a listed file.

## CreateAttachmentDownloadUrl

Read · Access `any` · Scope `tenant` · Retry `read_only`

Pass a verified `attachment_id` for the public file metadata (display pseudonym only), `presigned_get_url` and `expires_at`. Fetch with the same identity. Request a fresh link after five minutes. A pending upload returns 409 `unverified attachment` for its uploader and is hidden from non-uploaders with 404 `attachment not found`.

## ReadAttachment

Read · Access `any` · Scope `tenant` · Retry `read_only`

The authenticated GET route passes `attachment_id`, `expires` and `signature` from a download URL. After resolving the attachment, current work visibility and stored visibility/audience, it checks the signed grant and verifies the stored file before returning `filename` and base64 `data`; the object route serves decoded bytes. Pending uploads return 409 `unverified attachment` to the uploader and are hidden from non-uploaders with 404 `attachment not found`. Audience or grant denial returns 403 `access denied`. Missing bytes return 404 `blob not found`; a verified mismatch returns 409 and requires recovery from a verified copy. See [attachment prechecks and remediation](../verification/attachment-evidence.md#command-prechecks).

## DeleteAttachment

Write · Access `any` · Scope `tenant` · Retry `replay`

Supply `attachment_id` and, optionally, `work_item_id` as a guard. The exact uploader principal may remove their pending or verified file. Other internal staff can remove verified files they can see under the current work and audience policy; pending files remain hidden from them. Removes metadata and bytes together and returns `cleanup_pending` as false. Rows lacking the persisted full uploader principal fail closed instead of inferring ownership from the pseudonym.

A matching retry checks the original work item even when the request omitted `work_item_id`. The encrypted receipt retains the work ID, file audience, uploader identity and whether the caller acted as uploader or internal staff. The caller must still qualify on that basis and have access to the work and audience. The file and its bytes must still be absent.

## Tick

Write · Access `worker` · Scope `tenant` · Retry `replay`

Run one [worker](../worker.md) clock pass for the selected tenant. It processes pending recovery, pages, delivery eligibility, SLA timers and service impacts. Inspect `changes`, `recoveries`, `recovery_reviews`, `deadline_events`, `decision_escalations` and `journal_changes`. A new tick needs a fresh request.

`expired_uploads` counts the pending file reservations removed on this pass. Each adds one to `changes`. Removing staged bytes as well as the declaration writes two journal entries. A later tick skips both.

At the response deadline, an unanswered, signed [service period](decision-period.md#reviewserviceperiod) creates one private assignment. It adds one to both `decision_escalations` and `changes`. Later ticks skip that assignment.

`service_impacts` contains the [assessment counts](impacts.md#assessserviceimpacts). Each opened, changed or recovered impact adds one to `changes`. Opening an investigation for that finding adds no second change. `journal_changes` counts all journal entries written on this pass, including investigations and queued deliveries. An idle pass can still report pending reviews in `service_impacts.review`.
