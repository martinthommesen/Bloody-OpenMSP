# Listener exercise and allocation evidence

Exercise the #586 strict input boundary through real loopback listeners and collect server-side allocation evidence without changing the production listener or input code.

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

## Seams

- **Loopback.** [tests/listener_evidence.blood](../../tests/listener_evidence.blood) owns a real `std.sys.Net.listen` descriptor bound to `127.0.0.1:0`, reads its ephemeral port from `std.sys.Net.local_port` (no bind/rebind race), and serves the production `Web` app through `http.serve_on` with the same `http.ServeOptions { tick_ms: .Some(100u64) }` and scope-cancellation tick used by [gateway/listeners.blood](../../gateway/listeners.blood). The listener descriptor is closed on every exit. The bounded `on_tick` stops after the client sets a done atomic or the task scope is cancelled; client socket deadlines use `LISTENER_CLIENT_TIMEOUT_MS = 5000` milliseconds (passed to `http.read_deadline` and converted to nanoseconds for `poll_timespec`), and the loopback fixture remains on `127.0.0.1` only.
- **Gateway.** The gateway tests use the existing synthetic identities and `openmsp.transport.receiver_client` / `openmsp.transport.accept_for_test` from [tests/transport/receiver.blood](../../tests/transport/receiver.blood) under the actual `Web` app. They preserve the mutual ML-KEM-1024 / ML-DSA-87 / AES-256-GCM TLS profile, `server_name` `server.test`, 5-second endpoint timeout and 6-second accept poll bound. `accept_for_test` owns and closes its server context, poller and accepted descriptors; the test closes its listener descriptor on every exit. No new identity or credential is introduced.
- **Pre-body 413 probe.** [tests/transport/listener_probe.blood](../../tests/transport/listener_probe.blood) sends only an HTTP/1.1 head with a declared `Content-Length` over the existing synthetic mutual-PQ client identity and production transport channel functions. This lets the gateway and loopback tests exercise `413` refusals before `http.App.handle` without writing a body the server has already refused. Every TLS context, channel, socket and descriptor is closed on return. Owned request-head and wire buffers are zeroized on every exit in both the gateway and loopback probes; loopback replies are capped at 1 MiB during the read loop before `http.parse_reply_bounded`.

## Measurement protocol

[ListenerMeasuredApp](../../tests/listener_evidence.blood) wraps `http.App.handle` like [CountRequests](../../gateway/metrics.blood). It records the body length delivered to the handler and reads `std.perf.heap_allocs()` and `std.perf.heap_bytes()` immediately before and after the inner call on the same server thread. Five fixed atomic counters store `calls`, `status`, `body_bytes`, `allocs` and `bytes` after the measurement. The byte count covers the complete request body available to the handler. The allocation counters measure cumulative work on that thread, excluding buffers held by the listener.

A minimal accepted `GET /livez` request on the same listener and server thread is the baseline. It is constructed as a separate typed `ListenerEvidenceBaseline`, not as a zero `ListenerEvidenceSample` passed through the ordinary constructor: `listener_evidence_livez_baseline` requires exactly one wrapper call, reply/book status 200, one sample and the fixed cap, then re-reads the raw counters to reject a second call or changed status. Its observed allocation delta is subtracted from each later observed request (`listener_evidence_net_allocs` / `listener_evidence_net_bytes`). Each typed `ListenerEvidenceSample` records the listener, gate state, status, sample count, fixed cap, raw delta and baseline counters. The native tests validate samples with the same `listener_evidence_valid`, `listener_evidence_measured` and net helpers bound by the finite models.

