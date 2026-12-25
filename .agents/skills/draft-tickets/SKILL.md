---
name: draft-tickets
description: "Break a spec into independently verifiable implementation tickets with dependencies."
---

# Draft implementation tickets

Start from the supplied plan, conversation, spec or issue. Read relevant comments, code, glossary and ADRs. Use the project's tracker and triage conventions if present. Planning can proceed without a configured tracker.

## Design the breakdown

Create narrow, complete slices of behavior. Include the layers each slice actually touches and a way to verify it independently. Prefer a working path through the system early. Separate preparatory work only where it enables a later change and has its own observable check.

For a wide mechanical migration, follow the project's compatibility policy. If none is stated, preserve public interfaces and stored data.

- When the project requires a single contract or all consumers can switch together, coordinate producers, consumers, generated bindings, tests and documentation in one change. Identify tickets that must land together, any blockers to the switch and how to verify the combined result.
- Use **expand, migrate, contract** only when the policy allows overlap and a known consumer or support commitment requires it. Add the new form, migrate callers in independently verified batches and retire the old form only after consumer checks pass and support obligations end.

Give each ticket a stable draft ID, title, parent reference where applicable, observable outcome, acceptance checks and direct blockers. Identify only prerequisites that actually prevent work. Check for missing IDs, self-dependencies, cycles and duplicate work. Trace every in-scope requirement to at least one ticket. State which tickets can start now.

For an internal breakdown requested by `$implement-spec`, return the slices and dependencies directly to that run. Skip tracker writes and leave execution with the caller.

For a ticket draft, show a compact table in chat. Use an inline Codex diagram when a branching graph materially helps. For a substantive choice about scope or dependencies use the native question tool. Respect a breakdown the user has already approved.

## Save only to the requested destination

A draft does not create issues. When authorized to publish, verify the target, consult `docs/agents/issue-tracker.md` if present and prefer a connected tracker. Look for matching tickets before creating any. A previously successful write must not be duplicated on retry.

- **Local files.** Use one file per ticket at `.scratch/<feature>/issues/<NN>-<slug>.md` unless the project specifies another layout. Allocate unused numbers in dependency order. Preserve existing IDs on updates. Link to the parent when one exists. Omit the parent field for standalone work. Record the ticket type so build work remains distinct from planning decisions.
- **Remote tracker.** Create prerequisites first and replace draft IDs with real links. Use native dependency and parent relationships where available and authorized. Otherwise record them in the child body. Respect local label mappings and only mark genuinely specified work ready. Leave the parent content and state alone.

Use the same essential fields in either form. For example, a local ticket could read as follows.

```md
# 03 — Show the saved delivery address

Type: implementation
Parent: [Checkout preferences](../spec.md)
Blocked by: 01 — Save a default address
Status: ready-for-agent

Returning buyers see their saved address when opening checkout.

- [ ] The current saved address appears after reload.
- [ ] A buyer with no saved address can still proceed.
```

Read the results back. Check that the saved dependencies point in the right direction and that each acceptance check survived. Report actual links, blocked work and unverified relationships. If part of publication fails, reconcile the tracker state, finish unaffected work and retain unsaved drafts in chat. Do not switch trackers without agreement.

When the user also requests implementation, pass a single selected ticket to `$implement-change` or the complete linked set to `$implement-spec`. Drafting or publishing tickets alone leaves code unchanged.
