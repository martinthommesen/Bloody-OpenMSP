# GitHub issue tracker

Record the target owner and repository here. Prefer the connected GitHub tools. For unsupported operations, use an available authenticated `gh` CLI with an explicit `--repo OWNER/REPO` where supported. Check local help for version-dependent operations. Verify the target, particularly for forks. Do not infer it from the source of the installed skills.

## Issues and dependencies

- Resolve the project and item type before acting. An issue and PR share a number space. Read the body, labels, comments, state and relevant links. For a PR, include the diff and reviews. Use `$prepare-pr` for a requested description or reviewer walkthrough.
- For authorized creation, check for an existing issue first. Create prerequisites before dependants. Use native sub-issues and blocking relationships where supported. When an API requires a database ID, resolve it from the actual issue. Verify relationship direction by reading the result.
- Where relationships are unavailable, use `Part of #42` and `Blocked by: #12, #18` in the child body with actual numbers. Check blocker outcomes, including issues closed without implementation.
- Preserve unrelated labels. For authorized comments or status changes, check current state first. Verify the comment separately from closure. Reconcile ambiguous results before retrying. Return issue or PR links.

## Pull requests as a triage surface

**PRs as a request surface: no.** Set to `yes` only for projects that triage external PRs as requests. For discovery, paginate open PRs and check author association against project membership. Exclude maintainer work. Inspect named PRs independently of the discovery filter.

## Wayfinding operations

Use a `wayfinder:map` issue and children labeled `wayfinder:research`, `wayfinder:prototype`, `wayfinder:grilling` or `wayfinder:task`. Keep the map's destination, notes, decisions, unspecified questions and exclusions. Use native links or a linked task list and child references. The first open unassigned child with satisfied dependencies in map order is ready.

When tracker updates are authorized, verify the current assignee before claiming for the intended participant. Recheck after assignment. On resolution, record the answer on the child, verify closure and add a linked summary to the latest map body. Preserve concurrent changes.
