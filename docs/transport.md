# Connect two OpenMSP installations

Use `gateway` and `request` for a private evaluation with synthetic data. They use the same HTTP application and commands as the local workspace. The gateway checks the client certificate first. The RPC, event, object, SCIM and TM Forum APIs also require a bearer credential. Browser requests use a session. Health probes and schema documents need no application credential. A certificate by itself conveys no application permissions.

```text
client profile + OPENMSP_TOKEN
   │  one TLS connection to a pinned address
   ▼
gateway profile + client identity check
   │  authenticated HTTP/1.1
   ▼
Web, then principal, then command, then tenant transaction
```

## Dependencies

Choose a [native development host and its required Clang version](development.md). Use Blood 0.0.30 and a threaded build of OpenSSL 3.5 or newer in the 3.x series with the default provider, CLI and development libraries. Build and run with the same supported library. The Blood package links `libssl` and `libcrypto`. Treat the native libraries, provider configuration, system clock and host account as trusted. The CLI is also required for fresh certificates in tests. Confirm your installation with `openssl version -a` and `blood test tests/transport --engine native`.

[The binding](../transport/abi.blood) allows only explicitly listed OpenSSL symbols. OpenSSL handles TLS and certificate verification. Blood owns configuration, checks, socket I/O and the HTTP codec. The [socket adapter](../transport/socket.blood) passes only OpenSSL records to the TCP socket and uses `tls.Disabled` to reject a second TLS backend inside Blood's HTTP library. Each connection handler has its own [OpenSSL context](https://docs.openssl.org/3.5/man7/openssl-threads/) and each connection has a single owner.

## Provision identities

Issue two distinct leaves directly from a private root. Provide each process with the root certificate, its own leaf and its own key. The server example expects the client's exact DNS identity `worker.example.test`. The client expects `msp.example.test`. Use lower-case DNS names with at least two labels. Addresses may be IPv4 or bracketed IPv6 literals with a port. The client performs no DNS lookup.

| File | Requirement |
| --- | --- |
| Root certificate | Single DER certificate, ML-DSA-87 public key and signature, CA basic constraints and keyUsage exactly `keyCertSign` |
| Leaf certificate | Single DER certificate, ML-DSA-87 public key and signature, one exact DNS subject alternative name, keyUsage exactly `digitalSignature`, and exactly one role EKU OID (`clientAuth` or `serverAuth`) |
| Leaf key | Matching ML-DSA-87 private key in unencrypted DER, provided by a trusted secret mount in memory |

The local leaf must chain to the configured trust root. OpenSSL performs that local chain verification with the role purpose before the gateway opens its listener or the client connects. The DNS subject alternative name is read as raw length-aware IA5String bytes, not through a presentation formatter; control, high-bit, backslash, wildcard and multiple values are refused. The local root, leaf, key pairing, validity interval, role and applicable server name are checked before use.

Keep the root signing key offline. Never distribute it to application hosts. Keep each leaf key on a private read-only memory mount. Do not put unencrypted keys on persistent disk, in images or in the repository. Protect secret delivery, environment variables, temporary storage, backups and crash dumps. Use a protected temporary filesystem for tests. The [test fixture](../tests/transport/fixtures.blood) shows how disposable certificates are issued for a one-day loopback test. Its temporary directory is removed on ordinary exit.

Profiles and identity files must be regular files of at most 64 KiB. The last component cannot be a symlink. Use absolute paths under directories writable only by the deployment administrator. Relative paths resolve from the current working directory.

## Start the gateway

Create a private gateway profile like `gateway.json`. Bind to an address on your own host. Start with loopback.

```json
{
  "address": "127.0.0.1:3443",
  "server_name": "msp.example.test",
  "identity": {
    "trust_root": "/run/msp/ca.der",
    "certificate": "/run/msp/server.der",
    "private_key": "/run/msp/server.key.der",
    "peer_name": "worker.example.test"
  },
  "timeout_ms": 10000,
  "workers": 4,
  "admission": {
    "setups": 4,
    "pending": 4,
    "ready": 8,
    "principal_running": 2,
    "principal_queued": 4
  }
}
```

