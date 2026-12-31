# Project skill mechanics

Keep one source for each workflow: `.agents/skills/<name>/SKILL.md`. Use a lowercase, hyphenated directory name and matching YAML `name`. Give the `description` a specific outcome, trigger and any important exclusion. For example:

```yaml
---
name: release-notes
description: "Draft release notes from a verified change list."
---
```

## Routing

Add the name to [project guidance](../../../AGENTS.md#agent-skills) and link the file from the [workflow index](../find-skill/WORKFLOWS.md). Keep the existing selection policy unless the user changes it. For an explicit-only workflow, start its description with “On explicit selection,” and mark it manual in both places. A recommendation alone leaves it unopened.

Use plain names in examples: “Use the release-notes workflow to draft notes for this release.” Resolve references relative to the skill file and project commands relative to the documented working directory. Avoid dependencies on special invocation syntax, global installations or interface metadata.

## Capabilities and checks

Describe the operation and its evidence. Give a text alternative for optional controls. If the result requires a missing capability, identify the blocked step and continue independent work. Never infer approval from an unavailable interaction.

Check the directory name, front matter, index entries and relative links. Try routing a matching request and a nearby request with only the repository files available. Check that explicit-only workflows stay closed without selection. Report separately which tools actually discovered or ran the skill.
