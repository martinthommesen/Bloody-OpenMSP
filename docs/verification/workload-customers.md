# Compare outcomes by scheduled company

Use `customers` in the [mixed report](workload-report.md) to see where offers succeeded, waited or went unanswered. For a [paired pilot](workload-pilot.md#choose-a-prefix-and-placement), keep size, duration and seed fixed. Compare the same synthetic company keys in the distributed and concentrated reports.

## Read a company summary

1. Select a key such as `tenant-000` under `customers`. Each value is a [TrialSummary](outcomes.md#interpret-a-summary) across all lanes. For example, `customers["tenant-000"].offered` counts that company's scheduled commands, including those never sent.
2. Check `slots`, `offered`, `inspected` and `missed_inspections`. Every scheduled company has an entry, even if no slot fell in the chosen interval. An empty entry has zero counts and no finite percentiles. A company with only unchanged inspections has slots but no command offers.
3. Compare `on_time / offered` only when `offered` is positive. Read `offered_us` alongside `success_us` to include the cost of misses. Compare retries, refusals, lag and unresolved work. Company counts sum to the top-level counts. Use the pooled report for overall percentiles. Averaging company percentiles gives a different result.

The [schedule](workloads.md#compare-placement) assigns one company to each offer. A [provider directory read](workload-observer.md) counts under its scheduled company even when the call has no tenant selector. A [swarm broadcast](workload-swarm.md) counts once under its scheduled master company. A retry keeps that attribution. This view cannot measure work done in other companies by a broadcast, the number of recipients or the cost of scanning a shared directory. Use workflow evidence to check those effects separately.

## Check attribution and cost

The [company reducer](../../adapters/qualification/customers.blood) reconstructs the selected prefix, checks that every lane is complete and resolves the original slot from the lane and ordinal. It compares the saved command, cohort and due time with the schedule and checks whether the retained attempts are compatible with the reported outcome and deadline. It rejects missing or inconsistent evidence before returning any summaries. The [rotation](../../adapters/qualification/workloads.blood) needs one distributed company or 10 to 1,000 companies so the quiet group can receive offers.

The reducer cannot recover the original proof from a classification. Unchanged inspections retain no finish time in their rows. The reducer can reject a `late_inspections` total larger than the number inspected, but cannot split that total by company. The [dispatcher](workload-dispatch.md) and business checks establish the actual outcome.

At most eight lanes of 20,000 slots and three attempts per command give upper bounds of 160,000 rows and 480,000 attempts. One pass groups copies of the retained observations by company index. Each group uses the existing summary and percentile calculations on its own rows. Grouping and temporary storage grow linearly with companies, rows and attempts, plus the cost of sorting each company's samples. Only summaries keyed by synthetic slugs remain in the output. The reducer reads no customer records or credentials.

## Reproduce the checks

From the checkout root, run the [native scenarios](../../tests/qualification/customers.blood) and [finite model](../../tests/state/qualification/customers.blood).

```sh
blood test tests/qualification/customers.blood tests/state/qualification/customers.blood --engine native
```

Require an exhaustive `Proved` result for `TrialCustomers` over 40 states and 840 edges. The model uses the first second of the ten-company paired plan with seed 42. Switch placement or select one of 20 inputs. The intact report must match rows grouped when each offer was released. The other 19 cases change completion, lane membership, plan, prefix, row identity, timing, outcome, inspection count or schedule dimensions. They must fail, and restoring the intact evidence must recover the same summaries.

The scenarios account for two directory reads and a retried broadcast in a 400-offer interactive block. They also check a sparse 1,000-company schedule, a reduced ticket fixture and 24 generated traces with seed 9601. Keep the replay token for any generated failure. These checks use synthetic observations. They exclude live dispatch, storage, cross-company reconciliation, timing accuracy, capacity and fairness under contention.
