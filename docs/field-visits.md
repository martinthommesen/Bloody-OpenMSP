# Record a field visit

Use synthetic identities, work and photos only. This local exercise uses the browser **and the native OpenMSP listener on the same device**. The company store must be reachable to open a visit and to sync, but not to save a draft. Keep the loopback listener running. A browser alone, the demo and a gateway cannot retain drafts. Never expose a local HTTP listener to a phone over a network.

## Dispatch

1. On a [fresh local store](../README.md#try-a-private-local-database), set up a provider operator with an [approved shift](administration.md#assign-a-provider-operator), a company administrator and a separate `client` with [site rights](sites.md) `VIEW` and `SIGN_OFF`. Use distinct actors. Start `serve` on the device. The customer reviewer signs in separately.
2. Use a nonterminal `TROUBLE_TICKET` with `visibility: TENANT_INTERNAL` and `assignee_pseudonym_id` set to that operator. Use an incident outside a service case. The [photo audience](attachments.md) is organization staff, not just the signer. Do not include private provider notes.
3. Check the active site and [installed equipment](assets.md). Use [AssignFieldVisit](reference/workspace.md#assignfieldvisit) as an administrator or owner with the approved shift ID, ticket ID and current versions. Example body, replacing the identifiers, key and versions with the fixture's own:

```json
{
  "tenant_id": "acme", "idempotency_key": "dock-visit-1",
  "work_item_id": "ticket-id", "expected_work_version": 1,
  "assignment_id": "approved-shift-id", "expected_version": 0,
  "site_id": "dock-id", "expected_site_version": 1,
  "asset_id": "unit-id", "asset_version": 2
}
```

## Capture and review

Open the incident in **Work queue → Field visit** during the shift. Check site, model and serial. Focus **Asset identifier** and scan the tag with a keyboard scanner or type the displayed identifier exactly. For a unit without a tag, use its asset ID. Add one synthetic JPEG, PNG or WebP up to 768 KiB. Describe the work and choose **Save on this device**. **Pending locally** is not confirmation of server receipt. Reopen the visit in this session to sync or discard.

On reconnect select **Sync visit**. The server rechecks the ticket, assignee, shift, site, equipment revision, audience and any required support access before saving the verified attachment and summary together. An unavailable store leaves the draft pending until expiry. For an [uncertain commit](verification/command-commit.md), stop writers and reconcile first.

If the ticket or company has reached its [attachment limit](attachments.md#space-for-uploads), the same encrypted draft stays **Pending locally**. Ask dispatch to free space or wait for a pending upload to expire. Choose **Sync visit** again in the same session before the original deadline. Each retry uses the same key and rechecks access.

A stale assignment or loss of access clears the refused copy. Never transfer a photo to a different visit. If the shift ended, obtain a fresh approval and dispatch. If an asset changed, check the physical installation and any [replacement approval](replacements.md) before dispatching again. Discovery is not a replacement authorization.

Once the server shows the submitted revision, have the synthetic client open the same ticket and visit, download and check the photo, and accept or request a new visit. This reviewer cannot be the technician or dispatcher under another role. A changed revision, delegation or missing photo requires fresh review. The technician can reopen the visit to see the result. For a decline, request a new assignment. A new dispatch starts empty. Previously synced attachments remain on the ticket under the usual file access and removal rules, not on a replacement unit.

## Where the draft lives

`POST /files/visit` accepts a signed, session-bound form. The [device queue](../workspace/visit_drafts.blood) uses the existing [encrypted record API](../kernel/encryption.blood) in process memory, with fresh OS randomness and a separate record context bound to company, session, principal, ticket, action and deadline. It holds one draft per session, at most eight per process. No browser database, service worker, plaintext file, new store layout or remote sync service is involved. The browser receives no storage key. The workspace uses no-store responses. The original selected file and explicit downloads remain under the device owner's control.

The deadline is at most 15 minutes from opening the form, shortened by sign-in, shift, planned work end or required access expiry. Reads enforce the exclusive deadline. The native listener drops expired envelopes on its next housekeeping tick, even without another workspace request. Sign-out, session replacement, explicit discard, server confirmation or process exit also removes the copy. Recheck current authority on sync: a disconnected device cannot see early revocation until then. Do not use the device as a durable outbox.

## Reconnect exercise

On disposable data, prepare installed A and spare B at one site. Open A at a 320–360 CSS pixel width. Make only the disposable company store unavailable, leaving the local process running. Verify `/readyz` is unavailable, then use the keyboard and file chooser to save A. Restore access to the same store. On an unbound test installation, perform the authorized `SwapAssets` and dispatch B using the current visit revision. Sync A. Expect **Review photo and notes** naming A, no attachment or decision for B, and a link to check the current visit. Capture fresh evidence for B and sync. Sign in as the independent test client and decide on B's revision. Check the result as the technician.

Run `blood test tests/field_visits.blood tests/workspace/field_visits.blood tests/state/field_visits.blood --engine native`. These checks also repeat the exact sync and decision keys, count the file and vote, and exercise stale forms, removal and [bounded model cases](verification/workspace.md#send-files-and-browse-records). They are not physical scanner, mobile OS or real customer acceptance evidence.
