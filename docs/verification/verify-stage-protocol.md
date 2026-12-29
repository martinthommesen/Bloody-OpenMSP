# What a staged comparison verifies

Use the [comparison procedure](verify-stage.md) to check a frozen synthetic v25 copy against an existing, inactive PostgreSQL transfer. Have the [database owner](stage-owner.md) check the same count and fingerprint. The two checks use separate snapshots. Keep writers and workers stopped throughout the trial. Neither check authorizes a cutover.

## Follow the evidence

1. The [source reader](../../adapters/database/source.blood) verifies the independently retained snapshot ID before connecting to PostgreSQL. It keeps the same source read transaction through the final check of the ordered seals.
2. The [adapter](../../adapters/database/postgres/verify_stage.blood) opens one fresh serializable, read-only transaction. It checks the restricted login and session before selecting any company. The [transfer header](../../adapters/database/postgres/stage_prefix.blood) must match the schema, source inspection and ordered list of stored owners. An empty target or unfinished stream fails here.
3. The [reconciliation pass](../../adapters/database/postgres/transfer.blood) includes companies known only to the directory. It authenticates every [progress record](record-completion.md), requires generation one for each owner and compares the [ordered readback](record-order.md) with the source. A new receipt can advance the generation even when the journal sequence stays the same.
4. The source must reach verified end of input and the scope totals must agree. The adapter computes the fingerprint in that same PostgreSQL transaction. Require a confirmed commit and successful cleanup. If either fails, keep both stores isolated and use a fresh session for any retry.

## Reproduce the fingerprint

For `N` verified scopes, require exactly `N + 1` progress rows. Before concatenating anything, the adapter counts all rows, distinct ordinals, distinct bindings and rows satisfying all input checks. All four counts must equal `N + 1`. Ordinals range from zero through `N`. Each token must match the digest of the sealed header byte for byte. Tokens and bindings are each 64 lowercase hexadecimal characters.

Start with the completion row at ordinal zero. For each row in **numeric ordinal order**, append the token followed by the binding, without separators or line breaks. The fingerprint is the lowercase hexadecimal SHA-256 digest of those UTF-8 bytes. Five scopes contribute six pairs, or 768 bytes. The limit of 65,535 scopes allows exactly 8 MiB of aggregate input. Budget separately for sorting, the owner list, the largest complete partition and its readback. The [session deadlines](../../adapters/database/postgres/client/connect.blood) still apply.

A faithful restore retains this fingerprint. A separate installation of the same source uses fresh randomness for the sealed header and should produce a different fingerprint. Exact clones can share it. Later writes can leave the progress table intact. Repeat the full comparison and owner check to detect changed content and scopes hidden from the application.

## Check the protocol

From the checkout root with the [pinned toolchain](../toolchain.md), run the offline checks.

```sh
blood test tests/postgres/verify_stage.blood
blood test tests/state/verify_stage.blood --engine native
```

The [offline cases](../../tests/postgres/verify_stage.blood) check the size boundary, malformed counts and fingerprint replies, and a lost commit response. Let Blood select the engine. The generated count test uses `std.Tape` and runs in the VM. Retain the seed and replay information on failure.

Require exhaustive `Proved` for [VerifyStage](../../tests/state/verify_stage.blood) with 2,400 states and 36,960 generated edges. The model uses one provider and zero to four directory-only companies. It varies the header (absent, matching or foreign), every prefix length plus one surplus row, completion, generation one or two, verified or failed end of input and four commit outcomes. Only a complete, matching, unchanged transfer with a confirmed reply may pass.

The model supplies database evidence and a digest. It excludes SQL execution, hashing, physical readback, output delivery, concurrency and crash durability. Use the [live interruption exercise](record-stream.md#live-interruption-exercise) for the [five-scope comparison](../../tests/postgres/stage_resume.blood). An offline pass alone cannot establish that a database was checked.
