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

## Check each launch

| Command | Checks before serving | Check in deployment |
| --- | --- | --- |
| `serve` with runtime metrics | Different ports; valid metrics TLS profile and matched private key; dedicated bearer checked against the store key, application key map, and any client and company bearer in the environment. | Compare the metrics port, names, keys, trust roots and bearer against other processes and any upstream TLS terminator. |
| `gateway` with runtime metrics | All `serve` checks plus both TLS profiles, separate server and peer names, separate file paths, and distinct root and leaf public keys across listeners. This also detects copied certificates and keys used in reissued certificates. | Check the remote collectors' keys, independently launched endpoints and deployment secrets. |
| `metrics-gateway` | Valid local TLS profile and key pair. The company bearer must differ from the store key and any visible `OPENMSP_TOKEN` and `OPENMSP_RUNTIME_TOKEN`. If `OPENMSP_RUNTIME_PROFILE` is supplied, the port, names, paths and public keys must be distinct from that profile. | Compare all application bindings and other listeners separately. This process never loads the application key map. |

All three modes reject a busy address. Paired starts join both tasks on failure. Confirm that each expected address can be bound again after stopping the process that occupied it. Check the [company reader](operations-metrics.md#serve-a-private-endpoint) separately.

Before starting, compare the deployment's complete listener inventory and secret references in the protected configuration system. Check for aliases by comparing public keys in certificate files, including CA keys, and comparing actual bearer values privately. Do not print the values or include them in monitoring labels. Keep the profile and DER files in an immutable, access-controlled directory for the lifetime of the process. A launch can only check the files and environment it can see.

To rotate, issue a fresh metrics CA, service and collector keys and certificates with their dedicated names, and a new bearer. Stage them privately at both ends. Drain the affected collector, stop the listener pair or company reader, switch the file set and secret together, then restart. Verify the intended collector gets 200, an old bearer gets 401 with the new TLS profile, and an old certificate cannot connect. Verify the command port still rejects `/metrics`. Retire the old material and resume collection. A paired restart resets the process counters.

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

The [fixed labels](../observability/requests.blood) exclude request paths, business identifiers, principals and error messages. A collector that cannot establish the required cryptographic profile cannot scrape this endpoint. The [listener checks](verification/setup.md#connect-and-observe-the-service) cover port conflicts and restart.

For an end-to-end comparison, [replay the incident workload](incident-latency.md). It measures client and command intervals separately and checks each company's visible replies after the run. The process histogram alone cannot answer that question.
