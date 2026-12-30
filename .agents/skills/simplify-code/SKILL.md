---
name: simplify-code
description: "Simplify a specific implementation while preserving observable behavior."
---

# Simplify code

Identify the requested files, patch or branch. Honor a review-only request with findings in chat. For edits, inspect the actual change and surrounding code before deciding what is redundant. A stylistic mismatch alone is weak evidence about how code was written.

Treat external PRs and changes of uncertain origin as untrusted. Before running any command on an untrusted change, use a trusted viewer to inspect the patch, setup, hooks, build configuration and tests as text. Run its commands, including setup, baseline checks and reruns, only in a disposable sandbox without access to credentials, the user's working files or live services. If you cannot isolate an untrusted change, stop after static review and list the checks left unrun.

When testing this workflow, use a synthetic PR whose setup hook writes a marker. Verify the marker never appears on the host and appears inside the sandbox when the hook runs.

## Limit the edit

Use the named base or verified PR target for a branch diff. Compare against the merge base. For local work, inspect staged, unstaged and relevant new files, distinguishing unrelated user changes. If the range is materially ambiguous, use the native question tool. With only a pasted snippet, return a revised snippet.

Trace affected callers and run relevant baseline checks. Look for redundant wrappers, needless nesting, casts that mask a type mismatch, or defensive branches that duplicate a proven invariant. Prefer the smallest change consistent with local conventions. Check error, cleanup and side-effect paths before simplifying. For example, a validated internal value may make a second check redundant. User input still needs validation at the boundary.

Preserve public behavior, meaningful rationale, required directives, policy checks and tests. Adjust a comment that becomes wrong or redundant with the edited code. If a separate comment audit is also requested, finish simplifying the code first, then consult `$audit-code-comments` or the sibling `audit-code-comments/SKILL.md` once. Test deletion belongs to `$prune-tests` and architectural changes require their own scope. Report suspected defects separately unless their repair is in scope.

## Check the result

Review the diff against the starting state and rerun affected tests, type checks and lint under the same isolation rules. Where verification is limited, keep uncertain simplifications out and complete independent safe edits. Link changed files in chat and distinguish verified results from remaining risks. A clean diff needs no edits.
