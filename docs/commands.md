# Find and trace a command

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

## Check command bodies

The local `call`, remote `request`, `/rpc/{method}` and CloudEvents `/ingest/v1/cloudevents` entries measure the complete JSON body through the [shared reader](../kernel/document_limits.blood) before constructing a `Doc` or running a command. All four entries use the same default allowance. RPC and CloudEvents use the server's fixed default allowance, and production exposes no document-limit configuration path. `PreviewAgreement` and `PublishAgreement` use the shared agreement-proposal value ceiling of 24,576 on local `call`, remote `request` and RPC entries when the allowance is the default. Every other command keeps the default 16,384-value allowance.

| Limit | What counts |
| --- | --- |
| 16 levels | The root is level one. Each array element and field value adds one level, including a scalar. |
| 16,384 values | Every object, array, string, number, boolean and null counts once, including the root object and nested ignored or extension objects. Siblings share the allowance. Agreement preview and publication use 24,576 as described below. |
| 4,096 fields | Count the keys in each object separately. Keys do not count as values. |
| 4,096 items | Count the elements of each array separately. |
| 256 bytes | Count the UTF-8 bytes of each decoded key. |

The reader rejects malformed UTF-8, unpaired UTF-16 surrogates, duplicate decoded member names at any depth and trailing data after the JSON value. It does not re-encode accepted bytes. The existing decoder still requires an object where the command expects one, and the canonical request identity keeps array order and exact numeric spelling. Object member order and whitespace may vary, so a reordered retry still replays.

### Entry order