- An **observed** sample requires a non-413 response, exactly one sample for the single measured call, the fixed cap, a valid same-listener `/livez` baseline with status 200/one sample/fixed cap, matching book status and call count, and raw deltas at least as large as the baseline. A genuinely equal baseline is accepted as a measured zero delta. Wrong-listener, invalid-status, invalid-sample-count, invalid-cap or changed-counter baselines are rejected.
- A **displaced** sample is emitted only when the response is `413` and the wrapper was not called (`calls == 0`): raw sample and delta fields stay zero and `samples == 0`, while the sample carries the same baseline counters as an observed sample so aggregation can match them. It is valid evidence of displacement, but never treated as a measured zero allocation. A handler-produced 413 with a wrapper call is invalid, not displaced.
- The fixed sample cap is `4`. Repeated collection is fixed at `3` attempts per case in the aggregate helper; no vector or map grows with repetitions. Aggregation requires a valid sample and valid same-listener baseline, matching baseline counters (including displaced samples with a nonzero baseline) and fixed cap; attempts at the cap and samples exceeding attempts are rejected by guards before addition, multiple samples per call, min/max inversion and changed baseline identity are rejected, and raw-total additions are checked for overflow. Raw totals/min/max and the baseline counters are printed; the net helpers provide baseline subtraction.

The `measure` tests check the case count on every run. Set `OPENMSP_LISTENER_MEASURE=1` to run the requests in an isolated environment. They print fixed labels, statuses and numeric counters. No request body, token, cookie or identity is printed.

## Native observations

Blood 0.0.23, macOS 27.3.1, Apple silicon, native test build, OpenSSL 3.5.10, verdict cache disabled. Each handler entry shows **total allocations / total allocated bytes for three requests**. Both `/livez` baselines measured zero. Input bytes are per request. Each rejected request preserved the checked store and order snapshots.

| Input | HTTP | Body bytes | Loopback | Gateway |
| --- | ---: | ---: | ---: | ---: |
| 4,096 object fields | 201 | 39,858 | 3,802 / 7,687,521 | 3,803 / 7,687,585 |
| 4,097 object fields | 400 | 39,868 | 951 / 1,295,658 | 951 / 1,295,658 |
| Depth 16 | 201 | 164 | 4,413 / 3,243,516 | 4,413 / 3,243,972 |
| Depth 17 | 400 | 174 | 963 / 710,754 | 963 / 710,754 |
| 16,384 values | 201 | 32,803 | 4,581 / 9,694,703 | 4,579 / 9,693,975 |
| 16,385 values | 400 | 32,805 | 921 / 706,674 | 921 / 706,674 |
| Escaped duplicate | 400 | 41 | 921 / 706,410 | 921 / 706,410 |
| Isolated surrogate | 400 | 17 | 912 / 705,690 | 912 / 705,690 |
| Repeated SCIM query name | 400 | 0 | 1,662 / 1,167,843 | 1,662 / 1,167,843 |
| Repeated login field | 400 | 75 | 84 / 17,592 | 84 / 17,592 |
| `/files` over cap, headers only | 413 | 0 | No handler call | No handler call |

In the value pair the root, name, four arrays and 16,378 elements reach the limit. The extra zero in the final ignored array is the first refusal. Accepted requests also create tickets. The figures include that work and may change as the store grows. They are observations from one run, with no performance threshold implied.

## Native selectors and coverage

Run the always-on listener tests and the finite model with the pinned toolchain from the checkout root:

```sh
BLOOD_NO_VERDICT_CACHE=1 blood test tests/listener_evidence.blood tests/state/listener_evidence.blood --skip-tag measure --engine native
```

Use `--show-output` to display the 22 `OPENMSP_LISTENER_EVIDENCE` lines (11 per listener):

```sh
BLOOD_NO_VERDICT_CACHE=1 OPENMSP_LISTENER_MEASURE=1 \
  blood test tests/listener_evidence.blood -k measure --tag measure --engine native --show-output
```

Always-on native coverage:

