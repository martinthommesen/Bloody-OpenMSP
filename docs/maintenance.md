# Plan maintenance

A cold-room sensor reports through two collectors at the same company. During calibration, both still record readings. Operations wants the service to show that coverage is uncertain until a fresh reading arrives. Schedule **alarm suppression** for the sensor’s resource.

If automatic changes need additional scrutiny during payroll, schedule a **change freeze**. A freeze adds a human review requirement to the action policy. Alarms still arrive. This control does not prohibit manual work or grant permission for a supplier change. A [supplier change](managed-changes.md) also needs its own work item, approved target and live change window.

## Schedule from the workspace

1. Open **Operations → Monitoring → Maintenance**. The schedule includes current and upcoming windows. Choose **History** for ended and cancelled windows. Search by title, select a site, or open **Maintenance** on one monitor for its resource. Use **All resources** to clear the scope.
2. Select **Schedule maintenance**. A draft from a monitor starts with that resource selected. For a future private change with a resource, choose **Plan maintenance** on the work item to copy its interval and target. This does not modify or approve the change.
3. Enter a short title, effect and both UTC times. Choose monitored resources and add other SIDs or aliases, one per line. The monitor picker keeps selections across pages. To change a stale selection, clear it, refresh the choices and select the current revision.
4. Choose **Preview maintenance** to inspect the resolved resources, matching monitors, overlapping windows and [loss forecast](#read-the-loss-forecast). Return to the draft to adjust the plan. Confirm both the review and any whole-company scope before scheduling.
5. Open the saved window to inspect its revision and reviewer. Use **Edit window** before it starts, or **Cancel window** with a reason before it ends. Reload the schedule to see changes made by another operator.

## Choose the scope

Only company administrators and provider owners can preview, create, edit or cancel. Company operators can read the schedule and history. A provider owner must select a company. Customer and worker credentials cannot inspect internal maintenance records.

- Select a local monitor by its ID and current profile version. The monitor and site must be active. The server resolves its resource identity inside the company.
- For alarm sources without a monitor, use a canonical `sid:` target or an existing alias resolving to one. Each entry must be a single exact identifier. Alias resolution happens when the window is reviewed.
- All matching monitors share the effect, even across sites. A profile revision does not change a booked target. Check the resolved URIs, monitor count and overlaps before deciding. Select up to 32 distinct resources. An alias and a monitor that refer to the same resource count as a duplicate and must be corrected.
- Only a change freeze can cover the entire company. It requires an explicit confirmation and an empty target selection. This also covers resources added later during the window.

A scheduled or active targeted window protects each booked URI from becoming an alias. A monitor using an alias cannot move into or out of that scope until the window closes. To change the mapping sooner, resolve each affected window and review the new scope. Unrelated aliases and alias changes under a company-wide freeze remain independent. Alias chains are never supported.

## Review and book

Call [PreviewMaintenanceWindow](reference/incidents.md#previewmaintenancewindow) with a positive whole-second interval. Supply Unix seconds or RFC 3339 instants. The start can be now or later. The end must be strictly later than the start.

```json
{
  "title": "Cold-room calibration",
  "starts_at": "2032-05-12T08:00:00Z",
  "ends_at": "2032-05-12T09:00:00Z",
  "window_kind": "SUPPRESS_ALARMS",
  "monitored_resources": [
    { "monitor_id": "MONITOR", "profile_version": 1 }
  ],
  "affected_sid_uris": ["sid:device:backup-sensor"]
}
```

For a company freeze, set `window_kind` to `CHANGE_FREEZE` and `tenant_wide` to true. Omit both lists. For an edit, include `maintenance_window_id` and `expected_version`. Omitted target lists retain the previous entries. To remove all entries from a list, send an empty array.

Read `review.resource_uris`, `monitor_count`, `overlap_count` and the examples in `monitors` and `overlaps`. The response shows at most 32 examples from each list. Use [ListMaintenanceWindows](reference/incidents.md#listmaintenancewindows) and [ListMonitors](reference/performance.md#listmonitors) to inspect additional records. A window ending exactly at the proposed start does not overlap. Multiple windows on one resource can apply simultaneously. Cancelling one does not end any of the others.

Submit the reviewed input to [UpsertMaintenanceWindow](reference/incidents.md#upsertmaintenancewindow) with the returned `review_token` and `reviewed_at`. Include `confirm_tenant_wide: true` only for a company freeze. Use a fresh idempotency key and keep the complete body for an exact retry.

The server recomputes the scope under the write transaction. The token binds the company, actor, role, interval, target selection, matching monitor and site revisions, and all overlapping window revisions. New samples alone do not interrupt review. A review expires after ten minutes. If the start passes sooner, choose a new start. A changed scope or stale revision requires a fresh preview. An exact retry of an already committed request returns its receipt.

## Read the loss forecast

For a targeted window, `review.forecast` shows what would happen **if every selected physical resource failed at once**. It uses the [service forecast](service-map.md#forecast-a-loss) and the same company snapshot as the maintenance review. A power supply known by two names can take both a primary path and a standby path out of service.

- Check the calculation time and mapped inputs. Compare **Live** and **Projected** delivery health. A backup path can keep a delivery available after a loss.
- Inspect the total numbers of mapped inputs and deliveries, including the changed, unavailable and uncertain delivery counts. The review shows at most 32 examples of each list, sorted by ID. If any examples are omitted, get the complete list from [ForecastServiceImpact](reference/service-map.md#forecastserviceimpact) using the review’s `resource_uris` before booking.
- Investigate each unmapped resource, shared supply and uncertain result. An empty delivery list cannot establish that an outage would be harmless.
- A company-wide freeze has no selected resources. Its preview omits the forecast.

The scenario does not change health or perform a shutdown. Scheduling a window changes the specified alarm or approval policy only. The estimate uses current delivery paths and measurements. It cannot predict traffic, missing connections or service changes before the scheduled start. Refresh the preview after any material change. Run [ForecastServiceImpact](reference/service-map.md#forecastserviceimpact) with the saved `resource_uris` before starting work. Booking retains the approved scope and does not store the estimate.

## Follow the effects

The interval includes its start and excludes its end. Only a scheduled window accepts edits. An administrator can [cancel](reference/incidents.md#cancelmaintenancewindow) a scheduled or active window using the current revision. Expired and cancelled records stay closed. To resume suppression later, review a new window.

Suppression affects matching alarm intake and [service evidence](service-map.md#interpret-the-evidence). Existing incidents remain open. Raw monitor readings and threshold alerts continue. Suppression gives the service operator a reason for unknown evidence. When the window ends or is cancelled, readings from the repair period cannot verify restoration. Wait for a strictly later observation and inspect the [recovery proof](impacts.md#prove-recovery). Other dependencies, recovery holds or interrupted collection can still prevent verification.

## Verification

The [booking model](../tests/state/maintenance/review.blood) checks creation and editing under three scopes and fourteen disturbances, including role, date, monitor, site and overlap changes. The [effects model](../tests/state/maintenance/effects.blood) checks alarm correlation, service suppression and policy review together for four booking modes, five boundaries and three target identities. The [alias model](../tests/state/maintenance/aliases.blood) exercises seven mapping changes at six stages of a booking. The [workspace model](../tests/state/maintenance/workspace.blood) sends real forms and retries each decision across four roles and eight actions. It checks the reviewer, expiry, scope, explicit confirmation and CSRF token. The existing [closure model](../tests/state/maintenance.blood) checks expiry, cancellation and stale revisions. These are bounded state spaces. Clock synchronization and actual maintenance outcomes require operational checks.
