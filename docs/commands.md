# Find and extend a command

Start with [the command reference](reference.md) or a name such as `CreateWorkItem`. Run `./openmsp methods` for exact case-sensitive names. Run `./openmsp methods --json` for an array of command descriptors. Neither requires a database or credentials. An authenticated `Schema` request returns the same descriptors in `methods`.

```json
{"name":"CreateWorkItem","domain":"operations","access":"any","scope":"tenant","write":true,"retry":"replay"}
```

| Field | Meaning |
| --- | --- |
| `name` | Exact CLI name and final segment of the `/rpc/` path |
| `domain` | The dispatch arm in [handle](../application/dispatch.blood) |
| `access` | Required capability. Look up the principal's role in [Principal.allows](../kernel/access.blood) |
| `scope` | Primary partition used for the transaction, either tenant or provider directory |
| `write` | Whether the command may change the store. Derived from `retry` |
| `retry` | Whether to supply an `idempotency_key` and what a retry returns |

Discovery describes the service. Authorization also depends on the selected tenant, current grants, lifecycle, visibility, input and record revisions. Even `any` requires an authenticated principal with that capability. A write may update secondary records, other partitions or the outbox in the same transaction.

To maintain a local view of work, alarms, service health and approvals, follow the [snapshot and resume protocol](sync.md).

## Choose fields and identity

Command names are case-sensitive. The application usually uses `snake_case` keys. Enum spellings belong to each contract. For example, `TROUBLE_TICKET` is a work kind, `admin` is a role and `runbook` is an article kind. SCIM and TM Forum adapters have their own wire conventions in [the protocol guide](protocols.md).

