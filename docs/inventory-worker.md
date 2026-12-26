# Collect inventory from an enrolled feed

Use a deployment-approved feed when the supplier offers an authenticated equipment export. A data center may export IETF hardware components. A storage business may publish serials for its coolers. Both report the equipment they can identify. A missing response never proves a missing unit.

## Enroll both sides

1. As the administrator, [register a source](reference/inventory.md#registerinventorysource) with an active company site, an exact worker account, one [inventory format](discovery-formats.md) and `stale_after_secs`. Set `poll_interval_secs` to a positive integer smaller than the freshness limit. A one-minute interval with five-minute freshness is a starting point. Omission or 0 on registration enables direct submission only.
2. As the deployment operator, independently enroll the returned source ID and revision on a worker for the same tenant and actor. Pin a single numeric endpoint and HTTP path, the exact certificate peer name, mutual trust and a tenant-scoped secret reference. The example addresses a synthetic loopback service. Replace the IDs, files and endpoint with approved test values.
3. Provision a dedicated bearer through the [worker environment](worker.md#approve-a-destination). Run `./openmsp worker worker.json --once` on the private service host. Inspect `GetInventorySource`, `ListInventoryHistory` and [reconciliation](inventory.md) separately. The first accepted report creates evidence. It cannot install equipment or approve a manifest.

```json
{
  "tenant_id": "acme",
  "actor": "equipment-feed",
  "timers": false,
  "orders": false,
  "actions": false,
  "peers": [{
    "kind": "inventory",
    "id": "source-id",
    "version": 1,
    "path": "/equipment/cooler",
    "secret_ref_uri": "openbao://tenants/acme/equipment-cooler",
    "credential_env": "OPENMSP_WORKER_KEY_INVENTORY",
    "client": {
      "address": "127.0.0.1:3443",
      "identity": {
        "trust_root": "/run/private/root.der",
        "certificate": "/run/private/worker.der",
        "private_key": "/run/private/worker.key.der",
        "peer_name": "inventory.example.test"
      },
      "timeout_ms": 10000
    }
  }]
}
```

A source change starts a new revision. Recheck the profile, site and account before approving that version locally. Restart the worker to load new deployment settings. An outdated pin collects nothing. To switch back to direct submission, set `poll_interval_secs` to 0, remove the peer and retire its credentials. A scheduled source rejects direct submissions. An enabled direct source cannot be claimed.

For IETF hardware and OpenConfig platform, a device can instead provide its [RESTCONF resource](restconf.md) directly. Choose that profile on the worker to skip the outer envelope.

## Feed contract

Each collection is a single GET to the exact configured path. The worker requires verified [post-quantum transport](transport.md), bearer authentication, a 200 status and valid UTF-8 JSON. It sets `Cache-Control: no-cache`, `X-OpenMSP-Inventory-Source`, `X-OpenMSP-Site` and `X-OpenMSP-Revision`. Keep the lease in the worker. The data cannot direct a connection and redirects are refused.

Return exactly these fields. Use the source revision, the same site and tenant, an acquisition timestamp in Unix seconds and the original JSON document serialized as a string. For IETF and OpenConfig, replace only the inner string with the enrolled document. The outer JSON limit is 1,576,960 bytes including escapes. The decoded document is limited to 262,144 UTF-8 bytes and [bounded records](discovery-formats.md).

```json
{
  "tenant_id": "acme",
  "site_id": "site-id",
  "source_id": "source-id",
  "source_version": 1,
  "observed_at": 1800000000,
  "snapshot_json": "{\"equipment\":[{\"source_key\":\"compressor\",\"manufacturer\":\"Fjord\",\"model\":\"Cold 4\",\"serial\":\"N-101\"}]}"
}
```

## Interpret a collection

The worker considers up to 128 peers per deployment profile. Each round serves the earliest due enrolled source and gives monitors, events, tools and orders separate turns. Missing credentials skip the source. A [claim](reference/inventory.md#claiminventorypoll) commits before any socket opens. The 45-second lease is single-use. Its worker, source revision, site revision and deadline are checked again during [completion](reference/inventory.md#reportinventorypoll). A suspension, revision or expiry invalidates late work.

| Poll outcome | What to check |
| --- | --- |
| `PENDING`, `PAUSED` | Verify the site, source, worker account, profile revision and deployment settings. |
| `COLLECTING`, `EXPIRED` | One lease is active, or the worker missed its deadline. A later worker can reclaim expired work. |
| `COLLECTED` | A fresh snapshot advanced the retained sequence. Check the installation separately with `GetInventoryReconciliation`. |
| `DUPLICATE` | The latest acquisition time and original bytes were repeated. No new history was recorded and freshness did not advance. |
| `FAILED` | `TRANSPORT` covers channel and deadline failures. `REFUSED` covers non-200 responses. `CREDENTIAL` covers unusable local credentials during the claim. `UNREADABLE` covers malformed, mismatched, stale or conflicting evidence. |

A failure preserves previous evidence and any open review. The first retry waits the configured interval. Consecutive failures double the delay up to five minutes. Longer normal intervals stay unchanged. A missed lease counts as a failure when reclaimed. Successful collection or an accepted duplicate restores the normal schedule. Check `last_sample_at` separately from `completed_at` and [cycle counters](worker.md#read-cycle-counters). A poll result alone cannot establish the current installation.
