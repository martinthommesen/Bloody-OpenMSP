# Compare monitoring runs in the workspace

Open **Monitoring → Parallel runs**. Use synthetic feeds in a disposable company. The workspace collects evidence and records a review. No action here changes production routing, promotes a monitor or disables alerts.

## Check company coverage

Choose **Evidence coverage** to see which conditions need a new exercise. Start with the company totals. The list can focus on a selected site, monitor or result. The totals still include every site, even one that has never run a comparison.

- Each availability or performance threshold counts once. A disabled monitor or suspended site cannot supply a passing condition. A site with no thresholds contributes one gap. Informational measures have no alarm to compare and appear only in their own count.
- The latest reservation of the current monitor revision and measurement must use it as a candidate. A replacement revision starts without evidence. A new exercise supersedes the old one even if it was cancelled or reserved the measure as a reference.
- The whole run must pass, receive independent confirmation and keep all of its bindings current. Choose **Inspect comparison** to trace a condition to its intervals. Use **Plan a comparison** to cover a missing candidate.
- The defaults require a reported reference, an hour or more of observation and a run ending less than seven days ago. For a short lab exercise, set **Minimum run** to its duration. Choose **Reported or enrolled** to include both kinds of reference. Two enrolled feeds share the same evaluator. A reported feed needs separate verification of how its data was collected.

