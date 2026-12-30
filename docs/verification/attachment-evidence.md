# Check attachment contents during recovery

Run [`verify-store`](../store-recovery.md) on a closed backup before opening it to readers or workers. Keep the original and the independently recorded checkpoint. If the check fails, keep both copies unchanged and investigate the discrepancy.

The [store audit](../../application/store_audit.blood) compares the latest journal entry for each live row with the row itself. The [attachment check](../../domains/attachments/evidence.blood) links each file to its declaration and work item within the same tenant. It requires a recorded uploader and checks the audience, filename, media type, size and digest. Files on internal service cases must have the provider-only audience.

| Stored declaration | Accepted contents |
| --- | --- |
| None | No blob |
| Pending upload | No blob yet, or the exact staged file |
| Verified | The exact file |

For each present body, the check decodes at most one [bounded file](../attachments.md#limits-and-verification) at a time and verifies its format, byte count and SHA-256 digest. A second successful PUT can advance the blob revision independently of the declaration. An expired intent can remain in a backup with or without bytes. Its uploader can remove it.

The [command handler](../../domains/attachments.blood) checks the selected file after access and grant checks on download, and before it first confirms an upload. A content mismatch returns 409. A missing body still returns 404 on either operation. Confirmation must precede the five-minute deadline. Listing files and issuing links leave body validation to the download.

## Exercise the checks

```sh
blood test tests/store_audit/attachments.blood tests/state/attachment_evidence.blood --engine native
```

The [scenarios](../../tests/store_audit/attachments.blood) replace a file with different text of the same length and record the change in its journal. The chain remains valid. After reopening the encrypted store, both the snapshot check and the download must reject that file. Check the unchanged store, authorized and refused reads, a corrected PUT and keyed confirmation, expiry and deletion.

The [finite model](../../tests/state/attachment_evidence.blood) checks 24 states and 216 edges. It combines three declarations with four bodies (absent, exact, different and malformed) and a present or absent work item. Each of nine choices changes one dimension or keeps its current value. Each check reconstructs a journaled example and calls the production partition inspector. Require a nonempty exhaustive `Proved` result.

The model uses one tenant, one work item and one short log. Separate [access and upload tests](workspace.md) cover identities and formats. These checks exclude concurrent writers, external object stores and backup freshness without a trusted checkpoint.