CLI input keeps its 4 MiB standard-input cap and existing UTF-8 error. The local CLI validates the [selected key](runtime.md#select-the-store-key) before resolving the method or reading the body. A missing or invalid inline key returns 400 `invalid_argument`. An unavailable mounted key returns 409 even for an unknown method. With a valid key, an unknown method returns 404 before reading the body.

Remote `request` resolves the method, profile and token before reading the body. RPC authenticates, resolves the method and checks the route's required capability before preflight. CloudEvents authenticates and checks the ingest capability before preflight. A body rejected by preflight returns the existing 400 `invalid_argument` fault and leaves the store, journal and receipt unchanged.

For `PreviewAgreement` and `PublishAgreement`, the entry value allowance is 24,576 under the fixed default allowance. A canonical agreement proposal accepted by workspace preview is therefore not rejected by an earlier 16,384-value entry guard. A 24,577-value body is still refused with the existing value-limit fault, and all other commands keep the default 16,384-value ceiling. The internal `command_document_limits` rule preserves any non-default `DocumentLimits` unchanged, including a stricter cap. Production always constructs the default and has no document-limit override configuration path. Same-namespace tests set a stricter private `DocumentLimits { values:1 }` directly to verify the rule does not widen it. The agreement domain still enforces its own 262,144-byte input cap and validates the complete typed agreement. Command-visible domain JSON text fields apply the same strict per-payload reader before their domain decoders; see [domain embedded JSON](verification/embedded-input.md).

### Router and preflight order

Router dispatch runs before bearer authentication or handler code. `POST /rpc/` is an unmatched 404 with body `Not Found\n` and no `Allow` header because `{method}` requires a nonempty segment. `GET /rpc/CreateWorkItem` is a path-matched wrong-method 405 with `Allow: POST` and body `Method Not Allowed\n`. Neither request reaches authentication, method lookup, capability checks or body preflight.

For a matched `POST /rpc/{method}`, the order is:

1. Bearer authentication returns 401 `unauthenticated` for a missing, malformed or unrecognized non-SCIM bearer.
2. Method lookup returns 404 for an unknown method.
3. Route capability returns 403 `permission_denied` for a wrong role.
4. Entry preflight returns 403 for an invalid SCIM credential or inactive tenant, 500 `internal` for a non-busy store fault, or 503/404 for a store lookup failure.
5. Body preflight returns 400 `invalid_argument` for a malformed, duplicate-key, over-limit or trailing-data body.
6. Command execution runs under `run_command`.

Entry preflight checks the SCIM credential on a `.Scim` route. It checks known-tenant status on a non-SCIM tenant-scope command with a non-wildcard, non-ProviderOperator principal.

RPC and CloudEvents apply `Principal.allows` to the route's access class after authentication and, for RPC, after method resolution, before measuring the body. A wrong-role caller therefore receives 403 `permission_denied` before malformed or over-limit input can produce 400. An unknown RPC method returns 404 before capability and body checks.

### Credential checks

Authentication distinguishes credentials. A missing or unrecognized non-SCIM bearer, or a malformed Authorization scheme, returns 401 `unauthenticated`. A lowercase `scim.`-prefixed bearer that is not four dot-separated parts with a valid tenant slug fails authentication with 403 `permission_denied`. A well-shaped `scim.<tenant>.<id>.<signature>` bearer is admitted as role `scim`.

On a `.Scim`-access RPC route, role `scim` passes the route capability. A read-only preflight then opens one pinned snapshot, reads the active `_provider` envelope to require company status `ACTIVE`, and reads the bearer tenant envelope for the token digest, revocation and expiry before body preflight. A forged, revoked, expired, cross-tenant or suspended-tenant token returns 403 `permission_denied` before malformed or over-limit input can produce 400. An active token still returns 400 for malformed or over-limit input.

A suspended company returns before the tenant envelope is opened. A missing store or provider directory returns the same `503 store_missing` or `503 store_uninitialized` class as `run_command`. Exhausted contention returns `503 store_busy` after the same default one-second store wait budget as `run_command`. An active SCIM request costs one `_provider` current-envelope read plus one bearer-tenant current-envelope read before the transaction repeats the check. A suspended tenant costs only the provider read. On non-`.Scim` routes, role `scim` fails the route capability with 403 before the body.

SCIM HTTP performs the same read-only credential and tenant-status preflight before query and document preflight. Its public owner metadata path with no `tenant_id` remains store-independent. Non-SCIM RPC tenant-scope commands and CloudEvents with a non-wildcard, non-ProviderOperator principal also check provider-directory company status after capability or method resolution and before body preflight. An active company adds one `_provider` current-envelope read per request. Wildcard Owner, ProviderOperator and directory-scope commands keep body and transaction ordering.

`Principal.allows` is a necessary predicate only. Tenant scope, current role and authority, ProviderOperator assignment and JIT elevation, SCIM token digest, revocation and expiry, tenant status, consistency, visibility and retry receipts remain enforced transactionally in `run_command`. The SCIM and TMF entry preflights are early refusal projections. `run_command` rechecks the token, company status, assignment and all other authority against the writer snapshot. No entry preflight grants access or replaces transactional authorization. Passing a preflight or route capability does not imply full authorization. CLI local and remote body preflight uses the same command allowance rule, and remote requests reach the same RPC guard on the gateway.

A preflight refusal consumes no idempotency key or CloudEvents event ID. On one store, a CLI local `call`, RPC or CloudEvents refusal followed by a corrected request with the same key or same source and event ID creates one business result and one receipt. An identical reordered replay returns the same result and adds no receipt, journal entry or effect. Remote `request` preflight remains a client no-send check followed by transport reach. It creates no local store and does not prove a gateway reply.

## Retry a command

For `422 reply_too_large`, the [encoded gateway reply](transport.md#check-a-reply-before-retrying) exceeded 4,194,304 bytes before publication or return. This attempt added no work, delivery or receipt. Reduce the result if this was a first attempt. If you were recovering an earlier attempt, inspect its receipt before changing anything.

The `request` CLI also reports `503 commit_unknown` when it starts sending a write but cannot confirm the reply, including an unreadable, mismatched or oversized error reply. A failed connection before sending is a transport error. The gateway does not automatically repeat a write. The edge worker likewise stops on an unconfirmed write reply instead of retrying it.

For `503 commit_unknown`, stop writers. Preserve the selected file and sidecars and inspect the store with the original storage key. [Reconcile the outcome](verification/command-commit.md#reconcile-an-uncertain-outcome) before retrying. Keep the original body, principal and idempotency key for a keyed retry. Unkeyed writes and `no_receipt` commands have no saved reply: inspect the current work, lease, action or delivery and reconcile external effects with the receiving system. Never automatically repeat a supplier call.

If the request created the first directory entry, an old directory guard can block a committed receipt. Check `GetProvider` and `GetTenant` before planning any new work. See [first directory writes](verification/directory-epoch.md#first-guarded-keyed-provider-write-from-an-empty-directory).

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

Current authorization, visibility and revocation checks still run before replay; a replay uses the current context, not the original one. Expired or completed upload windows cannot be renewed by replaying the original command. A different body under the same key returns 409. The receipt and resulting writes commit together. A failed command leaves no new receipt. The store retains [receipts](architecture.md#retry-receipts) for the life of the partition. If a required page is unavailable, recover a consistent database snapshot. Never change the idempotency key to bypass a storage error.

## Drain a tenant's audit backlog

Call `SealMerkleAnchor` as a tenant administrator or owner. Use fresh requests without an `idempotency_key` to observe progress. The [audit handler](../domains/audit/commands.blood) verifies the journal and prior anchors before every poll. An omitted or zero `max_batch_entries` seals all pending entries. A positive limit caps each batch at that many entries, up to 100,000.

Each anchor covers the inclusive range `from_seq` through `to_seq` starting immediately after its predecessor. The target is the latest tenant change outside the `anchor` collection, including secondary writes. Writing an anchor adds a journal record. A tail of only those records returns `no_unanchored_entries: true` without another write. The next tenant change brings those records into range. The journal head can therefore exceed the last covered sequence while the job is idle.

Suppose an incident creates entry 1 and its anchor creates entry 2. A second incident at sequence 3 makes both 2 and 3 pending. With a one-entry limit, two polls cover 2 and then 3. The next poll is idle. Large batches reduce the number of anchor records carried into the next run.

Use `ListMerkleAnchors` to inspect the ranges, `GetMerkleProof` with a covered `tenant_seq` to verify inclusion and `VerifyAuditChain` to check the entire journal and saved anchors. The [local integrity guarantees](architecture.md#trade-offs) still depend on the application's key and store.

For a reviewed batch, pass `verify: true` to `ListAuditEntries` or `ListMerkleAnchors`. Check `verification.chain_intact` first. The result includes `sealed_through` and, when work remains, `pending_from` and `pending_to`. Use the first value of the pending range as `expected_from_seq` on `SealMerkleAnchor` and set a positive `max_batch_entries` no larger than the reviewed range. A different starting entry or an empty backlog returns 409 on a fresh guarded request. The [workspace](evidence.md) supplies both limits automatically.

## Rename a tenant department

Use `ListDepartments` to find the stable ID and revision. Pass `department_id`, the target `slug`, `name` and `expected_version` to `UpsertDepartment`. A different owner of the requested slug or a stale revision returns 409 and preserves both rows. Include `expected_version` on `DeleteDepartment` to reject a stale deletion.

With no ID, the slug selects the row. An unknown slug creates a department only when no expected version is supplied. Use `create_only: true` to reject an occupied slug. Team and responder updates require the team ID and version. See [organization administration](administration.md#command-contract) for roster pagination, provider settings and branding.

## Trace a request

Suppose a customer retries [CreateWorkItem](reference/workspace.md#createworkitem) after losing the first response. Should the second call reach the code that inserts a ticket? Start with the [ticket in the quick start](../README.md#try-a-private-local-database). Use the same company, identity, body and idempotency key on both calls.

The [execution stages](architecture.md#from-caller-to-commit) and [retry receipts](architecture.md#retry-receipts) cover the shared path through [authorization](../application/authorization.blood) and [command execution](../application/command.blood). Ticket creation belongs to the [operations handler](../domains/work/commands.blood). A first call commits the ticket, any queued notifications and the saved reply together. A retry checks current access and returns the saved reply without inserting another ticket. Reusing the key with a different body returns 409; a failed command leaves no new receipt and discards provisional writes.

Inspect the typed entry point, check ownership and effects, and use [callers and the domain outline](editors.md#find-a-definition-or-caller) to trace them, or run one focused probe from the checkout root after [setup](development.md#build-and-test):

```sh
blood show --sig openmsp.execute_authorized
blood test tests/work.blood --list
blood test tests/work.blood
```

The plain test run chooses the VM for the generated priority test and native execution for the other cases. You can also run the native [workspace model](../tests/state/workspace.blood) directly. The [verification guide](verification.md) lists focused selections; the [reference check](../tests/state/reference.blood) compares command metadata with the registry.

## Extend a reviewed command

Consider `include_impairment` in [service action policies](reference/assurance.md#setserviceactionpolicy). An owner wants a confirmed performance problem to open a case or send a notice. An outage already qualifies. A missing checkbox should leave impairment handling off.

1. **Declare the input once.** In [ServiceActionPolicy](../domains/assurance/policy.blood), `priv include_impairment: bool = false` gives an omitted member its meaning. The derived JSON decoder accepts both Booleans and rejects null, strings and unknown fields. `validate_action_policy` owns the duty, action and priority rules. [The decision](../domains/assurance/decision.blood) passes the decoded Boolean to `response_gate`.
2. **Check the outer request.** [Command authorization](../application/authorization.blood) owns scope, access and shared controls. In the domain, `action_policy_request` checks exact site and service identifiers, the current policy revision and a visible reason. Use [Doc.read](../kernel/document.blood) for required fields and `optional` when absence has a separate meaning. `expected_version: 0` explicitly selects a new policy. Missing or ill-typed revisions fail with 400; a well-formed stale revision fails with 409. Keep `num`, `text` and `flag` for presentation defaults.
3. **Separate enabling from disabling.** An enabled request carries a complete policy, current monitoring and sign-off revisions and a basis derived from the signed service inputs. `enabled: false` requires an existing enabled policy and excludes all three enable-only request fields, even if null. The staged writer takes only `ActionPolicyRequest`.
4. **Share review and confirmation.** [Review setup](../domains/assurance/setup.blood) stages the proposal in a private transaction copy. Preview returns the review and a token. Confirmation rebuilds the request against current state and compares the token before accepting the copy. The [receipt](architecture.md#retry-receipts) still binds the original submitted fields. Use the same body on an exact retry, even when omission and an explicit default would produce the same review.
5. **Translate form values at the edge.** RPC and the CLI pass JSON through the same command. A [workspace checkbox](../workspace/impacts/settings.blood) sends `on` when checked and no member otherwise. Map that representation into the typed policy and carry it through the [confirmation form](../workspace/components/impacts/confirmation.blood). Keep the decision rule in the domain.

For a new field, extend the [conformance cases](../tests/assurance/policy_input.blood). Pass the preview and submit operations, a candidate, a valid correction and the expected status to `reviewed_input_case`. The helper uses a real token, compares both refusals with the original partition and directory, commits the correction with the rejected key and checks exact replay. Compare the resulting business effect separately.

```sh
blood test tests/assurance/policy_input.blood tests/state/assurance/policy_input.blood tests/workspace/impacts/settings.blood --engine native
```
