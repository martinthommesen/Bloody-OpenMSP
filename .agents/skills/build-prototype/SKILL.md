---
name: build-prototype
description: "Build a disposable Blood experiment to test one design question."
---

# Build a prototype

Use a disposable Blood package or worktree and the native verification gates. Keep the experiment separate from live tenant data and production paths.

Identify the decision, the audience and what would change the answer. Inspect the relevant project conventions and examples. Use a native question only if competing interpretations would lead to materially different experiments.

- For business rules, state transitions or data shape, read [Logic](LOGIC.md).
- For layout, information hierarchy or interaction, read [UI](UI.md).
- For a mixed question, isolate the uncertain behavior and hold other variables constant.

## Choose where the experiment runs

For an in-conversation preview, use the installed `$visualize` skill and its current inline output contract. Keep the experiment in Codex chat. Use synthetic in-memory data and native controls. Keep interactions local. Avoid network dependencies, external browser launches and project changes for a chat preview.

For a requested standalone deliverable, create it in the requested format and link it. For an explicitly requested project prototype, use the existing toolchain and a clearly isolated development-only location. Keep real mutations disabled. If persistence is the point of the experiment, use a dedicated test store.

If the requested surface is unavailable, finish the independent analysis, explain the limitation and use the question tool to agree on any different deliverable. For a flexible request, use the smallest available representation that answers the question.

## Evaluate

Run through the main interaction, a difficult case and a reset or recovery. Check controls, layout, data and any material accessibility constraints. Explain the result, assumptions and limits in the response as the surface permits. Separate observed behavior from user preference. If rendering could not be checked, say so.

Preserve a requested prototype and capture its decision in the agreed destination. Do not promote it into production, create branches, commit, publish or edit the issue solely because a variant was selected.
