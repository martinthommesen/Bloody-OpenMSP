# Measure service reliability

Track how often a customer's delivered service meets its objective, including the intervals when a sensor or collector went quiet. Choose a delivery such as redundant internet access, vaccine storage or order processing. A failed component can leave the service available. The [service map](service-map.md) and active response policy determine what a given assessment means for that delivery.

A reliability objective counts **sampled intervals**. It does not estimate exact minutes of downtime, exclude maintenance, assess financial credits or change the [response and resolution clocks](agreements.md) for individual incidents. Only one period can run on a delivery at a time. Keep separate evidence for agreements that use other measures.

## In the workspace

Open **Services**, select the site and delivery, then choose **Reliability**. The default report covers today and the preceding 27 days in UTC. Choose **Objective history** to open a previous period. Set the first and last day for a range of up to 366 days. **Update dates** recalculates the range using complete intervals.

Use **Download CSV** for one row per reported UTC day. Each row carries the site, service, objective and revision along with the policy, measurement counts and outcome. Rates in the file use parts per million. For example, 999000 represents 99.9%. The download checks your current site permissions again. It omits staff notes, causes and monitor identities.

An administrator can start a period on a delivery with active response tracking. Enter the interval, availability target and minimum coverage. Both percentages accept up to four decimal places. For a service that must keep a backup available, choose **Count reduced redundancy as a failure**. Enter a reason, confirm and choose **Start objective**. To stop measuring, open **End this period** on the latest objective. Ending it keeps the recorded evidence.

## Start a period

1. [Enable response tracking](impacts.md#enroll-a-delivery) on the current delivery revision. Verify the expected paths and thresholds. Select a measurement interval that the feeds, worker and store can sustain.
2. Call [ListServiceObjectives](reference/reliability.md#listserviceobjectives) for that service and site. Retain the list revision even after a previous objective ended.
3. As an administrator, call [StartServiceObjective](reference/reliability.md#startserviceobjective) with a new idempotency key. This example targets 99.9% service availability with at least 99.5% known coverage. A surviving path still counts as available.

```json
{
  "site_id": "site-id",
  "service_id": "delivery-id",
  "service_version": 1,
  "expected_version": 0,
  "policy": {
    "interval_secs": 60,
    "target_ppm": 999000,
    "minimum_coverage_ppm": 995000,
    "require_redundancy": false
  },
  "reason": "Measure checkout availability throughout the new term",
  "idempotency_key": "checkout-term-start"
}
```

4. Keep [worker timers](worker.md) running. Affected monitor updates, periodic assessments and manual `AssessServiceImpacts` calls supply evidence. A tick evaluates the latest **still fresh** evidence, so several ticks can reuse one measurement. A long freshness window hides acquisition gaps. Size it independently of the objective and [verify the sources in parallel](shadow.md).

Once a synthetic measurement period has ended, [compare the customer outcomes](service-exercises.md) with your independent timeline of faults, notices, investigations and recoveries.

## Read the result

Call [GetServiceReliability](reference/reliability.md#getservicereliability) with the site, service and objective IDs. Customer accounts need current view access to that site. Their report omits causes, measurement identities, staff and administrative notes.

Intervals align to UTC midnight. An assessment belongs to its server processing interval. A late poll cannot fill a historical gap. A clock rollback behind the last recorded interval blocks reporting and closure until the clock catches up. The open interval is excluded until it closes. The report shows only the days intersecting the period. The total recomputes the fraction over all complete intervals, so a partial day has the appropriate weight.

| Field | Interpretation |
| --- | --- |
| `expected` | Complete scheduled intervals in the selected range |
| `counts.healthy` | An unaffected service, including a healthy path pending formal recovery verification |
| `counts.reduced` | Service remains available with less protection. Counts as bad when `require_redundancy` is true |
| `counts.impaired`, `counts.outage` | Service degradation or failure. Both count as bad |
| `counts.unknown` | An assessment could not establish the outcome, including stale evidence or a changed service revision |
| `missing` | No assessment in the interval |
| `coverage_ppm` | Known good and bad intervals as a fraction of all expected intervals |
| `worst_ppm`, `best_ppm` | Good fraction with all unresolved intervals counted as bad, then as good |
| `allowed_bad` | Whole intervals the target allows to fail, rounded down |

Rates are integer parts per million, rounded down. Repeated checks count once per interval. A confirmed failure takes priority over uncertainty, which takes priority over apparent success. Uncertainty never erases a known failure. The report uses `PENDING` until one complete interval exists. It returns `MISSED` when known failures exceed the budget, `MET` when the conservative result meets the target and the minimum coverage, and `INCONCLUSIVE` otherwise.

For example, 100 intervals at a 99% target allow one failure. With 98 good, one bad and one missing, the true fraction could be 98% or 99%. The result is inconclusive. Two known failures establish a miss even if every remaining check succeeded. At least 99 good intervals meet the target if the coverage requirement is also satisfied.

## Change or end the measurement

An objective pins the service revision. If it changes, later assessments of that revision mismatch count as unknown even after reenrollment. Disabling assessment causes gaps. End the old objective explicitly and begin the next one after its last interval. [EndServiceObjective](reference/reliability.md#endserviceobjective) uses the objective revision. Starting its successor uses the list revision. A change made during an interval cannot discard an observed failure in that interval. Periods cannot overlap.

The [domain](../domains/reliability/) stores compact counts per day and the worst assessment in the latest sampled interval. [The adapter](../domains/assurance_objectives_assessment.blood) writes a change when this evidence advances. [The tests](../tests/reliability/) cover midnight, retries, mixed evidence, revoked grants and changes to the delivery. The distinction between good events and total events follows the [Google SRE Workbook on implementing SLOs](https://sre.google/workbook/implementing-slos/).
