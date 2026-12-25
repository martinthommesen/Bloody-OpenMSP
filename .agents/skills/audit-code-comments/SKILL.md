---
name: audit-code-comments
description: "Audit source comments and suppressions for accuracy, ownership and purpose."
---

# Audit code comments

Honor the requested mode. An audit produces findings. A cleanup can edit the scoped comments. A request to remove comments alone does not authorize application changes or removal of required notices, safety checks or tool directives.

## Establish scope and evidence

Use the named files or diff. Otherwise inspect the current branch against its verified base, plus relevant staged, unstaged and new files. Distinguish unrelated changes. With an unclear base, use the verifiable scope and identify the gap. Read the adjacent code, callers, tests, history and applicable conventions. Check scoped lint and type suppressions as well as ordinary comments.

For a fresh perspective use a separate review pass, or an independent read-only reviewer when available and authorized. Check each finding against the actual code. Discard edits outside scope and resolve disagreement with evidence.

## Decide what can go

- Remove a restatement or stale explanation once verified. Preserve useful reasons, external requirements, public API documentation, required notices, generated markers and machine-consumed directives.
- Trace warnings like “do not remove” to a concrete failure or constraint. Protect the warning while its purpose remains uncertain. If a rule could be made reliable with a type, test, lint or runtime check, show the smallest option and what it would catch.
- Treat a suppression as potentially behavior-changing. Inspect the original diagnostic in isolation. A scoped authorization to fix the cause permits the smallest verified correction. For an interface decision consult `$design-module`. Leave other code changes as proposals.
- Use the native question tool for approval of proposed enforcement or code edits that need a user decision. Reuse existing authorization. Keep the comment until the replacement fails on a controlled violation and passes on valid behavior, and preserve any unique rationale.

## Verify

Compare the scoped diff with the original. Run affected lint, type, tests and documentation checks where relevant. Revisit unexpected changes and restore only your own mistaken edits. Summarize removals, retained constraints, verified fixes and open risks with source links. If `$simplify-code` has already simplified the code, inspect the remaining comments on that revision and keep this pass focused on them.
