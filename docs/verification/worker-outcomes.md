# Verify worker delivery outcomes and callback roots

[Run the checks](../verification.md) · [Operations worker](../worker.md) · [Service notices](../notice-delivery.md)

This proof covers issue #594: webhook delivery through receiver failures, route retirement and one root-path callback normalization. It changes worker event delivery, delivery cancellation/completion and event-hub registration without adding a production switch or schema change.

## Native checks

- [`tests/worker/outcomes.blood`](../../tests/worker/outcomes.blood) uses an offline synthetic `WorkerChannel` and disposable encrypted stores with isolated temporary paths. It covers successful 2xx delivery, retryable 503, malformed status zero, out-of-range status 700 and timeout outcomes; only 2xx acknowledges delivery; retries use the active route's budget and dead-letter the same delivery ID; a healthy destination in the same worker run progresses with its own counters and persisted attempt history; empty-payload validation records status zero without calling the receiver, while timeout and malformed/out-of-range replies record zero after the receiver was contacted; missing event credentials are excluded before claim without blocking a healthy destination, and post-claim destination refusal or credential faults fail closed with preserved lease and no downstream contact; retiring a route with queued and in-flight work preserves permitted success, records actual failure evidence, clears terminal lease metadata and rejects late completion; tick cancellation of an active Team page counts once, its expired lease cleanup counts zero and writes once, and a repeat tick writes nothing; claim cleanup on an active Hub route counts zero and writes once; completion of a cancelled in-flight attempt records evidence once and blocks repeat cleanup; cleanup selection over zero and 512 retained terminal deliveries plus 512 additional active pending deliveries stays within a fixed allocation and buffer-copy budget with no cancellation, skips malformed unrelated delivery rows, preserves active pending deliveries and their subscription, and an expired cancelled lease cleanup amid that history clears only the lease without recounting; and root callback normalization agrees across registration, listing, detail, saved replay, worker lookup, claim, dispatch, restart and replay for new and legacy bare-host rows without rewriting sealed rows or adding a delivery while explicit non-root paths remain intact.
- [`tests/notice_delivery/outcomes.blood`](../../tests/notice_delivery/outcomes.blood) verifies that a revoked in-flight notice records its actual response status, clears lease metadata and cannot be rewritten by a late completion.
- [`tests/tmf/subscriptions.blood`](../../tests/tmf/subscriptions.blood) checks that TMF and RPC hub registration/list/get return the same normalized root callback and preserve an explicit non-root path.
- [`tests/worker/accounting.blood`](../../tests/worker/accounting.blood) and [`tests/worker/event_window.blood`](../../tests/worker/event_window.blood) remain the existing lease, send-window and retirement checks.

## Finite models

[`tests/state/worker_outcomes.blood`](../../tests/state/worker_outcomes.blood) binds the production registration/listing, worker profile URL lookup, `dispatch_event`, `run_cycle` and `complete_delivery` behavior across `OutcomeResponse` (Success, Retryable, Malformed, OutOfRange, Timeout) × `OutcomeRoute` (Active, Retired) × `OutcomeCallback` (Root, Named, LegacyRoot). The model requires a nonempty exhaustive `Proved` result at **30 states / 300 generated edges** and asserts those hard bounds. It checks only 2xx delivered, active failures deferred, retired failures cancelled with evidence, terminal lease cleanup, retired second-poll `unavailable_subscriptions` accounting and canonical root/named/legacy-root callback matching without rewriting sealed subscription rows.

A second finite model in the same file covers `CancelledLeaseRoute` (Team, Hub) × `CancelledLeaseOperation` (Tick, Claim, Complete) × `CancelledLeaseTiming` (Before, At, After) = **18 states / 144 generated edges**, asserting those hard bounds and a nonempty exhaustive `Proved` result. It sets up an in-flight page delivery on each route, cancels it through a real Tick at the page deadline and asserts `cancelled_deliveries == 1` for that terminal transition, then uses production `retire_undeliverable`/`retire_if_due`, `run_deadlines` Tick, `ClaimDelivery` and `CompleteDelivery` behavior to check no recount on lease-only cleanup, one cleanup journal write at expiry, no repeat write, completion evidence, late-completion denial and stable delivery identity.

Exclusions: the models use synthetic offline receivers and simulated stores, not the real TLS transport or HTTP parser; they do not cover concurrent workers, process crashes, commit uncertainty, arbitrary retry counts beyond the first failed attempt, real clocks, or notice-route policy internals. Native tests above cover multi-attempt dead-lettering and restart/replay, while the notice tests cover notice-specific cancellation. Cleanup still performs two borrowed passes over every tenant row key under the v25 whole-partition layout; the retained-history control bounds materialization and buffer copies, not the key-iteration cost.

## Selectors

```sh
BLOOD_NO_VERDICT_CACHE=1 blood test tests/worker/outcomes.blood tests/notice_delivery/outcomes.blood tests/tmf/subscriptions.blood --engine native
BLOOD_NO_VERDICT_CACHE=1 blood test tests/state/worker_outcomes.blood --engine native
BLOOD_NO_VERDICT_CACHE=1 blood test tests/state --engine native
blood check
blood lint
blood test
```

No test contacts a live receiver, uses a real credential value or requires PostgreSQL. Run the repository [full checks](../development.md#build-and-test) from the package root for the complete gate.
