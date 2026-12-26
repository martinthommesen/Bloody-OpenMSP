# Security policy and review guidelines

## Scope

This is a pre-production Blood implementation for local evaluation with synthetic data. The local database, configured identities and signing secret are trusted administrative inputs. Local `call` has owner access. The plain HTTP commands bind to loopback. The [mutually authenticated gateway](docs/transport.md) can listen on an explicitly configured address. Blood's cryptographic package is pre-alpha and unaudited. Keep real customer data and production credentials out of this deployment.

Before reviewing, thoroughly understand the pinned Blood release as required by [AGENTS.md](AGENTS.md). Review the actual deployment and [transaction model](docs/architecture.md). External identity, policy, key custody and immutable storage systems in upstream OpenMSP do not establish guarantees for this build.

## Encryption requirements

Only quantum-resistant encryption is permitted. Require AES-256-GCM with 32 bytes of random key material for private persisted content. Reject unknown schemes, malformed envelopes and authentication failures before using their contents. Use vetted library operations and distinct contexts for each use. A 64-character hex string only establishes the encoding. Generate the key from the operating system and keep it separate from the database.

Remote communication requires authenticated post-quantum transport with no weaker fallback. Check the actual connection, peer identity and parameters. An HTTPS URL alone is insufficient. The pinned Blood TLS package lacks post-quantum negotiation. The [OpenSSL adapter](transport/) restricts both sides to TLS 1.3, ML-KEM-1024, ML-DSA-87 and AES-256-GCM. Review the entire verified chain, SAN checks, threading contract and every allowed FFI symbol. Keep deployment keys out of persistent plaintext storage. Use a protected read-only memory mount for leaf keys. Certificate trust never replaces command authorization. Local development HTTP is unencrypted and must stay on trusted loopback. Never expose it directly or configure a conventional TLS proxy as a substitute. Treat provider-controlled encryption that cannot meet this policy as unsupported.

## Security review guidelines

Trace a changed input from authentication through authorization, mutation, storage, response and asynchronous effects. For each trust decision, identify the trusted source and what happens when it is missing, expired, stale or malformed.

| Boundary | Evidence to require |
| --- | --- |
| Identity and tenancy | The principal comes from trusted configuration or a validated credential. Route permissions and all tenant selectors agree before a read, write or replay. Background jobs and cross-tenant operations check each affected scope. |
| Provider operator | Check the `provider_operator` binding to `_provider`, explicit company, live directory period, approval revision, suspension history and any ticket lease before returning customer data or replaying a write. Test a second actor, a different company, adjacent shifts, suspension, revocation and restart. Only the owner holds `*`. |
| Ticket access | Check the role, company policy revision, live ticket, shift and expiry on use and retry. Show the caller only their own state and deadlines before authorization. Test a pending decision and a stale withdrawal against a replacement grant in the same second. |
| Visibility | List, search, detail, sync, trace, knowledge, attachment and notification paths respect the same audience. Loss of access removes cached records. Tombstones do not disclose unrelated records. |
| Privileged actions | Tier caps only narrow authority. Unknown tools and missing facts fail closed. Approval binds to the reviewed payload, targets, actors and connector revision. Modification invalidates earlier approval. An independent reviewer satisfies each required role. |
| Transactions | A stale version, rejected input or failed secondary write cannot partially commit. Idempotency keys bind to principal, scope, operation and payload. Restore and retry tests include ambiguous provider outcomes. |
| [HTTP process metrics](docs/runtime-metrics.md) | Check separate post-quantum listeners and dedicated credentials. Keep labels finite. Exclude URLs, company data, identities, bodies, tokens and error details. Scraping should never reach a command handler. |
| Workers and leases | Validate ownership, expiry, cancellation and current binding before side effects. A reassigned task rejects late results. A timed-out mutation requires reconciliation before replay. |
| Data protection | Keep credentials, plaintext profiles and bearer material out of logs, traces, URLs, durable receipts and fixtures. Check retention and erasure across copies. Separate audit metadata from sensitive payloads. |
| Files and network | Bound input size and work. Verify attachment ownership, digest, length and expiry. Use explicit connector destinations and tenant-scoped secret references. Recheck redirects and avoid forwarding credentials to a different origin. |
| [Company metrics](docs/operations-metrics.md) | Pin one company at process startup. Use a distinct bearer and mutually authenticated peer. Keep the normal gateway and scrape routes separate. Check suspension and elevation on every read. Keep identifiers, errors, secrets and payloads out of both values and labels. |
| Blood and dependencies | Inspect manifest capabilities, transitive grants, lockfile revisions, host layers and FFI. Test malformed data, overflow, byte offsets and cleanup on early exits. Preserve integrity checks when decoding errors occur. |

Use synthetic tenants and disposable credentials. Write positive and negative tests through the same public command. Check storage after rejection and after reopening. For time-dependent behavior, control the clock and test immediately before, at and after the deadline. For browser changes, verify logout, scope changes, other tabs and offline state with representative data.

Treat unauthorized disclosure, unintended external mutation, irreversible data loss and forged approval as release-blocking. Record the affected revision, necessary privileges, expected behavior, observable impact and a safe local reproduction. Distinguish a new regression from an existing limitation. Do not include customer data or working credentials in a review.

## Reporting

Use GitHub's private vulnerability reporting option for this repository if available. Otherwise contact the maintainer privately and arrange a secure channel before sharing sensitive details. Do not disclose sensitive reports in public issues, PR descriptions, comments or CI output. For accidental credential exposure, revoke the credential and preserve redacted evidence for the maintainer.
