---
name: reframe-problem
description: "Research established terminology and rewrite a problem statement using it."
---

# Reframe a problem

Start with the user's own description, files and examples. Identify the outcome, constraints and what the current wording leaves ambiguous. When several interpretations fit, name their distinguishing signs and explain which the evidence favors. Retain alternatives that would change the design.

## Teach useful terms

Prioritize terms by the decisions they unlock. For each, give a plain definition, tie it to a specific part of the user's problem, link to a real system, paper or primary reference that uses it that way and show what the user could now ask for. Use an inline comparison table when helpful.

Look for a similar problem in neighboring fields. Explain what transfers, where the analogy fails and any important constraint the user has overlooked. Prefer a few terms with distinct consequences. For a broad exploration, eight to twelve terms across two or three fields can be useful when the evidence supports them.

For terminology that needs primary evidence, use the source checks in `research-topic`. Open each cited source and check the usage in context. Use the available research tools or relevant supplied material without exposing private details. Drop unverified citations. If sources are unavailable, distinguish provisional wording from confirmed terminology and say which evidence is missing.

## Rewrite

When supporting `refine-prompt`, return the relevant terms, evidence and caveats once. Leave the final task prompt with the calling workflow and skip a second rewrite.

For a standalone request, return a clear version of the original description in the response. Preserve the goal and unsettled choices. Label useful new questions separately. Verify that each introduced term clarifies a real decision. Keep project glossaries and decisions unchanged unless the user also requests `model-domain` work.
