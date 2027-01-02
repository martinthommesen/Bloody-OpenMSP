# Security policy

## Scope

This is a pre-production Blood implementation for local evaluation with synthetic data. The local database, configured identities and signing secret are trusted administrative inputs. Local `call` runs with owner access. The plain HTTP commands bind to loopback. The [mutually authenticated gateway](docs/transport.md) can listen on an explicitly configured address. Blood's cryptographic package is pre-alpha and unaudited. Keep real customer data and production credentials out of this deployment.

The [local transaction model](docs/architecture.md) describes the guarantees of this build. External identity, policy, key custody and immutable storage systems in upstream OpenMSP do not establish guarantees here.

## Encryption requirements

Only quantum-resistant encryption is permitted.

- Persisted private content uses AES-256-GCM with 32 bytes of random key material.
- Reject unknown schemes, malformed envelopes and authentication failures before using their contents.
- Use vetted library operations and distinct contexts for each use. A 64-character hex string only establishes the encoding.
- Generate the key from the operating system and keep it separate from the database.

Remote communication requires authenticated post-quantum transport with no weaker fallback. An HTTPS URL alone is insufficient; the pinned Blood TLS package lacks post-quantum negotiation. The [OpenSSL adapter](transport/) restricts both sides to TLS 1.3, ML-KEM-1024, ML-DSA-87 and AES-256-GCM. Authentication requires a verified chain, peer identity and negotiated parameters.

Keep deployment keys out of persistent plaintext storage and use a protected read-only memory mount for leaf keys. Certificate trust never replaces command authorization. Local development HTTP is unencrypted and must stay on trusted loopback. Never expose it directly or configure a conventional TLS proxy as a substitute. Provider-controlled encryption that cannot meet this policy is unsupported.

## Data and authority

Current authority governs every affected tenant, record, retry and background action. Revocation applies to cached and shared views. An approval covers only the reviewed action, actors, destination and revision. An uncertain external mutation requires reconciliation before replay. [Verification coverage](docs/verification.md) describes which scopes, failures and recovery paths have been exercised.

Credentials, plaintext profiles and bearer material must stay out of logs, traces, URLs, durable receipts and fixtures. [Process metrics](docs/runtime-metrics.md) and [company metrics](docs/operations-metrics.md) require separate authenticated listeners and dedicated credentials. Labels must exclude identities, secrets, payloads and error details.

Unauthorized disclosure, unintended external mutation, irreversible data loss and forged approval block release.

## Reporting

Use GitHub's private vulnerability reporting option for this repository if available. Otherwise contact the maintainer privately and arrange a secure channel before sharing sensitive details.

Include the affected revision, necessary privileges, expected behavior, observable impact and a safe local reproduction. Omit customer data and working credentials.

Do not disclose sensitive reports in public issues, PR descriptions, comments or CI output. For accidental credential exposure, revoke the credential and preserve redacted evidence for the maintainer.
