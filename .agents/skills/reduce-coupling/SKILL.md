---
name: reduce-coupling
description: "Refactor dependencies so modules can change independently while preserving behavior."
---

# Reduce coupling

Make routine changes easier to localize and regressions easier to detect. Trace which pieces need to change together and which should evolve independently.

## Set the scope and baseline

Honor the requested area or concern. Trace dependencies far enough to understand them. Keep unrelated changes out of the diff. For a whole-codebase request, prioritize the areas where coupling makes changes costly and account for the areas examined. For analysis alone, return the findings and proposed fixes without editing.

Comment and test cleanup are separate opt-ins. When selected, apply the relevant checks from `$audit-code-comments` or `$prune-tests` within this refactor's scope. Consult the sibling skill folder if needed. Honor choices already given. If useful, offer unresolved options together through the Codex question tool while continuing the core refactor. Leave optional cleanup out unless selected.

| Option | Scope |
| --- | --- |
| Comments | Remove comments that merely repeat the implementation. |
| Tests | Remove ineffective checks and rewrite brittle assertions while preserving coverage. |

Identify the project's test, build and type-check commands. Before edits, run the relevant checks and record failures, missing tools and existing user changes. Establish what callers observe, including errors, ordering and side effects. If coverage is thin, capture representative behavior with a focused check. Keep uncertain changes pending when you cannot verify them and continue independent work.

For long tasks, share the initial scope and baseline. Report meaningful changes in direction or verification failures while the user can still weigh in.

## Find coupling and choose fixes

Keep a working [decision log](#decision-log-example) tying file locations and evidence to each proposed fix. Use the current code, tests, dependency graph and available change history. Repeated edits together can suggest coupling. Check why they changed before combining them.

- **Hidden links** include duplicated rules, implicit call order, shared mutable state and one feature scattered across distant folders.
- **Needless links** include dependencies on internals, stable code tied to volatile details and parameters that only one caller understands.
- **Surplus** includes pass-through wrappers, unused extension points and unreachable code. Check public consumers and dynamic use before treating something as dead.

Investigate special cases such as waits, retries, disabled tests and caller-specific branches. Some encode real constraints. Preserve those constraints and prefer a single underlying fix when several symptoms share a cause.

When changing an interface, use `$design-module` to compare caller obligations and failure cases. Compare each proposal with keeping the current design. Show how a typical change becomes more local, what coupling the fix adds and how to verify the result. Preserve observable behavior. Report suspected bugs separately unless fixing them is in scope.

## Refactor and check

Make coherent changes within scope. Run the affected checks after each change, compare with the baseline and correct regressions before building on it. When a tool is unavailable, try an equivalent check and state any limits. A change to the requested outcome needs the user's agreement.

- If **Comments** was selected, retain external constraints and non-obvious reasons. Keep a comment about a proxy dropping WebSockets while that constraint applies.
- If **Tests** was selected, clean up after verifying the refactor against the existing suite. For every deletion, identify equivalent surviving coverage or establish why the check protects no current behavior. Rewrite brittle checks against observable outcomes and keep uncertain ones. Rerun the suite.

Review the final diff and repeat the relevant baseline checks. An independent pass can help when delegation is available and authorized. Otherwise, review the result directly against a representative change and failure case.

Finish when each in-scope finding is accounted for in the log. Link affected files in Codex chat. Identify verified fixes with their checks, retained designs with reasons, and blocked or unverified work with causes. Explain any remaining failures relative to the baseline. Do not expand the refactor to pursue unrelated findings.

## Decision log example

| Observed coupling | Decision and evidence | Outcome |
| --- | --- | --- |
| `ui/LogoutDialog.tsx:30` waits 100 ms. `ui/SettingsDialog.tsx:61` sets a global flag to prevent unwanted focus. | Let `Dialog` restore focus to its opener. Remove the wait and the flag. | Verified. The focus tests cover ordinary close, nested dialogs and return to the message input. |
| `checkout/submit.ts:9` and `refunds/refund.ts:22` both check provider availability. | Keep the two rules separate. Refunds must still work after a provider stops accepting purchases. | Retained. A shared guard would reject valid refunds. |
| `shortcuts/keymap.ts:18` duplicates menu bindings. | The native shortcut test cannot run here. A unit test verifies mappings but cannot exercise OS dispatch. | Blocked. Leave dispatch unchanged and report the missing integration check. |
