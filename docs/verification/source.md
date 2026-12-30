# Read a verified v25 snapshot

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

Exercise the [source reader](../../adapters/database/source.blood) on synthetic databases from the checkout root.

```sh
blood test tests/store_audit/source.blood
blood test tests/state/store_source.blood --engine native
```

## Stage a frozen copy

1. Stop writers and [record the trusted checkpoint](../store-recovery.md#record-a-checkpoint). Keep the snapshot ID separate from the database. Protect the original key, the restored copy and its directory.
2. In the storage adapter, call `open_verified_source(path,secret,expected)` and immediately arrange `defer close_verified_source(move source)`. The expected ID is mandatory. Opening verifies the entire store before returning a reader. A missing file stays missing.
3. Call `next_source_partition(mut source)` until it returns `.None`. Stage each owned partition privately under its `owner` and zero-based `ordinal`. The order follows the stored IDs. A numeric slug can precede `_provider`. Keep the directory rows for companies with no stored partition. A suspended company or a partition with only receipts still has to be copied if present.
4. Release each partition before requesting the next one. The reader restores its complete ordered journal, including deletions, and opens the pinned receipt pages into the receipt map. Budget for the largest partition with its full history and all saved replies, plus the inventory of owners and seal digests.
5. Require a successful end of stream before accepting the staged input. The reader checks the ordered seals again and ends the read transaction. On an error or early close, discard uncommitted work. Preserve scopes that have already committed and [check the last receipt](record-stream.md#what-a-failed-stream-leaves-behind). Reopen with the trusted ID for a retry. Verify any destination and reconcile its contents independently before activation.

Verification and extraction share a read transaction. This pins a consistent view. It cannot prevent another process from publishing a later version, replacing a path or writing outside the database locking protocol. Matching the ID establishes the selected v25 snapshot, without proving that its filename still points to it or that no newer writes exist.

## Evidence

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Verified source](../../tests/state/store_source.blood) | 18 states and 45 edges. The real adapter reads a directory alone, adds a receipt-only company, then includes a second company with work. Each inventory covers valid and refused opens, ordered reads, a missing partition at every position, repeated completion, close and reopen. A failed read stops the session. The simulated source file stays unchanged. | Concurrent writers, storage faults outside the injected missing row, arbitrary histories, destination durability and activation |

The [source scenarios](../../tests/store_audit/source.blood) check receipt-only drift, replay, a shared receipt page, a suspended owner and a deleted responder in an archived journal segment. The generated duplicate-receipt case uses `std.Tape` on the VM. It checks that a conflicting entry cannot replace a reply already read. Let Blood select the engine for this file.

The pinning test changes receipts through a second connection on hosts with shared WAL access. On Windows it checks writer exclusion and retries after close.
