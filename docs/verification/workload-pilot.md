# Run a mixed workload pilot

Use the [pilot entry point](../../adapters/qualification/mixed_main.blood) to compare scheduled demand with verified outcomes in a disposable, encrypted v25 store. Start with one offer at a time, then [compare parallel dispatch](workload-parallel.md) across companies in the same process. The pilot needs no configured database, customer credentials, listener or external delivery endpoint.

[Choose the workload](workloads.md) · [Check the dataset](workload-dataset.md) · [Read the report](workload-report.md)

## Start with one second of demand

Use the [development prerequisites](../development.md) and Blood 0.0.23. Run from the checkout root under an unprivileged account with the locked packages available. Allow time and local disk space for the **entire dataset** before the first offer. Shortening the measured interval leaves setup unchanged.

On Linux and macOS, provide writable local storage at `/tmp` with file locking, private directories and stable file identities. Run these commands in Bash or Zsh.

```sh
mkdir -p bin
blood build openmsp.mixed.main --dev -o bin/pilot
./bin/pilot smoke distributed 1 42
```

On Windows, use [a private local temporary directory](../deployment/verify-runtime.md) and x64 Developer PowerShell 7.4 or later.

```powershell
New-Item -ItemType Directory -Path bin -Force | Out-Null
blood build openmsp.mixed.main --dev -o bin/pilot.exe
.\bin\pilot.exe smoke distributed 1 42
```

Check the exit status immediately with `echo "$?"` in Bash or Zsh or `$LASTEXITCODE` in PowerShell. Keep stdout and stderr separate. A completed pilot writes one JSON object to stdout and exits with status 0.

For this example, check that `engine` equals `v25_serial`, `tier` equals `smoke`, `seconds` equals 1 and `seed` is the string `"42"`. Expect one company with 500 inventory records, 50 historical tickets, three swarm tickets and five monitors. Check that `lanes.Interactive.summary.offered` is 5. Other lanes can add work.

## Choose a prefix and placement