Use an explicit `tenant_id` for a tenant command from an [owner](runtime.md#bind-an-identity) or an [assigned provider operator](administration.md#assign-a-provider-operator). A tenant-bound identity can omit its own tenant. A directory command may use a slug to select a record inside the provider partition. The [role checks](../kernel/access.blood) and [domain rules](../domains/) can restrict a command further, for example to the requester who owns a ticket. A command descriptor lists the route's minimum capability.

## Retry a command

If a command returns 503 with `store_busy`, another connection prevented the transaction from completing. Pause before resending the same request with the same key. A 409 needs separate handling. Read the error and check the current record before changing a revision or the request body.

Check the command's `retry` field before resending a request after a lost response. The [route](../kernel/routes.blood) selects the policy. The [kernel](../kernel/receipts.blood) validates the key and binds it to the caller. The [application](../application/receipts.blood) decides which fields to retain and which access checks to repeat.

| Policy | Behavior |
| --- | --- |
| `read_only` | No receipt. Repeat the query to get current data. |
| `no_receipt` | Keys are rejected. Check the state of the lease, provisioning record or action first. |
| `require_key` | Supply a key. A retry normally returns the saved result. A worker retrying [EvaluateAgentAction](reference/automation.md#evaluateagentaction) gets the current status of the same action. |
| `replay` | A matching key and body recover the saved result, including the original version and consistency position. |
| `omit_secret` | Same replay behavior. One-time credentials are omitted and `secret_omitted` is true when that happened. Revoke or replace a lost credential. |

For keyed writes, choose a fresh string of 1 to 200 UTF-8 bytes with no surrounding whitespace or ASCII control characters. The scope includes the principal's tenant binding, actor, role and command within the selected partition. Reuse the original request, including explicit tenant selectors, expected versions and consistency requirements. Object member order and whitespace outside strings may vary. Array order and numeric spelling matter. Duplicate members are invalid. The storage adapter checks the depth of the complete encoded result before sealing it.

Authorization and consistency checks still run. Work records must remain visible. Expired or completed upload windows cannot be renewed by replaying the original command. A different body under the same key returns 409. The receipt and resulting writes commit together. A failed command leaves no new receipt. The store retains [receipts](architecture.md#retry-receipts) for the life of the partition. If a required page is unavailable, recover a consistent database snapshot. Never change the idempotency key to bypass a storage error.

## Drain a tenant's audit backlog

Call `SealMerkleAnchor` as a tenant administrator or owner. Use fresh requests without an `idempotency_key` to observe progress. The [audit handler](../domains/audit.blood) verifies the journal and prior anchors before every poll. Send `max_batch_entries` as an unsigned integer. An omitted or zero limit seals all pending entries. A value of the wrong type returns 400 without saving an anchor or consuming a fresh retry key. A positive limit caps each batch at that many entries, up to 100,000.

Each anchor covers the inclusive range `from_seq` through `to_seq` starting immediately after its predecessor. The target is the latest tenant change outside the `anchor` collection, including secondary writes. Writing an anchor adds a journal record. A tail of only those records returns `no_unanchored_entries: true` without another write. The next tenant change brings those records into range. The journal head can therefore exceed the last covered sequence while the job is idle.

Suppose an incident creates entry 1 and its anchor creates entry 2. A second incident at sequence 3 makes both 2 and 3 pending. With a one-entry limit, two polls cover 2 and then 3. The next poll is idle. Large batches reduce the number of anchor records carried into the next run.

Use `ListMerkleAnchors` to inspect the ranges, `GetMerkleProof` with a covered `tenant_seq` to verify inclusion and `VerifyAuditChain` to check the entire journal and saved anchors. The [local integrity guarantees](architecture.md#trade-offs) still depend on the application's key and store.

For a reviewed batch, pass `verify: true` to `ListAuditEntries` or `ListMerkleAnchors`. Check `verification.chain_intact` first. The result includes `sealed_through` and, when work remains, `pending_from` and `pending_to`. Use the first value of the pending range as `expected_from_seq` on `SealMerkleAnchor` and set a positive `max_batch_entries` no larger than the reviewed range. A different starting entry or an empty backlog returns 409 on a fresh guarded request. The [workspace](evidence.md) supplies both limits automatically.

## Rename a tenant department

Use `ListDepartments` to find the stable ID and revision. Pass `department_id`, the target `slug`, `name` and `expected_version` to `UpsertDepartment`. A different owner of the requested slug or a stale revision returns 409 and preserves both rows. Include `expected_version` on `DeleteDepartment` to reject a stale deletion.

With no ID, the slug selects the row. An unknown slug creates a department only when no expected version is supplied. Use `create_only: true` to reject an occupied slug. Team and responder updates require the team ID and version. See [organization administration](administration.md#command-contract) for roster pagination, provider settings and branding.

## Trace a request

Suppose a customer retries [CreateWorkItem](reference/workspace.md#createworkitem) after losing the first response. Should the second call reach the code that inserts a ticket? Start with the [ticket in the quick start](../README.md#try-a-private-local-database). Use the same company, identity, body and idempotency key on both calls.

```text
transact
  Operation.route → resolve_scope → open writer transaction
  authorize_command → load zones and the requested receipt page
  execute_authorized
    matching receipt → replay_result → check current visibility
    first submission → handle → operations → create_work → outbox
  commit
```

1. Locate `CreateWorkItem` in the [route table](../kernel/routes.blood). The [wire name](../kernel/wire_name.blood) comes from the [typed operation](../kernel/operation.blood). The route selects the company's partition, the operations domain and the replay policy. A valid name alone grants no access.
2. Follow [transact](../adapters/database/transactions.blood) into [authorize_command](../application/authorization.blood). It checks the caller against the loaded records and returns an `AuthorizedCommand`. [execute_authorized](../application/command.blood) consumes this plan once. Use the caller list below to find both the database path and the in-memory `execute` entry point.
3. On the first call, [handle](../application/dispatch.blood) dispatches to [operations](../domains/work.blood). Ticket creation, any queued notifications and the saved reply must all commit together. On the retry, a different fingerprint returns a conflict. A matching receipt goes through [check_work_retry](../application/receipts.blood) before it can return the saved reply. Neither retry inserts another ticket.

Run these commands from the checkout root in Bash or PowerShell after [setup](development.md#build-and-test). Use the signature to check ownership and effects, then follow the callers and the domain outline.

```sh
blood show --sig openmsp.execute_authorized
blood show --callers openmsp.execute_authorized
blood map --outline --sig domains/work.blood
blood test tests/work.blood --list
blood test tests/work.blood
blood test tests/state/workspace.blood --engine native
```

The list shows a generated priority test that needs the VM. The first test run chooses an engine for each case. The native [workspace model](../tests/state/workspace.blood) then exercises form retries, stale edits and role changes with a real temporary store. Use the [verification guide](verification.md) to reproduce failures.

## Read a request in Blood

Choose a [record accessor](../kernel/document.blood) that preserves the distinction the command needs.

| When the command needs | Use |
| --- | --- |
| A required, nonblank label | `q.require("title")?` trims surrounding ASCII whitespace and rejects missing, blank or non-string input. |
| An exact type | `q.read<u64>("quantity")?` rejects a quoted number, fraction or negative quantity. Validate the allowed range separately. |
| An exact form choice | `q.named<FinanceTab>("tab")?` uses the spelling produced by `tab.name()`. Use [the choice model](../tests/state/choice_names.blood) for a new control. Keep `read` for uppercase codes and custom JSON names. |
| An optional value with a default | `q.optional<u64>("offset")? ?? 0` uses zero only when the field is absent. A supplied `null` or quoted number fails the type check. |
| An explicit JSON `null` | Test `q.has("field")` before decoding a nullable value. A missing field decodes like `null` through `read` alone. |
| A display default | `text`, `num` and `flag` can return an empty string, zero or false. `num` also accepts a string of decimal digits. Keep these defaults out of authorization decisions. |

The [record decoder](../kernel/record_json.blood) rejects duplicate names even inside a nested object. The canonical representation sorts object keys and preserves array order and exact numeric spelling. Check the [field model](../tests/state/document.blood) before changing these rules. They affect request receipts and journal evidence.

## Add one command

1. Add a failing Blood test through a public adapter and a state check for allowed and rejected transitions. Use synthetic data.
2. Add one alphabetized variant to [Operation](../kernel/operation.blood). In the [exhaustive match](../kernel/routes.blood), choose `tenant_route` or `directory_route` and specify the domain, capability and retry policy. Group commands with identical decisions. Use `ReadOnly` only when no record can change. Choose `NoReceipt` when replay would issue a second lease. For one-time credentials, review `OmitSecret` and test what the retry returns.
3. Implement the typed transition in the owning domain. Parse open input at the boundary. Bind access checks to the target before returning or changing it. For a new domain, add an arm in both [dispatch](../application/dispatch.blood) and [replay](../application/receipts.blood). If a saved reply mentions a record that can change audience, test the retry after losing access. Avoid dispatch by fragments of the wire name.
4. Wire the relevant adapter or workspace action using the typed variant. Ensure read-only calls never save records. Exercise stale changes, retries, unexpected inputs, visibility and rollback. Add the command to a [reference chapter](reference.md). Use its exact wire name as a level-two heading (`## Name`), copy the metadata format from a nearby entry and describe the actual request fields and externally visible result.
5. Run the [full checks](verification.md). Each command adds 55 states and 44 transitions to the [access model](../tests/state/access.blood), plus eight states and seven transitions to the [key checks](../tests/state/receipt_modes.blood). Both models check conformance to the declared policy. Independently test the capability, partition and retry behavior the caller needs.
