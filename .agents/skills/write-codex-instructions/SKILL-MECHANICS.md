# Codex skill mechanics

Follow [the writing guidance](SKILL.md) and the installed skill-creator guidance when available. Check [OpenAI's skill documentation](https://learn.chatgpt.com/docs/build-skills) for current host behavior.

## Packaging and discovery

Give each workflow a concise lowercase hyphenated folder name and a matching `name` in `SKILL.md`. Include a specific `description` in the YAML front matter. State the task, when it fits and any important exclusion. Choose a clear name even when the initial list omits descriptions.

Use the project's existing layout. Codex can discover project skills under `.agents/skills/` including links to canonical skill folders. Avoid duplicate definitions or global installation for a project-only request. Resolve support files relative to the skill and project outputs relative to the intended workspace.

## Invocation and Desktop metadata

Keep the existing invocation policy unless the user requests a change. Automatic invocation is the default. For an explicitly manual skill, set `policy.allow_implicit_invocation` to `false` in `agents/openai.yaml` and keep the front matter description. Use `$skill-name` for explicit invocation.

When configuring Desktop, provide a useful display name, short description and a starter prompt naming the skill. For example, the following is for a hypothetical manually selected workflow.

```yaml
interface:
  display_name: "Release Notes"
  short_description: "Draft release notes from a verified change list"
  default_prompt: "Use $release-notes to draft notes for this release."
policy:
  allow_implicit_invocation: false
```

Preserve unrelated dependencies and UI fields. Name only capabilities that exist. Use native question tools for decisions and the installed inline visualization capability for in-chat exploration. Keep portable artifacts separate from chat-specific controls.

## Split and route

Separate a workflow when it has a distinct user intent, permissions or reusable outcome. Keep tightly coupled steps together. Check invocation policy before opening a candidate, as in [the workflow index](../find-skill/WORKFLOWS.md). A router can recommend a manual workflow from its metadata. Distinguish advice from execution and avoid unsupported slash commands.

Validate front matter and metadata, check relative resources and test both selection and non-selection. A valid schema alone cannot prove a skill will be chosen correctly.
