# Local execution model

A command moves from a bearer-bound principal through the route table and scope checks to one Blood handler. The CLI is a trusted local operator with direct database access. HTTP clients cannot set their role or actor in a command. An application can invoke the same handlers without the network.

Each tenant owns a separate SQLite row. The reserved provider row contains the tenant directory and published blueprints. The storage adapter acquires a transaction before reading either row. A command gets a mutable tenant partition and a read-only copy of its directory. An error discards the transaction. One SQL commit includes all resulting records, their audit journal, and any replay receipt.

## Trade-offs

This deployment targets local development and small installations. It serializes access and rewrites one partition per successful command. Time and memory grow with the partition, including its history. Store the database and backups in a private directory. Do not share it between replicas. The directory lookup, single-writer discipline and fault handling belong in the database adapter.

The journal holds hashes and metadata. It avoids appending a plaintext copy of every profile or ticket to an immutable history. The Merkle anchor MAC uses a local key. An external witness, WORM storage, independent audit key custody, replication and an independently retained head are still needed to detect rollback by an administrator. Blood's cryptographic libraries are pre-alpha.

A failed handler may have changed its local Tx. Only the database adapter decides whether to commit. Code calling a handler directly in a test must discard the failed transaction before checking persistence.
