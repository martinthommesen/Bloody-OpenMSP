# Qualify a desk connector offline

Use a disposable company and synthetic notes. `sandbox.desk` appends one note to a simulated service desk. The catalog contains **data, not packages**. Installing a version selects compiled Blood code in this company only. It never registers a network worker, subscribes to events, changes a real ticket or reads a credential. The ordinary [connector settings](integrations.md) cannot enable this peer.

**Keep replies private to the company.** A search filters `entries`, not `binding`. Even with no matches or after withdrawal, the binding can include a case ID and note. Withdrawal stops dispatch; it does not erase history. Keep notes, full replies, qualification evidence and receipts out of logs and shared caches. Reads and saved replies require current tenant admin or owner access and an active company.

## Inspect and install

Use a fresh [private local database](../README.md#try-a-private-local-database) through `CreateTenant` for `acme`. The local CLI runs as owner. A tenant administrator can use the same [commands](reference/delivery.md#listconnectorcatalog) for their own company. Start with:

```sh
./openmsp call ListConnectorCatalog '{"tenant_id":"acme","search":"desk"}'
```

Compare the owner, required permission, operations, limits, exact `target` and qualification of each entry. `openmsp` is the unreleased package version, not a promise about a future release. `connector_version` identifies the implementation; `binding.version` is a company revision that advances on each change to that binding.

To test A, copy its whole target unchanged:

```sh
./openmsp call QualifySandboxConnector '{"tenant_id":"acme","idempotency_key":"test-a","target":{"connector":"sandbox.desk","connector_version":"1.0.0","destination":"offline://desk/updates","peer":"fixture-desk/1.0.0","transport":"in_process","openmsp":"0.1.0"}}'
```

Review `qualification.manifest` and `checks`. The service records the testing actor and binds the evidence to this company, the entire manifest and suite results. Pass the returned `qualification.evidence_id` to `InstallSandboxConnector` with that `target` and `expected_version: 0`. The install is the administrator's explicit selection. Neither a successful test nor an old keyed reply authorizes a send.

## Change destination with work pending

Pass the action name and a JSON object to `./openmsp call`, as in the [examples above](#inspect-and-install). Each write needs `tenant_id`, a new `idempotency_key` and the fields below. Except for qualification, send the latest `binding.version` as `expected_version`. To recover a lost command reply, repeat the identical command and key. Read the catalog again for **current** state. For the same desk update, keep `request_id` and content fixed across attempts.

| Action | Additional input and result |
| --- | --- |
| `QueueSandboxUpdate` | Send A's `target` and `update: {"request_id":"notice-7","case_id":"case-12","note":"Carrier link restored"}`. Expect `queued`. |
| `WithdrawSandboxConnector` | Stop A. The evidence is permanently withdrawn here; the pending request still names A. Dispatch is refused. |
| `QualifySandboxConnector` | Test B's `target` separately. Even with B's evidence the install is blocked while A has unresolved work. |
| `ReconcileSandboxUpdate` | Send `request_id: "notice-7"`. The peer ledger has no receipt for this unsent request. Expect `not_applied`, not an automatic redirect. |
| `InstallSandboxConnector` | B's `target` with A's `evidence_id` must fail. Use B's own evidence. The change preserves the original request. |
| `QueueSandboxUpdate` | Send the unchanged `update` with B's `target`. A changed note or request ID is refused. |
| `DispatchSandboxUpdate` | Send B's `target`, `request_id: "notice-7"` and `simulation: "lost_ack"`. Expect `uncertain`. Do not queue or dispatch again. |
| `ReconcileSandboxUpdate` | Send the same `request_id`. Expect `applied`: the simulated peer already has one note. The ID cannot be used for another update. |

With `simulation: "timeout"` the reply is also uncertain but no note was written. Reconcile before retrying. Only this closed, in-process fixture treats an absent receipt as proof of no effect. A missing response from a remote desk proves nothing. If reconciliation fails, preserve the store and stop; do not switch IDs or destinations to force a retry.

## For integration authors

The [typed peer](../domains/integrations/desk_peer.blood) takes a `DeskUpdate` and an exact `DeskTarget`. Both IDs use 1 to 64 lowercase ASCII letters, digits or hyphens with no leading or trailing hyphen. Use a single unpadded line of 1 to 256 UTF-8 bytes for the note. The peer stores one `DeskReceipt` per request ID, including both target and payload. The [sandbox](../domains/integrations/sandbox.blood) permits one outstanding update per company and checks the pin before queue and dispatch.

With the right binding revision and a pending request, a malformed `request_id` returns `400 invalid_argument`. A valid ID that differs from the pending request returns `409 aborted`. Neither refusal consumes the retry key.

For another reviewed version, change the [compiled catalog](../domains/integrations/connector_catalog.blood) in source review. Give changed behavior a new version and update the suite identifier when the checks change. Do not repoint an old entry or interpret manifest fields as commands. The local suite runs success, duplicate, timeout, lost acknowledgement, lookup and revoked-access cases against the same peer used by dispatch.

```sh
blood test tests/integrations/connector_catalog.blood tests/state/integrations/connector_catalog.blood --engine native
```

The [command scenarios](../tests/integrations/connector_catalog.blood) include the version change on a disposable encrypted v25 store. The [finite model](../tests/state/integrations/connector_catalog.blood) checks all 16 combinations of four initial attempts, withdrawal and partition reload (96 generated edges). It compares rejected commands with the prior partition and expects one applied note at the right target. It does not establish concurrency, network delivery or third-party behavior.

## Compatibility record

Service desk leg for [the multi-peer exercise](https://github.com/martinthommesen/Bloody-OpenMSP/issues/623) and the [four-connection compatibility record](interoperability.md#compatibility-record). Owner: OpenMSP integration fixtures. Evidence: the native command scenarios and model above, with each company's own `qualification` in its catalog. The two targets below are local identifiers, not network addresses.

| OpenMSP package / connector | Desk peer and destination | Authority and transport | Mode and result |
| --- | --- | --- | --- |
| 0.1.0 development / 1.0.0 (A) | fixture-desk/1.0.0 · `offline://desk/updates` | Tenant admin or owner; in process, no peer credentials | Simulated pass: duplicate, timeout, acknowledgement loss, withdrawal and pending work |
| 0.1.0 development / 2.0.0 (B) | fixture-desk/1.0.0 · `offline://desk-v2/updates` | Same authority, separate qualification; in process | Simulated pass: A's evidence refused; one receipt after retry and lost acknowledgement |
| Any other release, peer or destination | No selected real test installation | Would require the [mutual post-quantum profile](transport.md#enforced-profile-and-limits) | Blocked and unverified; no remote adapter or fallback |

There is **no verified remote interoperability**. Browser, identity, monitoring and end-to-end results remain outside this kit. Keep the incumbent authoritative.
