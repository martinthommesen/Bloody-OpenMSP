# Work, updates and files

[Command reference](../reference.md) · [Access and retries](../commands.md)

Use a work item ID or display key such as `INC-1` for a work reference. Assign `visibility` as `PUBLIC_REQUESTER`, `TENANT_INTERNAL` or `MSP_INTERNAL` within your access. The record and its notes and files have separate audience checks. See [work states](../work.md), [the queue](../../domains/queue.blood) and [file transfer limits](../attachments.md).

## PreviewIncidentQueue

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Rehearse [one synthetic incident queue](../incident-queue.md) with an explicit `tenant_id`, source `manifest`, company and team `mapping`, independent `control_totals` and `csv`. The `preview` lists accepted mappings, holds and remedies, the excluded row count, missing source IDs and reconciliation totals. Activation stays blocked. The command creates no tickets, starts no timers and sends no notifications.

Each entry in `preview.held` gives the one-based data `row`, first `reason` and suggested `action`. It includes `source_id` only for an exact match in the manifest. Repeated IDs and incident numbers hold every copy. Use `row` in the current export to distinguish copies or locate a hold without an ID.

## CreateWorkItem

Write · Access `any` · Scope `tenant` · Retry `replay`

Pass `kind` and `title` for a new item. An incident uses `TROUBLE_TICKET`. Priority defaults to 2, severity to `MINOR` and visibility to `PUBLIC_REQUESTER`. For a [catalog order](../catalog.md), use `catalog_request` instead. Supply selected fields as text in `catalog_request.values`. Leave out unselected fields. The [workspace form](../catalog.md) uses `value_mode` set to `browser_form` for placeholders. Returns `work_item` with an ID, display key and version. Requesters can submit incidents and orders but cannot set assignments or select an SLA policy.

Only a trouble ticket accepts the optional [reported type](../verification/ticket-type.md) in `ticket_type`. Use a business label such as `Bill Dispute` on one line with 1–128 Unicode characters, visible text and no surrounding whitespace. The ticket retains the exact label, including case and internal spaces. Omit it to leave the type unspecified. The label can reach readers and subscribed systems, so keep personal details and secrets out. The label leaves work assignment, priority and work kind unchanged. A subscription’s `contains` filter can match the label or the field name `ticket_type` in a local work event.

## GetWorkItem

Read · Access `any` · Scope `tenant` · Retry `read_only`

Pass `id_or_display_key` to read one visible `work_item`. Running timers reflect the read time. This call does not record deadline events.

## ListWorkItems

Read · Access `any` · Scope `tenant` · Retry `read_only`

Returns a page of visible `work_items`. Use `assigned_team_id`, `assignee_pseudonym_id` or `requester_pseudonym_id` for an exact match. `impacted_cfs_uri` must match a stored service URI. `search_query` searches the display key, title and description without regard to case. Omit any of these string filters or send an empty string to leave it open.

Set `only_sla_breached` to Boolean `true` to show only items with a breach as of this read. It defaults to `false`. Use arrays for `kinds` and `lifecycle_states`. Omission and empty arrays leave that filter open. Supplying the wrong type for these filters, including `null`, returns 400 even on an empty list.

For queue counts and priority filtering, choose `queue` from `open`, `mine`, `unassigned` and `closed`. Then `sort` accepts `priority` (default), `newest`, `updated` or `deadline`.

## UpdateWorkItem

Write · Access `staff` · Scope `tenant` · Retry `replay`

Pass `work_item_id`, `expected_version` and the fields to edit, such as `title`, `description_md`, `priority` or `assigned_team_id`. Returns the revised `work_item`. Accepted order inputs are immutable.

Leave out `ticket_type` on edits and transitions. Both commands reject attempts to set, replace or clear the reported type on a current, editable ticket with 400.

To replace the affected services, set `update_impacted_cfs_uris` to `true` and pass `replace_impacted_cfs_uris` as an array of strings. Use `[]` to clear the list. Omit the flag or set it to `false` to keep the list. On tickets linked to a service case, always omit the flag.

For a current, editable ticket, a non-boolean flag returns 400. A missing or invalid replacement list also returns 400 when the flag is `true`. Both errors leave the revision unchanged.

## TransitionWorkItem

Write · Access `staff` · Scope `tenant` · Retry `replay`

