# Can one company recover without restoring its neighbour?

**Operator decision for the synthetic rehearsal: allow an isolated read-only recovery, not a switch to the recovered copy.** Acme could reopen its ticket and private attachment under a fresh key without copying West's history. The old backup alone was not sufficient. Recovery needed a separately recorded withdrawal and a current check of the shared supply. A company key on an export does **not** give that company independent custody of the [v25 source](../store-recovery.md).

From a trusted checkout with the [pinned toolchain](../development.md), run:

```sh
blood test tests/custody tests/state/company_custody.blood --engine native --show-output
```

The [fixture](../../tests/custody/fixture.blood) creates a disposable SQLite store, generates keys from OS randomness and uses local commands. No existing store, key service, integration or customer input is needed. The [rehearsal](../../tests/custody/rehearsal.blood) reports counts, not keys, signed links, file contents or identities. It exposes no restore command.

## Compare the records

The counts below are **current rows / journal entries / logical retry receipts / audit anchors**. The verified source reader opens the receipt pages; page packing is not a logical count.

| Checkpoint | Acme (A) | West (B) | Provider directory | Readable references |
| --- | --- | --- | --- | --- |
| Before backup | 9 / 10 / 6 / 1 | 8 / 8 / 4 / 1 | 4 / 5 / 0 / 0 | One ticket per company. A has one private file and an active responder. B's export and A's inlet refer to the same accepted offer. |
| After withdrawing the responder | 9 / 11 / 7 / 1 | unchanged | 4 / 6 / 0 / 0 | The assignment is revoked, the directory schedule is empty and the responder cannot list A's work. The supply is still accepted. |
| Fresh A readback | 9 / 11 / 7 / 1 | not copied | not copied | A's administrator can read the ticket and the three verified file bytes. The requester cannot obtain a download link. The responder gets 403. |
| After deleting A's attachment on the original | 7 / 13 / 7 / 1 | unchanged | unchanged | The declaration, body and file lookup are gone. A's original audit proof survives. B's auditor can still read the identical history and verify inclusion. |

**What travelled and what stayed behind:**

- **Source.** One v25 root opens both companies and the directory. The partitions contain the ticket indexes, A's file index, current records, journals and anchors. Receipts live on encrypted pages. The directory owns the two company records, the offer and A's operator schedule. The fixture uses the current [indexed trace layout](../store-formats.md#check-an-existing-installation) but requires zero trace indexes, frames, readable profiles and archived journal segments. There is no external index, log sink or object store.
- **Backup.** Only A's logical partition and a recipient-side supply reference enter the encrypted in-memory export. The reference contains the offer ID, revision, state, end, inlet and site references and public label, not B's resource, monitor or private reason. Check both local resource revisions against the directory before accepting the reference. This is not permission to resume a live feed.
- **Independent comparison.** Keep the verified snapshot IDs and B's sealed partition and audit answer outside the export. At withdrawal, retain the new assignment, linked journal entry, retry receipt, supply reference and expected A fingerprint separately. Only that one change can be reconciled. Rebuild indexes and compare the resulting partition, including all receipts, with the later verified source. The read test takes current company settings and schedule from the directory, never from the backup.
- **Recovery.** The [copy code](../../tests/custody/copy.blood) uses the existing [AES-256-GCM record envelope](../../kernel/encryption.blood) with a test schema. The two export generations use different keys and bind A, purpose, snapshot and generation. A third key protects the fresh local readback, bound to the current checkpoint and exact destination. Reopen it from disk before testing reads. These are test files and in-memory records, not a new v25 format.

## Stop conditions

| Observation | Decision in this rehearsal |
| --- | --- |
| Unavailable key, retired export generation, other company's path, stale authority, changed supply, invalid withdrawal or missing receipt | Refuse before creating a destination. Check source bytes and both candidate paths. A second restore cannot overwrite the first. |
| Active retention hold | Block restore and disposal. Leave the copy and source intact. Once released, still require the exact approved copy digest for disposal. |
| Attachment removed after backup | Reject the old readback and another restore. The later checkpoint alone also rejects the earlier review without an erasure marker. Remove the disposable readback and clear the test key variables. Do not infer physical erasure. |
| Old key or wrong company, generation or snapshot used to open the rotated export | Authentication fails. The original shared store key cannot open the rotated export either. West's sealed partition and verified history remain unchanged. |

## What would change the decision?

- **Custody and recovery:** a source design with separate company keys and a way to verify retained evidence and reconcile retry identities across rotations. The recovery key does not verify the original [anchor signature](../../domains/shared/audit.blood); the source-side check with the original root does. [Receipt identities](../../kernel/receipts.blood) also depend on that root. Do not start writers or workers on this copy.
- **Residency:** independently verified placement for all originals, temporary files, replicas, logs and backups. An exact allowlisted filename with exclusive creation inside a test-owned directory proves no geographic or infrastructure boundary.
- **Retention and freshness:** an authoritative hold and release process, trusted current permissions and deletion records outside the rollback domain, and evidence of destruction across keys, snapshots and all copies. The control record here is a separate in-memory simulation. Rolling it back with the backup, retaining an old key outside policy, concurrent writes and physical media recovery are not covered. There was no independent witness or legal determination.

The [native model](../../tests/state/company_custody.blood) requires **Proved** over exactly **64 states and 384 transitions**. It toggles location approval, current authority, key availability, retirement, erasure and hold. Only the single all-clear combination permits recovery. This checks the decision function, not cryptography, storage failures or the truth of the operator's inputs.
