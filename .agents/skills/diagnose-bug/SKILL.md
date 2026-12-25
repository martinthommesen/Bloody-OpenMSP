---
name: diagnose-bug
description: "Reproduce a failure, isolate its cause and verify the repair when requested."
---

# Diagnose a bug

Use the pinned Blood package sources and the smallest public reproducer. Distinguish toolchain refusal, type or ownership failure, model counterexample, runtime failure and unmet user-visible behavior. Check all routes compile when startup fails.

Identify the expected outcome, actual symptom, relevant version and request scope. For a measurement or verdict alone, use `$verify-claim`. For a diagnosis that follows a measurement, reuse a suitable reproduction and baseline. Keep diagnosis read-only with respect to project code unless a fix or instrumentation is requested. Inspect relevant project guidance, code, recent changes, glossary and ADRs.

**Plan only.** When asked for a diagnostic plan alone, propose plausible causes, the discriminating checks, expected observations and limits. Keep probes, instrumentation, test execution and changes for an execution request. Label predictions as untested.

Keep credentials in their approved store. Redact sensitive values from logs, requests, screenshots and reports. Use minimal sanitized fixtures. Avoid production probes, replaying side effects or load testing shared systems without explicit authorization.

## Build the shortest reliable reproduction

Find a signal that would actually catch the reported failure. Useful starting points include a focused test, a local CLI fixture, a development request, a Codex in-app interaction, or an isolated replay of a sanitized trace. For version regressions, compare the same input in known good and bad states without disturbing local changes. Bisect in an isolated checkout when appropriate.

Record a redacted invocation or steps, expected and observed results and the environment. Narrow one factor at a time while retaining the specific failure. Pin time, input, seed and external services where possible.

- **Intermittent behavior.** Compare failure counts and attempts under matched conditions. Bound repetitions by cost and confidence. A single clean run is weak evidence.
- **Performance.** Measure a representative baseline with consistent warm-up and inputs. Use timings, profiles or query plans to locate cost. Compare repeated measurements and spread.
- **Human-only steps.** Use the native question tool for non-sensitive observations where a user action is necessary. For a user-requested terminal loop run [the Blood observation tool](scripts/observe.blood) with `blood run -- observe` from `.agents/skills`. Interpret exit 2 as missing or malformed input. Keep sign-in and secrets out of captured output.

When reproduction is blocked, continue independent inspection. Explain the limits and request only the missing evidence through the question tool. Distinguish inferred causes from demonstrated ones. Do not present a speculative change as verified.

## Test explanations

Rank plausible hypotheses by evidence. For each material alternative, define the prediction and the cheapest check that distinguishes it. Use a debugger, focused observations or temporary scoped instrumentation when authorized. Tag diagnostic changes for cleanup. Revise the ranking as evidence changes. For a long investigation, share the key result or change of direction while it is actionable.

## Verify the outcome

For diagnosis, report the strongest supported cause, evidence, uncertainty and next discriminating check. For a requested fix, use `$develop-test-first` when the reproduction can become a regression test. Reuse the observed failure and baseline. Otherwise capture the failure at a representative interface before editing where possible. Apply the smallest behavior-preserving correction outside the faulty case. Run the regression test and original scenario, then relevant neighboring checks. If the interface cannot reproduce the failure, explain the gap and use the best available check.

Inspect the final diff. Remove only your own temporary instrumentation and keep any requested diagnostics. Link changed files and report the observed before and after, including unresolved failures and untested environments.
