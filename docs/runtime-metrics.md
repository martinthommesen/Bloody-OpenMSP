# Watch the HTTP process

The counters track completed application requests, handler time and response classes for one running instance across all companies. A flat count can mean the process is idle or requests are still in progress. Only platform operators responsible for that instance should see them. Company users can check service reliability in their [workspace](reliability.md).

## Connect a collector

The default has no metrics listener. To enable one on `serve` or `gateway`, bind a separate port and provide a [gateway identity](transport.md). The application listener does not gain a metrics route. Keep the metrics certificate, trust root and bearer separate from customer and application credentials. The collector must negotiate TLS 1.3 with ML-KEM-1024, ML-DSA-87 and AES-256-GCM.

1. Save this synthetic example as `runtime.json`. Use numeric addresses, exact certificate names and private DER files. Replace the paths with the evaluation host's own files.

```json
{
  "metrics": {
    "address": "127.0.0.1:9742",
    "server_name": "metrics.example",
    "identity": {
      "peer_name": "collector.example",
      "trust_root": "/run/openmsp/metrics/ca.der",
      "certificate": "/run/openmsp/metrics/server.der",
      "private_key": "/run/openmsp/metrics/server.key.der"
    },
    "workers": 2,
    "timeout_ms": 5000
  }
}
```

2. Set `OPENMSP_RUNTIME_PROFILE` to the profile path. Provision a dedicated value from `./openmsp generate-key` as `OPENMSP_RUNTIME_TOKEN` at each end. Pass secrets through the process environment. Use the [normal settings](runtime.md#settings) for the application.
3. Start the application. A missing token, a malformed profile, reuse of a store or application key, or a shared port stops startup. If either server exits, OpenMSP cancels its sibling and waits for both listeners to return. Check both listeners after a restart.
4. Have the authenticated collector send `GET /metrics` with `Authorization: Bearer <runtime token>` and the metrics host. Leave the query and body empty. Expect Prometheus text format 0.0.4 with `Cache-Control: no-store`. Missing or invalid authorization returns 401. Fix the client configuration before retrying.

## Interpret a scrape

| Series | Unit and scope |
| --- | --- |
| `openmsp_http_requests_total` | Completed handler calls by `surface` and `status`. The nine interfaces are `probe`, `rpc`, `workspace`, `scim`, `tmf`, `schema`, `events`, `objects` and `unmatched`. Status is `1xx` through `5xx` or `other`. |
| `openmsp_http_request_duration_seconds` | Histogram of all handler durations in this process. The 11 finite upper limits range from 5 ms to 10 s. `+Inf` includes every request. The histogram count should equal the sum of all 54 request series in the same scrape. |

To [check store readiness](runtime.md#check-readiness), send `GET /readyz` to the application listener. The `probe` series combines `/healthz`, `/livez` and `/readyz`. A `2xx` can come from a liveness check alone. The runtime metrics listener returns counters without checking the store.

Connection setup, rejected TLS handshakes, requests discarded before reaching the application, response transmission and scrapes are outside the measurement. Startup resets all counters. Compute a rate on each process before combining replicas. Allow for startup and quiet periods when evaluating rates. For example, use this query to count application failures per second by interface.

```promql
sum by (surface) (rate(openmsp_http_requests_total{status="5xx"}[5m]))
```

No metric value comes from a request path, business identifier, principal or error message. Validate new routes against the [fixed vocabulary](../observability/requests.blood). Run `blood test tests/observability tests/state/observability --engine native` for the handler and listener checks. The [socket test](../tests/observability/pair.blood) occupies each port in turn and binds both again after shutdown. The [lifetime model](../tests/state/observability/lifecycle.blood) runs both exit orders with and without failures, then checks a fresh start. A collector which cannot establish the required cryptographic profile cannot scrape this endpoint.
