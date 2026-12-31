# Work, updates and files

[Command reference](../reference.md) · [Access and retries](../commands.md)

Use a work item ID or display key such as `INC-1` for a work reference. Assign `visibility` as `PUBLIC_REQUESTER`, `TENANT_INTERNAL` or `MSP_INTERNAL` within your access. The record and its notes and files have separate audience checks. See [work states](../work.md), [the queue](../../domains/queue.blood) and [file transfer limits](../attachments.md).

## PreviewIncidentQueue

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Rehearse [one synthetic incident queue](../incident-queue.md) with an explicit `tenant_id`, source `manifest`, company and team `mapping`, independent `control_totals` and `csv`. The `preview` lists accepted mappings, holds and remedies, the excluded row count, missing source IDs and reconciliation totals. Activation stays blocked. The command creates no tickets, starts no timers and sends no notifications.

Each entry in `preview.held` gives the one-based data `row`, first `reason` and suggested `action`. It includes `source_id` only for an exact match in the manifest. Repeated IDs and incident numbers hold every copy. Use `row` in the current export to distinguish copies or locate a hold without an ID.

## PreviewProblemLink

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Supply visible `source_work_item_id` (a problem) and `target_work_item_id` (an incident or change), each as an ID or display key. In one tenant snapshot the command returns only `source` (`id`, `display_key`, `version`), `target` (`id`, `display_key`, `title`, `lifecycle_state`, `version`), `link_kind` (`suspected_cause_of` or `mitigated_by`), and `primary_resource_uri` (the current canonical change resource for `mitigated_by`, or the stored incident resource for `suspected_cause_of`, empty when absent), plus the standard command `consistency` field. It resolves current resource aliases for scoped changes, preserves the optional problem scope and blank-resource rules, and rejects a mismatched change resource. Missing, blank, whitespace-only or non-text endpoint fields, a non-problem source, an unsupported target kind, a self-link, a blank change resource or a mismatched resource return 400. A foreign tenant or Requester caller returns 403; hidden or unknown endpoints return 404. Preview takes endpoints only; `LinkWorkItems` revision checks and explicit `link_kind` requirements do not apply. The workspace binds the returned revisions to its review form and displays the returned target resource escaped. Preview creates no link, journal entry or receipt; use [LinkWorkItems](#linkworkitems) to revalidate the current versions and aliases and commit the link.

## CreateWorkItem

Write · Access `any` · Scope `tenant` · Retry `replay`

Pass `kind` and `title` for a new item. An incident uses `TROUBLE_TICKET`. Priority defaults to 2, severity to `MINOR` and visibility to `PUBLIC_REQUESTER`. For a [catalog order](../catalog.md), use `catalog_request` instead. Supply selected fields as text in `catalog_request.values`. Leave out unselected fields. The [workspace form](../catalog.md) uses `value_mode` set to `browser_form` for placeholders. Returns `work_item` with an ID, display key and version. Requesters can submit incidents and orders but cannot set assignments or select an SLA policy.

## GetWorkItem

Read · Access `any` · Scope `tenant` · Retry `read_only`

Pass `id_or_display_key` to read one visible `work_item`. Running timers reflect the read time. This call does not record deadline events.

## ListWorkItems

Read · Access `any` · Scope `tenant` · Retry `read_only`

Returns a page of `work_items`. `search_query`, `assigned_team_id`, `assignee_pseudonym_id`, `requester_pseudonym_id` and `impacted_cfs_uri` take strings. An empty string leaves that filter open. `only_sla_breached` takes a Boolean and defaults to `false`. A supplied `null` or wrong type returns `400 invalid_argument` even when no records match.

Use arrays for `kinds` and `lifecycle_states`. Omission and empty arrays leave that filter open. For queue counts and priority filtering, choose `queue` from `open`, `mine`, `unassigned` and `closed`. Then `sort` accepts `priority` (default), `newest`, `updated` or `deadline`.

## UpdateWorkItem

Write · Access `staff` · Scope `tenant` · Retry `replay`

Pass `work_item_id`, `expected_version` and the fields to edit, such as `title`, `description_md`, `priority` or `assigned_team_id`. Set `update_impacted_cfs_uris` to true and provide `replace_impacted_cfs_uris` to replace the service list. Returns the revised `work_item`. Accepted order inputs are immutable.

## TransitionWorkItem

Write · Access `staff` · Scope `tenant` · Retry `replay`

Supply `work_item_id`, `expected_version` and `target_lifecycle_state`. Include `status_change_reason` where required. Edits and the state change commit as one revision. Returns the updated `work_item`. A disallowed transition leaves the original record and history intact.

## AppendTimelineEntry

Write · Access `any` · Scope `tenant` · Retry `replay`

Pass `work_item_id`, `body_md` and `visibility`. The service assigns the author, tokenizes the body and returns `entry`. Optional `email_message_id`, `email_in_reply_to` and `external_chat_thread_id` preserve thread references.

## ListTimelineEntries

Read · Access `any` · Scope `tenant` · Retry `read_only`

Pass `work_item_id` for a page of visible `entries`, newest first. The service filters notes by audience before pagination and preserves reverse posting order for equal timestamps.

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

## UploadAttachment

Write · Access `any` · Scope `tenant` · Retry `replay`

Owners, admins, operators, provider operators, clients and requesters can upload files to work they may access.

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

## CreateAttachmentDownloadUrl

Read · Access `any` · Scope `tenant` · Retry `read_only`

Pass a verified `attachment_id` for the public file metadata (display pseudonym only), `presigned_get_url` and `expires_at`. Fetch with the same identity. Request a fresh link after five minutes. A pending upload returns 409 `unverified attachment` for its uploader and is hidden from non-uploaders with 404 `attachment not found`.

## ReadAttachment

Read · Access `any` · Scope `tenant` · Retry `read_only`

The authenticated GET route passes `attachment_id`, `expires` and `signature` from a download URL. After resolving the attachment, current work visibility and stored visibility/audience, it checks the signed grant and verifies the stored file before returning `filename` and base64 `data`; the object route serves decoded bytes. Pending uploads return 409 `unverified attachment` to the uploader and are hidden from non-uploaders with 404 `attachment not found`. Audience or grant denial returns 403 `access denied`. Missing bytes return 404 `blob not found`; a verified mismatch returns 409 and requires recovery from a verified copy. See [attachment prechecks and remediation](../verification/attachment-evidence.md#command-prechecks).

## DeleteAttachment

Write · Access `any` · Scope `tenant` · Retry `replay`

Supply `attachment_id` and, optionally, `work_item_id` as a guard. The exact uploader principal may remove their pending or verified file. Other internal staff can remove verified files they can see under the current work and audience policy; pending files remain hidden from them. Removes metadata and bytes together and returns `cleanup_pending` as false. Rows lacking the persisted full uploader principal fail closed instead of inferring ownership from the pseudonym.

## Tick

Write · Access `worker` · Scope `tenant` · Retry `replay`

Run one [worker](../worker.md) clock pass for the selected tenant. It processes pending recovery, pages, delivery eligibility, SLA timers and service impacts. Inspect `changes`, `recoveries`, `recovery_reviews`, `deadline_events`, `decision_escalations` and `journal_changes`. A new tick needs a fresh request.

At the response deadline, an unanswered, signed [service period](decision-period.md#reviewserviceperiod) creates one private assignment. It adds one to both `decision_escalations` and `changes`. Later ticks skip that assignment.

`service_impacts` contains the [assessment counts](impacts.md#assessserviceimpacts). Each opened, changed or recovered impact adds one to `changes`. Opening an investigation for that finding adds no second change. `journal_changes` counts all journal entries written on this pass, including investigations and queued deliveries. An idle pass can still report pending reviews in `service_impacts.review`.
