# Agent briefs

An agent brief gives the next implementer a verifiable contract. Draft in the response by default. Attach it to the intended issue or change only when posting is authorized. Follow the attribution convention in [Triage](SKILL.md).

## What to include

Give the category and a short title, current behavior with verification evidence, intended outcome, relevant interface constraints, acceptance checks and explicit exclusions. Mention durable names and public contracts. Link evidence rather than relying on transient line numbers. A request with unresolved requirements belongs in clarification.

For a pull request describe what already works, the remaining gaps and any relevant review feedback. Preserve the contributor's work.

## Example issue brief

### Prevent mid-word truncation in the description preview

**Bug.** The preview clips long descriptions at 1,024 characters, splitting words. This affects the preview only.

Keep descriptions of up to 1,024 characters intact. For longer inputs break at the last word boundary that leaves room for three dots. If a single word exceeds the available space, truncate the word.

- [ ] A 1,024-character value is unchanged.
- [ ] Longer values fit within 1,024 characters including the suffix.
- [ ] A single long word produces a nonempty preview.
- [ ] The stored description is unchanged.

## Example pull request brief

### Finish JSON output for triage listings

**Enhancement.** The proposed `--json` option serializes successful responses. Errors still emit prose. Keep the existing successful payload and default output.

- [ ] In JSON mode both paths emit parseable JSON. The error object includes an `error` string.
- [ ] Success and error exit codes retain their prior meaning.
- [ ] Tests cover both paths and confirm the original output without the flag.
- [ ] No other command changes.
