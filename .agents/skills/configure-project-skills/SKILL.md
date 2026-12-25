---
name: configure-project-skills
description: "Configure skill routing, tracker conventions, triage labels and domain pointers."
---

# Configure project skills

Make the engineering workflows usable with the project's own tracker and vocabulary. This setup is optional. It configures the target project and does not install skills or change global preferences.

## Inspect and decide

Read the applicable `AGENTS.md`, its linked guidance, `docs/agents/` and any legacy configuration. Inspect remote host and project identity without displaying tokens. Check for local `.scratch/` tickets, context glossaries, ADRs, label mappings and prior setup. Reuse settled choices.

- **Tracker.** Prefer the project's established tracker and connected tools. A Git remote is evidence for a proposal, not proof of the publishing destination. For a fork verify the exact namespace. Check access with a read-only query. Record unresolved access without inventing a successful connection.
- **Labels.** When triage is in use, compare existing labels with [the role mapping](triage-labels.md). Reuse exact strings. Include external PRs or MRs in intake only if configured.
- **Domain.** Follow [the domain guidance](domain.md) and existing paths. Map multiple contexts where present. Verify whether legacy context files really contain terminology before proposing a migration.

Use Codex's native question tool for unresolved material choices. Show the suggested destination, changes and trade-offs. If the request is for a plan, leave the files unchanged. Respect explicit selections and existing authorization. Remote label creation, changing Git remotes, initializing repositories, migrating files and publishing issues are separate operations requiring authorization.

## Configure

Use the matching seed for [GitHub](issue-tracker-github.md), [GitLab](issue-tracker-gitlab.md) or [local Markdown](issue-tracker-local.md). For a different tracker such as Linear or Jira, record the verified project identifier, access method, read and write actions, parent and blocking relationships, status mapping and any feature gaps. Preserve local overrides.

Write only the requested guidance in `docs/agents/issue-tracker.md`, `docs/agents/domain.md` and, where applicable, `docs/agents/triage-labels.md`. Tailor examples to this project. Use a concise `## Agent skills` section in the project's `AGENTS.md` or its established shared source. Update only managed entries in place. Create project guidance only when needed for the requested setup. Link each existing document once with a short explanation of when to consult it. Keep unrelated instructions intact.

## Verify

Read the diff, follow every pointer and confirm the selected project, tracker conventions and labels agree across files. Check that repeating setup would neither duplicate the section nor overwrite customizations. Verify authorized remote mutations independently. If access is blocked, finish the local configuration that can be established, document remaining gaps and avoid silently changing trackers. Link the changed files in chat.
