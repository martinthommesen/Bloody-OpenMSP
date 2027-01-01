# Dependency and restart checks

Use Blood **0.0.30** with the [host tools](../development.md#check-the-selected-tools). For a clean check, start with a new checkout and point `BLOOD_PKG_CACHE` and `BLOOD_CACHE_DIR` at new private directories outside it. Leave existing caches and stores in place. Give the contributor package its own fresh directories when checking resolution independently.

## Check the grants

| Package and dependency | Production use | Test use | Clean result |
| --- | --- | --- | --- |
| [Application](../../package.blood) → `verify` | None. The [lock](../../package.lock) marks it `test_only`. | State models and properties, including the [monitor lease](../../tests/state/collector.blood). | `openmsp -[test]-> verify`, no capabilities. Frozen application build and 16 selected native cases passed. |
| [Contributor tools](../../.agents/skills/package.blood) → `verify` | None. The [lock](../../.agents/skills/package.lock) marks it `test_only`. | The [staging test](../../.agents/skills/guide-setup/native_stage_model.blood) collects outcomes in `observed_paths` and runs the proof in the test. | `workflows -[test]-> verify`, no capabilities. Frozen contributor build and both staging tests passed. The destination exercise inside the second test requires Linux. |
| Application → `http` | [Server routing](../../gateway/http.blood), [listeners](../../gateway/listeners.blood) and the [socket codec](../../transport/socket.blood). | [Router tests](../../tests/transport.blood) and the upstream server and reactor tests. | The pinned package requires `.Clock`, `.Fs`, `.Net`, `.Process`, `.Random` and `.Scheduler`. Removing `.Process` in a disposable checkout fails resolution with `CapEscalation: Process in http`. |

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

Each link pins the verdict and exact state and generated edge assertions on [the reviewed base](https://github.com/martinthommesen/Bloody-OpenMSP/tree/d760dca97f3c1be9675d74409945ee1bdc1252ee). Each model requires exhaustive `Proved`. A state selects a finite scenario run against production decisions with synthetic inputs and a controlled clock. A partition reload encodes and decodes `Partition` in memory. There is no process change, SQLite connection or physical device in these model transitions.

| Model | States / edges | What changes and what must hold |
| --- | ---: | --- |
| [PollLease](https://github.com/martinthommesen/Bloody-OpenMSP/blob/d760dca97f3c1be9675d74409945ee1bdc1252ee/tests/state/collector.blood#L101-L103) | 64 / 704 | Eight alternatives after claim, crossed with expiry, actor and token. Reload is one alternative. Check consumption, history, sequence on refusal and second use. |
| [MonitorRestart](https://github.com/martinthommesen/Bloody-OpenMSP/blob/d760dca97f3c1be9675d74409945ee1bdc1252ee/tests/state/monitoring/restart.blood#L98-L100) | 10 / 60 | Five stored shapes and retention of one or two points. Invalid history blocks reads and retries; restoring the valid first sample preserves its streak, exact replay writes nothing and the next low value raises one alarm. |
| [PollSchedule](https://github.com/martinthommesen/Bloody-OpenMSP/blob/d760dca97f3c1be9675d74409945ee1bdc1252ee/tests/state/monitoring/cadence.blood#L106-L108) | 36 / 396 | Nine arrivals, two schedules and optional reload after claim. Check the next due time, idle one second before and availability at the boundary. |
| [StaggeredSweep](https://github.com/martinthommesen/Bloody-OpenMSP/blob/d760dca97f3c1be9675d74409945ee1bdc1252ee/tests/state/monitoring/staggered.blood#L87-L89) | 20 / 140 | Two pairs of monitors, five arrival offsets, two request orders and optional reload after both reports. Check deadlines, ordering and exclusion of claimed monitors. |
| [MonitorSweep](https://github.com/martinthommesen/Bloody-OpenMSP/blob/d760dca97f3c1be9675d74409945ee1bdc1252ee/tests/state/monitoring/sweep.blood#L104-L106) | 40 / 480 | Two leases, ten report changes, both orders and optional reload before reporting. Check individual outcomes, rejected data and repeat use. |
| [InventoryPoll](https://github.com/martinthommesen/Bloody-OpenMSP/blob/d760dca97f3c1be9675d74409945ee1bdc1252ee/tests/state/inventory/polling.blood#L114-L116) | 78 / 1,482 | Six timing choices including reload, crossed with 13 edits. A valid result stores one snapshot; a failure consumes the lease without one. Refusal and repeat attempts preserve state. |
| [LinkLease](https://github.com/martinthommesen/Bloody-OpenMSP/blob/d760dca97f3c1be9675d74409945ee1bdc1252ee/tests/state/link_evidence/polling.blood#L121-L123) | 56 / 896 | Fourteen edits and optional reload and repeat. Only current data or a failure report closes the lease. Check the stored snapshot, outcome and 30-second next poll. |

## Restart the server

After the application build above, run the [Python 3 exercise](../../evidence/monitor-restart/check.py) from the root on macOS or Linux:

```sh
python3 evidence/monitor-restart/check.py
```

It creates a private encrypted SQLite store, fresh identities and two synthetic monitors. The first loopback server accepts a push reading and grants a poll lease. After that process exits, the second rejects another worker, preserves the exact push retry and the live lease, accepts the original worker's report and raises the alarm on the second low sample. A third server rejects another use of the spent lease. The exercise compares database bytes on no-ops and denials, inspects the store between runs and checks history and poll status with the CLI. It exercises HTTP and reopening after completed commands. It excludes power loss during commit, concurrent collectors, device failures and deployment failover.

## Check supplier evidence

| Model | States / edges | Observed contract |
| --- | ---: | --- |
| [SupplierPreview](https://github.com/martinthommesen/Bloody-OpenMSP/blob/d760dca97f3c1be9675d74409945ee1bdc1252ee/tests/state/suppliers/review.blood#L156-L158) | 80 / 1,760 | Review and submit synthetic direct or upstream requests. Check current terms, reason, actor, revision, expiry, retry and changed input. |
| [DelayedProfile](https://github.com/martinthommesen/Bloody-OpenMSP/blob/d760dca97f3c1be9675d74409945ee1bdc1252ee/tests/state/profiles/delayed.blood#L173-L175) | 192 / 4,416 | Two planes, six moments and 16 observations. Reload before the delayed report. A matching final report after expiry or an uncertain outcome is held for review without redispatch. |
| [Restoration](https://github.com/martinthommesen/Bloody-OpenMSP/blob/d760dca97f3c1be9675d74409945ee1bdc1252ee/tests/state/suppliers/compensation.blood#L150-L152) | 40 / 840 | Immediate or delayed confirmation and 20 input or authority choices. Reload before preview and submission. Only the current linked proposal reaches pending approval without a lease. |

The [review scenario](https://github.com/martinthommesen/Bloody-OpenMSP/blob/d760dca97f3c1be9675d74409945ee1bdc1252ee/tests/profiles/delayed.blood#L65-L88) refuses the worker's receipt, an old version and the worker as reviewer. A different reviewer supplies `supplier/record/28` alongside the original `supplier/change/28`. These are fixture references. The [native receiver](../../tests/profiles/transport.blood) uses a loopback peer to confirm a profile or lose its reply. Independent inspection of a supplier's actual configuration and physical recovery remain external work.

## Reconcile the workflow

[PR 639](https://github.com/martinthommesen/Bloody-OpenMSP/pull/639) recorded 2,112 application passes, 646 required native and 91 contributor passes for that revision. Its [work filter model](https://github.com/martinthommesen/Bloody-OpenMSP/blob/d760dca97f3c1be9675d74409945ee1bdc1252ee/tests/state/work_filters.blood#L88-L90) still requires 32 states and 320 edges. Subsequent changes added [verified reuse](https://github.com/martinthommesen/Bloody-OpenMSP/commit/901ac4d5) and [both recovery comparisons](https://github.com/martinthommesen/Bloody-OpenMSP/commit/564224cd). Use the [current selection rules](../development.md#what-ci-verifies) and record the tested tree, platform, executed and cached passes, skips and refusals for each run.

The [proof caller check](../../.agents/skills/review-architecture/proofs.blood) checks the resolved calls for exploration, verdict, states and generated edges. The assertions in each executed test determine the bounds. The [native staging model](../../.agents/skills/guide-setup/native_stage_model.blood) requires 27 states / 324 edges for image selection and, on Linux, 3 / 12 for destination outcomes. Observed fixture paths feed that second proof. Run the [full check](../development.md#build-and-test) and [guide checks](../development.md#verify-a-guide); execute the examples above separately.
