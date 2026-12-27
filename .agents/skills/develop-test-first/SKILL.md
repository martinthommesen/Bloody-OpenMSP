---
name: develop-test-first
description: "Drive a behavior change or regression through native Blood tests and state checks."
---

# Develop test-first

Blood is mandatory. Pair a native behavior test with a finite state check tied to production. Run the full package gates in AGENTS.md after the targeted test. Record failures and replay inputs. Link the model from the [verification guide](../../../docs/verification.md#adding-a-state-check) with its invariant, bounds and limits.

Identify the requested behavior and the interface where its success or failure is observable. When supporting an implementation or repair, follow its scope and reuse the verified baseline. Review existing test conventions, the project glossary and relevant ADRs. Honor agreed test points. Choose the most representative existing interface when the choice is clear. Use the Codex question tool only for a material unresolved decision. Consult `$design-module` when interface design itself is at issue.

Run relevant baseline checks. Distinguish existing failures from those introduced by the change. For test-only work, keep implementation changes out of scope and report observed failures.

## Cover behavior that already works

A regression test for an existing fix or a characterization test may pass immediately. Confirm that it reaches the relevant path and would detect the specific fault. Where practical, run it against a known-bad revision, a controlled fault in an isolated copy or a counterexample. Keep a useful green test and state how sensitivity was checked. If you cannot show the failure, report that limit. Skip implementation and refactoring for a test-only request.

## Change behavior in small vertical slices

1. **Red.** Pick a user-visible example or a regression. Derive the expected value independently from a contract, worked example or known outcome. Run the focused test and check that it fails for the intended reason. If it already passes, investigate coverage and missing conditions before changing the code.
2. **Green.** For implementation work, make the smallest coherent change that satisfies the example. Rerun it and the relevant existing tests. Avoid changing the expected behavior to fit a result.
3. **Refactor.** While green, improve the affected design if needed within scope. Rerun the checks. Use the result to choose the next behavior.

See [test examples](tests.md) for durable assertions and [mocking](mocking.md) for external dependencies. Protect important edge cases and error behavior. Prefer a small test that exercises the real interaction over a mock that simply returns the expected answer.

Finish by checking the actual diff against the acceptance criteria. Run applicable integration and build checks. If the runner is blocked, try a meaningful alternative, continue independent work and identify missing evidence. Report which failures were observed, what now passes and what remains unverified. Do not claim a red-to-green cycle you could not run.
