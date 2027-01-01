# Compare paging without changing who gets paged

Use [CompareAlarmGroupingShadow](reference/shadow.md#comparealarmgroupingshadow) to ask which recorded alarm pages a dependency rule would have kept. Check **misses and delays for each customer impact** before looking at the reduction. A page here is a recorded trigger, not an escalation, delivery receipt, human response or customer notice. The read sends nothing and saves no plan or result.

## Replay the carrier exercise

From the checkout root, run the offline [scenario](../tests/shadow/alarm_grouping.blood) on a disposable store:

```sh
blood test tests/shadow/alarm_grouping.blood --engine native --show-output
```

The [exercise plan](../tests/shadow/fixtures/alarm_exercise.json) fixes the labels, timeline and expected counts before evaluation. The test checks the four site labels against the [independent carrier key and both streams](verification/decision-carrier-answers.md) **before** raising any alarm. It replays the first minute of the 14 April 2027 10:00 UTC outage. The store loses service, the warehouse stays online on backup radio, the clinic lacks observations and both depot reports come from one probe. The last two remain unresolved. A separate cooling fault and a short repair are additional synthetic controls, not changes to the carrier contract or its maintenance exclusion.

| Recorded outcome | Existing policy | Grouping for 30 seconds |
| --- | ---: | ---: |
| Alarm pages | 14 | 7 |
| Unnecessary pages | 10 | 3 |
| Confirmed impacts detected | 2 | 2 |
| Missed / delayed impacts | 0 / 0 | 0 / 0 |
| Pages with unresolved impact | 2 | 2 |
| First detection from exercise start | 0 s | 0 s |
| Cooling fault from onset at +12 s to page at +16 s | 4 s | 4 s |

Seven duplicate store pages account for **(10 − 3) / 10 = 70% fewer unnecessary pages**, not 70% fewer total pages. The warehouse page, the repair page triggered at maintenance expiry (+20 s) and the late store page exactly at grouping expiry (+30 s) remain. Neither the stale clinic signal nor the shared depot observation earns savings. Changing only the cooling dependency to point at the carrier hides one incident in the proposal. The report then shows one miss, identifies the underlying alarm and withholds the percentage.

## Prepare a comparison

1. Use synthetic data and a disposable company with no external workers. Before injecting faults, record a whole-second UTC interval, the proposed policy, a unique key and onset per impact, its evidence class and the signals that belong to it. Keep the original plan. The read cannot establish who chose these labels or prove independence.
2. Rehearse the existing policy. Record the IDs from [IngestAlarm](reference/incidents.md#ingestalarm) or [ListAlarms](reference/incidents.md#listalarms). A repeated observation updates the same alarm. Enter that ID only once, even if maintenance delayed paging or the alarm has several pages. Keep an expected outage with no signal as `alarm_ids: []`.
3. Once the interval has ended, submit the labels with the real IDs. An authorized operator can post to `/rpc/CompareAlarmGroupingShadow`. A local owner can use `./openmsp call CompareAlarmGroupingShadow` with the same body. This small example shows the shape, not the full replay; replace the times and IDs for your run.

```json
{
  "tenant_id": "acme",
  "started_at": 1807696800,
  "ends_at": 1807696860,
  "policy": {"grouping_window_secs": 30, "max_depth": 2},
  "impacts": [
    {"key": "store", "started_at": 1807696800, "evidence_class": "CONFIRMED_OUTAGE", "alarm_ids": ["carrier-alarm-id", "router-alarm-id"]},
    {"key": "cooling", "started_at": 1807696812, "evidence_class": "CONFIRMED_OUTAGE", "alarm_ids": ["cooling-alarm-id"]}
  ]
}
```

For a silent-outage control, stop the [fresh local example](../README.md#try-a-private-local-database) after `CreateTenant` and run:

```sh
./openmsp call CompareAlarmGroupingShadow '{"tenant_id":"acme","started_at":1700000000,"ends_at":1700000060,"policy":{"grouping_window_secs":30},"impacts":[{"key":"silent","started_at":1700000000,"evidence_class":"CONFIRMED_OUTAGE","alarm_ids":[]}]}'
```

Expect one missed impact and zero pages in both lanes. `reduction.reason` is `ZERO_BASELINE`; there is no percentage.

## Inspect the report

- **Groups.** The rule uses only the current `DEPENDS_ON` projection and recorded alarm and maintenance evidence, not the labels. It visits alarms by raise time, then ID. A fresh upstream root still inside its window wins before distance; equal distances choose the earlier root, then the smaller ID. Each group names the root, reason and exclusive `window_ends_at`. Each member gives the alarm ID, version, resource, linked work ID, recorded pages with IDs and versions, and any maintenance or dependency evidence. Follow `dependency.via` from the member toward the indicated root. A late alarm starts a new group; its dependency shows the previous expiry.
- **Kept pages.** Only automatic major or critical pages on a grouped member before the root's expiry are candidates for removal. Check `retained` on each trigger. Manual and later pages stay. A cleared alarm, stale or missing source, or active or expired maintenance remains separate. A stale path alone cannot group alarms. For overlapping suppression windows, active evidence beats expired evidence. The read considers windows covering the raise time or pinned by intake; a missing or cancelled pin requires reconciliation. Other scheduled or cancelled windows do not count.
- **Impacts.** A `CONFIRMED_OUTAGE` needs one page from its own alarms. Further pages are unnecessary. No retained page means `MISSED`; a later first page means `DELAYED`. Only removed pages at or after the retained detection count in `suppressed_duplicate_page_ids`. Per-impact `detection_secs` runs from the label onset, while each lane's `first_detection_secs` runs from the exercise start. A missing time is not zero. `PROTECTED_BACKUP` and `NO_IMPACT` require no page. `MISSING_OBSERVATIONS`, `SHARED_SOURCE_DUPLICATE` and `UNKNOWN` are unresolved, not evidence of safe removal.
- **Reduction.** Compare `baseline` and `proposed`. Divide the decrease in unnecessary pages by the baseline unnecessary pages. The result is rounded down in basis points; `7000` is the hypothesis. Zero denominator, any proposed miss (including a prior miss), a delay or loss of an unresolved page omits both `observed_bps` and `meets_hypothesis`. A measured zero is different from an omitted result. `non_alarm_pages` counts work-only pages separately.

Keep the request and response together, including `as_of` and the versions. This is a read of the **current** snapshot, not historical topology reconstruction. New assertions, expiry or a later clear can change a rerun. The store still scans company history and projects the graph; the [limits](reference/shadow.md#comparealarmgroupingshadow) bound the exercise, not the cost of reading an arbitrarily large store. The [finite checks](verification/parallel.md#compare-independent-collectors) establish neither a production reduction rate nor approval to change live paging.
