# Connect two OpenMSP installations

Use `gateway` and `request` for a private evaluation with synthetic data. They use the same HTTP application and commands as the local workspace. The gateway checks the client certificate first. Each API request also needs its own bearer credential to select a principal, role and tenant. A certificate by itself conveys no application permissions.

```text
client profile + OPENMSP_TOKEN
   │  one TLS connection to a pinned address
   ▼
gateway profile + client identity check
   │  authenticated HTTP/1.1
   ▼
Web → principal → command → tenant transaction
```

## Dependencies

Use 64-bit Linux, Blood 0.0.23, Clang 16 or newer and a threaded build of OpenSSL 3.5 or newer in the 3.x series with the default provider, CLI and development libraries. Build and run with the same supported library. The Blood package links `libssl` and `libcrypto`. Treat the native libraries, provider configuration, system clock and host account as trusted. The CLI is also required for fresh certificates in tests. Confirm your installation with `openssl version -a` and `blood test tests/transport --engine native`.

The pinned Blood TLS library lacks the required algorithms. [The binding](../transport/abi.blood) allows only explicitly listed OpenSSL symbols. Blood owns configuration, checks, socket I/O and the HTTP codec. OpenSSL handles TLS and certificate verification. Every worker has its own context and each connection has a single owner. Follow [OpenSSL's threading rules](https://docs.openssl.org/3.5/man7/openssl-threads/) when changing the binding.

## Provision identities

Issue two distinct leaves directly from a private root. Provide each process with the root certificate, its own leaf and its own key. The server example expects the client's exact DNS identity `worker.example.test`. The client expects `msp.example.test`. Use lower-case DNS names with at least two labels. Addresses may be IPv4 or bracketed IPv6 literals with a port. The client performs no DNS lookup.

| File | Requirement |
| --- | --- |
| Root certificate | Single DER certificate, ML-DSA-87 public key and signature, CA and certificate-signing usage |
| Leaf certificate | Single DER certificate, ML-DSA-87 public key and signature, exact DNS subject alternative name, digital signature usage and matching clientAuth or serverAuth extended usage |
| Leaf key | Matching ML-DSA-87 private key in unencrypted DER, provided by a trusted secret mount in memory |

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
  "workers": 4
}
```

Use the [private database setup](../README.md#try-a-private-local-database) to configure `OPENMSP_SECRET`, `OPENMSP_DB`, a tenant and `OPENMSP_KEYS`. Run `./openmsp gateway gateway.json`. A misconfigured local name, key or profile fails before listening. The server name and port establish the exact HTTPS origin used by browser forms. Trust one client DNS identity per gateway. Restart to load new settings or revoke credentials. A restart also invalidates browser sessions.

## Call from a client

Use a separate client profile like `client.json`. The address must reach the gateway. Its peer name determines both the certificate check and HTTP Host.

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

Supply `OPENMSP_TOKEN` through a trusted environment source using the provisioned tenant-scoped key. The client does not need the database, server key map or storage secret. Prefer standard input for sensitive payloads.

```sh
./openmsp request client.json GetTenant '{"tenant_id":"acme"}'
echo '{"kind":"TROUBLE_TICKET","title":"Link down","idempotency_key":"outage-1"}' |
  ./openmsp request client.json CreateWorkItem -
./openmsp request client.json ListWorkItems
./openmsp request client.json VerifyAuditChain
```

A successful command writes JSON to stdout. Failures write a structured error to stderr and exit nonzero. Check the profile paths and permissions for `File`, issuance and validity for `Certificate` or `Handshake`, addresses and capacity for `Socket` or `Timeout`. A 401 after a valid connection means the application did not accept the bearer. A transport error after sending a mutation leaves its outcome uncertain. Reconcile against the record or retry the same command with the same key and payload. Never manufacture a new key to resolve an ambiguous outcome.

## Enforced profile and limits

- Only TLS 1.3, ML-KEM-1024 key establishment, ML-DSA-87 signatures and TLS_AES_256_GCM_SHA384. Both peers verify certificate chains and exact DNS names. Every verified certificate, including the root, must meet the key and signature policy. Wildcard and common-name matching are disabled. There is no fallback to another suite or a conventional TLS endpoint.
- The client sends no credentials before verifying the server. The gateway dispatches no HTTP requests before verifying the client. Session tickets and session caching are disabled. One request per connection, no redirects or automatic retries. The client requires a TLS `close_notify` at the end of the response. An abrupt TCP close fails the request even if all expected body bytes arrived. After a clean close the receiver sends its own alert within the original deadline. A write failure on this last alert leaves the authenticated response usable. See [RFC 8446 $6.1](https://www.rfc-editor.org/rfc/rfc8446#section-6.1).
- The timeout defaults to 10 seconds and accepts 100 through 120000 milliseconds. Time spent waiting in the bounded queue counts against the socket deadline. This does not interrupt an application transaction already in progress. The gateway defaults to four workers, configurable from one to 64. HTTP request and client reply bodies are capped at 4 MiB. Use bounded queries.
- Outbound `Endpoint.send` starts one monotonic deadline before address validation, credential loading and HTTP encoding. An expired request stops before connect. Otherwise the socket receives only the remaining time for connect and the original deadline for TLS, request and response. A slow local file operation may finish after expiry. Direct `roundtrip` callers supply a prepared TLS context and retain a connection timeout starting after encoding.
- This profile is intended for explicitly provisioned peers. Many browsers and SaaS endpoints cannot negotiate it. Use the [trusted loopback demo](workspace.md) for ordinary browser evaluation. Do not weaken the remote profile to connect a peer. There is no automatic certificate renewal, live CRL or OCSP checking, hardware key custody, multi-node session replication or independent security certification. Keep lifetimes short and restart with fresh trust material when a credential changes.