These are [read-time criteria](reference/shadow.md#getshadowcoverage). They do not change sealed reports. For example, a warehouse with two alarms and a clinic without a monitor have three conditions to address. Confirming both warehouse alarms leaves the clinic gap visible even while viewing only confirmed rows.

## Check a delivery

Open **Services**, choose a site and delivery, then select **Monitoring evidence**. Owners, company administrators and operators can inspect the [delivery and all its dependencies](reference/shadow.md#getservicemonitoringevidence). A service that uses two carriers can stay online with one working circuit. Both circuits still need evidence. A supplier can share its current health without giving anyone access to its monitoring records.

Use **Change evidence criteria** to select the minimum run, maximum age and reference type. The defaults match [company coverage](#check-company-coverage). The selection applies only to this view. Pages keep these criteria. Every request checks current authority, support scope, measurements and evidence again.

| What to inspect | What to do |
| --- | --- |
| Response tracking | Enable tracking on the current [delivery revision](impacts.md#enroll-a-delivery). Follow an open impact to verify recovery. |
| Sign-off | Follow the link for each affected site. Resolve [support blockers](readiness.md) and obtain sign-off on the actual signal. An approved scope can exclude a new input. |
| Health and measurement | Review every input, including standby members. Refresh stale observations after equipment changes or maintenance. Rebind a changed monitor. A node whose health comes entirely from other inputs needs no separate monitor. |
| Confirmed conditions | Inspect each availability and performance condition on the bound revision. Informational values do not count. A confirmed run that began at or before the last path change stays visible. Repeat it against the current path. |
| Suspended sites | Ask an administrator to check the suspension. The count covers hidden inputs. The page omits their names and links. |
| Supplier checks | Check the supplier’s own parallel run separately. A [shared signal](sharing.md) can never establish that its supplier tested the collector independently. |

**Local evidence complete** requires current response tracking, no open impact, sign-off on every input and a healthy path. The path must have at least one local alarm condition. Every condition must have a current confirmation under the selected criteria from a run that began strictly after the last path change. A suspended, external or unmeasured input always prevents this result. The last change considers revisions throughout the path and evidence boundaries from equipment and maintenance.

The report counts each node once, even when several routes use it. `totals.nodes` includes the delivery itself. `unsigned`, `unhealthy`, `external` and `unmeasured` count affected active nodes. A node can need more than one check. `conditions`, `confirmed` and `before_change` count alarm conditions. `before_change` is a subset of `confirmed`.

A local pass cannot authorize production cutover. Verify [customer impact and recovery](service-platform.md#run-the-synthetic-scenarios), agreement permissions, notice delivery and the rollback plan separately. A new run can invalidate the result while this page is open.

## Plan one run

1. A company administrator or provider owner chooses **Plan a comparison**, then an active site. Choose a monitor with a threshold. Enroll a [monitor](monitoring-workspace.md) first if the measurement is missing.
2. Enter a short key for the service condition. Select the candidate measurement by name, metric and revision. Check the resource URI and source identity.
3. Choose the reference for that condition. Both choices require separate worker identities and feeds.

   | Choice | Use it to check | Verify separately |
   | --- | --- | --- |
   | A second enrolled monitor | Whether adapters such as IETF and OpenConfig agree on the same service condition | They use the same Blood evaluator. A shared implementation error could affect both. |
   | Reported reference | Whether a separate producer’s reported transitions agree with the candidate | Collection independence, interpretation of measurements and trust in the external producer |

   A reported reference requires the exact worker actor, stable external feed ID, positive revision and metric key. The worker must send a [reference observation](reference/shadow.md#recordshadowevidence) for each interval. The form neither connects to devices nor accepts credentials.

4. Use **Add pair** to include another condition at the same site. Choose between 1 and 32 pairs. Every enrolled series needs the same cadence. Keep each worker and each feed on one side throughout the run. The [matching rules](shadow.md#choose-a-reference-for-each-entity) apply separately to each pair.
5. Choose a UTC start, complete intervals, minimum duration and timing limits. Leave time to arrange both streams. Schedule a quiet period, an impairment and a recovery long enough for both alarm policies. At least three intervals are required. The total number of pairs multiplied by intervals cannot exceed 4,096.
6. Review the bindings, then choose **Schedule comparison**. A conflicting reservation or a changed revision requires a fresh selection. Save the run link for the person sealing the result and the independent reviewer.

### Match two enrolled workers

When two or more workers supply eligible measurements, **Match two workers** can fill a draft in one step. Choose the candidate, the reference and one collection interval. Optionally paste an exact resource URI to narrow the selection. Choose **Match measurements**.

A proposed pair needs one measurement on each side with the same resource URI and metric key, distinct feeds and [compatible thresholds](../domains/shadow/workflow/bindings.blood). Duplicate keys for one resource on either side exclude that pair. Review the unmatched counts. A count covers only the eligible measurements at the selected cadence and scope. More than 32 pairs requires a narrower selection or a manual plan.

Inspect the resource, metric rules, revisions and workers in the draft. Give each condition a recognizable name. For different key names, additional pairs or a reported reference, choose **Edit measurements**. Only **Schedule comparison** reserves the feeds. OpenMSP checks the selected revisions again at that point.

## Follow the evidence

Choose a run across all sites, narrow it by status or open the runs for a particular monitor. Received counts show which scheduled observations arrived. The sealed assessment determines how many intervals were usable. A late submission, duplicate or conflict can make a populated interval unusable.

Open a condition for its timeline. Each row represents one scheduled interval, even when neither stream reported. The chart shows the current page in time order. The table gives the same readings with observation and receipt times, signal and alarm notice. A missing reading cannot establish recovery. A baseline or counter reset is distinct from a healthy reading. The table marks empty intervals as missing once the last on-time receipt could have arrived. An actual late submission may still appear before the run closes. Cancelling leaves unfilled slots marked as uncollected. Use the linked measurement revision to inspect retained history. The bounded history may expire before the sealed evidence.

| Stage | Next action |
| --- | --- |
| Scheduled or observing | Watch the observation window. An administrator outside both streams may cancel before the end with a reason. Cancellation retains prior evidence and produces no verdict. |
| Awaiting receipts | Let the receipt budget expire. No new observation interval begins here. |
| Ready to seal | A staff member outside both streams chooses **Seal report**. A failed or incomplete comparison can still be sealed. |
| Awaiting review | A different staff member who neither opened nor sealed the comparison and supplied neither stream inspects the results. |
| Reviewed | Use the decision and evidence reference to trace the outcome. To retry, create a new comparison. |
| Cancelled | Inspect the actor, time, reason and captured evidence. Start a new run to collect new evidence. |

## Review a report

Inspect every condition and its reference mode. Check coverage, false positives, missed impairments, clock skew, matched transitions and maximum detection and recovery delay. Coverage measures paired evidence. A candidate that detects a failure one five-second interval after the reference can achieve 100% coverage and still fail a two-second limit. Use **First issue** to jump to the affected slot. A false negative counts an interval with an impairment only on the reference side. A false positive counts an impairment only on the candidate side. A passed assessment still describes only the specific scheduled exercise.

A reviewer may **Confirm** a passed report while all original bindings remain current. Use **Investigate** to record follow-up for any result. A changed monitor, suspended site or resumed collection epoch can prevent confirmation after sealing. The original report stays intact.

Record a reason and an evidence reference such as `review/42`. The reference must start with an ASCII letter or digit. It may contain letters, digits, slash, period, underscore and hyphen, up to 160 bytes. No link is opened.

## Verify a change

Use the [native comparison rules](shadow.md#verify-the-rules), [workspace scenarios](../tests/workspace/parallel/) and [state checks](../tests/state/parallel/). Run the focused suites from the package root.

```console
BLOOD_NO_VERDICT_CACHE=1 blood test tests/workspace/parallel tests/state/parallel tests/shadow tests/state/shadow --engine native
```
