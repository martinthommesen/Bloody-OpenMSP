# Check subject lookups for a timeline note

A fresh [AppendTimelineEntry](../reference/workspace.md#appendtimelineentry) can link a known address to a subject pseudonym. A [record reader](../adr/0006-record-storage.md) needs the relevant subject rows before the [timeline handler](../../domains/work.blood) renders the note. Missing a candidate could change a link into a redaction.

## Select candidates

After checking the ticket, body and audience, pass the same validated body to [`note_subject_hashes(t,body)?`](../../domains/privacy.blood). This read-only helper returns the distinct lookup hashes in order of first appearance. It includes unknown addresses. The lookup itself grants no access. Keep note text and raw addresses out of lookup metadata and diagnostics.

- Only bytes 0 through 32 separate tokens. A token containing `@` counts in full, including punctuation and any internal nonbreaking space. Even a lone `@` qualifies.
- The reader and renderer both use the profile's `email_hash` rule. It trims the token, lowercases it and applies the [tenant-scoped keyed hash](../../kernel/state.blood) for `email`. Case variants with the same hash need one lookup.
- The record projection accepts up to 64 distinct hashes. The 65th produces a 409 conflict without returning a partial list. Stop the comparison. Never truncate the body or continue with a subset.
- Ordinary tokenization has no such limit. With linking enabled, each matching token becomes `[subject:id]` using the stored ID. Unknown tokens containing `@` become `[redacted]`. With linking disabled, all such tokens become `[redacted]` without a profile lookup. Separators and other text stay intact.

## Run the offline checks

From the checkout root, let Blood select the engine for the generated cases. Keep the replay token on failure.

```sh
blood test tests/postgres/note_subjects.blood
blood test tests/state/note_subjects.blood --engine native
```

The [scenarios](../../tests/postgres/note_subjects.blood) check token boundaries, Unicode, tenant-specific hashes and generated combinations of tokens and separators. The ordinary command appends a note with 64 unknown addresses followed by a registered one. It must link the last address, keep the addresses out of stored state and return the same reply on retry without another write.

Require an exhaustive `Proved` result for [NoteSubjects](../../tests/state/note_subjects.blood) over 15 states and 120 transitions. Start with 0, 1, 63, 64 or 65 distinct unknown addresses. Leave the list unchanged, append the uppercase form of the first address or append a registered address. With an empty list the uppercase address is new. Each edit can repeat or replace either choice, including a correction after overflow. Check exact ordered hashes or conflict, unchanged partition data and uncapped rendering with linking enabled and disabled.

The model uses synthetic text and one in-memory profile. It excludes SQL, authentication, concurrent profile changes, persistence and recovery after process loss.
