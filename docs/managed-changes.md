# Change a supplier profile

A branch needs its backup circuit switched to a higher service tier. A cold store needs its controller on reserve power. In both cases a supplier owns the implementation. OpenMSP sends one named transition to one approved target and records the result. It never sends an arbitrary command or an entire ticket.

Use a synthetic controller for the first run. The supplier must compare its current profile and revision with the approved values before applying anything. It must deduplicate on the action ID, keep the result available for investigation and support a read independent of the write. A successful write alone cannot establish customer recovery.

To practice stopping at the first site, [rehearse a two-site rollout offline](supplier-rollout.md). Its preauthorization rule applies only to that exercise. It cannot authorize a workspace request or worker.

## Define the permitted change

1. Register the target's monitor and link it to a [resource or service](service-map.md) at the site. A service can use a controller directly. The review includes that service and every service that relies on it. Check every service that depends on it, including standby paths. Obtain [customer sign-off](readiness.md) at the affected sites. Check the freshness and ownership of the observation.
2. Under **Integrations**, register a `managed.service` connector with one or more exact permitted targets. Choose `service.changeProfile`. Enter one target, original profile and destination profile per line, separated by spaces. A binding can allow up to 512 distinct transitions. Each target needs at least one. Configure the [worker peer](tool-workers.md) independently and pin the same destination, binding version and secret reference.
3. Choose an internal incident or a scheduled or in-progress change. Use `MSP_INTERNAL` and set `primary_resource_uri` to the target. A monitored service case instead needs a verified dependency on the resource. For a change, set both `planned_start_at` and `planned_end_at`. Approval, claim and lease renewal require the open window. A lease ends no later than the window's exclusive end.

For a typed connector request, supply this `action_scope` alongside the [binding fields](integrations.md).

```json
{
  "tools": ["service.changeProfile"],
  "target_uris": ["sid:device:probe-room"],
  "profile_transitions": [
    {"target_uri": "sid:device:probe-room", "from_profile": "standard", "to_profile": "reserve"},
    {"target_uri": "sid:device:probe-room", "from_profile": "reserve", "to_profile": "standard"}
  ]
}
```

## Request a change as a provider

Open a monitor and choose **Plan a supplier change**. Check the resource, keep **Provider staff only** selected and enter the start and end in UTC. Submit the ticket. During the window, open **Change supplier profile**. For an incident, start from the private ticket or a service case with an affected monitored input.

1. Pick the supplier and the exact transition. Check the current profile and revision with the supplier. Enter that revision and explain why you need the change. Surrounding ASCII whitespace is removed and CRLF/CR line endings are normalized to LF; internal spaces, line breaks and multibyte text are preserved. A whitespace-only reason is rejected.
2. Select **Review change**. Verify the names, window, signed scope, supplier and approval rules. The preview binds the current work revision and shows the same canonical reason that confirmation submits. Go back if the current profile differs or a service is missing. Previewing has no effect on the ticket or supplier.
3. Confirm and choose **Request approval**. The request appears under **Approvals** for a separate reviewer. Never approve on behalf of the requester. A correction requires a new review. A changed canonical reason, target, preview time or supplier revision requires a fresh review. Use the execution history to follow the dispatch.

A staff request opens one execution for one profile change. A worker tick closes unclaimed requests after expiry. A lease that expires after claim requires investigation.

