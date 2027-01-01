# Compare reported connections

The warehouse switch reports a cable from its first port to a port on the branch switch. The branch switch reports the reverse. Those two statements can corroborate the connection. Neither tells you which customer needs it, whether traffic can pass or whether the two paths share a duct. Keep those decisions in the [service map](service-map.md).

The [Blood library](../domains/links/compare.blood) accepts evidence for one company at a time. The caller must select approved observers, authenticate each source, check its registration revision and supply the original document and the actual observation time. Neither decoder connects to a device or follows a reported address.

## Inspect a connection in the workspace

In **Services**, choose a site. Open **Connections** for the whole site or open a resource first to focus on one endpoint. An operator can see the matching endpoint at another active site in the same company. Customer site access alone never exposes this view.

1. As an administrator, open a resource and choose **Observer settings**. Enter the worker account, report format and exact device identifier. For [polled evidence](#poll-a-known-source), enter an interval shorter than the freshness limit. Leave the interval at zero for direct submissions.
2. OpenConfig can advertise a different port ID from the local interface name. Enter one CSV row per difference, without a header. For example, `"Gi,1",INTERFACE_NAME,uplink` maps the local name `Gi,1` to `uplink`. Omit aliases for declared reports. Choose **Review observer** and check the site, resource revision, worker, timing and identity. Confirm to register.
3. Open **Observers** to check the saved ID, revision and last submission. Configure the worker with that identity. Use **View evidence** to compare report times, readings and original document hashes. The **Collection** section explains the [latest attempt and next poll](monitoring-workspace.md#check-collector-progress). Compare the last sample time with the deadline before relying on a recovery. An administrator can revise or disable collection in **Observer settings**. Give a reason, check the proposed settings and confirm. An edit leaves history intact and requires a fresh report.
4. Return to **Connections**. Filter by expectation and [evidence status](#interpret-a-comparison). Open both reports and compare them with the installation record. For corroborated ports, choose **Set as expected**. Enter the evidence reference and your reason. Confirm after checking both ends. If another report arrives first, reload and review it before deciding.
5. To retire a pairing, choose **Withdraw expectation** on the expected connection and record the decision. Withdrawal leaves the reports available. Neither decision changes health, service dependencies or customer access.

## Review a reported connection

Use the [connection commands](reference/observed-links.md) with [authenticated clients](transport.md#call-from-a-client). The example uses two resources in one company, each at an active site. Only owners, administrators and operators can inspect this technical evidence.

1. As an administrator, create a [service resource](service-map.md) for each end. Use `RegisterLinkSource` once for each resource. Bind the current revision and choose the exact worker account that publishes its observations. The first device might use this registration.

   ```json
   {
     "site_id": "site-id",
     "resource_id": "resource-id",
     "resource_version": 1,
     "source_actor": "plant-observer",
     "profile": {"format": "DECLARED", "device": {"kind": "LOCAL", "value": "chiller"}},
     "stale_after_secs": 180,
     "idempotency_key": "plant-chiller-enrollment"
   }
   ```

2. Register the other resource using its own site, revision, device identity and collector. Use `tank` for its device value. Keep the source ID and revision returned for each registration. Before collection, an operator uses `GetLinkSource` to give each worker the current `site_version` for its site. Workers cannot read this operations view.
3. As the first worker, send `RecordLinkSnapshot` with the source ID, the observer revision as `expected_version`, the site revision at capture as `site_version`, `observed_at` and the original UTF-8 document below as a JSON string in `snapshot_json`. The other worker reports the tank intake connected to the chiller outlet. The worker cannot choose a different observer identity.
4. As an operator, call `GetObservedTopology`. Review each end's source, device, port, reported time and lifetime. Only a corroborated pair can become expected. This verifies two reports. It cannot prove that their collectors are independent or correct.
5. To record an expectation, copy the exact `connection` and `review_token` and send the comparison time as `reviewed_at` to `AcceptObservedLink`. Supply an evidence reference, reason and idempotency key. The server checks both participants again. Even a newer observation of the same connection requires refreshing the review.

A later mismatch leaves the accepted pair visible. Compare the last eight snapshots with `ListLinkHistory` and `GetLinkSnapshot`. Inspect the physical installation before changing an expectation. Use `WithdrawExpectedLink` with the current version to free a port before accepting a different pairing. Acceptance and withdrawal have no effect on dependency definitions, readiness or service health.

A changed resource revision pauses the observer until an administrator confirms the current resource in `UpdateLinkSource`. A site or observer revision invalidates older observations for current comparisons. A stale plan remains visible with `plan.current` false. Recheck both device reports and review the expectation again. The active site checks apply to history and retries as well as the live view.

Use the time the worker took the sample for `observed_at`. The first report can share a second with site registration or observer enrollment. After a site edit, including a rename or resumption, take a new sample in a later second. A report taken in the same second as the edit could describe the previous site revision. Keep the captured site revision with the sample through retries. If a site changes while the sample waits, discard it and collect again under the new revision. A clock adjustment can make a stale sample appear newer than the edit. Pausing or resuming an observer or site rejects earlier captures in either arrival order; history reads keep stored snapshots, while current link and comparison views use only eligible evidence from the active interval.

## Choose a format

For a switch, pass `OPEN_CONFIG_LLDP` in the [profile](../domains/links/snapshot.blood) and supply a complete `openconfig-lldp:lldp` JSON tree. The decoder uses [OpenConfig LLDP 1.2.0](https://github.com/openconfig/public/blob/master/release/models/lldp/openconfig-lldp.yang) and its [identifier types](https://github.com/openconfig/public/blob/master/release/models/lldp/openconfig-lldp-types.yang).

- Require the observer's exact `state/chassis-id` and `state/chassis-id-type`. Device names, management addresses and descriptions never identify a peer.
- Each `interfaces/interface` has a name. The default local port is that exact `INTERFACE_NAME`. If the other end sees a different ID, explicitly map the local name to its advertised type and value with `ports`. An alias collision rejects the snapshot.
- Each neighbor needs a unique `id` at this interface, both typed IDs in `state`, numeric `ttl` and quoted `last-update` seconds. [RFC 7951](https://www.rfc-editor.org/rfc/rfc7951#section-6.1) encodes a YANG int64 as a JSON string. The older `age` field counts time since discovery and cannot establish freshness.

For a business feed, choose `DECLARED` and use the [typed document](../tests/links/examples.blood). A cooling controller can report a pipe joining two local connectors.

```json
{
  "device": {"kind": "LOCAL", "value": "chiller"},
  "readings": [{
    "local": {"kind": "LOCAL", "value": "outlet"},
    "remote": {
      "device": {"kind": "LOCAL", "value": "tank"},
      "port": {"kind": "LOCAL", "value": "intake"}
    },
    "ttl_secs": 120,
    "age_secs": 4
  }]
}
```

Both formats use `openmsp.links.read(profile, payload)`. Keep the source text intact through decoding so duplicate keys can be detected. IDs are case-sensitive except for hexadecimal digits in a colon-separated six-byte MAC address. An explicit empty list contains no positive evidence. A malformed document cannot clear an earlier observation.

## Poll a known source

Set `poll_interval_secs` on the observer to a positive number shorter than `stale_after_secs`. A value of 30 with freshness of 120 allows several attempts. A positive interval disables direct submissions. Set zero to return to direct mode. After any update, pin the new observer version on the worker.

Add a [worker peer](worker.md) with kind `link`, observer ID and revision, credentials and a verified endpoint. Choose one of these two formats.

- For an `OPEN_CONFIG_LLDP` observer, you can read [RESTCONF](restconf.md) directly. Set `restconf.resource` to `open_config_lldp`, `restconf.site_id` to the enrolled site and use a path such as `/restconf/data/openconfig-lldp:lldp`. Omit `resource_uri`. The worker binds a successful direct read to the site revision in its current claim. It sends no OpenMSP headers to the device. Verify that the device supplies a complete current table and TTL values before relying on its reports.
- For either format, a gateway can return a JSON envelope. Omit `restconf`. The worker sends `X-OpenMSP-Link-Source`, `X-OpenMSP-Site`, `X-OpenMSP-Revision` for the observer and `X-OpenMSP-Site-Revision` for the site. Never place a lease in a gateway request.

Return exactly `tenant_id`, `site_id`, `source_id`, numeric `source_version` and `site_version`, Unix seconds in `observed_at` and the complete original text in `snapshot_json`. Preserve the revisions from capture. Never copy a new header onto cached data. If a gateway returns an older site revision, the worker reports `UNREADABLE` and leaves the last accepted snapshot intact.

A failed read preserves the last observation until it expires. Inspect `GetLinkSource` for the latest `poll` outcome, `consecutive_failures` and `next_poll_at`. A changed resource suspends collection until the administrator reviews the new revision. The worker never connects to a reported neighbour.

If the server rejects a sample with 409 after a site edit, the built-in worker reports `UNREADABLE` in a separate call to close the current lease. Check the next poll for fresh evidence. A lease issued before the edit is already invalid.

## Interpret a comparison

Build one [observer](../domains/links/assessment.blood) per authorized resource with its current readings. Supply the observed and comparison times as Unix seconds. Call `openmsp.links.compare(observers, plans, now)`. Plans are previously agreed pairs. The `expected` flag survives a missing report. Unknown peers are never enrolled implicitly.

| Condition | What the evidence says |
| --- | --- |
| `CORROBORATED` | Both sides report exactly the same pair in opposite directions. |
| `ONE_SIDED` | Only one enrolled end supplies current evidence. |
| `UNRECOGNIZED` | A current report names a device outside the supplied observer set. |
| `CONFLICT` | A port occurs in multiple distinct current pairs. Check whether the interface represents a shared medium. |
| `EXPIRED` | Neither direction supplies current positive evidence and at least one relevant observation is unavailable or too old. |
| `NOT_REPORTED` | Both ends supplied current snapshots that omit a planned connection. This alone cannot establish a physical disconnection. |

The earlier of the observer's freshness limit and its remaining advertisement lifetime governs. In the example, 116 seconds remain when the sample is taken. The reading expires at exactly that boundary, or sooner if the collector's window closes. Either end can expire first.

## Bounds and verification

The decoder accepts at most 256 KiB, 24 nested containers, 1,024 interfaces and 1,024 reports per observer. Comparison accepts 4,096 observers, 32,768 directions and 8,192 plans. Do not truncate evidence to fit. Divide collection into authorized scopes or reduce the configured input.

Run `blood test tests/links tests/state/links tests/link_evidence tests/state/link_evidence --engine native`. The [decoding model](../tests/state/links/advertisement.blood) varies identity, form and lifetime. The [pairing model](../tests/state/links/compare.blood) varies ordering, expectations, withdrawals, conflicting claims and cutoff times.
