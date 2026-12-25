# Autonomous implementation

Use this mode when the user requests implementation. “Implement all candidates autonomously” covers every candidate in the selected review. Skip the interview and routine approval checkpoints. Use independent judgment for reversible, in-scope design decisions.

## Fix the scope

Recover the candidate IDs, proposed outcomes, affected paths and checks from the review or the user's request. When asked to discover and implement in one run, use the evidence criteria in [the architecture skill](SKILL.md) to establish the set first. If a prior review is unavailable, recover its scope from the conversation and files. Never silently replace a missing set with a new review.

Recheck the current tree, project instructions, user edits, contracts and relevant decisions. Mark outcomes already satisfied with evidence. Reconcile overlaps, order by prerequisites and choose compatible designs that meet every approved outcome. If two outcomes truly conflict, isolate that conflict and continue the independent candidates.

## Implement and verify

1. Track each ID, intended result, dependencies and verification in a working plan. For longer runs, share the scope and baseline, then report material discoveries or failures. Keep the plan out of the project unless the user asked for a file.
2. Establish the baseline with relevant tests and available build, type and lint checks. Record pre-existing failures. Where coverage is thin, capture representative success and failure behavior before refactoring.
3. Make coherent edits in dependency order. Preserve unrelated user work, public behavior and external contracts. Keep unrelated cleanup out of scope. Replace existing tests only after establishing equivalent coverage for their inputs and failure paths. Use the guidance in `$design-module` when available.
4. Verify each candidate against its stated outcome, real caller and failure case. Run focused checks after each change. Diagnose new failures, repair them and rerun checks. Try another in-scope approach if needed. If a change cannot be made safely, isolate or undo only your own incomplete edits without disturbing other work. Continue with unaffected candidates.
5. Inspect the final diff for unintended changes. Rerun the applicable baseline checks and integration tests across interacting candidates. Distinguish remaining baseline failures from new regressions and identify any verification gaps.

Resolve technical details autonomously. Only escalate a genuine blocker such as an ambiguous target, incompatible user requirements, missing permission or a necessary change to the requested outcome. Use the native question tool for material user decisions and proceed with independent work while waiting. Implementation alone grants no permission to publish, deploy, erase history or change external systems.

## Account for the entire set

Report each ID once with its outcome, linked files and verification evidence. Distinguish implemented and verified, already satisfied, changed but unverified, and blocked. Identify the specific cause and consequence of any remaining gap. Claim full completion only when every requested outcome has been verified.
