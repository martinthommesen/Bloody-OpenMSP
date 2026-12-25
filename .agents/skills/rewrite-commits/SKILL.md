---
name: rewrite-commits
description: "Plan commit organization or perform an explicitly authorized history rewrite."
---

# Rewrite commits

Establish whether the user wants a proposal, a local rewrite or publication. For a PR body, reviewer walkthrough or proposed PR split, use `$prepare-pr`. A plan alone ends in chat.

## Establish the starting point

Inspect the requested range, base, branch, local head, commit sequence, worktree and uncommitted changes. A local rewrite can cover unpublished commits. For a published revision, verify the repository, target, branch ownership and exact remote head. Keep additional local commits intact. Resolve a mismatch before touching that history.

Group changes by dependency and purpose. Separate mechanical edits from behavior where useful. Explain the proposed order, why each intermediate commit is viable and which commit IDs or review anchors will change. Rewrite only on explicit request or acceptance of the plan.

## Preserve the result

Record a recoverable starting revision and explain how to restore it. Protect unrelated work. Use an isolated branch or worktree when needed. Keep hooks and repository protections in place.

After rewriting, inspect the new sequence and check relevant intermediate states. Compare the final tree with the original head tree and verify the complete base-to-head diff. Run the applicable checks. If the contents changed, the target moved independently or equivalence is uncertain, preserve the original, stop publication and report the discrepancy.

## Deliver the verified history

A local rewrite grants no permission to publish. Immediately before an authorized remote replacement, recheck ownership and the exact remote head. Use a lease tied to the verified starting revision. Stop on a mismatch and never overwrite intervening work. Verify the resulting remote head and PR state.

Report the old and new revisions, verification evidence, recovery point and any unpublished work. For a requested description or walkthrough, pass the verified revision to `$prepare-pr` once. If this workflow updates or continues a PR, use the available Codex PR attachment tool once with its canonical URL across the combined request.
