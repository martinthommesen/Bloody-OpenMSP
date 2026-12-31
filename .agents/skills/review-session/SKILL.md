---
name: review-session
description: "Review a development session for process and tooling improvements."
---

# Review a session

Use the current thread unless the user identifies another session. Review the available conversation, changed files, test results and relevant project guidance. For another session use the specific material the user supplied or authorized. Avoid broad searches of private history. If the source is unavailable, distinguish what can be assessed from what remains unknown.

Trace concrete incidents to their causes. Check what already exists before recommending changes. For a skill-specific lesson, identify the incident and recommend `refine-skills` if useful. Open that manual workflow and pass it the evidence only on explicit selection.

- **Navigation.** Where did hidden dependencies or missing pointers waste effort? Check existing guidance and consider `write-project-instructions` for a targeted correction.
- **Automated checks.** Inspect project lint, type, test and CI configuration. Distinguish a missing check from a useful one that was skipped, misconfigured or too costly to run. Prefer a deterministic check for a recurring mechanical mistake.
- **Judgment.** Consider which contextual trade-offs belong in review guidance. Check for redundant or contradictory instructions. Preserve useful constraints.
- **Tools and evidence.** Look for repeated expensive calls, missing diagnostics and inaccessible facts. Prefer a narrow read-only observation to expanded privileges. Do not infer that every repository requires a hook.

Prioritize a few changes by impact and confidence. Link each to a specific incident, explain the alternative and describe how the next run could verify improvement. Include what worked when it should be preserved. Avoid exposing credentials or unrelated history. Return recommendations in the response. Edit files or settings only when requested, then verify the resulting behavior and scope.
