# Compare serial and parallel pilots

Run the same [mixed pilot](workload-pilot.md) twice to see whether offers for different companies overlap and which companies miss deadlines. Each invocation builds a fresh [dataset](workload-dataset.md) in one shared, encrypted v25 store. Parallel dispatch starts only after setup. Shorter intervals and more workers leave the setup and [storage limits](workload-dataset.md#check-store-capacity) unchanged.

## Hold the schedule fixed

Follow the [build and scratch directory instructions](workload-pilot.md#start-with-one-second-of-demand). Use the same executable, host and resource limits. Run these commands separately in Bash or Zsh. In PowerShell use `.\bin\pilot.exe` with the same arguments.

```sh
./bin/pilot paired distributed 20 42 1
./bin/pilot paired distributed 20 42 8
```

1. Keep the JSON, diagnostics and exit status from each run. Record the revision, build flags, CPU and memory limits, disk and arguments. Repeat in reverse order to check sensitivity to run order.
2. Check [stops and cleanup](workload-pilot.md#interpret-a-stopped-trial). Expect `engine` to change from `v25_serial` to `v25_parallel`. Both schedules have ten companies and 400 interactive command offers. Background lanes add their own demand. Check that `summary.slots`, `summary.offered` and each [company's scheduled counts](workload-customers.md) match across the two reports.
3. For completed runs compare `elapsed_us`, `summary.lag_us`, `summary.offered_us` and delivery backlog. Compare `on_time / offered` when `offered` is positive, including separate comparisons for the quiet and provider cohorts. To test [placement](workloads.md#compare-placement), repeat **both** commands with `concentrated`.

## Read the worker limits

The [fifth argument](../../adapters/qualification/pilot.blood) limits simultaneous offers. Omit it or pass `1` for serial execution. For `paired`, `medium`, `reference` and `stress`, pass 4 through 64 for parallel execution. The [class limits](workload-admission.md#choose-the-worker-count) reserve capacity even when a class has no demand. At eight workers, four serve ordinary and hot traffic together, one serves quiet traffic, one serves provider traffic and two serve background work.

Read these fields under `concurrency` in both reports.

| Field | Meaning |
| --- | --- |
| `workers` | Requested limit on offers in one batch, including inspections |
| `pool_width` | Parallelism reported by Blood's task pool, independent of the request |
| `batches` | Number of groups joined, including singletons |
| `widest` | Largest number of offers selected together |
| `peak_overlap` | Most measured offer intervals active at one instant |

Check `peak_overlap <= widest <= workers`. The [runner](../../adapters/qualification/parallel.blood) times each job from before preparation or inspection through the result, including any waits inside the job and confirmation. It counts the start and excludes the end, using elapsed microseconds. Equal endpoints contribute nothing. A wide batch can have little overlap. A peak above one establishes overlap of job intervals only. It cannot establish simultaneous database writes, CPU utilization, tenant isolation or production throughput.

## Follow a due offer

Serial execution waits for each release and runs one job inline. Parallel execution waits for the earliest pending release and takes a [window](../../adapters/qualification/due.blood) of up to 64 offers already due. The coordinator drains this window before collecting newly due work. Deferred offers keep their place and [original deadlines](workload-report.md#check-the-prospective-deadlines).

Each [batch](workload-batches.md#preserve-company-order) uses a company at most once. A swarm read or broadcast also reserves its peer. Each job takes the scheduled company's fixture and delivery counters and returns them at the join. Directory reads and broadcasts count once under their scheduled company. Shared directory work and effects on peers can extend beyond that attribution.

The coordinator waits for the entire batch, then records results in release order when the window closes. A fatal result stops further batches. Already selected jobs can still finish. The first stop in release order supplies the reason. If a reply is lost, the pilot never retries the command.

For example, suppose the first two commands target one company and the third targets another. The first and third run together. If the first loses its reply and the third succeeds, the first counts as unresolved, the deferred second drops and the third keeps its success. That gives three offers and two attempts.

- An unsent command counts as `dropped` with zero attempts. An unfinished unchanged inspection counts as `missed_inspections`.
- A preparation failure counts as an attempt without command admission. A refusal counts as `rejected` and allows further batches. A lost reply counts as `unresolved` and can conceal a committed change.
- A [delivery poll](workload-worker.md) and any immediate completion share one attempt. A joined job alone earns no [success credit](outcomes.md#interpret-a-summary).

## Check joined results

```sh
blood test tests/qualification/parallel.blood tests/qualification/joined.blood --engine native
blood test tests/state/qualification/parallel.blood --engine native
```

Require an exhaustive `Proved` result for [JoinedOffers](../../tests/state/qualification/parallel.blood) over 64 states and 768 transitions. Use the first three of five smoke commands in one distributed second, seed 42. Each can be unsent, successful, lost or refused. Check that a gap without a loss fails before the cursor advances. With a loss, preserve every joined result, drop the unsent work and account for all five commands without retries.

The [native scenarios](../../tests/qualification/parallel.blood) cover worker arguments, due times, deferral, the 64-offer boundary, gaps and overlap arithmetic. The [joined trial](../../tests/qualification/joined.blood) releases a 24-slot window with seed 19056. One company is missing its site. Even when that preparation fails, the other company’s alarm and pending delivery must remain observable. Check one setup failure, one successful offer, 21 dropped offers and one missed inspection. [Snapshot checks](workload-snapshot.md) exercise a busy confirmation reader separately.

The model uses synthetic observations from one company. It excludes [company selection](workload-batches.md#what-the-checks-establish), task execution, clock accuracy, storage contention, actual commits and measured performance.
