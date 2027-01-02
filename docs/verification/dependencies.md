# Dependency and restart checks

Use Blood **0.0.30** with the [host tools](../development.md#check-the-selected-tools). For a clean check, start with a new checkout and point `BLOOD_PKG_CACHE` and `BLOOD_CACHE_DIR` at new private directories outside it. Leave existing caches and stores in place. Give the contributor package its own fresh directories when checking resolution independently.

## Check the grants

| Package and dependency | Production use | Test use | Clean result |
| --- | --- | --- | --- |
| [Application](../../package.blood) to `verify` | None. The [lock](../../package.lock) marks it `test_only`. | State models and properties, including the [monitor lease](../../tests/state/collector.blood). | Clean resolution keeps `openmsp -[test]-> verify` with no capabilities. The frozen production build omits `verify`; the frozen test build and 16 selected native cases passed. |
| [Contributor tools](../../.agents/skills/package.blood) to `verify` | None. The [lock](../../.agents/skills/package.lock) marks it `test_only`. | The [staging test](../../.agents/skills/guide-setup/native_stage_model.blood) collects outcomes in `observed_paths` and runs the proof in the test. | Clean resolution keeps `workflows -[test]-> verify` with no capabilities. The frozen production build omits `verify`; both staging tests passed. The destination exercise inside the second test requires Linux. |
| Application to `http` | [Server routing](../../gateway/http.blood), [listeners](../../gateway/listeners.blood) and the [socket codec](../../transport/socket.blood). | [Router tests](../../tests/transport.blood) and the upstream server and reactor tests. | Clean resolution keeps `.Clock`, `.Fs`, `.Net`, `.Process`, `.Random` and `.Scheduler` in the pinned package. Removing `.Process` in a disposable checkout fails resolution with `CapEscalation: Process in http`. |

The [contributor manifest](../../.agents/skills/package.blood) puts the model files and their test helpers in a [test batch](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/docs/guide/packages.md#workspace-and-tests) before the catch-all production batch. Blood 0.0.30 does not infer test-only status from a `_model.blood` suffix. Put new proof files under `tests/` or include them in that batch.

The [pinned HTTP manifest](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/http/package.blood#L8) declares `.Process` in `caps`, not a separate `test_caps` list. Its direct `std.sys.Process` calls are in the [server test](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/http/server_tests.blood#L372) and reactor tests for [signals](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/http/reactor_tests.blood#L1783) and [a child process](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/http/reactor_tests.blood#L2171-L2177). The dependency declaration determines the grant even when the application uses only a subset of the package.

**[Outstanding](https://github.com/martinthommesen/Bloody-OpenMSP/issues/615):** upstream must confine that authority to tests and publish a compatible release. Recheck the supported pin, remove `.Process` from the application grant and regenerate the lock together when supported. Rebuild both packages and rerun the listener, outbound client and contributor checks.

From the application root, fetch the pinned dependencies once, then resolve offline. Compare `package.lock` byte for byte before and after. `blood load .` records the accepted source before the frozen build.

```sh
blood pkg fetch
blood pkg lock --offline
blood pkg why verify
blood pkg why http
blood load .
blood build --frozen -o openmsp
blood test tests/state/collector.blood tests/state/monitoring/restart.blood tests/state/inventory/polling.blood tests/state/link_evidence/polling.blood tests/state/profiles/delayed.blood tests/state/suppliers/compensation.blood tests/monitoring/polling.blood tests/telemetry/restart.blood tests/profiles/delayed.blood --engine native --frozen
```

In a separate shell, start at the checkout root with the fresh contributor caches. Compare `.agents/skills/package.lock` the same way.

```sh
cd .agents/skills
blood pkg fetch
blood pkg lock --offline
blood pkg why verify
blood load .
blood build --frozen -o workflows
blood test guide-setup/native_stage_model.blood --engine native --frozen
```

## Match the proof to the claim

Each link pins the verdict and exact state and generated edge assertions on [the reviewed base](https://github.com/martinthommesen/Bloody-OpenMSP/tree/d760dca97f3c1be9675d74409945ee1bdc1252ee); the linked model sources and assertions are unchanged at the tested revision. Each model requires exhaustive `Proved`. A state runs a finite scenario against production decisions with synthetic inputs and a controlled clock. A partition reload encodes and decodes `Partition` in memory. There is no process change, SQLite connection or physical device in these model transitions. The [three-process restart exercise](#restart-the-server) and the native scenarios named below are the real adapter checks; they do not turn the models into proof about an external system's state.

| Model | States / edges | What changes and what must hold |
| --- | ---: | --- |
| [PollLease](https://github.com/martinthommesen/Bloody-OpenMSP/blob/d760dca97f3c1be9675d74409945ee1bdc1252ee/tests/state/collector.blood#L101-L103) | 64 / 704 | Eight lease states (including unchanged and in-memory reload), crossed with expiry, foreign actor and swapped lease token. Check consumption, history, sequence on refusal and second use. |
| [MonitorRestart](https://github.com/martinthommesen/Bloody-OpenMSP/blob/d760dca97f3c1be9675d74409945ee1bdc1252ee/tests/state/monitoring/restart.blood#L98-L100) | 10 / 60 | Five stored series shapes (valid columns, missing, object, encoded and malformed state) and retention limit of one or two points. Invalid history blocks reads and retries; restoring the valid first sample preserves its streak, exact replay writes nothing and the next low value raises one alarm. |
| [PollSchedule](https://github.com/martinthommesen/Bloody-OpenMSP/blob/d760dca97f3c1be9675d74409945ee1bdc1252ee/tests/state/monitoring/cadence.blood#L106-L108) | 36 / 396 | Nine arrival outcomes, two schedules (fixed rate and fixed delay) and optional in-memory reload after claim. Check the next due time, idle one second before and availability at the boundary. |
| [StaggeredSweep](https://github.com/martinthommesen/Bloody-OpenMSP/blob/d760dca97f3c1be9675d74409945ee1bdc1252ee/tests/state/monitoring/staggered.blood#L87-L89) | 20 / 140 | Four monitors in two reserved pairs, five arrival offsets, both request orders and optional in-memory reload after both reports. Check deadlines, ordering and exclusion of claimed monitors. |
| [MonitorSweep](https://github.com/martinthommesen/Bloody-OpenMSP/blob/d760dca97f3c1be9675d74409945ee1bdc1252ee/tests/state/monitoring/sweep.blood#L104-L106) | 40 / 480 | Two leases, ten report changes, both report orders and optional in-memory reload before reporting. Check individual outcomes, rejected data and repeat use. |
| [InventoryPoll](https://github.com/martinthommesen/Bloody-OpenMSP/blob/d760dca97f3c1be9675d74409945ee1bdc1252ee/tests/state/inventory/polling.blood#L114-L116) | 78 / 1,482 | Six timing choices including in-memory reload, crossed with 13 edits. A valid result stores one snapshot; a failure consumes the lease without one. Refusal and repeat attempts preserve state. |
| [LinkLease](https://github.com/martinthommesen/Bloody-OpenMSP/blob/d760dca97f3c1be9675d74409945ee1bdc1252ee/tests/state/link_evidence/polling.blood#L121-L123) | 56 / 896 | Fourteen edits plus optional in-memory reload and repeat. Only current data or a failure report closes the lease. Check the stored snapshot, outcome and 30-second next poll. |

## Restart the server

The models above reload a `Partition` in memory; this exercise is the process-restart check. After the application build above, run the [Python 3 exercise](../../evidence/monitor-restart/check.py) from the root on macOS or Linux:

```sh
python3 evidence/monitor-restart/check.py
```

It creates a private encrypted SQLite store, fresh identities and two synthetic monitors. The first loopback server accepts a push reading and grants a poll lease. After that process exits, the second rejects another worker, preserves the exact push retry and the live lease, accepts the original worker's report and raises the alarm on the second low sample. A third server rejects another use of the spent lease. The exercise compares database bytes on no-ops and denials, inspects the store between runs and checks history and poll status with the CLI. It exercises HTTP and reopening after completed commands. It excludes power loss during commit, concurrent collectors, device failures and deployment failover.

## Replace local workers

After [checking the Linux release](../deployment/verify-release.md), run the [handoff exercise](../../evidence/worker-handoff/check.py) as an unprivileged user on a disposable host. Use Python 3.11 or later, readable Linux procfs for the child process, a stable clock and a private local temporary directory. Start from a shell without OpenMSP settings. Allow loopback traffic only. From the trusted source root, point the command at the installed executable.

```sh
env -i PATH=/usr/bin:/bin python3 -IB evidence/worker-handoff/check.py /absolute/release/openmsp
```

The exercise starts three successive servers over one encrypted test store. Before sending a worker credential it checks that the child owns only the expected IPv4 loopback listener. It generates fresh keys for two synthetic companies. There is no argument for a store, key or remote system. Expect to wait for one 32-second lease.

1. **Keep the observations.** Write three readings into a two-point history. A new key for the same collector can retry the last reading without a write. A retired key, the other company, an old observation, a 129-reading frame and a superseded monitor revision must all fail. Check that the two retained points survive both restarts and the new revision starts with a separate history. The evicted reading is gone.
2. **Locate the interrupted attempt.** An isolated RPC client claims a TMF621 event and stops before dispatch. A second worker cannot claim during the lease. After expiry, compare the delivery ID, payload digest, saved revision and attempt number. The printed interval measures interruption confirmation through replacement claim, including restart and the remaining lease.
3. **Reconcile completion.** The only simulated destination is an exclusive local receipt file. The client records a 202 result and discards the response body. After restarting with a new key for the same worker, retry the exact completion command and compare the verified store snapshot. Retire the route with another ticket waiting. Expect one delivered event with two attempts and one cancelled event with zero attempts.

Stop on any discrepancy. Check the selected binary, clock, active worker identity, monitor revision, route version and remaining lease. Rerun in a fresh lab. With a real destination, reconcile its durable receipt before retrying any uncertain effect. A missing response alone cannot establish whether it ran.

The [delivery revision](../../tests/state/delivery_revision.blood), [monitor revision](../../tests/state/monitor_revisions.blood) and [frame](../../tests/state/monitoring/frame.blood) models require Proved over 16 states and 256 edges, 40 and 320, and 60 and 1,020 respectively. Run them separately with the pinned toolchain.

```sh
blood test tests/state/delivery_revision.blood tests/state/monitor_revisions.blood tests/state/monitoring/frame.blood --engine native
```

This checks the [worker command contract](../reference/delivery.md#claimdelivery) and [push history](../reference/performance.md#getperformancehistory) on one host. The foreground client has worker credentials. The fixture sends no webhook and makes no claim about supplier deduplication, TLS delivery, remote collectors, a standby database or cluster failover.

On 1 January 2027, three runs on the optimized [0a0f04ec executable](https://github.com/martinthommesen/Bloody-OpenMSP/commit/0a0f04ec17e9c38dc6c845b3b16157765577e5d4) passed in a disconnected Debian 13 x86-64 container. Each used a fresh store and credentials. Time from the confirmed stop to the second claim was 31.526, 31.784 and 32.190 seconds. The full runs took 42.78, 44.84 and 44.66 seconds respectively. These observations include a deliberate lease wait and local startup time. Measure a real destination separately.

| Installed input | SHA-256 |
| --- | --- |
| Executable | `3204bd94e20e0c5befde458fc896a8ab14fa993cec0d4b26d0ecf6f6108af95d` |
| Seven-file manifest | `9439d3574b7fcd36ef2ed8632bdc03dfef8277ed70e0b09e52a06535f4e63c80` |

## Check supplier evidence

| Model | States / edges | Observed contract |
| --- | ---: | --- |
| [SupplierPreview](https://github.com/martinthommesen/Bloody-OpenMSP/blob/d760dca97f3c1be9675d74409945ee1bdc1252ee/tests/state/suppliers/review.blood#L156-L158) | 80 / 1,760 | Twenty edits across synthetic direct and upstream requests, with optional in-memory reload. Check current terms, reason, actor, revision, expiry, retry and changed input. |
| [DelayedProfile](https://github.com/martinthommesen/Bloody-OpenMSP/blob/d760dca97f3c1be9675d74409945ee1bdc1252ee/tests/state/profiles/delayed.blood#L173-L175) | 192 / 4,416 | Two planes, six moments and 16 observations. Reload before the delayed report. A matching final report at or after expiry or after an uncertain outcome is held for review without redispatch. |
| [Restoration](https://github.com/martinthommesen/Bloody-OpenMSP/blob/d760dca97f3c1be9675d74409945ee1bdc1252ee/tests/state/suppliers/compensation.blood#L150-L152) | 40 / 840 | Immediate or delayed confirmation and 20 input or authority choices. Reload before preview and submission. Only the current linked proposal reaches pending approval without a lease. |

The [review scenario](https://github.com/martinthommesen/Bloody-OpenMSP/blob/d760dca97f3c1be9675d74409945ee1bdc1252ee/tests/profiles/delayed.blood#L65-L88) uses fixture references `supplier/change/28` and `supplier/record/28` to check that a different reviewer must supply a distinct, visible read-back reference after the worker's receipt, an old version and the worker as reviewer are refused. These are checked references, not independent verification of a supplier's state. The [native receiver](../../tests/profiles/transport.blood) uses a loopback peer to confirm a profile or lose its reply. Independent inspection of a supplier's actual configuration and physical recovery remain external work.

## Reconcile the workflow

[PR 639](https://github.com/martinthommesen/Bloody-OpenMSP/pull/639) recorded 2,112 application passes, 646 required native and 91 contributor passes for that revision. Its [work filter model](https://github.com/martinthommesen/Bloody-OpenMSP/blob/d760dca97f3c1be9675d74409945ee1bdc1252ee/tests/state/work_filters.blood#L88-L90) still requires 32 states and 320 edges. Subsequent changes added [verified reuse](https://github.com/martinthommesen/Bloody-OpenMSP/commit/901ac4d5) and [both recovery comparisons](https://github.com/martinthommesen/Bloody-OpenMSP/commit/564224cd). Use the [current selection rules](../development.md#what-ci-verifies) and record the tested tree, platform, executed and cached passes, skips and refusals for each run.

On 2 January 2027, the hosted Linux `verify` job for [PR #822](https://github.com/martinthommesen/Bloody-OpenMSP/pull/822) at commit `7ec241458147d26d488c5be672ed46539ffae184` (tree `b9f0d5ea6bdda094f8d6e55053416ea283692da4`, Blood 0.0.23, Ubuntu 24.04 x86-64, Clang 18.1.3, OpenSSL 3.5.10, libpq 18.7) recorded `ok picked=3118 executed=3118 passed=3118 cached=0 skipped=0 refused=0 required_native=835` for the application gate and `ok listed=0 picked=166 executed=166 passed=166 failed=0 skipped=0 refused=0` for the contributor gate, followed by the build, disposable-store and optimized qualification steps. The Windows native job on the same commit recorded 166/166 contributor passes and `ok picked=3101 executed=3101 passed=3101 cached=0 skipped=17 refused=0 required_native=823`, with only target-OS exclusions. On this macOS arm64 host (Apple clang 21.0.0, Python 3.9.6), which lacks OpenSSL 3 development headers for native application linking, pinned Blood 0.0.23 passed the contributor suite 166/166 with zero skipped or refused, the guide tests 16/16 with `BLOOD_TEST_TIMEOUT_MS=120000`, and changelog validation. The new [bounds test](../../.agents/skills/tests/guides/bounds.blood) rejected a mutated `65 / 704` bound before restoration. Every state and generated-edge bound documented in the verification guides matched its linked assertion at this revision.

The [proof caller check](../../.agents/skills/review-architecture/proofs.blood) checks the resolved calls for exploration, verdict, states and generated edges. The assertions in each executed test determine the bounds. The [native staging model](../../.agents/skills/guide-setup/native_stage_model.blood) requires 27 states / 324 edges for image selection and, on Linux, 3 / 12 for destination outcomes. Observed fixture paths feed that second proof. Run the [full check](../development.md#build-and-test) and [guide checks](../development.md#verify-a-guide); execute the examples above separately.
