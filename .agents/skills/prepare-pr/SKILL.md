---
name: prepare-pr
description: "Prepare a semantic PR description, reviewer walkthrough or split using the project template."
---

# Prepare an OpenMSP PR

Check the actual target repository, `main` revision, branch, merge base and published head. Review the entire comparison including new files, linked requirements and initial review if one exists. Preserve concurrent edits. Use `$review-code` for findings and `$rewrite-commits` only for commit planning or an authorized history change.

## Write for the reviewer

Use the [repository template](../../../.github/pull_request_template.md) for GitHub, CLI and API submissions. It follows the [PR skill](https://github.com/mattpocock/skills/blob/main/skills/engineering/pr/SKILL.md). Start with a semantic title such as `fix(sync): remove records after access is revoked`. Use the [project vocabulary](../../../GLOSSARY.md).

Keep the section order and bold field names. Replace the comments with one short call tree, component tree or diff sketch, comparable observations on the base and proposed revisions, and the consequences of merging. State whether the change is one-way or two-way, how to recover and who could be affected. Name the blast radius in one word.

Prefer accessible screenshots for visual changes. For logic, include a specific Blood test, state invariant and actual result. Identify what the model excludes. Distinguish observed behavior from planned checks. Omit credentials, private notes, machine-local links and mentions that trigger another review.

For a walkthrough, group the diff by behavior and point to the public entry, decision and regression test. For a proposed split, explain how each intermediate state works. Neither operation changes history.

## Deliver within scope

Before authorized publication verify the head, latest base and effective diff again. Update the evidence when any changes affect it. Reconcile uncertain writes before retrying. Read back the resulting PR and attach its canonical URL once when a Codex task attachment tool is available.

For authorized merges, wait for both initial reviews, address findings and verify the corrections. Resolve covered threads and merge the verified head into `main` when ready. Do not request a repeat Codex review. Confirm the merged revision. Report any issue left unresolved.
