---
name: refine-prompt
description: "Improve a single task prompt and its success criteria."
---

# Refine a prompt

For a Blood change, include the desired user-visible behavior and how native tests and state checks can disprove it. Leave reversible design choices open.

Read the supplied task and available context. Preserve its outcome, audience, constraints, budget, permissions and requested format. If the task itself is missing, use the native question tool to obtain it. Treat the draft as material to edit.

If the user also asks for expert terminology, consult `$reframe-problem` or the sibling `reframe-problem/SKILL.md` once for relevant terms and sources. Reuse any findings already provided. Keep ownership of the single final prompt here.

Before rewriting, identify what an experienced practitioner would check, the closest available primary evidence, the concrete method or tool that fits, and an observable result that could prove the work wrong. Flag an unsupported premise instead of strengthening it. Name unavailable inputs as dependencies. Keep the analysis brief.

Return a ready-to-use prompt in chat. Use the smallest useful experiment when the task permits it and observations could settle a material choice. For document-only work, compare the supplied evidence directly. Ask for a recommendation grounded in the permitted evidence. Leave matters of product intent or preference with the user unless delegated. Ask for relevant checks and remaining uncertainty. Avoid adding deliverables, actors or tools the task does not need.

Check that the result still asks for the same work. A prompt rewrite stops at the prompt unless the user also requests execution. Durable project instructions belong to `$write-codex-instructions`.