The [argument parser](../../adapters/qualification/pilot.blood) requires four positional values in order. Use a lowercase tier, `distributed` or `concentrated`, positive whole seconds and an unsigned 64-bit integer seed. An optional fifth value sets the [worker count](workload-parallel.md#read-the-worker-limits). The default is one. Use only `distributed` and one worker for `smoke` and `small`.

The pilot selects the start of a one-hour [schedule](workloads.md#select-the-load). It includes only slots due strictly before the ending second. The [reporter](../../adapters/qualification/report.blood) rejects more than 20,000 slots in **any one lane** before creating a store. Unchanged inventory inspections count toward that limit. A slow run can outlast the scheduled provider shift. The pilot keeps the original due times and checks current access at dispatch.

| Tier | Companies | Inventory per company | Interactive offers/s | Longest prefix in seconds | First limiting factor |
| --- | ---: | ---: | ---: | ---: | --- |
| `smoke` | 1 | 500 | 5 | 3,600 | Schedule length |
| `paired` | 10 | 500 | 20 | 1,000 | Interactive |
| `small` | 1 | 3,000 | 5 | 3,600 | Schedule length |
| `medium` | 30 | 10,000 | 100 | 200 | Interactive |
| `reference` | 300 | 30,000 | 1,000 | 8 | Inventory |
| `stress` | 1,000 | 50,000 | 5,000 | 1 | Inventory |

These bounds describe accepted schedules. Check [v25 storage limits](workload-dataset.md#check-store-capacity) before attempting a larger population. Reference alone schedules 2,500 inventory slots per second. Even an accepted one-second request can exhaust storage during setup.

For a reduced comparison, run both commands on the same host with the same build and save the reports separately.

```sh
./bin/pilot paired distributed 20 42
./bin/pilot paired concentrated 20 42
```

Each run schedules [one block of 400 interactive offers](workloads.md#compare-placement). Compare `lanes.Interactive.cohorts`. Both schedules have 20 `Provider` and 20 `Quiet` offers. The three `Hot` companies share 120 offers when distributed and 240 when concentrated. The `Ordinary` companies share the remaining 240 or 120. Background lanes have their own counts. Report `smoke` and `paired` separately from the four full sizes.

## Interpret a stopped trial

Check `complete`, `stop` and `cleaned` together. A stopped pilot returns status 1 even when it emits a report. A handled failure before a report is available writes a diagnostic to stderr. Check argument spelling, the prefix limit, scratch space, permissions and the clock. If output is missing or incomplete, record the failed run and keep the diagnostic. Never count it as zero demand or a successful measurement.

| Stop reason | What to check |
| --- | --- |
| None | The loop and final checks finished. Refusals, idle polls, backlog and missed deadlines can remain. |
| Preparation | An individual command could not be prepared. It counts as a setup failure without admission. Initial dataset setup can fail before any report exists. |
| Dispatch | A command failed or its reply could not be established. Check `failed_attempts`, `lost_replies` and `unresolved`. A lost reply can hide a committed write. |
| Evidence | A binding, inspection, interval or outcome check failed. Disqualify the run even if a reply arrived. |
| Reconciliation | Check for missing `delivery` or `final_bytes`. Each company's verified enqueues and completions must agree with its stored queue before totals are published. |
| Cleanup | The runner could not confirm removal of the temporary store. Check `cleaned` even after an earlier stop, which retains its original reason. |

After an early stop, the [runner](../../adapters/qualification/mixed.blood) accounts for the entire selected interval. It preserves every observed outcome, including [other jobs in the stopping batch](workload-parallel.md#follow-a-due-offer). Unsent commands count as `dropped` and unfinished unchanged inspections as `missed_inspections`. A 4xx refusal counts as a rejection and lets the loop continue. The pilot never retries an uncertain dispatch.

Even with `complete` and `cleaned` both true, check the denominator. Divide `on_time` by `offered` in each nonempty command summary. A refusal or an idle poll counts in `failed`. A positive `offered_us.n` with a null p95 means too few offers succeeded for a finite 95th percentile. Do not substitute the p95 of successful offers.

The pilot requires a fresh private directory and a random key for each store. Once it accepts the directory, it attempts cleanup even after a failure. If it acquired a directory but has no report and cannot confirm cleanup, stderr includes a second line.

```text
Mixed trial cleanup unconfirmed. Verify the trial directory's identity, ownership and contents before removing anything.
```

This can happen before the store opens if the new directory fails the privacy or emptiness check. It can also follow a dataset or clock failure. The pilot keeps an untrusted directory and refuses to remove unexpected files. After an interruption, missing output leaves cleanup uncertain even without a warning.

If cleanup is uncertain, wait until the process has stopped. Inspect only the trial's own directory under the temporary root used at startup. A name beginning with `.openmsp-trial.blood-tmp-` helps locate a candidate. Leave it in place if you cannot verify its identity, ownership and contents. Never clear a shared temporary directory. Keep the report, exit status and diagnostics with the revision, build flags, host limits and exact arguments. Use a fresh invocation for a repeat.

## Read the measurements

- Setup advances synthetic business time through 90 days of history to Unix second `1800000000`. `setup_us` covers initial preparation. Check the [six phases](workload-setup.md) against that total.
- After setup the pilot takes one monotonic reading from the host. Business dates advance from the synthetic epoch by the elapsed time on that clock. All workers use the same origin for release and dispatch. After a short wait the pilot waits again if the offer is still early. When the wait returns, the pilot aborts if the clock has stayed still or moved backwards. This check cannot interrupt a blocked host sleep.
- `elapsed_us` covers release waits and processing through the interval or early stop, including batch joins. It can exceed the requested duration. It excludes final aggregation, queue reconciliation, cleanup and output.
- `timings.preparation` and `timings.confirmation` give `calls` and total `elapsed_us` across companies. A stage can issue several commands. Preparation can delay launch. [Confirmation reads](workload-snapshot.md) can delay later offers. Overlapping jobs can make stage totals exceed elapsed time. Use [dispatch timing](workload-dispatch.md#interpret-a-measurement) and [offered and successful latency](outcomes.md#interpret-a-summary) to separate these costs.
- A worker offer covers a claim and any immediate completion, including the gap between them. `timings.claim_us` and `timings.completion_us` describe the individual commands. A simulated 204 response exercises [offline delivery](workload-worker.md). A claim alone earns no delivery credit. Within `delivery`, compare `delivered` with `pending`, `sending` and `dead_letter`.
- `initial_bytes` and `final_bytes` measure the main file after setup and after dispatch. They exclude side files and peak temporary usage. Neither pilot mode establishes production throughput, tenant isolation under contention, remote acceptance or operating cost.

## Check the pilot logic

```sh
blood test tests/qualification/pilot.blood tests/qualification/stopped.blood tests/qualification/pilot_cleanup.blood --engine native
blood test tests/state/qualification/pilot.blood tests/state/qualification/stopped.blood tests/state/qualification/pilot_cleanup.blood --engine native
```

Require an exhaustive `Proved` verdict for each model.

- [WorkerInterval](../../tests/state/qualification/pilot.blood) requires 10 states and 100 edges. Small, distributed, seed 41 uses the first worker slot and a synthetic 40 µs budget. Check completion before, at and after the deadline, malformed or missing intervals, refusals, failures, pending replies and per-company backlog consistency. Any case can repeat or return to the intact evidence.
- [StoppedOffers](../../tests/state/qualification/stopped.blood) requires 15 states and 120 edges. Small, distributed, seed 9271 uses two seconds with 12 commands and two inspections. Vary the stop point across a write, a read and a worker poll, and the cause across preparation failure, loss, unconfirmed reply, error and refusal. Check earlier credit, the full denominator, an unbounded offered p95 and continuation after refusal, including inspection at and just past the hourly cutoff.
- [PilotCleanup](../../tests/state/qualification/pilot_cleanup.blood) requires 12 states and 144 edges. Pair confirmed or unconfirmed cleanup with a missing report, a complete report or a stop at preparation, dispatch, evidence or reconciliation. Each fresh invocation can reach any pair. Check the exit status, warning, redaction, offer count and preservation of the first stop. Only a complete report with confirmed cleanup can succeed.

The [cleanup scenarios](../../tests/qualification/pilot_cleanup.blood) deny entropy before opening the store. They check successful removal and preservation of an unexpected file found before or after admission. They also check directory creation failure and a broken output pipe.

The [pilot scenarios](../../tests/qualification/pilot.blood) check argument bounds, operation routing and timing. The [stop scenarios](../../tests/qualification/stopped.blood) reject contradictory evidence without advancing the cursor, accept a correction and check that dropping the remaining work twice leaves the summary unchanged. These models use constructed observations and exclude database I/O, actual commits, delivery, clock accuracy, filesystem behavior and concurrent execution.
