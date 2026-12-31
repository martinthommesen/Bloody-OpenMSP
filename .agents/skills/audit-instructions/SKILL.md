---
name: audit-instructions
description: "On explicit selection, audit agent rules for duplication and enforceability."
---

# Audit instructions

Use this workflow only when the user explicitly selects it. Ordinary instruction writing leaves rule migration out of scope.

Identify the project and requested files. Default to the active repository for an inventory. Respect narrower scopes. Review the effective `AGENTS.md` hierarchy, project skills, scoped instructions and referenced specifications that govern the task. Skip caches, dependencies and unrelated documents. Treat a request for an audit as read-only.

## Classify individual claims

Record the source and scope of each rule, where it is enforced and what would go wrong without it. For multi-file edits, capture file sizes and totals before and after. Size describes the change. Success depends on preserving behavior.

- **Redundant.** Verify that a canonical rule, script or check covers the same cases and is actually applied in this context. Preserve discoverability, trigger conditions and exceptions. Remove proven duplicates only within an editing request.
- **Enforceable.** Prefer a type, API constraint, lint or test with a useful failure message. If implementing a check is authorized, prove it rejects a real violation and accepts valid use. Verify the project runs it on the intended path before removing the rule it replaces.
- **Judgment or policy.** Retain concise rationale, operational knowledge, authorization boundaries and safety requirements while they matter. Keep task-specific guidance close to the task. Use `write-project-instructions` for a requested rewrite of the remaining guidance.

If a check is outside scope or cannot be verified, keep its rule and propose the missing work. Never infer that a rule is dispensable just because it was absent from one run.

## Test disputed guidance

For substantial uncertainty, use a controlled comparison when in scope and supported. Pick representative tasks with objective probes. Define the pruning threshold, critical regressions and scoring rubric before running. Compare the full instructions, domain guidance only and minimal instructions in isolated copies of the same starting revision. Vary only the text being tested. Keep model, tools, task, settings and environment constant.

Use repeated independent trials per condition, for example three. Inspect available run records for which sources were read and any leakage between conditions. Grade anonymized outputs in varied order against the rubric and probes. Report per-condition scores, spread, failures, unread guidance and limits to blinding. When isolation or grading is unavailable, complete the static audit and label the comparison unrun. An inconclusive trial is no basis for deletion.

Apply an agreed pruning rule only within the authorized scope. Preserve unique protections and user-required workflows. Verify the resulting instructions, references, discovery and checks. Report evidence, retained exceptions and remaining proposals in the response.
