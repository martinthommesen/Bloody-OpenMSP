# Send a reviewed tool call

The [action policy](actions.md) decides what may run. A deployment profile controls where it can run. A tenant record cannot supply an arbitrary network address. A local lookup needs no peer. A remote action stays ready until a worker advertises the exact binding and version or the dispatch window closes.

For `service.changeProfile`, require the [verified before and after profiles](managed-changes.md#check-the-result) and a new supplier revision. Confirm recovery independently.

A trusted verifier may return [incident evidence](recovery.md#interpret-evidence) inside the typed receipt. Only a reviewed recovery request accepts this extension.

For an isolated execution zone, follow the [edge setup](edge.md). The provider contract is the same on both planes.

## Pin a control-plane peer

Register a binding with an explicit action scope. Use a service that implements the OpenMSP evidence contract below and supports the [post-quantum transport](transport.md). The following JSON uses illustrative names and a reserved documentation address. Supply a real, private post-quantum peer and replace the example ID with the ID returned from `RegisterConnectorBinding`.

```json
{
  "tenant_id": "acme",
  "name": "Staging queue",
  "connector_type": "cloud.kubernetes",
  "execution_plane": "CONTROL_PLANE",
  "secret_ref_uri": "openbao://tenants/acme/staging",
  "action_scope": {
    "tools": ["k8s.scaleDeployment"],
    "target_uris": ["sid:staging:queue"]
  },
  "config_payload_json": "{\"endpoint_url\":\"https://queue.example.test/tools\"}"
}
```

Run `./openmsp worker profile.json --once` with a private [worker profile](worker.md). Provide `OPENMSP_WORKER_KEY_STAGING` through the worker environment. Keep tokens and private keys out of the profile and action payload. The secret reference identifies an injected value.

```json
{
  "tenant_id": "acme",
  "actor": "staging-runner",
  "actions": true,
  "orders": false,
  "timers": false,
  "peers": [{
    "kind": "tool",
    "id": "replace-with-binding-id",
    "version": 1,
    "path": "/tools",
    "secret_ref_uri": "openbao://tenants/acme/staging",
    "credential_env": "OPENMSP_WORKER_KEY_STAGING",
    "client": {
      "address": "192.0.2.40:443",
      "timeout_ms": 5000,
      "identity": {
        "peer_name": "queue.example.test",
        "trust_root": "/run/identity/root.der",
        "certificate": "/run/identity/worker.der",
        "private_key": "/run/identity/worker.key"
      }
    }
  }]
}
```

The worker rejects a changed host, path, credential reference or binding revision before dispatch. It rechecks the decision and renews the lease immediately before sending. Choose a lease long enough to cover the peer timeout, the return to the queue and at least one second of slack. Local state transactions finish before the worker begins network I/O.

## Provider contract

Each action is one stateless [MCP 2026-07-28 Streamable HTTP](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http) request. The deployment supplies a static tool catalog. Peers must accept this schema without additional parameter-header annotations. OpenMSP supports neither server-selected tools nor executable commands in a binding.

- The JSON-RPC method is `tools/call`. The tool name is from the [typed registry](../domains/actions/tools.blood). The request ID and `X-OpenMSP-Idempotency-Key` equal the action ID.
- `params.arguments` contains the reviewed `target_uris`, `expected_revision` and `parameters`. The provider must resolve only the authorized targets, enforce its own tenant and tool permissions, and compare the revision at the time of mutation. Deduplicate by tenant and action ID.
- `params._meta` includes the protocol version, client capabilities and client identity. Its `openmsp/action` object carries the tenant, action ID and payload digest. No lease, reviewer identity or work history is sent.
- The provider must return HTTP 200 with a matching JSON-RPC result, `resultType` equal to `complete`, server identity metadata, a content array and typed `structuredContent`. Keep the evidence reference and summary suitable for staff to read.
- Use `application/json` or a finite `text/event-stream` body of at most 256 KiB. For an event stream, use UTF-8 with an optional single initial byte-order mark. LF, CRLF and CR all end a line. End every event with a blank line, including the last one. The worker accepts up to 127 event boundaries, counting comments and related notifications toward this limit. Include exactly one result.

```json
{
  "agent_action_id": "same-id-as-request",
  "outcome": "SUCCEEDED",
  "evidence_reference": "provider/change/31",
  "summary": "Verified five replicas."
}
```

For an explicit failure return `FAILED` with `isError` true and evidence. A partial or uncertain change must not be reported as a definitive failure. A timeout, redirect, malformed result, unrecognized response ID or contradictory evidence requires [reconciliation](actions.md#worker-contract). Never automatically resend an uncertain action. For a delayed supplier profile response, the enrolled worker can [forward the evidence](managed-changes.md#record-a-delayed-supplier-reply) separately. The control gateway retains it for review.

## Check a tool review

Only `service.changeProfile` accepts a `profile` confirmation. If another tool returns one during its lease, the worker discards that evidence and reports `UNKNOWN` for the original action. An accepted report saves one receipt and places the action in `REVIEW`.

The queue's clock decides whether a report reached it before `leased_until`. When its own clock reaches the deadline, the worker still submits ordinary tool reports and definitive supplier replies. It withholds supplier replies with a private reference containing `@` and flags them for review. At expiry an unresolved action appears in `REVIEW` with the last lease revision and no new receipt. If the worker has no usable supplier reply by the deadline, it can flag the review even when the queue is offline.

A timely supplier reference can include an internal space, as in `supplier change 28`. After the queue confirms expiry, a [delayed supplier reference](managed-changes.md#record-a-delayed-supplier-reply) must contain no whitespace or `@`. A stop during the call or before the delayed write preserves the stop and refuses the old revision. The worker never repeats the tool call.

If the queue denies access or cannot confirm storage, have the assigned local worker inspect the [current action](reference/automation.md#getagentaction). Edge credentials cannot read actions. Follow the [edge recovery steps](edge.md#after-an-interruption) so staff can check `ListAgentActions` by action ID or the proposing worker can use `GetAgentAction`.

The [cycle summary](worker.md) counts newly observed reviews in `reviewed_later`. Both workers exit 2 with `--once` when this counter is positive. An idle restart can exit 0 while the earlier action still awaits verification.

### Recover a reply when another writer wins

Before enabling supplier changes, arrange for the supplier to retain the original response under the `tenant_id` and `agent_action_id` sent with the call. Keep the worker's cycle output in a restricted log. Each `supplier_handoffs` entry identifies a definitive reply that lost a race. An empty list can also mean there was no usable reply.

1. Select the cycle's tenant. Look up the entry's `agent_action_id` with [ListAgentActions](reference/automation.md#listagentactions) as authorized staff. Compare `dispatch_version` with the stored revision. A stop and a later decision can each advance the revision. `action_stopped` means a stop won, `supplier_reported` means another reply was saved and `supplier_decided` means an independent reviewer settled the action. The counter flags a review even if the stored decision is final.
2. Retrieve the original response from the supplier by the same tenant and action ID. Use a read-only lookup. Never repeat `service.changeProfile`. To compare `receipt_sha256`, encode the original [ToolReceipt](../domains/actions/evidence.blood) with its exact strings and empty defaults for `summary` and `evidence_reference`. Omit absent optional objects. Use [ordered JSON](../kernel/record_json.blood) (recursively sorted keys, compact UTF-8, no trailing newline) and SHA-256 in lowercase hex. The digest checks a match; it cannot reconstruct the receipt or authenticate its source.
3. Keep a stop or final decision in place. Escalate missing records, a mismatch or contradictory evidence with the supplier and the independent administrator. For an unresolved action, check the current revision and follow the [delayed reply and independent review rules](managed-changes.md#record-a-delayed-supplier-reply). Never overwrite an existing report. Only the original worker can attach eligible evidence, and the reviewer must use separate evidence.

The summary is emitted at the end of a cycle. If output was lost, check the queue's `REVIEW` actions and the supplier's records even when the restarted worker is idle.

## Verify a peer integration

Run `blood test tests/tools tests/state/tool_sessions.blood tests/state/tool_outcomes.blood --engine native`. The network test connects a real worker to Blood's own MCP server over a private TLS listener, checking protocol headers, typed arguments and a structured receipt. The [worker models](verification/actions.md#reach-a-worker-or-supplier) cover profile reload, receipt framing, lease deadlines, printed counts, exit status and absence of a second dispatch. These checks cannot establish the behavior of a deployed provider.
