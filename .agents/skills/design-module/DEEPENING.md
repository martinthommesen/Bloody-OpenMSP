# Deepening

Use the [shared vocabulary and deletion test](SKILL.md). Look for a simpler interface that localizes a specific rule. A dependency category suggests how to test the design. It does not by itself justify merging modules.

## Dependency choices

| Dependency | Design and verification |
| --- | --- |
| In-process logic or state | Exercise the public interface directly. Merge only where callers benefit from shared policy. Tax and shipping calculations can be pure yet change independently. |
| Locally substitutable I/O | Use a local stand-in when it preserves the behavior under test. Check transactions and error behavior against the real system where the substitute differs. |
| Remote system owned by the team | Consider a port at the seam with a transport adapter and an in-memory adapter. Check the shared contract, including timeouts and retries. |
| External service | Keep provider-specific details behind a narrow adapter when useful. Verify success, failure and retry behavior with representative fixtures or a controlled substitute. |

Explain why each seam is needed. Keep private test seams internal. Avoid exposing mock-specific knobs to production callers.

## When implementation is requested

Identify the requested scope and establish a baseline with the affected tests and relevant build or type checks. Make a coherent change, then verify the same representative caller and failure path through the revised interface. Preserve observable outcomes and intentional side effects. Inspect the diff and rerun applicable checks. Fix regressions and report the results.

If a check cannot run, try another way to exercise the same behavior. Explain any difference in what the substitute can establish. Continue independent work. Distinguish verified changes from unresolved outcomes and name the missing evidence. Ask before substituting a different result for the one the user requested.

Before retiring any test, identify the regression it could catch. Show which surviving check exercises the same conditions and detects the same failure, establish that the requirement is obsolete, or show that the test exercises no application behavior. A passing replacement suite alone cannot prove equivalence. Check rewrites against a counterexample or isolated fault. Keep unique and uncertain cases. Leave unrelated test cleanup out of the change.
