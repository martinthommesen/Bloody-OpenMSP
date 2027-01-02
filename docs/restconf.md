# Read a YANG resource from an enrolled source

Use this path when an approved device or controller serves operational JSON over [the required post-quantum channel](transport.md#enforced-profile-and-limits). The worker issues an authenticated, read-only RESTCONF `GET` to a single configured path. It cannot enumerate hosts, learn an endpoint from a reply, fall back to a weaker channel or change device configuration.

## Select the source

1. Register a [scheduled monitor](monitoring.md#schedule-collection), [inventory source](inventory-worker.md#enroll-both-sides) or [connection observer](observed-links.md#poll-a-known-source). Match the company, site, actor, source revision, resource format and, for a monitor, the exact resource URI. For interfaces also pin the precise interface name in the monitoring profile.
2. Copy the worker example from that guide. Keep its approved client identity, peer name, credential reference, source ID and revision. Replace the peer's `path` and add `restconf` as shown below.
3. Run `./openmsp worker worker.json --once` on a private synthetic installation. Review `GetMonitor` and its measurement history or `GetInventorySource` and `ListInventoryHistory`. Verify both a fresh reading and rejection after a profile change before scheduling repeated cycles.

| Worker `resource` | Kind | Enrolled `format` | Required container |
| --- | --- | --- | --- |
| `ietf_interfaces` | `monitor` | `IETF` | `ietf-interfaces:interfaces` |
| `open_config_interfaces` | `monitor` | `OPEN_CONFIG` | `openconfig-interfaces:interfaces` |
| `ietf_hardware` | `inventory` | `IETF_HARDWARE` | `ietf-hardware:hardware` |
| `open_config_platform` | `inventory` | `OPEN_CONFIG` | `openconfig-platform:components` |
| `open_config_lldp` | `link` | `OPEN_CONFIG_LLDP` | `openconfig-lldp:lldp` |

A monitor peer can bind these fields alongside its existing deployment settings.

```json
{
  "path": "/restconf/data/ietf-interfaces:interfaces",
  "restconf": {
    "site_id": "site-id",
    "resource": "ietf_interfaces",
    "resource_uri": "urn:acme:router:7",
    "max_clock_skew_secs": 5
  }
}
```

Inventory identifies the site and source. Omit `resource_uri`. This example selects an operational datastore.

```json
{
  "path": "/restconf/ds/ietf-datastores:operational/openconfig-platform:components",
  "restconf": { "site_id": "site-id", "resource": "open_config_platform" }
}
```

The approved root may be the standard `/restconf` root or a configured deployment prefix. The runner joins the root, `/data/` or `/ds/ietf-datastores:operational/`, and the named top-level container exactly once; root `/` therefore produces `/data/...`, not `//data/...`. Keep ambiguous double slashes, query strings, list keys, fragments, unsupported suffixes and extra segments out of the path. A path only selects a representation. Bind each peer to its approved deployment independently.

## Share one device reading

To read several ports from one switch, enroll each port as its own monitor. Give each monitor its own `resource_uri`, `interface_name` and worker peer. On those peers, set the same `restconf.snapshot_group`, for example `rack-7-switch-a`. Enable [concurrent collection](worker.md#poll-several-monitors-at-once). To read eight ports together, set both `monitor_concurrency` and `max_per_cycle` to at least 8.

- Use one group for a single interface representation. Set a name of 1 to 64 lowercase letters, digits or interior hyphens. Omit it or leave it empty for independent reads. Hardware and neighbour feeds cannot join.
- The worker rejects a shared name across sites, resources, request paths, clock allowances, client settings or credential mappings. Use the same device credential only within that device and purpose. A group cannot redirect a request or enroll a monitor.
- Each reservation must still match its own source, version, site, URI and format. Only matching request headers and expiry times within the same sweep share a GET. A later sweep reads again. Different due times, other queued work and the limit of 16 reservations can split a device across sweeps.
- Each monitor selects its own interface from the response. A missing port fails that monitor. A rejected device response fails all participants in that read. Every monitor keeps its own history, lease, retry delay and alert rules.

## Interpret the evidence

The request sends the bearer, `Accept: application/yang-data+json` and `Cache-Control: no-cache`. It omits the OpenMSP lease, tenant, site, revision and source headers. Refuse a profile that fails its identity checks before sending a request.

Accept an HTTP 200 response with the same media type, exactly one expected container and a valid HTTP `Date`. Redirects, partial content, positive `Age`, a warning, content encoding or duplicate checked headers fail collection. Interface responses have a 65,536-byte limit. Hardware and neighbour responses have a 262,144-byte limit. Keep the original bytes for duplicate checks. The [interface](telemetry.md), [equipment](discovery-formats.md) and [connection](observed-links.md) decoders still enforce their own required fields and bounds.

The representation time must lie between the request start and completion with a clock allowance of 5 seconds on either side by default. Set `max_clock_skew_secs` from 0 to 30. Record the earlier of the request start and the origin's date. This bounds the age of a response. It cannot prove when every leaf changed or whether a controller is serving current device state. Use a source with explicit acquisition timestamps when that distinction matters.

A successful read contributes an observation only. [Reconcile](inventory.md) equipment, [review support readiness](handover-workspace.md) and [compare monitoring](shadow.md) separately. The adapter supports the listed resources and a strict JSON profile. It does not negotiate YANG modules, follow pagination, subscribe to streams or implement general RESTCONF.

## Verify locally

```sh
blood test tests/yang tests/state/yang_source.blood tests/state/yang_reply.blood tests/state/yang_groups.blood tests/state/yang_paths.blood --engine native
```

The [offline peer](../tests/yang/paths.blood) records one GET per supported read. The [path tests](../tests/state/yang_paths.blood) cover all five resources on the data and operational datastores, with `/restconf`, a deployment prefix and `/` as roots. For example, the data path for link observers under the standard root is `/restconf/data/openconfig-lldp:lldp`.

The loopback test uses disposable client and server identities. The [port history test](../tests/yang/group.blood) shows what happens when one port is missing from a shared response.
