# Compare customer outcomes in a service exercise

Two collectors agreed that a carrier failed. Did the backup keep the warehouse online? Did the cold store get an outage case and a recovery notice? Check those decisions separately from the [sensor comparison](shadow.md). A service exercise compares an independent, caller-supplied expectation with recorded outcomes. It uses synthetic data in a disposable installation.

To compare recorded responder pages with a proposed rule instead, [replay alarm grouping in shadow mode](alarm-grouping-shadow.md). Check each fault's detection time before counting duplicate pages.

To replay the current and proposed **response policies** on the same historical evidence, [compare one response rule](response-comparison.md). This is separate from scoring recorded events against an independent expectation.

## Run a controlled exercise

1. Prepare the expected timeline before injecting faults. Use the service design, agreed responsibilities, customer permissions and an independent observation of the scenario. Keep the original file with the run record. The application cannot establish who wrote it or whether the observation was independent.
2. Enroll a [delivery](impacts.md#enroll-a-delivery), obtain the required [sign-off](readiness.md) and review [automatic action policy](assurance.md). Start a separate [measurement period](reliability.md) on the current delivery. Use one period per affected service. Use whole UTC intervals; the comparison requires an ended, nonempty period of at most seven days.
3. Assess the healthy baseline, the injected faults and the recovery. Leave time for any recovery hold and a fresh reading from each required path. Include a control where a surviving alternative prevents an outage. Keep [worker timers](worker.md) running and check actual collection times. Repeated assessments can reuse a still-fresh observation.
4. End the period while inside its final interval. Wait for the exclusive end time. The comparison includes all completed intervals, including quiet ones. It never switches monitoring, edits an incident or issues a notice.

## Compare in the workspace

As an operator, open the service, choose **Reliability** and select the ended period from **Objective history**. Choose **Compare exercise**. If the choice is missing, check your role, the end time and the seven-day limit.

1. Match the service revision, interval length and full period to the plan you prepared. Date filters affect only the reliability view.
2. Enter the expected number of intervals in each condition. Their sum must equal the number of intervals in the period. Set the allowed delay in whole seconds.
3. Enter the expected events, one per line. Use the names shown on the form or the command names below. Start each line with a time in seconds and a space. Leave the timeline blank for an exercise with no expected events.
4. Choose **Compare outcomes**. Check the evidence gaps first. Compare the interval counts, then check the first different event and review everything after it. The comparison does not save the reference.

For the exercise below, use two healthy intervals, one outage interval and three seconds of allowed delay. Enter this timeline.

```text
6 Outage
6 Case opened
6 Outage notice
11 Recovered
11 Restored notice
11 Case settled
```

## Supply the reference

Call [CompareServiceExercise](reference/reliability.md#compareserviceexercise) as an authorized operator, company administrator or owner. Substitute the IDs and current measured revision. This example covers three five-second intervals with a direct outage in the second and verified recovery in the third. The policy permits a case and notices. The recovery hold is zero.

```json
{
  "site_id": "site-id",
  "service_id": "delivery-id",
  "objective_id": "objective-id",
  "reference": {
    "service_version": 1,
    "interval_secs": 5,
    "max_lag_secs": 3,
    "counts": {"healthy": 2, "outage": 1},
    "events": [
      {"offset_secs": 6, "kind": "OUTAGE"},
      {"offset_secs": 6, "kind": "CASE_OPENED"},
      {"offset_secs": 6, "kind": "OUTAGE_NOTICE"},
      {"offset_secs": 11, "kind": "RECOVERED"},
      {"offset_secs": 11, "kind": "RESTORED_NOTICE"},
      {"offset_secs": 11, "kind": "CASE_SETTLED"}
    ]
  }
}
```

Supply the worst assessment counts for all intervals. Use `healthy`, `reduced`, `impaired`, `outage` and `unknown`. Omitted categories count as zero. Missing evidence cannot count as unknown. See [interval scoring](reliability.md#read-the-result). A match to an expected outage can still miss the availability target.

List up to 128 events in commit order. Use whole seconds from the start of the period. The first second has offset zero. Equal offsets are allowed. The lag allowance defaults to zero and cannot exceed one measurement interval or 300 seconds, whichever is shorter. An early event always differs.

| Evidence | Event kinds |
| --- | --- |
| A change of impact state | `UNCERTAIN`, `REDUNDANCY_LOST`, `IMPAIRED`, `OUTAGE`, `VERIFYING`, `RECOVERED` |
| A new investigation | `REVIEW_OPENED` |
| A monitoring case | `CASE_OPENED` |
| A published notice | `OUTAGE_NOTICE`, `IMPAIRED_NOTICE`, `RESTORED_NOTICE` |
| A case decision recorded after recovery | `CASE_SETTLED`, `CASE_HELD`, `STAFF_SETTLEMENT` |

For a backup test, expect `REDUNDANCY_LOST` followed by `REVIEW_OPENED`. Check the interval count under `reduced`. Include a recovery transition once all paths are healthy. Leave out case and notice events when no action was authorized. To test a quiet control use an empty event list and a positive interval count.

## Read the result

- **Matched** means the interval counts and every event agree within the allowance. `matched_events` counts the matching prefix. `maximum_lag_secs` is the largest delay in that prefix.
- **Different** means the counts or ordered effects disagree. Check `counts_match` and `actual_counts`. Compare the one-based `first_difference.position` with `actual_events`. The first mismatched event can be missing, extra, a changed kind, early or late.
- **Incomplete** takes precedence. Check `missing_intervals` and `gaps`. Look for an impact open at either boundary, a tracking or delivery edit, reversed time or more than 128 observed events. Split a long exercise into complete runs and collect again.

The read authenticates the company's [journal](architecture.md#journal-segments) and follows committed records, including effects in the same second. A repeated assessment with no state change adds no transition. Customer reports and private correspondence are separate. Publication establishes that a notice exists. Check [delivery receipts](notice-delivery.md) for the external outcome. The counts summarize the whole period. They cannot locate every quiet or unobserved interval. Check the source history, review discrepancies and keep a separate deployment decision.
