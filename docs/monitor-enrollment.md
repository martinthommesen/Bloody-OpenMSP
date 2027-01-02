# Apply one monitoring policy at several sites

A provider adds identical cooling status sensors to two cold stores. The sensors need the same threshold and history settings. Each site has a different collector and resource. A company administrator can review both rows together. The resulting monitors collect independently, with a separate history for each resource.

## Copy a policy in the workspace

1. In **Monitoring**, open an enabled monitor at an active site and choose **Copy policy**. Review the measurement keys, units, thresholds, history, channel and interval. Adjust the original only if that monitor also needs the change.
2. Prepare a UTF-8 CSV file with the exact header below. Enter the expected count from the deployment list and a reason. Select **Review monitors**.
3. Check every site, worker and resource. If the file uses an alias, compare it with the resource it currently identifies. A resource URI is an identifier. OpenMSP never fetches it.
4. Check the confirmation box and choose **Enroll monitors**. Open a new monitor from the receipt. A link under **Registration** leads back to the original batch. Administrators can recover the receipt after a restart.
5. Follow [collector setup](monitoring.md#schedule-collection). A polling deployment must still authorize the exact monitor ID, version and peer. For a push source, use the assigned worker to [submit the readings](monitoring.md#submit-simultaneous-readings). Verify the first observation before relying on the new monitor.

For declared measurements, leave the last cell empty. Include its comma.

```csv
site_code,code,name,resource_uri,source_actor,interface_name
cold,freezer-east,"Freezer, east",urn:chiller:east,cooling-east,
dry,freezer-west,"Freezer, west",urn:chiller:west,cooling-west,
```

For an IETF or OpenConfig policy, supply an exact interface on every row.

```csv
site_code,code,name,resource_uri,source_actor,interface_name
north,north-primary,North primary,urn:switch:north,network-primary,eth1
north,north-backup,North backup,urn:switch:north,network-secondary,eth2
```

- Use 1 to 128 targets, up to 64 KiB in total, with one existing site code per line. All sites belong to the selected company. The header does not count toward the row total. LF and CRLF work. Avoid surrounding spaces and embedded line breaks.
- Use a new, company-unique monitor code. A single file may name a site, resolved resource, collector and interface combination only once. A [parallel comparison](shadow-workspace.md) requires different worker identities.
- Include only the identities needed for the enrollment. Keep connection addresses, credentials and trust settings in the protected worker deployment.
- Copying a policy starts new series at revision 1. It copies no observations, assignments, alert acknowledgments, comparison roles or leases. Later changes to the original leave the copies unchanged.

## Create a batch by API

Use an owner in the selected company or its administrator. [PreviewMonitorEnrollment](reference/performance.md#previewmonitorenrollment) can accept a new profile directly. Supply an empty or omitted `interface_name` in that profile. Replace the synthetic sites and worker identities in this example.

```json
{
  "reason": "Equip both cold stores",
  "expected_count": 2,
  "profile": {
    "format": "DECLARED",
    "channel": "PUSH",
    "interval_secs": 60,
    "measures": [{
      "key": "ready",
      "impact": "AVAILABILITY",
      "policy": {
        "kind": "GAUGE",
        "unit": "boolean",
        "stale_after_secs": 180,
        "threshold": {
          "direction": "LOW", "trigger": 0, "clear": 1,
          "fire_after": 2, "clear_after": 2
        }
      }
    }]
  },
  "csv": "site_code,code,name,resource_uri,source_actor,interface_name\ncold,freezer-east,East chiller,urn:chiller:east,cooling-east,\ndry,freezer-west,West chiller,urn:chiller:west,cooling-west,\n"
}
```

To copy a policy, replace `profile` with `template_id` and its `expected_version`. Inspect `preview.policy` and `preview.targets` in file order. Compare the input digest in `csv_sha256` if the file came from another team. Use [EnrollMonitors](reference/performance.md#enrollmonitors) with the same input, the returned `review_token` and a new `idempotency_key`.

The writer checks the whole plan again. A changed file, reviewer, site revision or source policy requires another preview. An unavailable site or a code claimed by a concurrent deployment blocks the batch. No partial registration survives a failure. If the reply is lost, repeat the same command with the same key to recover it.

Keep `enrollment.id` and the mapping from `enrollment.monitors`. [GetMonitorEnrollment](reference/performance.md#getmonitorenrollment) retrieves the original decision. Use [GetMonitor](reference/performance.md#getmonitor) before configuring a worker for a later revision.

## Verify the flow

Run `blood test tests/monitoring/enrollment.blood tests/workspace/monitoring/enrollment.blood tests/state/monitor_enrollment.blood tests/state/monitor_upload.blood --engine native`. The [review model](../tests/state/monitor_enrollment.blood) checks changes between preview and commit. The [workspace model](../tests/state/monitor_upload.blood) drives file uploads, confirmation and retries through the HTTP handler. Their scope excludes the credentials and reachability of real sources.
