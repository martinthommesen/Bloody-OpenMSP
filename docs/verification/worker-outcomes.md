# Verify worker delivery outcomes and callback roots

[Run the checks](../verification.md) · [Operations worker](../worker.md) · [Service notices](../notice-delivery.md)

This proof covers issue #594: webhook delivery through receiver failures, route retirement and one root-path callback normalization. It changes worker event delivery, delivery cancellation/completion and event-hub registration without adding a production switch or schema change.

## Native checks

- [`tests/worker/outcomes.blood`](../../tests/worker/outcomes.blood) uses an offline receiver and disposable encrypted stores. Only 2xx acknowledges delivery. A 503, malformed response, status 700 or timeout consumes an attempt. A healthy destination in the same cycle still receives its own event. Retries exhaust the active route's budget on the same delivery ID.
- Empty payloads record zero without a send. Timeouts and malformed responses record zero after contact. Missing event credentials exclude a route before claim; destination and credential faults after claim preserve the lease without sending.
- Retiring a route preserves a permitted in-flight success or the actual response on cancellation. Late completions cannot rewrite the result. The cleanup tests check counts, saved revisions and allocation bounds with up to 512 retained terminal deliveries and 512 additional pending deliveries.
- Registration saves an omitted root path as `/`. List, detail, replay and dispatch use the same stored URL. Approval rejects a stored address missing the slash. Explicit non-root paths remain intact and restart or replay creates no additional delivery.
- [`tests/notice_delivery/outcomes.blood`](../../tests/notice_delivery/outcomes.blood) verifies that a revoked in-flight notice records its actual response status, clears lease metadata and cannot be rewritten by a late completion.
- [`tests/tmf/subscriptions.blood`](../../tests/tmf/subscriptions.blood) checks that TMF and RPC hub registration/list/get return the same normalized root callback and preserve an explicit non-root path.
- [`tests/worker/accounting.blood`](../../tests/worker/accounting.blood) and [`tests/worker/event_window.blood`](../../tests/worker/event_window.blood) remain the existing lease, send-window and retirement checks.

## Finite models

[`tests/state/worker_outcomes.blood`](../../tests/state/worker_outcomes.blood) exercises production registration, listing, worker lookup, dispatch and completion. It combines five receiver outcomes, two route states and three callback inputs (omitted root, explicit root and named path). It requires exhaustive `Proved` at **30 states / 300 generated edges**. It checks the stored address, 2xx-only delivery, deferred active failures, cancellation evidence, terminal leases and `unavailable_subscriptions` on the next poll.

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
