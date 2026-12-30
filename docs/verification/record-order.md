# Check a restored record partition

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

Run the offline checks with synthetic records from the checkout root.

```sh
blood test tests/postgres/readback.blood --engine native
blood test tests/postgres/restore_window.blood tests/state/record_restore_window.blood --engine native
blood test tests/state/record_order.blood --engine native
blood test tests/state/record_generation.blood --engine native
blood test tests/postgres/transfer.blood tests/state/record_transfer.blood --engine native
blood test tests/postgres/owners.blood tests/state/record_owners.blood --engine native
```

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Company and actor identity](../../tests/state/record_owners.blood) | 20 states and 140 edges. Vary directory membership and the presence of a stored partition independently. Only a listed company without a partition needs an empty checkpoint. Across five actor and owner spellings, require an exact match when reading an encrypted grant. | SQL visibility, malformed directories, grants for other roles and arbitrary Unicode |
| [Transfer retry](../../tests/state/record_transfer.blood) | 3 states and 18 edges. Try installation, interruption, loss of a reply, a different source, a new receipt and a delivery against an empty, pristine or modified target. The header and generation checks permit a new installation or reconciliation of an unchanged copy. | SQL atomicity, concurrent imports, key custody and changes outside the adapter |
| [Storage generation](../../tests/state/record_generation.blood) | 48 states and 192 edges. A receipt without a journal entry, a delivery, both or two deliveries advance the write generation once and update the corresponding counts. Starting generations are one and the largest `u64`. Row counts are zero or either of the two largest values. Receipt counts are zero or the maximum. Overflow rejects the change without modifying the starting checkpoint. | Persistence, journal arithmetic and more than two new rows |
| [Restore windows](../../tests/state/record_restore_window.blood) | 36 states and 468 edges. Supply 12 responses to a three-entry page starting after 64 rows, receipts or journal entries. Only complete, ordered addresses and exact revisions pass. Every rejection leaves the input intact and accepts a corrected retry. | SQL execution, decryption, arbitrary window sizes and damaged storage |
| [Record order](../../tests/state/record_order.blood) | 9 states and 68 edges. Row and receipt prefixes each range independently from zero to two keys. The production checks accept the next distinct key at its ordinal and preserve insertion order. A repeated first key, gap, reserved row family or malformed receipt key leaves both prefixes unchanged. Valid input can follow rejection, and restart discards both prefixes. | Database queries, encryption, journal verification, larger inputs and concurrent writes |

The [native scenarios](../../tests/postgres/readback.blood) exercise IDs containing slashes, count overflow, changed journal links, mismatched owners and checkpoints, altered rows, row order and receipt-only partitions.

## Compare a disposable database

Use the [private PostgreSQL fixture](postgres-runner.md#exercise-the-private-database) with synthetic data only. The [comparison](../../tests/postgres/readback.blood) walks a [verified v25 source](source.md) and reads each owner in one serializable PostgreSQL transaction. At seed, require the same row, journal and receipt order. After paired commands and replay, compare each saved reply and fingerprint by its exact key. A fresh receipt can change the order of the v25 page walk. Row and journal order must still match exactly.

The [reader](../../adapters/database/postgres/readback.blood) checks the owner's physical record count, opens each ordered value at its bound address and revision, rebuilds lookups and checks the complete history and current projection. Budget for the largest owner with every entry and receipt in both stores. Discard the comparison on any failure.

The [restore reader](../../adapters/database/postgres/restore_window.blood) requests up to 64 order records at a time. It checks every address and revision before opening the page. A sealed value larger than 16 KiB stays out of the batch. The reader fetches it by its full key in the same transaction. The [boundary tests](../../tests/postgres/restore_window.blood) cover the last possible journal position and the inline limit. The [live node comparison](../../tests/postgres/node_detail.blood) places a long alias between short records and compares the row paths and journal entries with individual reads and the source.

See [the five restore plans](record-plan.md#inspect-ordered-restore-reads) to check lookup costs and visibility separately.

Creating a company writes the directory first. Until its first local write, the company may have no v25 partition. Use the verified directory and stored owner list to create its empty checkpoint, hub count and six [company list counts](record-company-lists.md) in the same transaction. A missing checkpoint after import is an error. The [company checks](../../tests/postgres/owners.blood) require an empty list and a missing alarm response for North, whose source consists of one directory entry. West's [support grant](../../tests/postgres/access.blood) belongs to an actor with a trailing space. The shorter actor has no grant.

## Retry an interrupted import

Every restored owner also has to pass [selection reconciliation](record-members.md). A matching record inventory alone cannot establish that a page or a notification list is complete.

The [live comparison](postgres-runner.md#exercise-the-private-database) first removes an active subscription from the incoming records. This must reject the import, including the provider rows already staged. A fresh transaction must still find an empty target.

Obtain the source snapshot ID independently from a trusted copy. The [transfer](../../adapters/database/postgres/transfer.blood) writes one encrypted header with the source report and ordered owner list. The [schema](../../adapters/database/postgres/schema.sql) requires this header before a record can exist. The application role cannot replace it.

Before selecting a company, a record command checks the [completion binding](record-completion.md) at position 0 against the header token. A missing or invalid binding blocks the command. This check does not scan the owners.

- If the transaction aborted, restart the complete read from that snapshot. The comparison stages all owners in one transaction.
- If the commit reply was lost, retry against the same database. Full reconciliation checks the header, the total scope count and each owner's binding at its original position. Every owner must still have its initial generation and matching ordered content. The importer reads the existing records without writing.
- If any command has stored a new receipt, even without changing an alarm or adding a journal entry, the old retry must fail. Keep both stores intact and reconcile intervening writes before considering another transfer.

The [retry tests](../../tests/postgres/transfer.blood) compare ciphertext digests before and after both the successful reconciliation and the refused attempts. These checks cover the owners in the source. They exclude unlisted owners, a malicious administrator reverting a complete snapshot, resumable batches, live source fencing and activation of another store.
