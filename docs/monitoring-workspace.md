# Operate site monitors

Open **Operations → Monitoring** in a selected company. The [command guide](reference/performance.md) covers the same records. A provider owner, company administrator or operator can inspect technical measurements. An owner must select a company first. Only owners and administrators can change collection. A customer with site access sees the equipment summary on **Sites**.

Open **Parallel runs** to [compare two monitoring streams](shadow-workspace.md) across a scheduled exercise. Operators can inspect the evidence, seal a report and take part in an independent review. Collection and alert handling continue throughout the exercise.

Open **Maintenance** to [review booked windows](maintenance.md#schedule-from-the-workspace) for one resource, a site or the company. Check the end time before using fresh readings to verify recovery.

## Start a shift

1. Open **Firing**. Follow a monitor name to see its site, resource, collector and current signals. Select **All sites** to clear a site filter. From a site, **View monitors** limits the list to that location.
2. Open the affected measurement's **history** link. It selects the policy revision that raised this alert. Check freshness, gaps and the condition that triggered it. A stale reading can coexist with a firing alert.
3. Select **Acknowledge**, enter a short operator note and save. Include what you are checking. Keep credentials and personal data out of the note. The command records who acknowledged the condition and when. The alert remains active until the measured recovery rule is satisfied.
4. Use **Recovered** to compare the triggering and clearing readings. Check dependencies, alternate paths and customer impact before declaring an outage or closing related work.

The list and detail views use current server time on load. Refresh to see new samples or ageing data. A monitor's health can become unknown without receiving another event. A suspended site stops collection, and a resumed site needs a fresh observation.

## Check collector progress

A poll label on the monitor list describes the enrolled worker's latest attempt. The separate health badge describes measured conditions. A completed poll can contain data that has since gone stale. When pickup is overdue, **Scheduled for** keeps the original due time visible. Changing the source revision starts a separate collection cycle. Open **Signals → Collection** to compare the poll interval, lease deadline, next due time, last completion and last sample. [Inventory checks](inventory-workspace.md) and [neighbour reports](observed-links.md) use the same timing and failure categories.

| Collector state | What to check |
| --- | --- |
| Direct submission | The worker sends readings itself. There is no polling schedule. |
| Pending | Check the enrolled ID, revision, worker identity and active site if a poll stays due. A due time marks eligibility. It cannot guarantee pickup. |
| Collecting | The worker has a lease. Wait for completion or its deadline before investigating a missed poll. |
| Expired | The worker missed the deadline. Another eligible worker can claim the next attempt. Check the count of previous failures as well. |
| Failed | Inspect the safe failure category. Check approved transport, worker provisioning, supplier access or document format. The next due time includes retry delay. |
| Duplicate | The completion time can advance without a new sample. Check upstream acquisition times before treating the data as current. |
| Collected | Check the actual measurements, alert state and [service evidence](service-map.md#interpret-the-evidence) before confirming recovery. |
| Paused or site suspended | Check the monitor and site records. Resuming may require an updated worker revision. Wait for new evidence. |

Collection status is read-only. Refresh the page to update deadline and freshness decisions. The view never provides a worker lease, supplier endpoint or credential.

## Register a monitor

To reuse settings on several resources, open an enabled monitor and [copy its policy](monitor-enrollment.md). Check the worker and site on each row before confirming.

As an administrator, choose **Add monitor** and select an active site. Register a site first if the company has none. Supply a unique lowercase code, a descriptive name, a resource URI and the exact identity of the enrolled worker. The resource URI identifies equipment and is never fetched. The site, code, resource and worker stay bound for this registration.

| Source | Choose in the form | Validate with the worker |
| --- | --- | --- |
| Declared values | Leave interface blank. Select a declared gauge or counter and its unit. | Every key maps to one typed value in the [declared snapshot](monitoring.md#send-a-complete-reading). |
| IETF or OpenConfig | Enter the exact interface name. Select one native field per measurement. Leave the declared unit blank. | Each [interface field](monitoring.md#read-an-interface-feed) supplies the correct kind and unit. |

For example, start a five-second availability check with the declared gauge `ready` in `boolean` units. Choose **At or below**, trigger at 0 and clear at 1. Require two readings for each decision, stale after 20 seconds, and retain 120 samples. A pair of zeroes opens the alert. It takes two fresh ones to clear it. For an inbound traffic graph use **In octets** as an informational counter. The graph shows octets per second.

- A profile contains 1–16 measurements. Use **Add measurement** and **Remove measurement** to edit the draft. Only saving the complete profile changes collection.
- The interval is 1–86,400 seconds. Set freshness above the interval. Retain 1–256 samples per key. See the [metric engine](telemetry.md) for exact counter, unit, threshold, history and continuity rules.
- An informational measurement contributes no alarm or equipment health. Availability affects availability status, and a performance alert indicates degradation.
- **Poll timing** defaults to a fixed schedule. Select **Wait after each poll** if a device requires a full interval of rest. Leave the field at the default for push. Review the [examples](monitoring.md#choose-the-polling-schedule) before changing a live profile.
- **Push** requires the bound worker to send observations. **Poll** requires a separately enrolled worker. Registration does not start a connection.

## Change a profile

Use **Settings** on the monitor. Record why you are making the change. A name change, profile edit, pause or resumption starts a new revision and empty histories. A suspended site or a firing alert blocks changes. Resolve the measured condition first. An outdated form cannot overwrite a newer revision.

In **History**, choose **Open revision** before selecting an earlier measurement. This restores the names and definitions in effect at the time, including removed keys. An archived profile has no live status. A missing or ambiguous revision cannot replace the current monitor.

## Read a trend

To keep longer trends, fill in both **Summary history** settings on the profile. In **History**, switch between **Raw readings** and **Summary history**. Range bars show the low and high reading for each observed segment. A collection restart splits a segment, even within the same interval. Check the table for acquisition gaps, receipt delays and resets. See [retention and timing](performance-history.md).

The chart and newest-first table use the same bounded history and inclusive UTC start. A point represents the value at its observation time. Larger dots mark active alerts. Missing values, resets, expired continuity or a changed site epoch interrupt the line. A baseline alone has no rate. The table preserves raw input, exact fractions, sample quality, alarm state and receipt delay. A truncation warning means older observations fell outside the retained window.

The chart scales the visible range for readability. For a constant series the dots appear at the middle. Use the exact readings for decisions. The time-weighted counter mean includes the whole interval of each retained rate, even if the earlier baseline has expired.

## Synthetic checks

In a disposable demo, sign in as the operator, open **Monitoring** and inspect **Oslo gateway latency**. Its worker submitted 15 one-minute readings with one recovered condition and one firing condition. The example stops sending after startup. Freshness expires after 30 minutes. Acknowledge the firing alert, reopen the monitor's history and review the larger markers and the table. Sign in as a requester and verify the technical screen is absent.

From the repository root, run `BLOOD_NO_VERDICT_CACHE=1 blood test tests/workspace/monitoring tests/state/monitoring_ui tests/monitoring tests/state/monitored_health.blood tests/state/workspace.blood tests/workspace.blood tests/state/reference.blood tests/state/demo.blood --engine native`. The [HTTP scenarios](../tests/workspace/monitoring/) use the production forms, role checks and encrypted transactions. The [state models](../tests/state/monitoring_ui/) require exhaustive `Proved` results over these finite inputs.

| Model | Scope and check | States | Transitions |
| --- | --- | ---: | ---: |
| Chart | Six numeric ranges, four continuity cases and two alarm states. Exact bounds, line breaks and event markers survive fractional and near-maximum input. | 48 | 528 |
| Actions | Four roles and six submissions. The HTTP handlers reject unauthorized or stale changes, and retries preserve the original decision. | 24 | 240 |
| Profile | Three formats, two impact settings and eight draft variants. Editing preserves the typed policy and prior revision or rejects the change. | 48 | 576 |

The [workspace navigation model](../tests/state/workspace.blood) checks direct links and navigation across the registered screens, roles and three tenant selections. The model derives its bounds from the screen count. Separate exercises must establish collector independence and deployment capacity.
