# Workflow index

Choose the lead workflow by the next requested result. Honor an explicit choice. For advice about which workflow to use, choose [`$find-skill`](SKILL.md). For direct work, use the matching workflow below.

Check eligibility before opening a candidate. If a skill is marked manual or absent from the available skill list, check its `agents/openai.yaml` policy. When `allow_implicit_invocation` is false, leave its instructions unopened until the user selects it. You can recommend it from its metadata. Manual links open the policy file. Other links open the workflow instructions. Read the eligible lead skill's `SKILL.md` to confirm the fit.

| Desired outcome | Lead workflow |
| --- | --- |
| A stronger one-off task prompt | [`$refine-prompt`](../refine-prompt/SKILL.md) |
| Established field terms and a rewritten problem statement | [`$reframe-problem`](../reframe-problem/SKILL.md) |
| Project vocabulary, glossary or architecture decision record (ADR) | [`$model-domain`](../model-domain/SKILL.md) for the terms and records, with [`$interview`](../interview/SKILL.md) for a live discussion when requested |
| A decision reached through live questions | [`$interview`](../interview/SKILL.md) for open choices, [`$grill-me`](../grill-me/SKILL.md) to challenge a proposed answer in chat |
| Questions for someone else to answer later | [`$draft-questionnaire`](../draft-questionnaire/SKILL.md) |
| Linked decisions across a large, uncertain effort | [`$map-decisions`](../map-decisions/SKILL.md) |
| A technical answer supported by primary sources | [`$research-topic`](../research-topic/SKILL.md) |
| A small experiment comparing design options | [`$build-prototype`](../build-prototype/SKILL.md) |
| Settled requirements or build tasks | [`$draft-spec`](../draft-spec/SKILL.md) for a specification, [`$draft-tickets`](../draft-tickets/SKILL.md) for its implementation slices and dependencies |
| Working software | [`$implement-change`](../implement-change/SKILL.md) for one scoped change, [`$implement-spec`](../implement-spec/SKILL.md) for the integrated specification. Use [`$develop-test-first`](../develop-test-first/SKILL.md) for a requested test-first cycle or new regression test. |
| Incoming work classified for a tracker | [`$triage-issues`](../triage-issues/SKILL.md) |
| A measurement or a verdict | [`$verify-claim`](../verify-claim/SKILL.md) for observed behavior, timing, failure frequency or a claim checked against evidence |
| A cause, diagnostic plan or repair | [`$diagnose-bug`](../diagnose-bug/SKILL.md) when the user wants to know why a failure occurs or how to fix it |
| A structural change | [`$design-module`](../design-module/SKILL.md) for one module interface, [`$review-architecture`](../review-architecture/SKILL.md) for an inline candidate review with optional autonomous implementation, [`$reduce-coupling`](../reduce-coupling/SKILL.md) for a direct coupling refactor |
| Less code maintenance | [`$simplify-code`](../simplify-code/SKILL.md) for noisy implementation changes, [`$audit-code-comments`](../audit-code-comments/SKILL.md) for source comments and suppressions, [`$prune-tests`](../prune-tests/SKILL.md) for redundant tests |
| Feedback on correctness, standards and missing coverage of requirements in a change | [`$review-code`](../review-code/SKILL.md). For a coverage percentage alone, use the project's coverage tool. |
| PR description, reviewer walkthrough or proposed split | [`$prepare-pr`](../prepare-pr/SKILL.md) |
| Commit grouping, reordering, splitting or squashing | [`$rewrite-commits`](../rewrite-commits/SKILL.md) for a plan or an explicitly requested history edit |
| A reader-facing deliverable | [`$edit-prose`](../edit-prose/SKILL.md) for an existing draft's voice and clarity, [`$improve-library-docs`](../improve-library-docs/SKILL.md) for library documentation and examples |
| Understanding a topic | [`$explain-again`](../explain-again/SKILL.md) for a previous answer, [`$teach-topic`](../teach-topic/SKILL.md) for a lesson with practice |
| A better development process | [`$review-session`](../review-session/SKILL.md) for the session and environment, [`$refine-skills`](../refine-skills/agents/openai.yaml) (manual) for specific lessons to apply to existing skills |
| Better Codex instructions | [`$write-codex-instructions`](../write-codex-instructions/SKILL.md) for authoring or revision, [`$audit-instructions`](../audit-instructions/agents/openai.yaml) (manual) for replacing redundant rules with verified checks |
| Project setup | [`$configure-project-skills`](../configure-project-skills/SKILL.md) for tracker, triage and domain configuration, [`$guide-setup`](../guide-setup/SKILL.md) for a human walkthrough or requested setup script |
| Continuity | [`$recap-recent-work`](../recap-recent-work/agents/openai.yaml) (manual) to recover recent state for the user, [`$prepare-handoff`](../prepare-handoff/SKILL.md) to brief the next reader |
| Administrative tasks, scheduling or maintaining a project wiki, index and backlinks | [`$manage-admin-tasks`](../manage-admin-tasks/SKILL.md). Use the domain workflow for an ADR even if the wiki links to it. |
