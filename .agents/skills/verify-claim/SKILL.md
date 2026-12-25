---
name: verify-claim
description: "Measure behavior, performance or reliability against a concrete claim."
---

# Verify a claim

For state claims distinguish an exhaustive proof of a finite model, sampled scenarios and a run against a real adapter. Record the Blood revision and relevant action or input bounds.

Identify the requested measurement, input and environment. When testing a claim, state the expected result and what would disprove it. Preserve the user's criterion. If a vague term like “faster” needs a consequential choice of workload or target, check the available acceptance criteria, then use the native question tool if needed. Avoid inventing a passing threshold.

## Measure the right thing

- For a comparison, capture the old behavior and the proposed behavior under matching conditions. Verify the two revisions or states. Reuse the input, command, environment and warm-up. For timing or flaky results, repeat and show variation. Isolate checkouts or use temporary copies without disturbing user changes.
- For an absolute claim, exercise the stated condition against its explicit expected result. Use a control or counterexample where useful. A current result alone cannot establish that a change caused an improvement.
- Pick the smallest check that observes the claim directly. A passing unit test cannot settle a rendering claim. Use the available app or browser inspection tools for UI, terminal output for CLI behavior or matched responses for an API. Use authorized test data and avoid live side effects. Keep the project unchanged.

Check that the intended path actually ran. Investigate mismatches, control for confounds and try equivalent measurements if blocked. Do not substitute a weaker claim. For a separate request to explain or repair a failure, pass the reproduction to `$diagnose-bug` and retain the original measurement for the recheck.

## Report in chat

Report observed values with units, a repeatable command or path and the key limitation. For a failure rate, include the failure count and total attempts. For a comparison, include the baseline and delta. Give an expectation and verdict only when testing a claim.

- **VERIFIED** means valid observations meet the claim.
- **NOT VERIFIED** means valid observations contradict it or miss the threshold.
- **INCONCLUSIVE** means evidence is missing, too noisy or incomparable, including a missing baseline for a comparison.

Use a compact table or inline visual when it helps. Redact sensitive data. Keep sensitive evidence out of saved artifacts unless the user approves an appropriate destination. Link requested non-sensitive artifacts and identify anything that could not be measured.
