# Check attachment contents during recovery

Run [`verify-store`](../store-recovery.md) on a closed backup before opening it to readers or workers. Keep the original and the independently recorded checkpoint. If the check fails, keep both copies unchanged and investigate.

The [store audit](../../application/store_audit.blood) compares the latest journal entry for each live row with the row itself. The [attachment check](../../domains/attachments/evidence.blood) links each file to its declaration and work item within the same tenant. It requires a recorded uploader and checks the audience, filename, media type, size and digest. Files on internal service cases must have the provider-only audience.

| Stored declaration | Accepted contents |
| --- | --- |
| None | No blob |
| Pending upload | No blob yet, or the exact staged file |
| Verified | The exact file |

For each present body, the check decodes at most one [bounded file](../attachments.md#limits-and-verification) at a time and verifies its format, byte count and SHA-256 digest. A second successful PUT can advance the blob revision independently of the declaration. An expired intent can remain in a backup with or without bytes. Its uploader can remove it while they retain current visibility of the work item; after visibility changes, the uploader receives 404 `work item not found`, staff who can see the work item receive 404 `attachment not found`, and no other cleanup path exists. Although bodies are decoded one at a time, `verify-store` loads each partition's complete history and scans total stored contents, so its aggregate cost grows with store size; budget memory for the largest partition and time for the whole store, and run it on a closed backup.

The [command handler](../../domains/attachments.blood) checks the selected file on `ReadAttachment` after current access, visibility and grant checks, and on the uploader's first `ConfirmAttachmentUpload` of an unexpired pending upload before publication. A fresh already-verified confirmation requires the uploader and current attachment, work visibility and audience prechecks, returns saved metadata and skips only the body check. A keyed confirmation retry repeats current attachment, work visibility and audience checks and replays the saved receipt without stored upload-status or body recheck. Listing files and issuing links leave body validation to the download.

## Command prechecks

Commands that address an existing attachment first resolve the live attachment, visible work item, stored visibility/audience and stored upload status. Missing attachment or invisible work item returns 404 `attachment not found` or `work item not found`; malformed stored visibility returns 400 `select a visibility`; audience denial returns 403 `access denied`; malformed stored upload status returns 400 `invalid upload_status`. Pending uploads are hidden from non-uploaders with 404 `attachment not found`; a verified non-uploader confirmation that passes the prechecks returns 403 `access denied`. Saved-receipt replay skips the stored upload-status precheck except `CreateAttachmentUploadUrl`, which rechecks owner, pending status and expiry; see the replay rows below.

## Rejections and remediation

| Task | Outcome | Action |
| --- | --- | --- |
| `verify-store` on a closed backup | 409 `missing verified attachment bytes`, `invalid attachment status` or `file has no attachment`, plus other audit faults. | Keep the store and trusted checkpoint unchanged, pause readers and workers, and recover from a verified copy in a separate location. |
| Verified download (`ReadAttachment`) | After prechecks and grant check: 404 `blob not found` when the body is missing; 409 `stored file does not match its attachment` when bytes differ, or another declaration, identity or data fault. | Keep the store and checkpoint unchanged; recover from a verified copy. A verified upload cannot be corrected with PUT. |
| First pending confirmation (`ConfirmAttachmentUpload` before deadline) | After prechecks: 404 `blob not found` when no body is stored; 409 `stored file does not match its attachment` when bytes differ; other 409 declaration, identity or data faults leave the upload pending. | For missing bytes or a mismatch, send a fresh `PutAttachment` with exact declared bytes before the deadline, then confirm; the raw HTTP PUT carries no command key, so use a new command key if the earlier keyed PUT already saved a receipt. For other 409 faults, keep the store and checkpoint unchanged and recover from a verified copy. |
| Pending upload download or link | 409 `unverified attachment` for the uploader (`ReadAttachment` after the grant check); non-uploaders see 404 `attachment not found`. | Complete `PutAttachment` and confirmation before the deadline, or the uploader may delete an expired intent and start again while they retain current work visibility. |
| Fresh `PutAttachment` before deadline | 400 validation error; 403 `access denied` for an invalid or expired grant, an already-verified upload, or a pending upload past its deadline. | Send exact declared bytes before the deadline. A failed PUT leaves prior staged bytes unchanged and does not verify the upload. Correct input on 400 and do not reuse an expired URL. |
| Expired pending confirmation or keyed `CreateAttachmentUploadUrl` replay | 409 `upload window ended` for the uploader's first `ConfirmAttachmentUpload` after the pending deadline, or a keyed `CreateAttachmentUploadUrl` replay after expiry or once verified, after current attachment and access checks. | Use the verified attachment if confirmation already succeeded; otherwise the uploader may delete the expired intent and start again while they retain current work visibility. Do not reuse its URLs. |
| Saved receipt replay | `UploadAttachment`, `PutAttachment` and `ConfirmAttachmentUpload` replay current attachment, work visibility and audience checks without stored upload-status or body recheck; `CreateAttachmentUploadUrl` replay also requires the owner, pending status and an unexpired window (row above). A keyed `PutAttachment` replay cannot rewrite bytes; `DeleteAttachment` replay checks only an optional `work_item_id` guard. | Treat replay as the saved result, not body verification; use a verified download or `verify-store` for body checks. Correct pending bytes with a fresh PUT or new command key before expiry. |
| Fresh already-verified confirmation | Requires the uploader and current attachment, work visibility and audience prechecks; returns saved metadata and skips only the body check. A verified non-uploader receives 403 `access denied`. | Use a verified download or `verify-store` for body checks; no new bytes are verified. |
| Other `verify-store` conflicts | 409 `database busy, retry verification`, `store does not match the expected snapshot` or `could not read a complete database snapshot`. | These do not identify attachment corruption. Follow [store recovery](../store-recovery.md); retry `verify-store` only when it reports a busy database. |
| Busy command transaction | 503 `store_busy` (`database busy, retry the same command`). | Pause and retry the same request with the same key; see [retry a command](../commands.md#retry-a-command). |
| Upload validation | 400 invalid filename, media type, size, digest or contents. | Correct input and retry. Files must be 1 to 1,048,576 bytes and pass format, UTF-8 and active-markup checks. |

## Exercise the checks

```sh
blood test tests/store_audit/attachments.blood tests/state/attachment_evidence.blood --engine native
```

The [scenarios](../../tests/store_audit/attachments.blood) replace a file with different text of the same length and record the change in its journal. The chain remains valid. After reopening the encrypted store, both the snapshot check and the download must reject that file. Check the unchanged store, authorized and refused reads, a corrected PUT and keyed confirmation, expiry and deletion.

The [finite model](../../tests/state/attachment_evidence.blood) checks 24 states and 216 edges. It combines three declarations with four bodies (absent, exact, different and malformed) and a present or absent work item. Each of nine choices changes one dimension or keeps its current value. Each check reconstructs a journaled example and calls the production partition inspector. Require a nonempty exhaustive `Proved` result.

The model uses one tenant, one work item and one short log. Native scenarios cover malformed declarations and command-path prechecks; separate [access and upload tests](workspace.md) cover identities and formats. These checks exclude concurrent writers, external object stores, backup freshness without a trusted checkpoint and pending cleanup after work visibility changes.
