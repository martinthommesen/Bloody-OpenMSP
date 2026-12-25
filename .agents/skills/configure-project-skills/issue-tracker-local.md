# Local Markdown tracker

Use one directory per feature, normally `.scratch/<feature-slug>/`. Resolve the feature before interpreting a bare ticket number. Keep identifiers stable when files change and use relative links between related files.

- **Specification** — `spec.md` in the feature folder.
- **Implementation tickets** — one file per ticket at `issues/<NN>-<slug>.md`. Allocate unused numbers starting at `01`. Link the parent when one exists. Record `Status:`, `Blocked by:`, deliverable and acceptance checks. Use `Type: implementation` and the configured state names for new build tickets.
- **Updates** — append entries under `## Comments`. Preserve history. Verify completion with the linked change or checks, even when a file is marked closed.

Only write requested changes. Inspect existing files before assigning numbers and recheck destinations before writing. Follow the project's existing completion convention. Where none exists, use `Status: resolved` and record the verification evidence.

## Wayfinding operations

Keep decision tickets out of ordinary intake and implementation queues even in a shared folder. Use the map parent and type to distinguish them, and link each child back to the map. The map is `.scratch/<effort>/map.md`. Store one decision per file under its `issues/` directory. Use `Type: research`, `prototype`, `grilling` or `task`. Record `Status: open`, `claimed` or `resolved`, and `Blocked by:` followed by prerequisite numbers or `None`.

Choose the first open, unclaimed ticket by number whose prerequisites have verified answers. When updates are authorized, check current state, record the owner and claim, then reread before work. On resolution append an `## Answer` with supporting links, mark resolved and add a linked summary under `## Decisions so far` in the map. Record exclusions separately. Verify the map and child agree.
