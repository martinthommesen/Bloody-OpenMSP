# Work item attachments

Open a work item and select **Attach file**. Choose a file, check the audience and select **Upload file**. Requester uploads are visible to the requester and staff. Organization staff can limit access to staff. Provider staff can also choose **Provider staff only**. The work item's own permissions still apply. For example, making the item private hides its public files from the requester.

Select a filename to download it. Refresh the page for new links after five minutes. Use **Remove** and **Delete permanently** to delete your upload. Provider staff may also delete visible, verified files. A pending upload is visible only to its uploader. If an upload expires, remove it and start again.

## Send a file

The [workspace](../workspace/attachments.blood) submits one file to `POST /files` using the session cookie, exact origin, form token and action key. The [multipart parser](../workspace/multipart.blood) reads the request as bytes. It accepts the six text controls and one file in any order. It rejects duplicate fields, unknown parts, malformed delimiters and truncated bodies.

The [upload profile](../workspace/upload.blood) selects the controls, decoding rules and file limit. [Meter imports](meter-import.md), purchases, statement comparisons, monitor enrollment and service maps share the parser. Each form allows up to 16 KiB beyond the file limit for boundaries, headers and controls. Each control allows 512 bytes, except the finance `review` field, which allows 4,096 bytes for signed site selections.

The [attachment commands](../domains/attachments.blood) enforce the same access and validation on every transport. Supply `tenant_id` as the owner or an [assigned provider operator](administration.md#assign-a-provider-operator). Use a fresh `idempotency_key` for each write and reuse that key only to retry the same command.

- **Atomic upload** — Call `UploadAttachment` with `work_item_id`, `visibility`, `filename`, optional `content_type` and standard base64 `data`. The server derives the size and SHA-256 digest and checks either value if supplied. A successful transaction stores the bytes, verified metadata and any requested receipt together. The receipt excludes file contents and signed links. Browser uploads use this command. For large API requests, allow for base64 expansion inside the JSON body limit or use staged transfer.
- **Staged transfer** — Call `CreateAttachmentUploadUrl` with the same metadata plus integer `byte_size` and hexadecimal `sha256_digest`. Send the raw bytes with an authenticated PUT to `presigned_put_url`, then call `ConfirmAttachmentUpload` with the returned `attachment_id`. Both operations must complete before `upload_expires_at`. Retrying a pending intent preserves its original deadline; after expiry or confirmation, a keyed retry returns 409 `upload window ended`. Unconfirmed bytes remain inaccessible.
- **Download** — Call `ListAttachments` with `work_item_id`, or `CreateAttachmentDownloadUrl` with `attachment_id`. Use the returned `presigned_get_url` with the same bearer identity. Workspace links use a separate cookie-authenticated path. Each [five-minute grant](../domains/attachments/grants.blood) binds the issuing tenant, account scope, actor, role, work item, file, audience, direction and expiry. Every request checks current authorization. Downloads use an encoded filename, binary content type, forced attachment disposition, no sniffing and no caching.
- **Removal** — Call `DeleteAttachment` with the file's `attachment_id`. Pass `work_item_id` to guard against removing a file from the wrong item. Metadata and stored bytes disappear in one transaction. The journal retains change hashes.

## Limits and verification

Files must contain 1 to 1,048,576 bytes. Use a plain filename of at most 160 UTF-8 bytes, without directories, hidden-file prefixes, repeated dots, reserved punctuation or direction overrides. The [format rules](../domains/attachments/formats.blood) accept PDF, PNG, JPEG, WebP, ZIP, gzip, JSON, YAML, CSV, plain text and logs. Extension, declared MIME type and file signature must agree. Text undergoes full UTF-8, NUL and active markup checks.

The MIME detector treats `BM` alone as a bitmap signature. For text uploads beginning with those letters, the service also checks the remaining bytes as text. This accepts ordinary `BMC` status logs while rejecting real bitmap headers, which contain NUL bytes. Atomic and staged uploads use this same validation.

Treat downloaded files as untrusted. Signature checks cannot guarantee structural validity or safety. The service does not run malware scans, unpack archives or stream files to an external object store. Files share the [encrypted tenant partition](architecture.md), so large collections increase read and write costs.

Verified downloads and the uploader's first confirmation of an unexpired pending upload verify stored bytes against the declaration. Pending bytes can be corrected with `PutAttachment` before confirmation; verified mismatches require recovery from a verified copy. Already-verified confirmations return saved metadata, and keyed confirmation retries repeat current attachment, work visibility and audience checks before replaying the saved receipt without rechecking the body. See [attachment recovery](verification/attachment-evidence.md#rejections-and-remediation) for errors, prechecks and limits.

Run `blood test tests/workspace/attachments.blood tests/state/attachments.blood tests/state/attachment_upload.blood tests/store_audit/attachments.blood tests/state/attachment_evidence.blood --engine native`. The [finite models](verification.md) exercise real commands and the parser. HTTP cases cover the actual router, session boundary, headers, permissions, retries, downloads and deletion.
