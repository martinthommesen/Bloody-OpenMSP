---
name: implement-spec
description: "Deliver the full specification across dependent changes and verify the integrated result."
---

# Implement a specification

Trace each intended OpenMSP outcome from its reference workflow to the Blood entry point, native types, observable test and finite state check. Record missing behavior explicitly. Re-evaluate old interfaces and preserve outcomes under the greenfield policy.

Deliver the agreed specification as a coherent set of verified changes. Resolve the spec, child tickets and dependencies from the supplied files or configured tracker. For any requirements without tickets, use the slicing and dependency checks in `$draft-tickets` to fill the gaps. Keep this breakdown internal unless the user requests ticket creation. If a referenced source is missing, recover what you can and mark the gap. A missing tracker setup alone should not halt local work.

Identify implementation tickets by their spec links, parent, type and project conventions. A shared directory or label alone may include unrelated work. Exclude decision maps and their `research`, `prototype`, `grilling` and `task` children from the build set. Consult their outcomes as context. Flag unverified membership without dropping known work.

## Plan the integration

Map each acceptance criterion to a ticket and a check. Distinguish implemented prerequisites from tickets closed for other reasons. Identify missing dependencies, cycles, shared files and conflicting requirements. Use the native question tool only for decisions that cannot be resolved from evidence.

Establish a baseline for the worktree, user edits, test suite and relevant build checks. Use the intended working branch or authorized integration branch. Keep the user's changes intact. Do not reset a checkout to match a plan.

## Execute and verify

- Start with work whose prerequisites are satisfied. For a ready slice, consult `$implement-change` or its sibling `implement-change/SKILL.md` if it is absent from the automatic skill list. If unavailable, use equivalent focused test-first changes. Reuse the integration baseline and keep publication and the final review here. Keep a working list of completed, available and blocked tickets.
- Execute directly by default. If parallel work is authorized and useful, isolate disjoint assignments in separate worktrees when available. Provide the same verified base, ticket, spec and integration constraints. Check each returned diff and its tests before integration. Fall back to sequential execution when paths overlap or isolation is unavailable.
- Check interactions after each integration. Recompute what is ready based on verified outcomes. Resolve new regressions before dependent work. Continue unrelated ready work when one ticket is blocked. Give brief progress updates at meaningful integration points.
- Review the complete diff against standards and the spec using `$review-code` if available. Validate findings independently. Run integrated tests, type and build checks. When a check fails to run, try a meaningful alternative and describe its limits.

## Finish

Account for every ticket and criterion with links, results and remaining blockers. Distinguish code completion from externally recorded status. Avoid claiming completion where required behavior remains unverified.

Honor requested delivery actions. Only create commits, merge branches, push, open or update a PR, post comments or close issues within the user's authorization. For an authorized PR, use `$prepare-pr` and verify its base, links and actual state. Preserve open work and unrelated changes. Remove only disposable worktrees created for this task after verifying there is no unique or uncommitted work.
