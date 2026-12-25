---
name: write-codex-instructions
description: "Write or revise durable Codex instructions, AGENTS.md and project skills."
---

# Write Codex instructions

Apply the [official GPT-6.3 prompting guidance](https://developers.openai.com/api/docs/guides/latest-model#gpt-6.3-astra-prompting-best-practices) and [OpenAI skill guidance](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra/). Keep outcomes, verification and project-specific constraints explicit. Put optional procedures in linked references. Retain the mandatory Blood prerequisite and review workflow.

Start with a realistic request. Identify who will use the instructions, the result they need, the context available at invocation, decisions they can make and how to verify success. Respect the requested mode. A critique can stay in chat. For an editing request, preserve useful behavior and change the smallest set of instructions that addresses the evidence.

For a single execution prompt use `$refine-prompt`. Reuse an available audit or approved proposal. Only open `$audit-instructions` or `$refine-skills` when the user explicitly selects that workflow.

## Put information where it is needed

- Keep durable project conventions and navigation in the appropriate `AGENTS.md`. Prefer the narrowest relevant scope. Leave unrelated configuration and user-level instructions alone.
- Use a skill for a distinct repeatable task. Read [Skill mechanics](SKILL-MECHANICS.md) for Codex discovery, metadata and routing.
- Keep required constraints near the action they govern. Put long examples, templates and branch-specific detail in linked references. Explain what each link contains and when to follow it. Keep shared facts in one maintained location.
- Prefer an existing source for volatile facts such as runner commands or flags. Record the reason behind a non-obvious project rule.

A useful pointer changes a decision. For example, “When adding a public export, read `docs/api-coverage.md` for the reference entry and compatibility check.” Ensure the target actually exists.

## Write for judgment and completion

State the observable outcome and critical invariants. Prescribe an order when it prevents a specific failure. For example, establish the baseline before changing a test. Leave reversible implementation choices to the agent. Distinguish requirements from examples, heuristics and preferences. Encourage checking contradictory evidence.

Identify which actions need user direction. Give a way to make independent progress when a tool or source is absent. Preserve the requested outcome and obtain agreement before changing it. For long work, describe useful milestones and verification failures worth reporting. Tailor user-facing results to their intended reader.

Use established terminology, clear verbs and examples that expose real ambiguities. Remove repetition, vague claims and blanket formatting constraints that obscure the goal. Do not remove requirements on intuition alone.

## Verify changes

Check each branch with a representative request, an adjacent request outside scope and a missing-dependency case. Verify what the agent would read, change or return. Run available validators, follow reference paths and test changed scripts using isolated fixtures. For model comparisons, change one instruction at a time on the same cases and settings. Distinguish static review from observed behavior.

Return the requested draft or link the changed sources, explain material decisions and identify what remains untested.
