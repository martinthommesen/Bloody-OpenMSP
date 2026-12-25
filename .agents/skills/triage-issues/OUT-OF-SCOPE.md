# Decisions about rejected enhancements

Check the project's `.out-of-scope/` records for the underlying concept. A request for a night theme may relate to a previous dark-mode decision. Compare the actual use cases and ask for a maintainer decision through the native question tool when the distinction matters. A new accessibility requirement may justify revisiting an older decision.

Use these records for an explicit, durable rejection of an enhancement, including a rejected enhancement PR. Exclude bugs, duplicates, already implemented features, temporary deferrals and unresolved ideas.

When the user requests updating project records, keep one short Markdown file per concept. Reuse the existing file or choose an unused descriptive name such as `.out-of-scope/dark-mode.md`. Explain the decision, constraints, trade-offs and prior requests. For example, an embeddable editor may leave theming to the host because the host owns the design tokens. Link the relevant issues once.

On reconsideration, preserve the previous rationale and mark the decision superseded with a link to the new outcome. Do not delete history or reopen related items automatically. Check the diff and links. Posting a comment, changing labels and closing a request are separate tracker actions governed by [Triage](SKILL.md).
