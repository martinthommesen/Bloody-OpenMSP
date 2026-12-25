# GitLab issue tracker

Record the host and project namespace here. Prefer connected project tools. For missing operations, use an available authenticated `glab` CLI targeting the verified project. Inspect the installed version's help for supported commands. Keep tokens out of notes.

## Issues and dependencies

- Resolve issues (`#42`) and merge requests (`!42`) separately. Check the host and project path. Read the description, discussion, labels, state and related issues. Include the diff and review threads for a merge request.
- For authorized publication, check for matching items before creating new issues. Create prerequisites first. Use supported parent links and native blocking relationships, verifying that the child depends on the intended blocker. Where unavailable, use real identifiers in `Part of #42` and `Blocked by: #12, #18` in the description.
- Use `$prepare-pr` to draft merge request descriptions. For authorized notes, labels or closures, preserve unrelated state and verify each outcome by reading it back. Check for success before retrying a failed request.

## Merge requests as a triage surface

**MRs as a request surface: no.** Set to `yes` only for projects treating external contributions as incoming requests. Paginate open requests, compare authors with project membership and exclude maintainer work. A named request can be examined directly.

## Wayfinding operations

Use one `wayfinder:map` issue. Link each child to the map and mark it `wayfinder:research`, `wayfinder:prototype`, `wayfinder:grilling` or `wayfinder:task`. Check all blockers and assignees. The first open unassigned child with satisfied prerequisites in map order is ready.

When authorized, refresh and verify the assignee before and after claiming a decision. On resolution, record an answer on the child, confirm closure and add a named link and summary to the map. Reconcile concurrent updates before writing.
