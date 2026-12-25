---
name: implement-change
description: "Implement one scoped feature, fix or ticket in Blood with native verification."
---

# Implement a change

Start from the public method or user action and follow the call into the owning domain. Make invalid states unrepresentable where possible. Apply the mandatory Blood verification section of the repository AGENTS.md to every change. Keep changes to effects, grants and the lockfile visible in the same review.

Resolve the target from the user's request. When called by `$implement-spec`, handle only the assigned slice and return the evidence. Leave ticket selection and integration with the parent workflow. For a ticket, read the full body, relevant discussion and parent spec via the configured tracker or local files. Identify the title and acceptance criteria. Check prerequisite work, current code and repository instructions. Use the native question tool only if consequential ambiguity remains after inspection.

Record existing user edits and the starting diff. Run the relevant checks before editing. Work in small, testable changes. Use `$develop-test-first` for behavior that can be exercised test-first. Verify a failing example for a missing behavior, implement it and rerun affected tests and type checks. If the criterion is already met, verify it directly and avoid needless code changes. Respect agreed interfaces and keep unrelated refactoring out of scope.

Review the scoped change against both requirements and documented standards using `$review-code` when available. Include new files. Within a spec run, report any risks to the coordinator and reserve the integrated review, full suite and delivery for the combined change. Investigate findings before fixing them. For a standalone change, run the relevant full suite and build checks. If a check is blocked, try a targeted equivalent and state what remains unverified. Continue independent work.

In Codex chat, link affected files, tie each criterion to evidence and distinguish baseline failures from regressions. Commit, publish, change ticket status or open a PR only when requested. For an authorized commit, stage only the relevant changes and verify the resulting diff and commit.