To automate the same workflow from a staff client, call [ListSupplierOptions](reference/automation.md#listsupplieroptions), [PreviewSupplierChange](reference/automation.md#previewsupplierchange) and [RequestSupplierChange](reference/automation.md#requestsupplierchange). Keep one idempotency key across exact retries of the approved submission; the keyed receipt binds the raw request text, so changing only surrounding whitespace or line endings under the same key conflicts. The preview binds the current `work_version` and expires after 15 minutes or when relevant terms change.

## Submit for approval from an agent

Start a [ticket execution](actions.md). On the worker proposal set `mcp_tool_name` to `service.changeProfile`, choose the matching `connector_binding_id` and supply this `tool_input`.

```json
{
  "target_uris": ["sid:device:probe-room"],
  "expected_revision": "rev-19",
  "parameters": {"from_profile": "standard", "to_profile": "reserve"}
}
```

Check the destination, version, resource, transition and affected services before voting. The proposal always requires an independent reviewer. Tenant policy can require more signers or deny it entirely. The impact summary counts monitored inputs, affected services and shared links. A signed fingerprint binds those results to the work revision, service dependencies, customer sign-offs and current health. Review a fresh proposal after a material change. Decline a wrong transition and start again.

The dispatcher checks authority when claiming and again before submitting. A closed window, revoked approval or changed dependency prevents a new send. The supplier receives the reviewed arguments and the [MCP request identity](tool-workers.md). It has no need for staff notes, unrelated customers or a worker lease.

## Check the result

For success, return the matching action ID, `SUCCEEDED`, a durable `evidence_reference` and this `profile` object in the tool receipt.

```json
{
  "target_uri": "sid:device:probe-room",
  "previous_profile": "standard",
  "previous_revision": "rev-19",
  "profile": "reserve",
  "revision": "rev-20"
}
```

The new revision must differ. A timeout, missing proof or contradictory confirmation leaves the action in `REVIEW`. Stop automatic retries. Check the supplier log and read back the target. An independent administrator can [reconcile the action](reference/automation.md#reconcileagentaction) with its current version, a reason and the verified receipt. Record `FAILED` only when the supplier has confirmed failure. Record a missing reply as unknown until that decision is possible.

In **Automation**, choose **Unconfirmed supplier changes** and then **Verify outcome**. Compare the supplier record with the approved target and both revisions. An administrator independent of the requester, proposer, worker and recorder can enter the result and evidence. If the outcome is still uncertain, leave it for investigation.

Both success and confirmed failure need a new visible evidence reference, including after a lease expires without a reply. Use up to 512 UTF-8 bytes without whitespace, control characters or `@`. Use a different reference from any previous supplier observation. For a reversal, the outcome reference must also differ from the pre-change read-back in `compensation` and from every earlier observation across the linked restoration chain, including each source action's initial result, delayed supplier reply and independent decision. Both confirmed success and confirmed failure require that fresh independent outcome; reusing any earlier observation leaves the action in review. Direct worker and edge reports for a reversal enforce the same fresh-reference rule before settlement. Keep your reason within 1,000 UTF-8 bytes after trimming. A 400 leaves the action in review. Correct the reference or reason and submit the same decision again. Never rerun the supplier command.

A pending, dispatchable, leased or unresolved request holds the target across tickets. A succeeded change consumes its starting revision. To return to `standard`, confirm `reserve` at `rev-20` and obtain fresh approval for the second permitted transition. Verify customer recovery separately using [current readings](impacts.md).

## Record a delayed supplier reply

The lease deadline stops dispatch authority. A supplier might already have applied the change. If its answer reaches the worker after expiry, the worker submits the answer separately to the control gateway. It uses fresh authentication and the original dispatch identifiers. It never renews an expired lease, follows a new connector address or repeats the supplier write. If no definitive reply arrives by expiry, the action stays under review without an invented receipt. Only the original worker or edge role and actor may add evidence. Matching an owner's actor name does not confer that authority.

1. Check **Automation**, then **Unconfirmed supplier changes**. A delayed reply still holds the resource. Open **Verify outcome** and compare the original connector revision, action ID, transition, supplier reference and receipt time. Check for other activity at the supplier since that response.
2. Obtain an independent log or current read-back. Use a separate evidence reference. If the current profile differs or the history is unclear, investigate and leave the request open. Reconciliation concerns the original effect. It cannot prove the current state or authorize another change.
3. Submit a reason of at most 1,000 UTF-8 bytes after trimming and the independently verified result. A new report changes the action version. Reload the journal and review it again if an earlier form conflicts.

For an adapter, use [RecordDelayedSupplierReceipt](reference/automation.md#recorddelayedsupplierreceipt) or [RecordDelayedEdgeReceipt](reference/automation.md#recorddelayededgereceipt). A successful reply needs the exact confirmation above. A confirmed failure carries no profile. Omit recovery evidence. Use a visible reference of at most 512 UTF-8 bytes without whitespace, control characters or `@`. The independent check requires a [separate reference](actions.md#reasons-and-independent-evidence). For a reversal, the delayed reply must also differ from the pre-change read-back in `compensation` and from every earlier source in the linked restoration chain. Keep secrets and personal identifiers out of evidence.

The service stores one `delayed_receipt` with the server reception time and the supplier's report. A prior unknown result stays visible until reconciliation and moves to `initial_receipt` after the decision. A newer revision, another worker, an altered dispatch or a completed action blocks attachment. A changed connector does not change the origin of historical evidence. A lost vendor reply or an unavailable gateway still needs investigation. The worker has no durable spool of unsent answers.

## Restore a previous profile

Use a **new private change** if the customer wants to return to a previously confirmed profile. The supplier might have made other changes since the recorded result. Check both records before you request a reversal.

1. Open the successful supplier request in **Automation**. Select **Plan a follow-up change**. Check the resource, add the purpose, and give this change its own UTC start and end times. Submit the private change.
2. During the new window open **Change supplier profile** and select **Restore** for the original ticket. Follow the original request link to check what the supplier confirmed. For example, if the controller moved from `standard` at `rev-19` to `reserve` at `rev-20`, read the live controller through your approved supplier process. Confirm that it still reports `reserve` at `rev-20`.
3. Enter the current revision, a new evidence reference and the reason for the return. Do not reuse a reference from any earlier effect in the restoration chain, including the original result, a late observation, its independent decision or a previous read-back. Select **Review reversal**. Check the original action, both profiles, the expected revision and the affected services. Request independent approval. The reviewer must verify the read-back and scope before voting.
4. Follow the new execution through receipt or [independent verification](#check-the-result). Keep the original request intact. Confirm customer recovery separately in [service health](impacts.md).

**If verification fails**, stop. Keep any unresolved outcome under review. Record the discrepancy in the private ticket, escalate to the service owner and supplier, and obtain an authoritative log and current read-back. Never guess the revision, reuse the delayed reply as independent evidence or repeat a write to learn its outcome. If a newer revision requires a different plan, assess that change from its current state with fresh approval.

### Command contract

[Read the options](reference/automation.md#listsupplieroptions) for the new work. Copy only the action ID and version from the matching option's `compensation` object. Add the separate evidence reference. Include the following object alongside the ordinary transition fields on [preview](reference/automation.md#previewsupplierchange) and [submission](reference/automation.md#requestsupplierchange).

```json
{
  "compensation": {
    "source_action_id": "action-identifier-from-the-option",
    "source_version": 4,
    "evidence_reference": "controller/readback/29"
  }
}
```

The evidence reference follows the [same format as an independent check](#record-a-delayed-supplier-reply). Use an opaque identifier for the read-back, never credentials. Review and approval record this link. The supplier receives only the approved profile transition and its ordinary dispatch identifiers.

A successful action records the tenant journal sequence in `profile_sequence`, so two results in the same second still have a definite order. The latest success must match the resource, current supplier revision, original connection and connection version. The connection must permit the inverse. Missing ordering evidence blocks restoration. A pending, leased or uncertain change must be resolved first. An already consumed revision cannot be used again.

Neither an ordinary profile request nor an agent proposal can reverse the latest confirmed transition at that revision without the linked staff review. A separately observed revision or a different transition uses the usual proposal and approval checks. OpenMSP verifies the evidence references and the recorded facts. Only the operator and supplier can attest to the live read-back.

## Verify the boundary

Run `blood test tests/profiles tests/state/profiles tests/suppliers tests/state/suppliers tests/state/agent_policy.blood tests/tools --engine native`. The [receiver](../tests/profiles/transport.blood) uses a loopback post-quantum TLS connection and a separate Blood MCP session. The [finite models](../tests/state/profiles/) cover scope, expiry, restart, approval, reauthorization and evidence. This scenario exercises the OpenMSP contract. Live supplier APIs, equipment behavior, atomic conditional writes and physical rollback require validation with each supplier.
