# Check a restored database

Run `verify-store` as the local database owner before starting any workers on a recovered copy. It reads the entire encrypted store in one SQLite snapshot. It makes no network requests and does not repair the data. A remote account cannot run it.

## Record a checkpoint

Use the [private local database](../README.md#try-a-private-local-database) for a rehearsal. Keep the matching executable, the original `OPENMSP_DB` and exactly one [source for the original key](runtime.md#select-the-store-key). Protect the key independently of the copy. Generating a new key will not open it.

On Linux, if you use `OPENMSP_SECRET_FILE`, leave `OPENMSP_SECRET` unset. For inline delivery, leave `OPENMSP_SECRET_FILE` unset. Selecting both returns `400`, even if one value is empty. If a selected file is missing or inaccessible (`409`), keep writers stopped. Check the private path and permissions, recover the original key from separate custody and retry with the same trusted checkpoint. Never print the key or copy it into a shell command.

1. Stop writers, including scheduled workers. Take a consistent SQLite backup using your backup tool. A file copy is safe only after all connections close and all journal files have been accounted for.
2. While writers remain stopped, run `./openmsp verify-store` against the original. Require exit status zero. Retain the `snapshot_id` from the JSON result with a trusted off-host record of the backup, time and executable version. Protect that record against modification and deletion independently of the database.
3. Check the restored copy in a separate private directory. Set `RESTORED_DB` to the restored file's [absolute path](runtime.md#select-a-database) and `TRUSTED_ID` to the separately recorded snapshot ID. Use all 64 lowercase hexadecimal characters. Keep the same key source selected. The examples below change only the database path for this check.

In Bash, use a temporary environment assignment.

```sh
OPENMSP_DB="${RESTORED_DB:?set the restored path}" \
  ./openmsp verify-store --expect "${TRUSTED_ID:?set the original snapshot ID}"
```

In PowerShell 7.4 or newer, restore the original selection even when verification fails.

```powershell
if ([string]::IsNullOrWhiteSpace($env:RESTORED_DB) -or $env:TRUSTED_ID -cnotmatch '^[0-9a-f]{64}$') {
  throw 'Set RESTORED_DB and the trusted snapshot ID first'
}
$original = $env:OPENMSP_DB
try {
  $env:OPENMSP_DB = $env:RESTORED_DB
  .\openmsp.exe verify-store --expect $env:TRUSTED_ID
  if ($LASTEXITCODE -ne 0) { throw 'Store verification failed' }
} finally {
  $env:OPENMSP_DB = $original
}
```

A later write can change the ID. Running the first inspection against the restored copy cannot establish which backup it came from. An older complete database and a store missing a whole company partition can be internally consistent. An independently saved ID detects both changes.

## Interpret the result

If the command stops, leave the workers off. Keep the database files and the original checkpoint.

| Diagnostic | How to proceed |
| --- | --- |
| `400`, missing or unreadable `OPENMSP_SECRET` | Check that the original key was supplied as 64 lowercase hex digits. If needed, retrieve it from separate custody. Both examples restore the previous database selection. For `status`, temporarily set `OPENMSP_DB` to `RESTORED_DB` again and use the matching build. Repeat the same copy check above with the trusted ID. If the original key is unavailable, stop. Never initialize a replacement. |
| `409`, snapshot mismatch | Confirm the backup selection, build and separately saved ID. A readable store may be older or newer than the backup. Keep both histories and [account for later writes](#preserve-work-since-the-backup). Never replace the trusted ID with a value from the rejected copy. |

A successful check returns the [format](store-formats.md), aggregate counts and the snapshot ID. The partition count includes the provider directory. Companies with no writes can have a directory entry without a separate partition. The ID covers the ordered partition identities and their encrypted state, including the recorded journal heads, trace index references and receipt page revisions. It identifies the logical snapshot, independent of SQLite page layout.

[Verification](../adapters/database/verification.blood) checks all of the following in one read transaction.

- A provider directory, valid company identities and an entry for each stored company
- The encrypted current records, every historical segment, the audit chain and its anchors
- Agreement between the final change for each record and the [current projection](../application/store_audit.blood), including deletions and readable profiles
- Every attachment declaration against its stored body, digest, size and work item, including orphan blobs; see [attachment evidence](verification/attachment-evidence.md)
- Every retained [monitoring history](telemetry.md#how-history-is-stored) against its own measurement policy, including earlier revisions
- Every [execution trace](architecture.md#execution-trace-records) against its ordered frame IDs, capacity charges and monthly token totals, with `trace_frames` and `trace_indexes` accounting for all stored trace records
- Each occupied retry page against its recorded revision, the stored request fingerprints and the total numbers of historical segments and pages

The verifier reads one complete company history and up to one receipt page at a time. Budget memory for the largest company. Isolate large checks from live traffic. A busy database can require a retry. A missing file, incompatible format, wrong key, inconsistent record or failed comparison exits with a fault on standard error. Keep the original copy, stop there and investigate. Do not generate a fresh database at that path.

## Preserve work since the backup

If work continued after the backup, pause new requests and scheduled jobs. Let outstanding commands finish before stopping the service and workers. Leave the original and the backup intact. If the current store is available, [back it up and record its own checkpoint](#record-a-checkpoint). Restore each backup into a separate, unused private directory.

For a rehearsal with [Acme's first ticket](../README.md#try-a-private-local-database), set `RESTORED_DB` and `TRUSTED_ID` for each copy in turn. Keep all follow-up reads inside this Bash subshell or inside the PowerShell `try` block after verification succeeds. Outside either block, a bare `call` uses the previous database selection.

```sh
(
  export OPENMSP_DB="${RESTORED_DB:?set the restored path}"
  ./openmsp verify-store --expect "${TRUSTED_ID:?set the matching snapshot ID}" || exit 1
  ./openmsp call ListAuditEntries '{"tenant_id":"acme","descending":true,"verify":true,"page":{"page_size":1}}' || exit 1
  ./openmsp call GetWorkItem '{"tenant_id":"acme","id_or_display_key":"INC-1"}'
)
```

Compare the [company lists](reference/organization.md#listauthorizedtenants) and account for any added or missing companies. For each company present in both copies, require `verification.chain_intact` to be `true` on both. If either copy denies an audit read, for example because the company is suspended, stop reconciliation and keep both copies unchanged.

1. If the earlier `head_seq` is positive, set both `from_seq` and `to_seq` to that number in [ListAuditEntries](reference/evidence.md#listauditentries) on the later copy. Stop if the entry is missing or its `hash` differs from the earlier copy's last entry.
2. On the later copy, omit `to_seq` and set `from_seq` to the earlier `head_seq` plus one (1 for an empty history). [Page through](reference.md#common-fields) the changes and compare affected records' IDs, versions and contents.

Two copies that accepted writes independently can have different tickets with the same ID and version. A saved [retry receipt](architecture.md#retry-receipts) can also change the snapshot ID without advancing the journal. Never submit a write to check whether it already ran. Without the receipt, OpenMSP could run it again.

The [two-company return rehearsal](verification/v25-return.md) tests this distinction with a closed backup, an accepted customer update and an operator whose access was revoked. It uses a test-only writer fence. A normal v25 database has no such protection: keep every restored copy isolated.

## Before resuming work

Verification establishes record consistency. It cannot tell whether a supplier acted after the backup. Keep delivery and change workers paused while reconciling outstanding order references, leases, acknowledgements, notifications and billing releases against independent records. A restored copy may predate a successful operation and its receipt. Rehearse recovery with synthetic destinations and a separate store. The [recovery direction drill](verification/recovery-direction.md) exercises an accepted customer update, a later incident edit, a receipt-only change, an unavailable destination ledger and a fresh worker restart. It does not claim production reconciliation automation or human acceptance. Only reconnect real integrations after an operator has resolved those differences.

After reconciliation, set `OPENMSP_DB` for the service and every local worker to the selected copy's absolute path. Run `verify-store --expect` with that copy's recorded ID before the first write. [Readiness](runtime.md#check-readiness) checks the provider record and returns 503 for a missing or unreadable store. If a client reports `reset required`, [reload its snapshot](sync.md#load-and-resume).

For the underlying storage guarantees see [architecture](architecture.md#storage-protection). For checking a single company's history see [audit commands](reference/evidence.md#verifyauditchain).
