# Workflow index

Choose the lead workflow by the next requested result. Honor an explicit choice. For advice about which workflow to use, choose `$find-skill`. For direct work, use the matching workflow below.

Check eligibility before opening a candidate. If a skill is marked manual or absent from the available skill list, check its `agents/openai.yaml` policy. When `allow_implicit_invocation` is false, leave its instructions unopened until the user selects it. You can recommend it from its metadata. Read the eligible lead skill's `SKILL.md` to confirm the fit.

| Desired outcome | Lead workflow |
| --- | --- |
| A stronger one-off task prompt | `$refine-prompt` |
| Established field terms and a rewritten problem statement | `$reframe-problem` |
| Project vocabulary, glossary or architecture decision record (ADR) | `$model-domain` for the terms and records, with `$interview` for a live discussion when requested |
| A decision reached through live questions | `$interview` for open choices, `$grill-me` to challenge a proposed answer in chat |
| Questions for someone else to answer later | `$draft-questionnaire` |
| Linked decisions across a large, uncertain effort | `$map-decisions` |
| A technical answer supported by primary sources | `$research-topic` |
| A small experiment comparing design options | `$build-prototype` |
| Settled requirements or build tasks | `$draft-spec` for a specification, `$draft-tickets` for its implementation slices and dependencies |
| Working software | `$implement-change` for one scoped change, `$implement-spec` for the integrated specification. Use `$develop-test-first` for a requested test-first cycle or new regression test. |
| Incoming work classified for a tracker | `$triage-issues` |
| A measurement or a verdict | `$verify-claim` for observed behavior, timing, failure frequency or a claim checked against evidence |
| A cause, diagnostic plan or repair | `$diagnose-bug` when the user wants to know why a failure occurs or how to fix it |
| A structural change | `$design-module` for one module interface, `$review-architecture` for an inline candidate review with optional autonomous implementation, `$reduce-coupling` for a direct coupling refactor |
| Less code maintenance | `$simplify-code` for noisy implementation changes, `$audit-code-comments` for source comments and suppressions, `$prune-tests` for redundant tests |
| Feedback on correctness, standards and missing coverage of requirements in a change | `$review-code`. For a coverage percentage alone, use the project's coverage tool. |
| PR description, reviewer walkthrough or proposed split | `$prepare-pr` |
| Commit grouping, reordering, splitting or squashing | `$rewrite-commits` for a plan or an explicitly requested history edit |
| A reader-facing deliverable | `$edit-prose` for an existing draft's voice and clarity, `$improve-library-docs` for library documentation and examples |
| Understanding a topic | `$explain-again` for a previous answer, `$teach-topic` for a lesson with practice |
| A better development process | `$review-session` for the session and environment, `$refine-skills` (manual) for specific lessons to apply to existing skills |
| Better Codex instructions | `$write-codex-instructions` for authoring or revision, `$audit-instructions` (manual) for replacing redundant rules with verified checks |
| Project setup | `$configure-project-skills` for tracker, triage and domain configuration, `$guide-setup` for a human walkthrough or requested setup script |
| Continuity | `$recap-recent-work` (manual) to recover recent state for the user, `$prepare-handoff` to brief the next reader |
| Administrative tasks, scheduling or maintaining a project wiki, index and backlinks | `$manage-admin-tasks`. Use the domain workflow for an ADR even if the wiki links to it. |