Use the [private database setup](../README.md#try-a-private-local-database) to configure [one store key source](runtime.md#select-the-store-key), `OPENMSP_DB`, a tenant and `OPENMSP_KEYS`. Run `./openmsp gateway gateway.json`. The gateway checks the profile, server name and local TLS identity and chain against the certificate profile before it listens. The server name and port establish the exact HTTPS origin used by browser forms. Trust one client DNS identity per gateway. Restart to load new settings or revoke credentials. A restart also invalidates browser sessions.

Run `./openmsp status` with the same `OPENMSP_DB` and key source as the gateway. Then check [store readiness](runtime.md#check-readiness) with `GET /readyz` over the configured TLS connection. `GET /livez` can succeed even when the database is missing or a well-formed key is wrong for that store.

## Call from a client

Use a separate client profile like `client.json`. The address must reach the gateway. Its peer name determines both the certificate check and HTTP Host. The client validates its local trust root and leaf chain, key pairing, validity, role and exact SAN syntax before opening a connection.

```json
{
  "address": "127.0.0.1:3443",
  "identity": {
    "trust_root": "/run/worker/ca.der",
    "certificate": "/run/worker/client.der",
    "private_key": "/run/worker/client.key.der",
    "peer_name": "msp.example.test"
  },
  "timeout_ms": 10000
}
```

For direct API calls, send `Authorization: Bearer <token>`. The [gateway](../gateway/bearer.blood) accepts any [letter case for the scheme](https://www.rfc-editor.org/rfc/rfc9110.html#section-11.1) and [one or more ASCII spaces](https://www.rfc-editor.org/rfc/rfc6750.html#section-2.1) before the token. Preserve the token exactly, including the lowercase `scim.` prefix on issued provisioning credentials.

Supply `OPENMSP_TOKEN` through a trusted environment source using the provisioned tenant-scoped key. The client does not need the database, server key map or storage secret. Prefer standard input for sensitive payloads.

```sh
./openmsp request client.json GetTenant '{"tenant_id":"acme"}'
echo '{"kind":"TROUBLE_TICKET","title":"Link down","idempotency_key":"outage-1"}' |
  ./openmsp request client.json CreateWorkItem -
./openmsp request client.json ListWorkItems
./openmsp request client.json VerifyAuditChain
```

`request` prints the JSON result to stdout. A command fault normally produces a JSON error on stderr and exit status 1. If the command succeeds but writing to stdout fails, `request` can exit 1 without a complete JSON result or a JSON error. Verify the outcome before retrying a write.

- For `400 invalid_argument` with `cannot read connection profile`, check the path and permissions of the JSON file passed to `request`.
- For `502 transport` with `File`, check the files named by `trust_root`, `certificate` and `private_key` in that profile. Each must be a readable, regular file of 1 to 65,536 bytes. For `Key`, check the [private key format](#provision-identities) and its match to the leaf certificate.
- For `Certificate`, check ML-DSA-87 key and signature, local leaf chaining to the configured trust root, root CA basic constraints and exact certificate-signing keyUsage. Check leaf non-CA basic constraints, exact digital-signature keyUsage, exactly one clientAuth or serverAuth extended usage OID, and both validity bounds. Missing, extra or invalid required extensions are refused before startup, outbound use or peer data. For `Name`, check the raw exact lower-case DNS subject alternative name bytes, the gateway `server_name` and the configured `peer_name`; control, high-bit, backslash, wildcard, multiple and common-name matches are refused. For `Handshake` or `Chain`, check issuance and the verified chain. For `Socket` or `Timeout`, check addresses and capacity. A 401 after a valid connection means the application did not accept the bearer.
- A transport error after sending a write leaves its outcome uncertain. [Check the result before retrying](runtime.md#read-the-result).

## Enforced profile and limits

- Only TLS 1.3, ML-KEM-1024 key establishment, ML-DSA-87 signatures and TLS_AES_256_GCM_SHA384. Both peers verify certificate chains and exact DNS names. Every verified certificate, including the root, must meet the ML-DSA-87 key and signature policy. The trust root must have CA basic constraints and keyUsage exactly `keyCertSign`. Each leaf must be non-CA, have keyUsage exactly `digitalSignature`, exactly one clientAuth or serverAuth extended usage OID for its role and one exact raw DNS subject alternative name, with a current validity interval. The local leaf must chain to the configured trust root. Local identities are checked before the listener starts or the client connects; peer identities are checked before any application record is accepted. Wildcard and common-name matching are disabled. There is no fallback to another suite or a conventional TLS endpoint.
- OpenSSL verifies the peer chain, purpose and hostname during the TLS handshake and exposes the verified chain for the post-handshake profile checks. OpenMSP applies its stricter certificate profile and negotiated-policy checks immediately after the handshake, before any application record is sent or accepted. The client may send its TLS client certificate and CertificateVerify during the handshake before the profile check completes. Those profile checks are not inside the OpenSSL verify callback. It sends no application credentials or HTTP request before the profile check completes. The gateway dispatches no HTTP requests before verifying the client. Session tickets and session caching are disabled. One request per connection, no redirects or automatic retries. The client requires a TLS `close_notify` at the end of the response. An abrupt TCP close fails the request even if all expected body bytes arrived. After a clean close the receiver sends its own alert within the original deadline. A write failure on this last alert leaves the authenticated response usable. See [RFC 8446, section 6.1](https://www.rfc-editor.org/rfc/rfc8446#section-6.1).
- The timeout defaults to 10 seconds and accepts 100 through 120000 milliseconds. Time spent waiting in the bounded queue counts against the socket deadline. This does not interrupt an application transaction already in progress. The gateway defaults to four workers, configurable from one to 64. HTTP request and client reply bodies are capped at 4 MiB. Use bounded queries.
- Outbound `Endpoint.send` starts one monotonic deadline before address validation, credential loading and HTTP encoding. An expired request stops before connect. Otherwise the socket receives only the remaining time for connect and the original deadline for TLS, request and response. A slow local file operation may finish after expiry.
- This profile is intended for explicitly provisioned peers. Many browsers and SaaS endpoints cannot negotiate it. Use the [trusted loopback demo](workspace.md) for ordinary browser evaluation. Do not weaken the remote profile to connect a peer. There is no automatic certificate renewal, live CRL or OCSP checking, hardware key custody, multi-node session replication or independent security certification. Keep lifetimes short and restart with fresh trust material when a credential changes.

### Check a reply before retrying

The 4 MiB limit is **4,194,304 encoded body bytes**, inclusive. HTTP headers are separate. JSON quotes, escape sequences and every UTF-8 byte count. A small input can produce a larger reply, for example when a command adds the current work item, consistency position and audit seal.

The [gateway adapters](../adapters/reply.blood) measure the JSON they will return, not the size of the internal record. TMF detail reads, list pages and usage downloads use the same limit after projection; a `304` decision and list field selection happen before measurement, so a cached read and a reduced-field page stay available. No-op edits and saved receipt replays use the same projected reply check. For writes, the [transaction](../adapters/database/transactions.blood) has already checked access and staged any notifications and retry receipt. It has not written a partition or attempted `COMMIT`. A `422 reply_too_large` at that point means **this attempt published no changes**. A first refusal consumes no key. A replay can still have an earlier committed result. Inspect that result locally rather than trying another key. The local `call` command has no gateway reply cap.

If another handler produces an oversized body only after dispatch, the TLS listener replaces it with a small diagnostic. A read can request less data; a write gets a 503 warning, not a promise of rollback. A missing, truncated or unreadable write reply after sending starts is also uncertain. Follow [Retry a command](commands.md#retry-a-command).

### Plaintext lifetime

The TLS transport clears its [plaintext buffers](../transport/plaintext.blood) before replacing or discarding their backing storage. Growth copies live bytes into a new bounded allocation and wipes the old block before release. The one-request [socket path](../transport/socket.blood) keeps ownership of the receive and encoded response buffers through HTTP processing. The same cleanup runs on normal return, refusal, cancellation and I/O errors. The TLS read scratch block and serialized client request are cleared separately.

This is not a process-wide erasure guarantee. It excludes caller-owned inputs and returned results, application records and copies internal to Blood's HTTP/JSON libraries, OpenSSL, the allocator and the OS. It does not cover abrupt process termination, memory dumps or swap.

### Share one gateway among clients

The [listener plan](../transport/policy/endpoint.blood) pairs a validated address with the [capacity limits](../transport/policy/admission.blood) from `workers` and the optional `admission` object. Its settings apply to all tasks in the serving process for the configured peer. Separate metrics listeners have their own budget. The loopback development server uses Blood's local HTTP server.

| Field | Default for four workers | Rule |
| --- | --- | --- |
| `workers` at the top level | 4 | 1 to 64 running requests, including response writes |
| `setups` | 4 | 1 to 64 TLS handshakes and request reads. Defaults to the smaller of `workers` and 4 |
| `pending` | 4 | 1 to 64 sockets waiting for setup. Defaults to the smaller of `workers` and 16 |
| `ready` | 8 | 2 to 64 complete requests waiting for a worker. Defaults to twice `workers`, capped at 32 |
| `principal_running` | 2 | 1 through `workers`. Defaults to half the workers rounded up |
| `principal_queued` | 4 | 1 through `ready` minus one. Defaults to half the ready queue rounded down |

The first four limits together cannot exceed 128. Choose a smaller total to reduce memory, descriptor and TLS context use. At one worker the defaults allow one setup, one socket waiting for setup and two ready requests, at most one waiting per client. A stalled handshake can delay other handshakes until its deadline. It cannot take the worker from a complete request.

Budget `1 + workers + setups + ready` runtime carrier threads per TLS listener, including its accept loop. `pending` needs descriptors, not extra threads. With the defaults, one gateway needs 17 carriers. Add the metrics listener's requirement when enabled; a loopback application alongside TLS metrics needs one extra carrier. This is a thread ceiling, not a CPU count.

On a capacity error, reduce `workers`, `setups` or `ready`, or raise the process or container thread limit. The [startup check](../transport/startup.blood) gives workers two seconds to see all forks submitted and the accept loop two seconds to see all workers enter. An inline fallback cannot wait indefinitely for the caller that started it. A failed start closes the queue, joins submitted workers and releases the listener and TLS contexts before returning. These bounds cover the startup waits, not certificate I/O, OS scheduling or active request shutdown.

Setup ends after peer verification, a complete single HTTP request and identification. The [gateway](../gateway/capacity.blood) uses the configured principal's home tenant, actor and role across keys and live browser sessions. [Provisioning](../adapters/capacity.blood) uses the issued credential ID after a current read. No lease is held while waiting. Sign-in and unidentified requests share an allowance. The metrics token uses a separate identity. No submitted tenant selects a budget. The application authenticates again and checks current command permissions at dispatch.

The [scheduler](../transport/admission/schedule.blood) grants a free worker immediately when a client has room. On release it takes the earliest eligible client, preferring a different client from the last grant. It keeps each client's order and moves the winner's other requests behind waiting competitors. An independent client can use spare workers while a busy client waits. With one worker, a ready second client gets the next turn ahead of another request from the running client. An eligible client's first request waits at most `ready + 1` grants while eligible. Elapsed time depends on the running handlers. A command already running may finish after the connection deadline.

### Recover from capacity limits

- A full setup queue closes the new socket before TLS. Wait before reconnecting. A client that already sent a command must still reconcile an uncertain outcome.
- The client and shared queue limits apply only when a request must wait. A full client queue returns 429 even if the shared queue is also full. Otherwise, a full shared queue returns 503. An unavailable identity store can return 503 before scheduling. A plain-text reply beginning `Request not started.` with the header `Retry-After: 1` confirms the gateway did not dispatch the command. Wait at least one second before resubmitting the same input, including the original key if supplied.
- The `request` CLI reports the exact admission refusal and retry header as `429 admission_busy` or `503 admission_busy`. An arbitrary plain-text error does not confirm that a write was refused.
- A structured `503 store_busy` means the database transaction could not complete. Pause before resending the same request with its original key if supplied.
- A structured `503 commit_unknown` means the local commit outcome is uncertain, not an automatic-retry response. Stop writers, inspect the store and reconcile the result before considering any retry; never automatically retry a write, never change the key, and never resend a committed command with a fresh key. For an unkeyed `replay`/`omit_secret` write or a `no_receipt` command, inspect the record, action or lease before acting again. Follow the [retry policy](commands.md#retry-a-command).
- While a request waits, the gateway checks for a socket hangup or error at least once per 50 ms of scheduled waiting and checks again before dispatch. A lost network path may remain undetectable until the deadline or a failed write. Closing a client cannot undo a transaction that has started.
- One [absolute deadline](../transport/policy/deadline.blood) runs from acceptance through setup, both queues and the response. An expired request cannot start. A timeout or missing reply after dispatch leaves the outcome uncertain. On shutdown the gateway stops accepting connections, drops unstarted work and waits for active handlers to finish. It never retries a mutation for the client.
