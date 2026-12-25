# Find and extend a command

Start at a name such as `CreateWorkItem`. Run `./openmsp methods` for exact case-sensitive names. Run `./openmsp methods --json` for an array of command descriptors. Neither requires a database or credentials. An authenticated `Schema` request returns the same descriptors in `methods`.

```json
{"name":"CreateWorkItem","domain":"operations","access":"any","scope":"tenant","write":true}
```

| Field | Meaning |
| --- | --- |
| `name` | Exact CLI name and final segment of the `/rpc/` path |
| `domain` | The dispatch arm in [handle](../kernel/command.blood) |
| `access` | Required capability. Look up the principal's role in [Principal.allows](../kernel/access.blood) |
| `scope` | Primary partition used for the transaction, either tenant or provider directory |
| `write` | Whether the command may mutate the store and record a receipt |

Discovery describes the service. Authorization also depends on the selected tenant, current grants, lifecycle, visibility, input and record revisions. Even `any` requires an authenticated principal with that capability. A write may update secondary records, other partitions or the outbox in the same transaction.

## Trace a request

```text
argument or URL segment → Operation.from_wire
                              ↓
                     Operation.route
                              ↓
              resolve_scope → transact
                              ↓
                      execute → handle → domain
```

The [WireName derive](../kernel/wire_name.blood) emits exact matches for the declared identifiers at compile time. [Operation](../kernel/operation.blood) uses Blood's `std.Variants` to enumerate them. Internal callers pass an enum value. This lets the compiler catch misspelled or removed commands across the application. Use `blood show openmsp.Operation.route`, `blood show --callers openmsp.execute` and `blood map --outline --all domains/work.blood` to follow the boundary.

## Add one command

1. Add a failing Blood test through a public adapter and a state check for allowed and rejected transitions. Use synthetic data.
2. Add one variant to [Operation](../kernel/operation.blood). The exhaustive [route match](../kernel/routes.blood) now requires a decision about capability, scope, mutation and domain. Keep the declaration list alphabetic and the dispatch table grouped by domain.
3. Implement the typed transition in the owning domain. Parse open input at the boundary. Bind access checks to the target before returning or changing it. For a new domain also add one exhaustive arm in `handle`. Avoid dispatch by fragments of the wire name.
4. Wire the relevant adapter or workspace action using the typed variant. Ensure read-only calls never save records. Exercise stale changes, retries, unexpected inputs, visibility and rollback. Document the actual request fields and externally visible result.
5. Run the [full checks](verification.md). The access model automatically adds 50 cases and 40 edges per command. It verifies the declared matrix, so independently test that the chosen capability and scope match the user outcome.
