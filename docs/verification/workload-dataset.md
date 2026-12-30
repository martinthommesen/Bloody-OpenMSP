# Prepare the workload dataset

All companies in one trial share a single disposable encrypted v25 store. The [mixed pilot](workload-pilot.md) creates and cleans up its own store. For a custom Blood harness, follow the setup below. Start a fresh store for each trial. Keep the inventory, history, UTC start and seed fixed when comparing placements.

## Choose the population

Select a [named workload](workloads.md#select-the-load) or one of the two reduced pilots. Both reduced cases use five sites per company, four measures per monitor and a 60-second period. `smoke` uses Small’s distributed placement, five interactive offers per second and two edges per inventory record. `paired` uses either placement, 20 interactive offers per second and Medium’s three edges per record. Report both separately from the full sizes.

| Population | Companies | Inventory sites per company | Historical tickets per company | Monitors per site | Baseline frames per company |
| --- | ---: | ---: | ---: | ---: | ---: |
| Reduced smoke | 1 | 5 | 50 | 1 | 1 |
| Reduced paired | 10 | 5 | 50 | 1 | 1 |
| Small | 1 | 30 | 300 | 10 | 3 |
| Medium | 30 | 100 | 1,000 | 10 | 8 |
| Reference | 300 | 300 | 3,000 | 10 | 24 |
| Stress | 1,000 | 500 | 5,000 | 20 | 79 |

## Check store capacity

A short prefix still requires the complete selected population. Budget space for all companies, setup history, receipts and temporary files. The [v25 writer](../../adapters/database/partitions.blood) stores each company's active partition as one text value even after separating journal segments and receipt pages. The pinned bsqlite [binding check](https://github.com/anomalyco/blood/blob/f3fc22cb0beab5bef698feaf274a7d472deb61af/pkg/bsqlite/session/statement/exec.blood#L159-L166) rejects a value over [64 MiB](https://github.com/anomalyco/blood/blob/f3fc22cb0beab5bef698feaf274a7d472deb61af/pkg/bsqlite/tree/btree.blood#L8-L9). The [Base64 envelope](../../kernel/encryption.blood) leaves less than 48 MiB for the serialized partition. This limit applies to each value regardless of free disk space.

For example, assume 2,048 serialized bytes per inventory record and 256 per directed link. One Reference company would need `30,000 × (2,048 + 3 × 256)` bytes, about 112.64 MB after Base64 encoding, before other state. This estimate exceeds the binding limit. It does not measure the generated fixture's actual size. Check actual setup separately and record any failure without substituting a smaller dataset under the same name.

## Build the shared store

1. Pick a UTC epoch in whole seconds, such as `1800000000`. The trial must fit in its starting UTC month. Initialize a fresh disposable store with a new random key. Set the simulated clock to exactly 90 days before the epoch. Use the same store and key throughout. Start execution at the epoch the setup clock reaches.
2. In the `openmsp` namespace, call [`prepare_trial_companies(path,secret,p,start)?`](../../adapters/qualification/dataset.blood). The helper checks dimensions and time bounds before writing. It installs [each company and its reviewed shift](workload-authority.md) before the first historical ticket.
3. Expect [five historical writes per ticket](workload-history.md), oldest first. Before each round all companies must agree on the next second. Each company executes that step before the clock can advance to the next one.
4. At one period before demand, each [inventory site](workload-sites.md) receives 20 assets and 80 nodes, its links, one [team](workload-teams.md) and its monitors. Each [baseline frame](workload-telemetry.md) covers at most 128 consecutive monitors in one company, including any final partial frame. The saved sample count must match the frame width times the measure count. Keep each company’s equipment with its ticket history when advancing to the epoch.
5. At the epoch, install the [commercial records](workload-commerce.md), [swarm](workload-swarm.md) and [delivery route](workload-delivery.md). The swarm adds three tickets per company beyond the historical counts above. The prior observation can fall in the preceding month. Setting up commercial records at the epoch puts the allowance in the correct month.

The result is ordered by customer. Use each company’s zero-based site, team and monitor indices. Ticket bindings are oldest first. Use the ticket runner for rank lookup. Prepare approvals and additional purchases on demand. Start measurement only after the whole dataset returns with the clock at the epoch.

Each command commits separately. On failure, stop and discard the incomplete fixture. Retain the revision, plan, host limits and diagnostic separately. Never measure or resume a partially installed population. The pilot attempts to remove its private store even after a failure, so capture its [report and exit status](workload-pilot.md#interpret-a-stopped-trial) outside that directory.

## Check the setup

```sh
blood test tests/qualification/dataset.blood tests/state/qualification/dataset.blood --engine native
```

The [native tests](../../tests/qualification/dataset.blood) check malformed dimensions and clock skew before a write, two companies through their first ticket, and the reduced equipment, commerce, swarm and queue setup in a separate store. They check that a skipped step or a duplicate company in the history leaves the store and clock unchanged. They verify a baseline through the scheduled history read. These checks omit the complete 50-ticket smoke run.

Require `Proved` for the [model](../../tests/state/qualification/dataset.blood) across 70 states and 1,330 edges. Each step selects one of five populations or one of 14 input conditions. Check the ordinary epoch, a month boundary, a clock one nanosecond past the baseline and eleven invalid dimension or time choices. Valid layouts preserve every record, ticket and monitor count. The first appointments agree for up to two companies. A history assigned to the wrong company fails even when the appointment times match. The newest ticket fits before the baseline and advancing to the epoch is repeatable. Rewinding fails without moving the clock. Selecting the intact input restores acceptance.

The model covers the reduced smoke case and the four full sizes. It excludes the reduced paired population, persistent I/O, concurrent execution, full installation, interrupted commands and measured capacity. A verified layout alone cannot establish that a host can install or sustain its workload.
