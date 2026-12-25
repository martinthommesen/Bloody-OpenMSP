# Blood behavior and state checks

Start at the public interface where the reported failure is observable. An in-memory handler may skip routing, authorization, receipts or rollback. For persistence use a temporary store and reopen it through `run_command`. For HTTP use `http.compile_app` and `http.call_req` with the production layer. Exercise a real listener when the claim concerns socket behavior.

## Derive the expected outcome independently

Take a work item at version 1. Two callers submit edits against version 1. Exactly one can win. Assert version 2, the winning title and no extra history after the rejected edit. Check the public read after reopening. Counting calls to a private helper cannot show which result committed.

Run the proposed case on the base revision. A missing symbol is a compilation failure. To demonstrate a behavioral regression, use an existing public method or a caller that compiles against both versions. Use the same fixtures and assertions when testing the repair.

## Explore state transitions

Define a finite `verify.Model` with meaningful initial state, actions and invariants. For the example include each edit, its replay, a changed payload with the same key and a stale edit. Include a path to each outcome and prove nontrivial reachability. Check the production operation or compare the real implementation against a reference model. A separate idealized model alone cannot prove the implementation.

Run the model from a Blood test and require a complete graph verdict. Record the state bound, explored transitions and exclusions. A generated `std.Tape` test can add larger and malformed inputs. Preserve a counterexample or replay token when it fails.

Keep assertions about contractual outcomes and irreversible effects. Remove redundant setup only after confirming the same regressions are detectable.
