---
name: review-architecture
description: "Rank structural improvements and compare their effects on callers and verification."
---

# Review architecture

Find changes that simplify real callers and make regressions easier to detect. Default to a review. A request to review, discuss or rank candidates authorizes no project edits.

## Work from the user's request

- **Review.** Identify candidates and deliver the [inline review](INLINE-REVIEW.md). Offer **Implement all candidates autonomously** alongside guided exploration when there are candidates. The user can also keep the review without taking action.
- **Explore.** When the user selects a candidate for discussion, start the guided interview below. Selection alone authorizes discussion only.
- **Implement.** An explicit request to implement all candidates, including the confirmed follow-up from the inline review, starts [autonomous implementation](IMPLEMENTATION.md) without another interview or repeated confirmation. Honor a narrower selection. If the user requests review and implementation together, identify the set, proceed in the same run and report verified outcomes. If they refer to an existing review, use that set.

## Find defensible candidates

Respect the named area or concern. Otherwise use file history such as `git log --oneline --name-only` to find repeated changes. With missing or shallow history, follow representative call paths and tests. Explain the basis for the scope. Read relevant project guidance, the glossary for that context via `GLOSSARY-MAP.md` when present, and applicable ADRs. Missing documents do not block review.

Use `$design-module` for the shared design principles. Read available skills by name or resolve the sibling skill directory when bundled together. If unavailable, apply the criteria below directly. Inspect the code yourself. A fresh independent pass is optional when useful, authorized and available.

Check OpenMSP's [module boundaries](../../../docs/architecture.md#module-boundaries) from the checkout root with `blood run .agents/skills/review-architecture/layers.blood`. For each reported edge, identify the caller and callee with `blood show --callers` and the dependency map. Inspect record ownership, transaction scope and effect capabilities even when the map passes.

Trace a real caller and a failure case. Look for repeated policy, knowledge scattered across files, callers that rely on internals or tests that miss integration failures.

- **Deletion test.** If mentally removing a module eliminates ceremony, consider removal. If it spreads a rule to callers, retain the abstraction. Check compatibility and important side effects.
- **Consolidation.** Compare with leaving the design alone. Identify the caller obligations removed, the changes localized, new coupling and the test that would demonstrate improvement.
- **Evidence.** Cite actual paths and symbols. Distinguish observed friction from a hypothesis. Flag any conflict with an ADR and only propose revisiting it when the evidence warrants it.

Give each candidate a stable ID, a concrete outcome and a verification check. Group mutually exclusive alternatives under one candidate. Note prerequisites and overlaps. Preserve these IDs across the review, follow-ups and implementation. If no change is justified, give the reviewed scope, evidence and conclusion in chat. Stop without inventing a recommendation or presenting empty actions.

## Guided exploration

Follow the [live interview policy](../interview/SKILL.md#live-interview-policy) in `$interview` for one discussion, starting with candidate selection if unclear. Consult `$model-domain` for project terminology. If the interview pauses, finish independent checks and leave the design choice open.

Focus on material constraints, the interface, what it should hide and which failures must remain covered. For competing interfaces, use the comparison in `$design-module`. Check facts directly and revise the recommendation when the evidence changes.

Keep proposals in chat. Only write settled glossary terms or ADRs when documentation was requested. Implement only the authorized selection. A later explicit request to implement the full set switches to autonomous implementation.