Supply `work_item_id`, `expected_version` and `target_lifecycle_state`. Include `status_change_reason` where required. The [reported type and affected service rules](#updateworkitem) also apply here. Edits and the state change commit as one revision. Returns the updated `work_item`. A disallowed transition leaves the original record and history intact.

## AppendTimelineEntry

Write · Access `any` · Scope `tenant` · Retry `replay`

Pass `work_item_id`, `body_md` and `visibility`. The service assigns the author, tokenizes the body and returns `entry`.

Supply `email_message_id`, `email_in_reply_to` and `external_chat_thread_id` as optional strings. The entry preserves whitespace and empty strings exactly. Omitted fields stay absent. For a new post, `null` or any other non-string value returns 400 `invalid_argument` after the ticket and audience checks. Correct the input and retry with the same key. Once a post succeeds, changing the input under that key returns 409.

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

Supply `work_item_id`, `filename`, `visibility` and standard base64 `data`. Add `content_type` if known. Use `MSP_INTERNAL` for a provider ticket linked to a service case. The server checks size, file format and any supplied digest before saving. For a controller log beginning with `BMC`, specify `text/plain` and supply UTF-8 text. Returns `attachment_id` and the verified `upload_status`.

## CreateAttachmentUploadUrl

Write · Access `any` · Scope `tenant` · Retry `replay`

To stage a file, pass `work_item_id`, `filename`, `visibility`, `byte_size` and the hexadecimal `sha256_digest`. A ticket linked to a service case accepts `MSP_INTERNAL` files only. Returns `attachment_id`, `presigned_put_url` and `upload_expires_at`. Use the same identity to upload raw bytes and confirm before the five-minute window closes.

## PutAttachment

Write · Access `any` · Scope `tenant` · Retry `replay`

The authenticated PUT route supplies `attachment_id`, `expires` and `signature` from the upload URL and encodes the bytes as base64 `data`. The command returns `stored` after checking the pending file's digest and size. Confirmation must follow before readers can download it.

## ConfirmAttachmentUpload

Write · Access `any` · Scope `tenant` · Retry `replay`

As the uploader, supply `attachment_id` after the PUT finishes. The first confirmation checks the stored file against the upload declaration before returning the verified `attachment`. Missing bytes return 404. An expired pending upload or mismatched file returns 409 and leaves the upload pending.

## ListAttachments

Read · Access `any` · Scope `tenant` · Retry `read_only`

Pass `work_item_id` to get visible `attachments`, `deletable_attachment_ids`, `upload_visibilities` and `max_upload_bytes`. Only the uploader sees pending files. Verified entries carry short-lived download links.

## CreateAttachmentDownloadUrl

Read · Access `any` · Scope `tenant` · Retry `read_only`

Pass a verified `attachment_id` for the file metadata, `presigned_get_url` and `expires_at`. Fetch with the same identity. Request a fresh link after five minutes.

## ReadAttachment

Read · Access `any` · Scope `tenant` · Retry `read_only`

The authenticated GET route passes `attachment_id`, `expires` and `signature` from a download URL. The command rechecks access and [verifies the stored file](../verification/attachment-evidence.md) before returning `filename` and base64 `data`. Missing bytes return 404. A mismatch returns 409. The object route serves the decoded file.

## DeleteAttachment

Write · Access `any` · Scope `tenant` · Retry `replay`

Supply `attachment_id` and, optionally, `work_item_id` as a guard. The uploader may remove their file. Provider staff can remove verified files they can see. Removes metadata and bytes together and returns `cleanup_pending` as false.

## Tick

Write · Access `worker` · Scope `tenant` · Retry `replay`

Run one [worker](../worker.md) clock pass for the selected tenant. It processes pending recovery, pages, delivery eligibility, SLA timers and service impacts. Inspect `changes`, `recoveries`, `recovery_reviews`, `deadline_events`, `decision_escalations` and `journal_changes`. A new tick needs a fresh request.

At the response deadline, an unanswered, signed [service period](decision-period.md#reviewserviceperiod) creates one private assignment. It adds one to both `decision_escalations` and `changes`. Later ticks skip that assignment.

`service_impacts` contains the [assessment counts](impacts.md#assessserviceimpacts). Each opened, changed or recovered impact adds one to `changes`. Opening an investigation for that finding adds no second change. `journal_changes` counts all journal entries written on this pass, including investigations and queued deliveries. An idle pass can still report pending reviews in `service_impacts.review`.
