# Run a zone worker

A zone worker pulls approved tool calls from the control gateway. The worker needs outbound access to that gateway and the approved provider. It has no listener, tenant store, root key or database credentials. The gateway owns the queue, clock and audit trail.

## Deploy one zone

1. Prepare two [post-quantum client identities](transport.md), one for the gateway and another for the tool. Restrict the trust root and expected peer name on each connection. Synchronize clocks. Use a dispatch lease that covers both calls, network delay and clock error.
2. On the gateway, bind a fresh bearer to a principal such as `{"role":"edge","actor":"west","tenant":"acme"}` in `OPENMSP_KEYS`. Inject that bearer into the worker as `OPENMSP_WORKER_KEY_GATEWAY`. Generate a different tool-provider bearer and inject it as `OPENMSP_WORKER_KEY_QUEUE`. Never reuse an identity across tenants or zones.
3. As tenant administrator, use `RegisterConnectorBinding` with the following payload. Replace the documentation names and addresses throughout. Use the returned ID and version in the deployment profile. An approved action must select that binding and a target inside its scope.

```json
{
  "tenant_id": "acme",
  "name": "West queue",
  "connector_type": "cloud.kubernetes",
  "execution_plane": "EDGE_MTLS",
  "edge_zone": "west",
  "secret_ref_uri": "edge-secret://tenants/acme/west/queue",
  "action_scope": {
    "tools": ["k8s.scaleDeployment"],
    "target_uris": ["sid:queue"]
  },
  "config_payload_json": "{\"endpoint_url\":\"https://queue.example.test/tools\"}"
}
```

4. Create a private `edge.json` file on the worker. The profile maps each secret reference to an injected environment variable. The program never resolves a secret URI over the network.

```json
{
  "tenant_id": "acme",
  "zone": "west",
  "interval_ms": 5000,
  "max_per_cycle": 8,
  "gateway_credential_env": "OPENMSP_WORKER_KEY_GATEWAY",
  "gateway": {
    "address": "192.0.2.20:443",
    "timeout_ms": 5000,
    "identity": {
      "peer_name": "control.example.test",
      "trust_root": "/run/control/root.der",
      "certificate": "/run/control/edge.der",
      "private_key": "/run/control/edge.key"
    }
  },
  "peers": [{
    "kind": "tool",
    "id": "replace-with-binding-id",
    "version": 1,
    "path": "/tools",
    "secret_ref_uri": "edge-secret://tenants/acme/west/queue",
    "credential_env": "OPENMSP_WORKER_KEY_QUEUE",
    "client": {
      "address": "192.0.2.40:443",
      "timeout_ms": 5000,
      "identity": {
        "peer_name": "queue.example.test",
        "trust_root": "/run/queue/root.der",
        "certificate": "/run/queue/edge.der",
        "private_key": "/run/queue/edge.key"
      }
    }
  }]
}
```

5. Run `./openmsp edge edge.json --once`. A successful idle poll has zero calls and zero unavailable tools. Inspect missing credentials, unavailable bindings, failures and reviews on exit code 2. Configuration, control and transport errors return a fault. Omit `--once` for continuous polling. Restart after changing a profile or credential.

The summary counts events in this cycle. If a claimed tool stops at renewal, `cancelled` increases and the worker sends no tool request. When the action also needs independent verification, `reviewed_later` increases once and `--once` exits 2. A cancellation before claim leaves no review. A later healthy idle poll exits 0 even when a previous cycle left an action in `REVIEW`. Check `ListAgentActions` with `status` set to `REVIEW` for the outstanding work.

## Correct a rejected profile

If the worker rejects `edge.json`, it prints a fault and exits with code 1 before polling. Correct the setting and rerun `./openmsp edge edge.json --once`.

| Setting | What to check |
| --- | --- |
| `gateway.address` and `gateway.identity.peer_name` | Use a numeric IP address with a nonzero port and the gateway's exact lowercase DNS name. |
| `gateway.timeout_ms` | Use `100` to `30000` milliseconds, inclusive. The default is `10000`. |
| `zone` | Match the gateway principal's actor and the zone in each tool's `secret_ref_uri`. Use 1 to 128 ASCII letters, digits, hyphens, underscores, dots or tildes. A lone dot is invalid. Consecutive dots anywhere in a [credential reference](../domains/integrations_destination.blood) cause a credential mapping error, even if the zone matches. For example, use `west.lab` instead of `west..lab`. |
| `gateway_credential_env` | Choose a different variable from each tool's `credential_env`. Each name starts with `OPENMSP_WORKER_KEY_` followed by one or more uppercase ASCII letters, digits or underscores. The whole name can contain up to 128 characters. |
| `peers` | Include 1 to 128 entries. Set `kind` to `tool` for each entry. |

## After an interruption

For each call, the [remote queue](../worker/edge/control.blood) claims a task, checks current authority again, invokes [one MCP tool](tool-workers.md#provider-contract) and records the result. Only this tenant, zone and deployed destination can claim it. The tool sees no gateway bearer or lease. The gateway sees no tool bearer.

If contact is lost, staff can use `ListAgentActions` with the `agent_action_id` filter. The proposing worker can inspect the edge action with [GetAgentAction](reference/automation.md#getagentaction). A committed result survives losing the confirmation. A claimed action with no definitive receipt reaches `REVIEW` at lease expiry. A separate administrator must [reconcile the action](actions.md#worker-contract) with provider evidence. Restarting the edge process never resends it.

Run `blood test tests/edge tests/state/edge_zone.blood --engine native` for the network round trip and restart cases. Use synthetic keys and targets. The built-in edge process only dispatches reviewed tools. It does not collect host data.
