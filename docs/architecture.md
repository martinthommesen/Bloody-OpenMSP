# Local execution model

A command moves from a bearer-bound principal through the route table and scope checks to one Blood handler. The `call` command is a trusted local operator with direct database access. The `request` command uses [mutual TLS](transport.md) and a scoped bearer to reach the same application as local development HTTP. HTTP clients cannot set their role or actor in a command. An application can invoke the same handlers without the network.

Each tenant owns a separate SQLite row. The reserved provider row contains the tenant directory and published blueprints. The storage adapter opens a pinned read snapshot for queries. A writer acquires a transaction before reading either row. A command gets a mutable tenant partition and a read-only copy of its directory. An error discards the transaction. One SQL commit includes all resulting records, their audit journal, and any replay receipt.

## Storage protection

[Encryption](../kernel/encryption.blood) seals each complete partition before SQLite receives it. That includes the journal, receipts, attachments and private rows. Profiles also have a separate envelope within that partition. Each new seal uses 32 random salt bytes and a 12-byte nonce from the OS. HKDF-SHA-256 derives a fresh 32-byte key from the root, salt and context. AES-256-GCM authenticates the context including the current format, tenant, purpose and, for profiles, subject. The adapter authenticates the record before decoding its contents. Blood's linear secret wrapper and deferred cleanup wipe the derived key on ordinary exits.

The v7 format records [monthly usage evidence](usage.md). Profile and directory events contribute a seat status to the authenticated journal. The status contains no personal fields. Incidents retain their opening priority and service timers retain per-month outcomes. Previous formats cannot reconstruct these facts.

The format binds [retry receipts](commands.md#retry-a-command) to an ordered representation of the request and stores [typed order plans](orders.md) and [reviewed actions](actions.md). Work revisions record the time of the last lifecycle transition separately from the time of the latest edit. CloudEvents alarm identities use the resolved resource so an explicit and an implicit reference to the same resource can clear one another. Earlier records can contain two conflicting keys for the same condition. Each connector stores the first binding revision for its current provider identity. Earlier bindings lack this ownership boundary. Using those bindings could strand orders or authorize an unrelated provider. The adapter rejects earlier stores. Start with a new path and keep any old file separate.

The database still exposes tenant slugs, sizes, access timing and SQLite metadata. Whole-record encryption does not detect rollback to a previous valid snapshot, deletion of a complete partition or compromise of the running process. The root remains available in process memory. Protect the account, environment and disk. Use only synthetic data with the pre-alpha library. The [greenfield policy](adr/0002-greenfield.md) permits breaking storage changes. Use a new file when a format is unsupported.

## Trade-offs

This deployment targets local development and small installations. It serializes writes and replaces each changed partition once on commit. Replaying an unchanged receipt avoids a second encryption and write. Time and memory grow with the partition, including its history. Store the database and backups in a private directory. Do not share it between replicas. The directory lookup, single-writer discipline and fault handling belong in the database adapter.

The journal holds hashes and metadata. It avoids appending a plaintext copy of every profile or ticket to an immutable history. The Merkle anchor MAC uses a local key. An external witness, WORM storage, independent audit key custody, replication and an independently retained head are still needed to detect rollback by an administrator. Blood's cryptographic libraries are pre-alpha.

A failed handler may have changed its local Tx. Only the database adapter decides whether to commit. Code calling a handler directly in a test must discard the failed transaction before checking persistence.
