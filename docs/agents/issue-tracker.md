# GitHub issue tracker

Use [martinthommesen/Bloody-OpenMSP](https://github.com/martinthommesen/Bloody-OpenMSP/issues) for this rewrite. Target `main`. The original [OpenMSP](https://github.com/martinthommesen/openmsp) and [Blood](https://github.com/anomalyco/blood) repositories are reference sources.

Prefer connected GitHub tools. For unsupported operations use the authenticated GitHub CLI with an explicit repository, for example `gh issue view 42 --repo martinthommesen/Bloody-OpenMSP --comments`. Substitute the actual issue number. Verify owner, repository, item type and revision. Issues and pull requests share a number space.

## Intake and dependencies

**PRs as a request surface: no.** Discover work in issues. Inspect a named PR directly regardless of author. Read the body, discussion, [triage labels](triage-labels.md), state, links and blocker outcomes. Exclude planning questions and already scoped implementation tickets from ordinary intake.

Keep planning local unless publishing has been requested. Before authorized creation, search for duplicates and establish prerequisites. Create prerequisites before dependants. Use native sub-issues for membership and blocking relationships for ordering. Resolve actual issue IDs and verify the direction. Where links are unavailable, use Markdown references to the real parent and blockers. A closed issue can be unimplemented.

For authorized updates, refresh the current body and assignments, preserve unrelated content and read the result back. Check for an existing write before retrying after a timeout. Verify comments and status changes separately.

## Decision maps

Use a parent labeled `wayfinder:map`. Each child answers one question with `wayfinder:research`, `wayfinder:prototype`, `wayfinder:grilling` or `wayfinder:task`. Link children from the parent in dependency order and link back to the parent. Record answers and remaining unknowns. Choose the earliest unassigned open child with satisfied dependencies. Keep implementation tickets separate.

## Pull requests

Follow [the repository workflow](../../AGENTS.md#change-and-verify) and [PR skill](../../.agents/skills/prepare-pr/SKILL.md). Use a semantic worktree, branch, commit and PR. Check the actual base-to-head diff. Address initial review findings, verify corrections, resolve covered threads and merge the reviewed change when authorized and ready. Never request another automated review after fixes.
