# Review a possible repeat outage

A cooling service has failed twice. Check whether the same input was observed
failing both times, compare a next-day warning with an outage count and decide
whether to investigate. This **offline simulation** has no trained weights,
external calls or automatic repairs. Its predictions cannot establish a cause.
Use the [ordinary problem workflow](work.md#trace-a-suspected-cause) with or
without model access.

## Freeze a trial

Use synthetic records on a disposable private store. Choose one [monitored
delivery](assurance.md) with automatic cases and a [reliability objective](reliability.md)
for its current revision. Keep observations running. Staff need current operations,
site and incident access. A provider operator also needs a live assignment.
Use the same company throughout. The local [CLI](commands.md) runs as the owner named `local`.

1. Confirm that readers, workers and recovery tools use the matching build.
   Ask a company administrator to [preview and enable](model-policy.md#review-activate-and-stop)
   the settings below. Start with the current version. Include any other
   permitted evidence types the company wants to retain. One successful
   forecast consumes one shared lifetime unit. This scope alone permits
   no knowledge questions.
2. Before the day to evaluate, call `ForecastServiceRecurrence` with the
   site, delivery and objective IDs. Save `forecast_id`. The server fixes the
   cutoff at the committed evidence snapshot and predicts the **next UTC day**.
   Its start is inclusive and end exclusive. There is one trial per delivery
   and target day. Caller-supplied observations, cutoffs and results are rejected.

```json
{"model_id":"local-quote","model_version":"2","evidence_types":["service_recurrence"],"usage_ceiling":10}
```

```sh
./openmsp call ForecastServiceRecurrence '{"tenant_id":"acme","site_id":"<site>","service_id":"<delivery>","objective_id":"<objective>","idempotency_key":"cooling-day-1"}'
./openmsp call GetServiceRecurrenceForecast '{"tenant_id":"acme","forecast_id":"<forecast>"}'
```

The forecast stores the cutoff second and journal position, the window,
the selected model and policy versions, both rule identifiers and up to three recent outage
incidents from the preceding 30 days. Each citation identifies the ticket,
opening impact revision, input revision, monitor observation ID and observation, assessment and
case-report times in Unix seconds. Review the ticket and the original impact.
A later report about an earlier fault cannot revise this snapshot. An exact
retry returns the accounting receipt. Use the read command to recover
the prediction.

Eligible cases opened for a monitored outage of this delivery revision with
one directly observed failing input. Ambiguous or unsupported explanations
count as `unclassified`. This excludes customer correspondence and competing
diagnoses from the prediction. No qualifying case or more than 256 candidate
outages in a window requires manual investigation.

- `frequency_warning` asks whether at least two cited outages occurred.
- `model_warning` asks whether the most recent failed input and its revision
  match at least one other citation. Both methods target a repeat of that
  input failure. Check `matching_incidents`, `uncertainty` and `suggested_check`.
  A sparse history or a new revision can hide a real repeat.

## Decide and follow up

To dismiss a suggestion, send `ReviewServiceRecurrence` with `forecast_id`,
the latest `expected_version`, `decision` set to `DISMISS`, a visible `reason`
and a fresh `idempotency_key`. Existing cases and problems stay unchanged.

Before the prediction window starts, `ACCEPT` requires `model_warning` to be `true`.
A frequency-only warning (`frequency_warning` is `true` and `model_warning`
is `false`) cannot be accepted; use the ordinary problem workflow for manual
review. For an eligible warning, choose an open internal problem. Record the
proposed check on that problem, assign it to the person accepting the task
and set `planned_end_at` to the follow-up time at or after the window
end. [Preview and confirm the link](reference/workspace.md#previewproblemlink)
from the problem to the **first cited ticket** using `suspected_cause_of`
and both reviewed revisions. Keep other explanations in separate links.
Supply its returned link ID and both versions when accepting. A stale review
requires another look at both records. If the clock moves behind the latest
objective measurement, check the host clock before trying again. Once the
objective has reached the forecast day, moving the clock back cannot reopen
the acceptance window. Ending or replacing the forecast objective also
closes that window. An authorized retry of an earlier acceptance still
returns the recorded decision.

```sh
./openmsp call ReviewServiceRecurrence '{"tenant_id":"acme","forecast_id":"<forecast>","expected_version":1,"decision":"ACCEPT","reason":"Compare controller and independent probe","link_id":"<link>","expected_problem_version":1,"expected_target_version":2,"idempotency_key":"cooling-accept"}'
```

The accepted record retains the owner, due date, task, link and reviewed
versions. Reopen the forecast after the window and inspect coverage and
any repeat before deciding what to do. The same assigned owner and role
can record one follow-up with `KEEP`, `REVISE` or `STOP`, the current problem
version and a reference to independent evidence. The follow-up records the
window's coverage and `reported_recurrences`. A lower count does not show
that the check or another action caused it. These decisions change only the
forecast record. Use normal change approval for any intervention.
Disabling this scope blocks forecast reads, reviews and retries. Continue
tracking the problem in the service desk.

```sh
./openmsp call GetServiceRecurrenceForecast '{"tenant_id":"acme","forecast_id":"<forecast>","days":7}'
./openmsp call ReviewServiceRecurrence '{"tenant_id":"acme","forecast_id":"<forecast>","expected_version":2,"decision":"REVISE","reason":"One interval lacked evidence","expected_problem_version":1,"evidence_reference":"cooling/probe-log-42","idempotency_key":"cooling-review"}'
```

## Compare the held-out days

The read command scores the selected forecast and compares one to 31 UTC
days ending with its target day. Use `comparison.scored` as the shared
denominator for both methods. Report `days`, `no_forecast`, `pending` and
`incomplete` alongside it. Dismissed warnings still count.

| Status | How to interpret the selected window |
| --- | --- |
| `PENDING` | The day has yet to end. No partial outcome enters the totals. |
| `INCOMPLETE` | The objective ended early, monitoring missed an interval, an interval is unknown or an outage lacks a classified report. Investigate those gaps separately. |
| `SCORED` | The objective covers the day, every interval has a known result, each monitored outage has a classified case and the outage interval count agrees with classified opening assessments. |

Two outages in the same interval each need their own case opened that day.
An outage without a report counts once in `unclassified`, even if monitoring
revised that episode several times. A missed report excludes both methods.
An outage still unresolved at midnight also excludes the day, even if
monitoring repeats the same failure without a new episode. A recovery
confirmed by midnight clears that condition. During a recovery hold,
`VERIFYING` keeps the original outage open. A later recovery leaves the
earlier result intact. An uncertain reading before midnight can become a
first confirmed failure at midnight. That failure belongs to the new day.
Reviewing yesterday's continuing outage does not start another case.

For each method, `hits` plus `missed_recurrences` counts positive days.
`false_positives` plus `correct_negatives` counts the remaining scored days.
A matching observation and its case must fall inside the held-out day.
An unrelated outage counts in `other_incidents`. Several repeats in one day
count as one positive trial. Divide `total_warning_secs` by `hits` when hits
are nonzero for the mean lead from cutoff to first matching observation.
This measures available warning time. It cannot establish whether anyone
acted, an action helped, or no faults occurred between samples.

## Reproduce the synthetic comparison

Run `blood test tests/recurrence tests/state/recurrence.blood --engine native`.
The [backtest](../tests/recurrence/backtest.blood) freezes two warnings
before supplying 24 hourly frames. The branches below are independent
alternatives for the same service, each with one forecast day.

| Earlier failed inputs | Later observations | Scored days | Input match | Frequency |
| --- | --- | ---: | --- | --- |
| Chiller twice | Chiller in hour five | 1 | Hit | Hit |
| Chiller twice | Pump only | 1 | False positive | False positive |
| Chiller twice | Pump then chiller in hour five, both reported | 1 | Hit | Hit |
| Chiller twice | Pump then chiller in hour five, only pump reported | 0 | Incomplete | Incomplete |
| Chiller twice | All healthy | 1 | False positive | False positive |
| Chiller twice | One hour missing or both inputs fail together | 0 | Incomplete | Incomplete |
| Pump then chiller | Chiller in hour five | 1 | Miss | Hit |
| Pump then chiller | All healthy | 1 | Correct negative | False positive |

The paired fixture cuts off at 08:00:10 UTC on 15 January 2027. A repeat at
04:00:02 UTC the next day gives 71,992 seconds of warning. When the pump
fails and recovers first, the chiller repeats at 04:00:06 UTC, giving
71,996 seconds. Misses contribute no warning time.

The [midnight tests](../tests/recurrence/boundary.blood) follow one
interruption across two forecast days with and without a staff review.
The [recovery tests](../tests/recurrence/recovery.blood) compare a four-second
hold with immediate recovery, then repeat the same failure two seconds
after midnight. The [decision tests](../tests/recurrence/review.blood)
roll the clock back after a healthy sample and compare a new acceptance
with a retry of a decision recorded before the sample. They repeat the
check after replacing the objective on the same delivery.

The [forecast test](../tests/recurrence/forecast.blood) adds a late report
about an observation before the cutoff and reloads the prediction. The
[finite model](verification/service-desk.md#investigate-incidents-and-page-responders)
checks accounting and clock rejection. These fixtures make no claim about
accuracy, calibrated probabilities or human response times in production.
