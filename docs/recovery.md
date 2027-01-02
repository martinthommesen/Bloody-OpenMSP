# Verify incident recovery

Use recovery when an approved connector can tell whether a specific service has returned to health. A restart, a successful deployment and a completed change request can all leave an incident unresolved. OpenMSP tracks the tool outcome separately from the service observation.

## Start a supervised recovery

Use a [new private local store](../README.md#try-a-private-local-database) and synthetic inputs. Start before the example tenant is created. These commands use `jq` and create a pending approval. They make no network request.

```sh
./openmsp call CreateTenant '{"slug":"acme","display_name":"Acme","default_autonomy_tier":"TIER_1_SUPERVISED","autonomy_governance":{"incident_recovery":"SUPERVISED"}}'
./openmsp call CreateWorkItem '{"tenant_id":"acme","kind":"TROUBLE_TICKET","title":"Queue delays","primary_resource_uri":"sid:staging:queue"}'
binding=$(./openmsp call RegisterConnectorBinding '{"tenant_id":"acme","connector_type":"cloud.kubernetes","name":"Staging","execution_plane":"CONTROL_PLANE","action_scope":{"tools":["k8s.scaleDeployment"],"target_uris":["sid:staging:queue"],"verify_incident_recovery":true}}' | jq -r .binding.id)
run=$(./openmsp call CreateAgentExecution '{"tenant_id":"acme","work_item_id":"INC-1"}' | jq -r .execution.id)
proposal=$(jq -nc --arg id "$run" --arg binding "$binding" '{tenant_id:"acme",agent_execution_id:$id,connector_binding_id:$binding,mcp_tool_name:"k8s.scaleDeployment",tool_input:{target_uris:["sid:staging:queue"],expected_revision:"4501",parameters:{replicas:3},recover_incident_version:1},idempotency_key:"restore-1"}')
./openmsp call EvaluateAgentAction "$proposal"
./openmsp call ListApprovalRequests '{"tenant_id":"acme","status":"PENDING"}'
```

An independent reviewer can inspect the proposed scale, target, incident revision and number of open alarms in **Approvals**. Approval previews bind `recovery.work_version`, the reviewed incident revision. A vote covers the reviewed payload. A changed proposal requires a fresh vote. [Dispatch](tool-workers.md) needs an enabled binding with the exact approved endpoint and a separately configured worker peer. The isolated example deliberately leaves that endpoint unconfigured.

### What the reviewer authorizes

- `autonomy_governance.incident_recovery` defaults to `DISABLED`. `SUPERVISED` requires human review. `AUTOMATIC` leaves the decision to the [tenant policy](actions.md), including the autonomy cap, blast budget and mandatory votes.
- Set `action_scope.verify_incident_recovery` only on a connector authorized to verify the health of its exact targets. A worker or connector holding that authority is trusted to report honestly. A successful post-quantum connection proves peer identity and transport integrity. It cannot establish service health.
- A recovery proposal pins a live trouble ticket, its version, one canonical primary resource and the IDs and versions of **all** active alarms on that ticket. A second active resource makes the proposal ineligible. Ordinary tool calls omit `recover_incident_version` and cannot resolve the incident.
- Keep the recovery execution dedicated to the change. Another execution may gather read-only evidence. Finish or cancel competing mutations first. Reconcile any outstanding provider result even after cancellation.

## Interpret evidence

The external tool returns a typed receipt to the [control worker](worker.md) or [edge worker](edge.md). Use the issued action ID and opaque references. Keep names, addresses, credentials and private logs out of these fields.

```json
{
  "agent_action_id": "<issued action ID>",
  "outcome": "SUCCEEDED",
  "evidence_reference": "dispatch/105",
  "recovery": {
    "status": "WAITING_CHANGE",
    "target_uri": "sid:staging:queue",
    "reference": "changes/482"
  }
}
```

The reporting principal can record evidence. The next `Tick` independently checks the current authority, connector version, impact, incident and active alarms before publishing an outcome.

| Evidence | Result | Next action |
| --- | --- | --- |
| Successful, `CONVERGED`, exact target and observed revision within the dispatch window | `RESOLVED` | Check the resolution, trace and notifications. |
| Verified convergence while another execution holds a diagnostic read lease | `REPORTED` | Let the read finish or its lease expire. The next eligible tick rechecks the evidence. The original dispatch deadline still applies. |
| Successful, `WAITING_CHANGE` and a change reference | `WAITING_CHANGE` | Keep the ticket open until an independent check confirms restoration. |
| Successful without a recovery observation or with late convergence | `NEEDS_VERIFICATION` | Verify the current service before resolving. |
| Lost or uncertain operation | Action in `REVIEW` | An independent administrator uses `ReconcileAgentAction` after checking provider records. Never blindly dispatch again. |
| Definitive failure or cancelled execution | No automatic resolution | Review the provider result before considering another plan. |
| A reviewed fact changed or a transition guard rejected the change | `BLOCKED` | Inspect the reason. Review the latest ticket, alarms and authority before proposing another change. |

Open the execution in **Automation** to confirm a pending change or missing observation. **Confirm recovery** requires an administrator independent of the requester, proposer, worker and person who recorded the outcome. Supply the observed revision and evidence reference as single-line values of at most 256 UTF-8 bytes each, without outer whitespace or `@`. Give a [visible explanation](actions.md#reasons-and-independent-evidence) of at most 1,000 UTF-8 bytes. The form pins the action version, the current work revision and the target; after a waiting-change settlement the current work revision is the committed waiting-change revision, otherwise it is the reviewed incident revision. `ConfirmIncidentRecovery` accepts the incident ID or display key in `work_item_id`. It requires `expected_work_version`, `expected_version` for the action and an idempotency key. If a separate diagnostic read is still running, retry after it finishes. An unresolved mutation blocks settlement until reviewed. A stale form fails without changing the incident. Cancel an obsolete execution before proposing a new plan.

Resolution closes the execution, clears pinned active alarms, resolves linked pages, settles the service clock, appends a service-owned trace frame and queues notifications in the same transaction. `recovery.work_version` stays the reviewed incident revision bound by previews and confirmation tokens. When settlement moves the incident to `WAITING_CHANGE` or `RESOLVED`, `recovery.committed_work_version` records the work revision committed by that transaction, and **Automation** shows the committed work revision instead of the earlier reviewed revision. The returned result, a later action read and a reopened store carry both revisions, and replaying the confirmation preserves them. A competing work edit or failed settlement leaves the incident, both recorded revisions and the committed status unchanged and never publishes a resolved recovery result; a blocked tick records only the blocked recovery state, and a blocked confirmation leaves the incident, pages, alarms and timers untouched by recovery. Ordinary timer processing still runs. The dispatch receipt remains available even if verification fails.

## Verify a change

Follow [plan and pins](../domains/actions_recovery_plan.blood), [evidence](../domains/actions_recovery_receipt.blood), [settlement](../domains/actions_recovery_settlement.blood) and [confirmation](../domains/actions_recovery_confirmation.blood). Run the [native checks](verification.md) with a fetched Blood package.

```sh
blood test tests/recovery tests/tools/network.blood tests/state/incident_recovery.blood tests/state/recovery tests/state/lifecycle.blood --engine native
```

The [scenario tests](../tests/recovery/) include current and stale evidence, request replay, two alarm revisions, two active pages and form submissions. The [network test](../tests/tools/network.blood) exchanges a typed receipt with a local post-quantum MCP peer. It changes no real infrastructure.
