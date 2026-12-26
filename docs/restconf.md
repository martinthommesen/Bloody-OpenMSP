# Read a YANG resource from an enrolled source

Use this path when an approved device or controller serves operational JSON over [the required post-quantum channel](transport.md#enforced-profile-and-limits). The worker issues an authenticated, read-only RESTCONF `GET` to a single configured path. It cannot enumerate hosts, learn an endpoint from a reply, fall back to a weaker channel or change device configuration.

## Select the source

1. Register a [scheduled monitor](monitoring.md#schedule-collection), [inventory source](inventory-worker.md#enroll-both-sides) or [connection observer](observed-links.md#poll-a-known-source). Match the company, site, actor, source revision, resource format and, for a monitor, the exact resource URI. For interfaces also pin the precise interface name in the monitoring profile.
2. Copy the worker example from that guide. Keep its approved client identity, peer name, credential reference, source ID and revision. Replace the peer’s `path` and add `restconf` as shown below.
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

The approved root may differ between deployments. It must be followed by `/data/` or `/ds/ietf-datastores:operational/` and the named top-level container. Keep query strings, list keys, fragments and extra segments out of the path. See [RFC 8040 $3.5](https://www.rfc-editor.org/rfc/rfc8040#section-3.5) and [RFC 8527 $3](https://www.rfc-editor.org/rfc/rfc8527#section-3). A path only selects a representation. Bind each peer to its approved deployment independently.

## Interpret the evidence

The request sends the bearer, `Accept: application/yang-data+json` and `Cache-Control: no-cache`. It omits the OpenMSP lease, tenant, site, revision and source headers. Refuse a profile that fails its identity checks before sending a request.

Accept an HTTP 200 response with the same media type, exactly one expected container and a valid HTTP `Date`. Redirects, partial content, positive `Age`, a warning, content encoding or duplicate checked headers fail collection. Interface responses have a 65,536-byte limit. Hardware and neighbour responses have a 262,144-byte limit. Keep the original bytes for duplicate checks. The [interface](telemetry.md), [equipment](discovery-formats.md) and [connection](observed-links.md) decoders still enforce their own required fields and bounds.

The representation time must lie between the request start and completion with a clock allowance of 5 seconds on either side by default. Set `max_clock_skew_secs` from 0 to 30. Record the earlier of the request start and the origin’s date. This bounds the age of a response. It cannot prove when every leaf changed or whether a controller is serving current device state. Use a source with explicit acquisition timestamps when that distinction matters.

A successful read contributes an observation only. [Reconcile](inventory.md) equipment, [review support readiness](handover-workspace.md) and [compare monitoring](shadow.md) separately. The adapter supports the listed resources and a strict JSON profile. It does not negotiate YANG modules, follow pagination, subscribe to streams or implement general RESTCONF.

## Verify locally

```sh
blood test tests/yang tests/state/yang_source.blood tests/state/yang_reply.blood --engine native
```

The loopback test uses disposable client and server identities. Check [the binding](../worker/yang/profile.blood), [response validation](../worker/yang/read.blood) and [worker dispatch](../worker/feeds/read.blood) when extending a resource type.
