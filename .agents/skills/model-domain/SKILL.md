---
name: model-domain
description: "Define project vocabulary and relationships or record an architecture decision."
---

# Model the domain

Start with docs/agents/domain.md. Distinguish the upstream design, behavior demonstrated by this revision and proposed integrations.

Use the project's language to distinguish concepts that lead to different behavior. For discussion, review or a draft in chat, keep suggested wording in the conversation. Only edit documentation the user has requested you create or update. Agreement about a term alone does not authorize a write.

## Find the relevant context

Check the repository's documentation conventions. If `GLOSSARY-MAP.md` exists, follow it to the owning context and its glossary. Look for decisions in the context's `docs/adr/` and any applicable system-wide records. Otherwise, start with the project's existing glossary and decision log. Ask about ownership through the native question tool only if the evidence leaves a consequential ambiguity.

For example, Ordering and Billing may each define an **Account** differently. A Billing decision belongs with Billing unless it changes a shared rule. A map can point to different paths than the examples in [GLOSSARY-FORMAT.md](GLOSSARY-FORMAT.md).

## Test the language

- Compare the proposed meaning with the glossary, callers, tests and existing decisions. Surface conflicts and distinguish the system's current behavior from the intended change.
- Use a concrete counterexample. If the code cancels whole orders, establish how cancelling one line should affect the remaining items and invoice. Check the code first for facts it can settle.
- When two meanings coexist in one context, qualify the term by its owner, such as **Message Action**. If words are synonyms, suggest one canonical term and explain why. Revise the suggestion if evidence points elsewhere.

## Interview when requested

For a design interview, follow the [live interview policy](../interview/SKILL.md#live-interview-policy) in `$interview`. Combine terminology and trade-offs in one conversation. If the interview pauses, check established terms and keep disputed definitions provisional.

If an interview or `$grill-me` challenge is already underway, contribute the domain checks to that discussion. Reuse settled answers. For a preview, return the proposed wording in chat. Agreement about a design alone grants no permission to implement it.

## Record settled decisions

For an authorized glossary update, follow [the glossary format](GLOSSARY-FORMAT.md). Capture the definition and relationships. Keep implementation choices in code or an ADR and leave unresolved proposals in the conversation.

Consider offering an ADR when the choice is hard to reverse, would surprise a future reader and involved a real trade-off. Use [the ADR format](ADR-FORMAT.md) for requested records, including decisions that supersede earlier ones. Preserve historical records and avoid unrelated cleanup.

After writing, reread the changed documents in context. Check term consistency, map targets, relative links, ADR identifiers and the diff. Run applicable documentation checks when available. Link changed files in chat and report unresolved conflicts and any checks you could not complete.
