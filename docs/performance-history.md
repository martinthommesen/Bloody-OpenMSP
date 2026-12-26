# Keep performance summaries

Use summaries to follow a measurement after its individual readings expire. A raw series with a 30-second collection cycle and 120 readings covers about an hour of continuous reporting. Keeping 168 hourly summaries adds about a week of trends under uninterrupted collection. It does not preserve a second copy of the readings.

## Choose a retention policy

In **Monitoring → Add monitor** or **Settings**, set **Summary interval (s)** and **Retained segments per measurement**. Leave both fields blank to keep only raw history. Saving a change starts a new monitor revision. Open **History → Open revision** to inspect the previous policy.

API clients put `summary` alongside `interval_secs` and `measures` in the [monitor profile](monitoring.md#enrol-a-source).

```json
{
  "summary": {
    "bucket_secs": 3600,
    "bucket_limit": 168
  }
}
```

| Setting | Bounds |
| --- | --- |
| Interval | At least the collection interval and at most 2,678,400 seconds (31 days) |
| Segments per measurement | 1–366 |
| Segments per revision | Number of measurements × segments per measurement ≤ 4,096 |

A segment contains the observations from one collection period within one UTC interval. Intervals begin at multiples of `bucket_secs` since the Unix epoch. A measurement at exactly the boundary starts a new interval. Suspending and resuming a site starts a new collection period. Its next reading starts a separate segment even if it falls inside the previous UTC interval.

No record is allocated solely because time passed. An empty interval therefore consumes no capacity. Collection restarts can use several segments in the same interval. Choose the limit by **observed segments** and allow for restarts. A new policy applies to new observations. It cannot reconstruct discarded samples.

## Interpret the evidence

Open **History → Summary history** and choose a measurement. The chart plots one range bar and mean per segment in time order. Segments take equal horizontal space. A cross marks an interval with observations but no numeric reading. Dashed markers call attention to long gaps, missing values or resets. Check the dates and the newest-first table before drawing conclusions about elapsed time.

- Gauge means weight each numeric observation equally. Counter means divide the total valid change by the total elapsed seconds of the corresponding rates. A change of 21 over four seconds followed by 11 over seven seconds gives `32/11` units per second. Averaging the two displayed rates would overweight the shorter interval.
- A counter rate belongs to the interval containing its final **observation time**. Keep its full elapsed time even if the baseline fell in an earlier interval. Baselines, absent readings and discontinuities contribute no rate. A resumed site needs a fresh baseline.
- The acquisition gap compares successive observation times. An over-cadence count records gaps longer than one scheduled cycle. It cannot establish how many unreported samples a collector took.
- Receipt lag is the delay from observation to server receipt. A stale boundary occurs when receipt of the current sample is at least the freshness limit after the previous observation. Two samples acquired five seconds apart can cross a 20-second freshness boundary when the second reaches the server 15 seconds late.
- Raised and cleared counts reflect actual alarm transitions. Active sample counts describe the alarm at observation time. They do not measure outage duration, service availability or contractual performance.

No value is inferred for a silent interval. `empty_buckets_before` counts whole UTC intervals skipped before a later observation. `epoch_changed` records a change from the prior observed collection period, including across a long gap. If a site resumed repeatedly without reporting, only its last resume time is available. Check the site’s history for intervening changes. On a current revision the workspace warns when collection is paused, stale or waiting for the first observation after a resume.

## Read the API

As an authorized operator or administrator, call [GetPerformanceHistory](reference/performance.md#getperformancehistory).

```json
{
  "monitor_id": "monitor-id",
  "profile_version": 1,
  "metric_key": "temperature",
  "view": "SUMMARY",
  "page": { "page_size": 24 }
}
```

The default view remains `RAW`. Summary mode requires an enabled summary policy on the requested revision. Each `buckets` entry has the UTC interval start, collection epoch, first and last observation, last receipt, gap counts, alarm counts and `stats`. Statistics use the exact [window representation](telemetry.md), with extrema as rates or gauges and the mean as `whole + remainder/divisor`. Only the most recent segment can still receive samples.

Pages are newest first. `since` is an inclusive Unix second. The response includes a whole segment if its last observation is at or after `since`. Check `first_observed_at` for earlier samples included in that segment. `truncated` is true when an evicted observation could have matched the filter. `evicted_through` records the last discarded observation. The page token is an offset. New samples, new segments or eviction can change a later read, so refresh from the first page before comparing a live series.

## Storage and checks

The [accumulator](../domains/telemetry/summaries/) uses Blood’s `std.bigint.BigInt` temporarily. At most one observation per second enters a segment. A sum of at most 2,678,400 unsigned 64-bit values fits in two limbs. Only the exact quotient, remainder and divisor are persisted for the mean. Chart coordinates are scaled for display. The table preserves the fractions.

The [ring](../domains/monitoring/summaries/) keeps one head per active measurement revision and up to the configured number of reusable slots. Each accepted observation writes one slot and each rollover also writes the head. Updating a segment does constant work relative to the retention count. Listing scans at most 366 retained slots. Resolving an archived monitor may scan older revisions. The journal, other revisions, database serialization and transport have separate storage and runtime costs. A profile’s retention limit does not bound the entire store.

Push, frame and poll receipts all apply summary changes in the transaction that saves the raw reading. A retry that contributes no new measurement leaves both histories unchanged. A rejected write discards provisional updates. The head must match the latest raw observation and the numbered slot it references. Never repair a mismatch by inserting a fabricated reading.

```console
BLOOD_NO_VERDICT_CACHE=1 blood test tests/performance tests/state/performance tests/telemetry tests/state/telemetry tests/monitoring tests/state/monitoring tests/workspace/monitoring tests/state/monitoring_ui tests/shadow/gateways --engine native
```

[Scenarios](../tests/performance/) exercise eviction, exact arithmetic, acquisition versus receipt, source changes, HTTP controls, poll sweeps and retries. [Post-quantum loopback gateways](../tests/shadow/gateways/) exercise both interface formats using synthetic reports. The [state checks](../tests/state/performance/) require exhaustive `Proved` results and exact nonempty counts.

| Model | Finite scope and invariant | States | Edges |
| --- | --- | ---: | ---: |
| BucketMath | Both measurement kinds and all triples of eight input classes agree with full-window recomputation after each step | 1,024 | 25,600 |
| HistoryRetention | Two kinds, three capacities and seven mutations preserve authority over each retained slot, ordering and rollback | 42 | 462 |
| HistoryOptions | Two monitor sizes and thirteen form variations exercise limits, authorization and HTTP retries | 26 | 364 |
| HistoryDisplay | Three readers see only the permitted evidence across eleven collection, revision and paging states | 33 | 462 |
