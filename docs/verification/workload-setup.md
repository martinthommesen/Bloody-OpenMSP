# Measure workload setup time

Run the [one-second smoke pilot](workload-pilot.md#start-with-one-second-of-demand) and keep its JSON report and exit status. Use `setup_us` to see how long the [runner](../../adapters/qualification/mixed.blood) spent preparing the entire dataset before the first offer. Add the six values in `setup_phases_us`. They must equal `setup_us` exactly.

## Read the six phases

Each phase starts where the previous one ended. A value covers all companies together, even when several workers will dispatch offers.

| Field in `setup_phases_us` | Work included |
| --- | --- |
| `initialization` | Create the trial report and initialize the fresh encrypted store. |
| `authority` | Start the simulated clock, validate the layout, install each company and its approved shift, and prepare the ticket schedules. |
| `history` | Run each historical ticket command and check the final ticket and timeline. Confirm all companies finished. |
| `equipment` | Advance to the baseline. Install sites, inventory, teams and monitors, then prime and verify monitor frames as each batch fills. |
| `commerce_swarm_delivery` | Advance to the trial epoch, prepare each commercial account, swarm and delivery route, and check the assembled companies. |
| `sessions` | Assign each company to a session, record the worker pool width and read the initial store size. |

The [installer](../../adapters/qualification/dataset.blood) advances business time through 90 days of history. The [timing calculation](../../adapters/qualification/setup_phases.blood) uses the host monotonic clock throughout. It checks each boundary in nanoseconds, converts cumulative elapsed time to whole microseconds and subtracts adjacent readings. A short interval can therefore contribute zero.

This synthetic report fragment illustrates the arithmetic. Its values come from the [native test](../../tests/qualification/setup_phases.blood).

```json
{
  "setup_us": 26,
  "setup_phases_us": {
    "initialization": 1,
    "authority": 3,
    "history": 5,
    "equipment": 8,
    "commerce_swarm_delivery": 0,
    "sessions": 9
  }
}
```

A missing boundary, a backwards clock, a setup interval of 48 hours or more, or a mismatched total stops the pilot before dispatch. Keep the diagnostic and exit status. Discard an incomplete fixture and use a fresh invocation. A [later stop](workload-pilot.md#interpret-a-stopped-trial) can still have complete setup timings.

## Compare runs

`elapsed_us` starts from a new clock reading after the setup checks. `timings.preparation` covers individual offers during execution. Keep that cost separate from installing the fixture. Argument checks, creating the private directory and key, final reconciliation, cleanup and output fall outside the setup interval.

Compare repeated runs with the same revision, build flags, host limits, storage, workload and seed. Check the [dataset](workload-dataset.md) and verified outcomes before comparing phase times. A long phase tells you where to profile. Its elapsed time alone cannot distinguish database work, CPU use or scheduling delays.

## Check the calculation

From the checkout root run the following [native tests](../development.md#build-and-test).

```sh
blood test tests/qualification/setup_phases.blood tests/state/qualification/setup_phases.blood --engine native
```

Require `Proved` with 24 states and 240 edges for the [setup model](../../tests/state/qualification/setup_phases.blood). Each action selects one of six endpoints or one of four readings. An intact reading or a tie with the preceding boundary must produce the expected fields and exact total. A missing reading or a reversal by one nanosecond must fail. Each selection can repeat or return to the intact sequence.

The native examples also check cumulative rounding near the largest unsigned timestamp, all endpoints equal and the two-day limit. The model checks the report calculation on constructed samples. It excludes host clock accuracy, database operations, complete fixture installation and the timing of live offers. Check the actual phase fields on a [fresh pilot run](workload-pilot.md).
