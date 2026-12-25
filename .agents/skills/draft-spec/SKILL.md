---
name: draft-spec
description: "Turn agreed requirements into a specification with observable acceptance criteria."
---

# Draft a specification

Synthesize what has already been decided. Read the supplied material, relevant code, glossary and ADRs. For a decision map, follow the links that contain the actual decisions. Resolve factual gaps directly. Flag unresolved requirements and conflicts. If several choices depend on one another, suggest `$map-decisions` and state which choice blocks the spec. Keep known requirements in the draft.

## Draft for the people building and verifying the change

Use the project template if available. Otherwise cover these elements in proportion to the work.

- **Problem and outcome.** Describe the user's difficulty and the observable result.
- **User stories and acceptance criteria.** Cover distinct actors, normal use, edge conditions and failure behavior. Tie each agreed outcome to a check.
- **Implementation decisions.** Include agreed interfaces, data changes, invariants and constraints. Separate proposals from settled decisions. Include a short attributed prototype excerpt if it captures a state transition or contract more precisely than prose.
- **Testing decisions.** Choose the highest practical observable interface for each behavior. Identify existing examples and any additional checks needed where that interface cannot expose a failure.
- **Out of scope and open questions.** Identify limits, remaining dependencies and their effect on readiness.

Reconcile the draft with the original request. Remove unsupported promises, unrelated conversation and transient implementation detail. A concise spec is enough when each requirement has a testable outcome.

## Deliver

Show the draft in chat unless a file or publication was requested. For an authorized tracker write, read project guidance such as `docs/agents/issue-tracker.md` and `triage-labels.md`. Prefer the relevant connected tracker. With a local tracker use the established path, typically `.scratch/<feature>/spec.md`. Check for an existing spec and preserve unrelated edits.

Use the native question tool only for a material unresolved delivery choice. A missing tracker does not block drafting. Do not change the destination silently. Apply a configured readiness label only when authorized and the spec is actionable. Verify the saved body, destination, references and status. Return the link or path with remaining gaps.

When tickets are also requested, give `$draft-tickets` the settled requirements, acceptance criteria and verified parent link if available. If a required parent could not be saved, keep the ticket drafts in chat until they can be linked.