- **TMF create/authorization/retry:** loopback and gateway listeners exercise a malformed worker `403` before parsing, escaped duplicate member `400`, lone surrogate `400`, over-depth nested extension `400` (loopback), corrected same-key `201` create, reordered same-key `201` replay with identical body, and unchanged order/store snapshots after every refusal and replay.
- **Other route families on loopback:** `/rpc/CreateWorkItem` duplicate refusal and corrected/reordered replay, `/ingest/v1/cloudevents` duplicate refusal and accepted valid surrogate pair, SCIM normalized query duplicate refusal and canonical query, workspace `/login` duplicate form alias refusal and accepted login, workspace overlong query-name refusal and accepted page. Each refusal keeps order/store snapshots unchanged.
- **Caps:** loopback rejects a declared body above the default 1 MiB cap with `413` before handle, accepts a `1 MiB + 1` `/files` body up to the shared `MAX_UPLOAD_FORM` route cap, and rejects a declared `/files` body at `MAX_UPLOAD_FORM + 1` with `413`. Gateway accepts a valid TMF body above 1 MiB, rejects a declared body at `BODY_LIMIT + 1` with `413`, accepts a `/files` body above 1 MiB within `MAX_UPLOAD_FORM`, and rejects a declared `/files` body at `MAX_UPLOAD_FORM + 1` with `413`. All `413` cases are displaced, not measured zeroes, and leave state unchanged. Entry document limits use the fixed default kernel rule; production has no document-limit override configuration path. The internal `command_document_limits` rule is covered in [tests/command_entry.blood](../../tests/command_entry.blood), which sets a stricter private `DocumentLimits { values:1 }` directly in the same namespace, not in the listener tests. Always-on listener tests assert unchanged order/store snapshots after every refusal and replay; the opt-in measurement matrix also snapshots state around its refusal cases.
- **Purchase forms:** [asset purchase tests](../../tests/workspace/assets/purchases.blood) submit and replay one 256-unit order and refuse 257 units without a write. The 128-item limit applies to service orders. The [delivery test](../../tests/assets/delivery.blood) checks all 256 received assets across pages.

The production-linked finite models are [tests/state/listener_evidence.blood](../../tests/state/listener_evidence.blood):

- `ListenerEvidenceModel` explores **288 states and 4,608 generated edges** across listener (2), gate (3), outcome class (4: accepted, parser refusal, authorization denial, transport refusal), sample count (4: zero, one, cap, over-cap) and delta (3: zero, positive, underflow). It checks observed acceptance with exactly one sample per measured call, sample-cap and underflow refusal, displaced `413` acceptance only with zero raw sample/delta fields and `samples == 0`, rejection of displaced masquerade as measured evidence, and observed zero net delta after baseline subtraction.
- `ListenerObservationModel` explores **48 states and 2,304 generated edges** over independent observation and aggregation cases using raw counter books and typed baselines. Observations cover exact/positive/underflow for both listeners, Loopback byte-underflow, zero/multiple/over-cap samples, wrong-listener baselines for both listeners, invalid status/sample-count/cap baselines, calls zero/many, status mismatch, exact displaced `413` with a nonzero baseline, displaced nonzero tuples and wrong displaced status. Aggregation covers exact for both listeners, Gateway positive and underflow, Gateway wrong-listener baseline, exact displaced `413` with zero baseline, displaced `413` with nonzero baseline for both listeners, displaced changed-baseline refusal, changed baseline counters, wrong-listener/invalid baselines, attempts at cap and samples exceeding attempts, raw-total allocs/bytes checked-add overflow, multiple samples, wrong status/gate/listener/baseline, cap mismatch, min/max range updates and inversion, and invalid tuples. It asserts unchanged raw books, samples and baselines.

Require nonempty exhaustive `Proved` verdicts for both `ListenerEvidenceModel` and `ListenerObservationModel`.

## Exclusions

- `413` responses are produced by HTTP routing/body-cap handling before `http.App.handle`; the wrapper is displaced and no transport, TLS, socket-buffer or pre-handler parsing allocation is attributed.
- Allocation measurements cover only the server-thread inner `http.App.handle` window. TLS handshakes, request framing, response writing, listener polling, other threads and client work are outside the counters.
- The gateway `Endpoint.send` client also enforces the 4 MiB body limit; the head-only probe exercises the gateway one-past 4 MiB `413` without an oversized body. Actual transport allocation and latency are not measured.
- Workspace embedded JSON is covered by the [workspace embedded JSON guide](workspace-json.md), its production-linked native/model tests and the command-entry tests; listener coverage here exercises workspace query/form names and the shared `/files` cap. Stored/server-response readers and domain-only payloads are unchanged.
- Arbitrary encodings/shapes, concurrent connections, allocation failure, timing, peak live memory and full-suite/CI execution are excluded. The finite models prove only typed evidence acceptance and observation/aggregation rules, not measured memory or latency.
