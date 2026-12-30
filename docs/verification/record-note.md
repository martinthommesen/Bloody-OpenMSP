# Check a timeline note on selected records

The [private PostgreSQL comparison](postgres-runner.md#exercise-the-private-database) uses a fresh disposable database with the [current record schema](../adr/0006-record-storage.md). Keep earlier fixtures intact. The [note adapter](../../adapters/database/postgres/note.blood) qualifies [AppendTimelineEntry](../reference/workspace.md#appendtimelineentry) on an existing ticket.

A new post resolves the ticket ID or display key in the selected company. The [work handler](../../domains/work.blood) checks ticket visibility, the body and the permitted note audience before any subject lookup. The [tokenizer](note-subjects.md) limits this record path to **64 distinct normalized email hashes**. A 65th distinct hash rejects the post with status 409. Repeated words sharing one hash use one lookup.

An absent selection leaves the token unrecognized. An existing selection must have exactly one authenticated subject from this company with the expected hash. The adapter keeps the identity and lookup fields needed for tokenization and discards the sealed profile. Known addresses become pseudonym references and unknown addresses become `[redacted]`.

A successful post appends one version-one timeline row, its ordinal and one journal entry. The ticket keeps its revision. A keyed post also saves the reply and its ordinal. The [visible timeline lists](record-timeline.md) advance by one entry each. Their counts and memberships, the checkpoint and all other effects commit together. On failure the caller must discard the transaction. For an unknown commit outcome, reconcile the result or retry the same keyed request. An unkeyed repeat can add a second note.

A matching retry uses the saved ticket ID and checks current access to the ticket and the saved audience. It returns the original reply without looking up subjects, posting again or advancing the checkpoint. Reusing a key with changed input conflicts before any ticket lookup for the note.

## Run the offline controls

```sh
blood test tests/postgres/note.blood --engine native
blood test tests/state/record_note.blood --engine native
```

The [native examples](../../tests/postgres/note.blood) check author and thread metadata, known and unknown addresses, damaged selections and effects, replay and the final available row, receipt, sequence and generation slots.

The [finite model](../../tests/state/record_note.blood) requires exhaustive `Proved` with 54 states and 540 transitions. It crosses the original requester, a company client and an operator with three ticket audiences and six trials. The trials cover keyed and unkeyed posts, a discarded attempt followed by retry, an existing reply, changed input and a provider-only note. Each case compares selected records with full-partition execution, including masked tickets and audience changes after posting. Failures must leave stored data unchanged.

The model excludes SQL, persistence across process restarts, provider assignments, concurrent writers and timeline pagination. The [live exercise](../../tests/postgres/live.blood) uses the real adapter. Keep its evidence separate from the offline projection checks.
