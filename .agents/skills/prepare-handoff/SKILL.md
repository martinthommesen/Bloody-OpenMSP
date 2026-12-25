---
name: prepare-handoff
description: "Prepare a self-contained, verified handoff to another contributor."
---

# Prepare a handoff

Include the base and head revision, worktree and PR state, passing Blood checks, model bounds, any failing reproduction and the next unresolved requirement. Keep secrets out of the brief.

Identify the next reader, intended task and what they can access. Open `$recap-recent-work` only on explicit selection. Reuse any supplied results. A handoff alone does not start a history search. Carry over only evidence relevant to the recipient. Use this thread and the relevant current files. Distinguish the user's requests and decisions from suggestions, hypotheses and unverified claims. Preserve the latest constraints and corrections.

Start with the date, time and timezone when known. State what must be refreshed before acting. Include only the sections the reader needs.

- **Goal and scope.** The intended outcome, exclusions and remaining decisions.
- **State.** Completed changes, current branch or revision when applicable, existing user work, blockers and work in progress.
- **Evidence.** Link specs, decisions, issues, changed files and actual checks. Record relevant commands, failures and what has yet to run.
- **Next action.** A concrete starting point, expected result and any necessary permissions. Name an available skill if useful, for example `$review-code` for a final diff check.

Prefer a copyable brief in Codex chat for thread-to-thread use. For a requested handoff document, honor the destination or use a unique Markdown file in the OS temporary directory outside the project. Explain when that path is local and temporary. Use portable project-relative references for other machines and accessible links for colleagues.

Check that the brief stands alone, references resolve and no secrets, unrelated personal details or private deliberations are exposed. Report the path for a saved file. Do not transmit it to a recipient unless explicitly asked.
