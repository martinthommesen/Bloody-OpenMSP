# Authorize an agent action

Use a [fresh database and key](architecture.md#storage-protection) when changing [store formats](store-formats.md). Actions recorded before v23 lack the role bindings needed for worker reads. Complete ongoing approvals and reconcile uncertain outcomes on the original build.

For a supervised supplier transition, start with [Change a supplier profile](managed-changes.md).

An execution gathers evidence for one ticket. A worker proposes a tool, a typed input and an optional confidence. OpenMSP decides whether to refuse, wait for a person or allow automatic dispatch. A vote never carries a worker credential. A single durable action moves from review to one tenant-bound worker or edge zone.

A tool can resolve its incident only through a [reviewed recovery](recovery.md) that pins the current work and alarms.

Pass a visible incident's stable ID or display key such as `INC-1` as `work_item_id` when creating an execution or filtering executions, actions and approvals. Omit the filter to list all visible records. To check the link on a detail read or cancellation, supply the reference alongside `agent_execution_id`. A cancellation also requires that execution's current `expected_version`. Returned records always use the stable work ID.

Start with [incident analysis](analysis.md) to check the evidence without scheduling a change.

## Try a supervised change

Use an empty, private database with `OPENMSP_DB` and `OPENMSP_SECRET` as described in [setup](../README.md#try-a-private-local-database). Stop before creating a tenant. These commands require `jq`. The local operator plays both requester and proposer. The example uses synthetic targets. It cannot send a remote change without an independently configured worker.

```sh
./openmsp call CreateTenant '{"slug":"acme","display_name":"Acme","default_autonomy_tier":"TIER_1_SUPERVISED","autonomy_governance":{}}'
./openmsp call CreateWorkItem '{"tenant_id":"acme","kind":"TROUBLE_TICKET","title":"Queue delays"}'
binding=$(./openmsp call RegisterConnectorBinding '{"tenant_id":"acme","connector_type":"cloud.kubernetes","name":"Staging","execution_plane":"CONTROL_PLANE","action_scope":{"tools":["k8s.scaleDeployment"],"target_uris":["sid:staging:queue"]}}' | jq -r .binding.id)
run=$(./openmsp call CreateAgentExecution '{"tenant_id":"acme","work_item_id":"INC-1"}' | jq -r .execution.id)
proposal=$(jq -nc --arg id "$run" --arg binding "$binding" '{tenant_id:"acme",agent_execution_id:$id,connector_binding_id:$binding,mcp_tool_name:"k8s.scaleDeployment",tool_input:{target_uris:["sid:staging:queue"],expected_revision:"4501",parameters:{replicas:3}},idempotency_key:"change-1"}')
./openmsp call EvaluateAgentAction "$proposal"
./openmsp call ListApprovalRequests '{"tenant_id":"acme","status":"PENDING"}'
```

Start the [private workspace](../README.md#try-a-private-local-database) with the separate `ada` administrator. Open **Approvals**. Inspect the input, connector version, review reasons and unresolved target count. The example target has no projected impact, so independently verify it before acting. Supply a reason to approve or reject. Amending the replica count clears prior votes and disqualifies the editor. Another eligible person must vote.

`ListAgentActions` returns the visible state. `GetAgentAction` takes an `agent_action_id` and lets the worker recover status after restart. A worker replaying the same proposal with its original key recovers the action ID and current status. A replay never claims the action.

## Review a tool's effect

Open **Approvals**. Compare the tool and targets with the work request. The expected revision is what the provider must find before making a change. For a rollback or undo, also check the destination revision. Expand **Exact tool input** to inspect the payload. Verify any incident recovery intent and the alarms that would clear. If the proposal is incomplete, reload the page or ask for a fresh proposal.

The [typed effect](../domains/actions_effect.blood) determines which parameters a change accepts. Every change requires exact `target_uris` and a visible `expected_revision` of up to 256 UTF-8 bytes. Use these fields inside `parameters`. Extra parameters on a change are rejected.

| Tool | Parameters and visible effect |
| --- | --- |
| `argocd.rollbackToRevision`, `k8s.rolloutUndo` | `revision` selects the destination |
| `k8s.scaleDeployment`, `k8s.scaleWorkload` | `replicas` sets the count from 0 through 10,000 |
| `k8s.rolloutRestart`, `k8s.deletePod` | Empty parameters. Check every restart or deletion target |
| `service.changeProfile` | `from_profile` and `to_profile` select one [permitted transition](managed-changes.md) |
| `catalog.createRollbackPullRequest` | `revision` identifies the rollback destination for the pull request |
| `catalog.createRevertMergeRequest` | `revision` identifies the change to revert in the merge request |
| `catalog.provisionNamespace` | `namespace` names the namespace to create |
| `catalog.grantTimeBoxedRole` | `grantee_id`, `role` and positive integer `duration_seconds` identify the grantee, permission and duration |

Use a single visible line of up to 256 UTF-8 bytes for each revision, namespace, grantee and role. Keep credentials out of every field. To change a target, expected revision, recovery intent or supplier transition, submit a fresh proposal.

## Policy and amendments

- [Tool registry](../domains/actions_tools.blood) associates every accepted name with its risk and exact connector family. A binding must opt into an `action_scope` with nonempty unique tools and exact target URIs. No wildcards. The provider must derive the physical target from the authorized URI, ignore any alternative selectors and enforce the expected revision atomically. Only provision peers that honor that contract. Never put credentials in tool parameters, traces or evidence.
- [Governance](../domains/actions_governance.blood) defines the tenant limits. The live tenant, pinned and current blueprint, and execution caps can only reduce authority. A missing governance object refuses all tools. `DISABLED` permits none, `TIER_0_OBSERVE` permits reads, and `TIER_1_SUPERVISED` requires human review for mutations. `TIER_2_CATALOG_AUTOPILOT` can automate eligible catalog changes outside production. `TIER_3_AUTONOMOUS` can automate eligible state changes. Pod deletion and managed profile changes always require human review.
- [Policy decisions](../domains/actions_policy.blood) distinguish a refusal from a request for review. A refusal takes precedence. An execution starts with untrusted input by default. Check the [review reasons and hourly budget](#interpret-a-policy-decision) before changing a limit.
- [Approval](../domains/actions_approvals.blood) requires an independent actor, `expected_version` and `expected_payload_digest`. Supply `approved` and `decision_reason`, or only `modified_input` to amend. The payload digest covers OpenMSP's ordered JSON representation, including the target revision. The stored proposal separately pins the tool, binding, impact and quorum. A production cosign requires distinct provider and client voters. A client or tenant administrator counts as the client. An operator or owner counts as the provider.
- Default windows are 3,600 seconds for review, 300 seconds for dispatch and 60 seconds per lease. Set `review_seconds`, `dispatch_seconds` and `lease_seconds` on `autonomy_governance`. All end instants are exclusive. Changes in reviewed policy facts or binding revision require a fresh proposal. Cancel the obsolete execution if a pending vote can no longer succeed.

### Interpret a policy decision

A denied tool, an inactive execution or a protected target can block even a read. Check `deny_reasons` first. An authorized read consumes no change budget and cannot itself recover an incident. For a write, read all of `review_reasons` together. For example, increasing the budget cannot satisfy `client_cosign`.

The [impact check](../domains/actions_impact.blood) determines affected services, customer signatures, change freezes and the freshness of the evidence. The [automation limits](../domains/actions_limits.blood) then compare the service count and confidence with the applicable tier. A missing confidence threshold or budget disables unattended writes. Confidence exactly at a configured positive threshold passes that check.

Each automatic write reserves one unit per affected service, with a minimum of one. Suppose a company has a budget of two and a change affecting two services reserves both units at 09:00 UTC. A competing change at 09:59:59 needs review, even if the first one was cancelled. At 10:00 UTC the reservation expires. A worker claiming the original action excludes its own reservation while rechecking the current limits. If the budget has since fallen to one, the two-service change no longer qualifies.

See the [reservation model](../tests/state/action_budget.blood) for the last second of an active charge, expiry, new limits and conflicting reasons.

### Service environments

Set `environment` in the `attributes_json` of a customer-facing service. [Classification](../domains/shared/service_environment.blood) ignores surrounding whitespace and ASCII letter case.

| Value | Effect on a proposed change |
| --- | --- |
| `production`, `prod`, `live` | Include the service in production impact. Require client signoff if the company enables `require_client_production_signoff` or the service requests `require_client_prod_cosign`. |
| `staging`, `test` | Apply nonproduction rules. Denials, freezes, trust, impact and budget checks still apply. |
| Omitted or unclassifiable stored value | Apply production rules and require human review with reason `unclassified_environment`. |

[Topology intake](reference/context.md#ingestassertions) rejects the whole batch for a blank, unknown or nonstring environment. It reserves room for the projected node, graph, action and approval policy, saved approval reply and stored discovery graph. Correct a rejected observation and reuse its request key.

A mutation requires the complete [impact preview](reference/context.md#getblastradius) through dispatch. Even a deeply nested note can make the preview unavailable. Inspect the original observations and correct the affected source. If its binding was deleted, an administrator or owner can [retire the exact observation](reference/context.md#recover-a-node-after-connector-deletion). Check the remaining services and signers again.

An amendment recalculates the required voters. If service impact changes after approval or cannot be checked, dispatch cancels the action without issuing a lease. Review the original decision and submit a fresh proposal.

## Reasons and independent evidence

Describe what you checked and why the decision follows. A vote needs a reason of up to 1,000 UTF-8 bytes. A temporary support request needs a justification. Written explanations can include line breaks, tabs, punctuation and text in any language. Spaces, blank cells and invisible marks alone cannot satisfy a required explanation. Staff supplier reasons are trimmed of surrounding ASCII whitespace and CRLF/CR line endings are normalized to LF before preview, token binding and confirmation, while internal spacing and multibyte text are preserved.

A definitive tool result needs a visible evidence reference on one line, up to 512 bytes with no outer whitespace. An unusable reply leaves the worker uncertain and the action in review. Do not repeat the tool call. Use the provider log and a separate observation to [reconcile it](#worker-contract).

Keep identifiers free of contact details and secrets. Existing privacy filters still apply. Independent checks compare the original reference privately for the action, so creating, erasing or changing a directory subject does not make a reused reference look new. If an earlier stored reference was redacted, a contact-bearing replacement is refused conservatively; use a fresh reference without `@`. For [late supplier replies](managed-changes.md#record-a-delayed-supplier-reply) and [order decisions](orders.md#cancel-and-reconcile), changing only spacing, combining marks of zero display width, blank cells or soft hyphens cannot establish a separate reference. The [text check](../domains/shared/review_text.blood) preserves spelling and punctuation for accepted records. It cannot verify a claim or establish that two sources are independent.

## Observe a decision

A resumed `APPROVALS` subscription receives a replacement collection even if the journal sequence is unchanged. Replace the prior view, including expired requests. A pending request becomes expired at its deadline without a database write.

Submit 1 to 128 frames for a running execution. OpenMSP trims surrounding whitespace from `frame_id` and `phase` before validation, storage and comparison. Each must be nonempty. The limits are 160 and 80 UTF-8 bytes respectively. Only system recovery can use the case-sensitive prefixes `openmsp.recovery/` for IDs or `RECOVERY_` for phases. Choose an ordinary name, correct the rejected batch and retry. A failed append consumes no step or request key.

Trace timestamps submitted in RFC 3339 are stored as UTC instants at nanosecond precision. Reusing a frame ID with a different offset for the same instant is a replay. A different instant is a conflict. Use the original frame ID, phase, summary, redacted detail and step index when retrying. A replay with a saved request key requires the original request body. See [monthly token limits](usage.md#read-the-counters) for delays and adjustments.

An execution retains up to 1,024 worker frames and 1 MiB of [encoded evidence](reference/automation.md#appendagenttraceframes), whichever fills first. Two additional system frames with 2,048 bytes in total remain available for [incident recovery](recovery.md). At the limit, an identical replay still works. A new observation cannot displace earlier evidence. Preserve any unsubmitted evidence separately under your handling policy.

Open **Automation**, select the execution and use **Next steps** or **Previous steps**. The action list keeps its own position. With [StreamAgentTrace](reference/automation.md#streamagenttrace), save `latest_step_index` after processing a whole page. If you stop partway through, save the last step you finished instead. For example, the second 16-step page of 35 ends at step 32. If you stop three steps into it, your position is 19. Resume with this request:

```json
{"tenant_id":"acme","agent_execution_id":"<execution ID>","since_step_index":19}
```

You receive steps 20 to 35. If more have arrived, follow `page.next_page_token`. Otherwise check again from step 35 when ready. A reader who loses access must obtain it again; a saved link or token cannot restore visibility.

## Worker contract

Workers receive an [outcome and execution identifiers](reference/automation.md#evaluateagentaction). Keep the returned action ID. After an uncertain response, use [GetAgentAction](reference/automation.md#getagentaction) as the original proposer or assigned worker. The current status and deadline can change between calls. Only a successful remote claim gives you a payload and lease.

Authorized staff can inspect policy reasons, service impact, quorum and budget details through [ListAgentActions](reference/automation.md#listagentactions) and approval records for visible work. The server keeps the full decision to recheck before approval and dispatch.

See [tool worker setup](tool-workers.md) to use the built-in worker. It matches deployed destinations, verifies the grant again and sends a stateless MCP call. The following describes the manual worker API.

A control worker uses `ClaimAgentAction`, `HeartbeatAgentAction` and `ReportAgentAction`. A zone principal uses `PollEdgeTask`, `HeartbeatEdgeTask` and `CompleteEdgeTask`. For remote claims, pass a `bindings` array of objects with `id` and `version` or worker-approved `destinations`; for the local lookup, `agent_action_id` alone is sufficient. Both planes use the [same queue](../domains/actions_dispatch.blood). `openmsp.discoverTopology` is the sole local lookup. It rejects any nonempty target revision, requires targets only, completes in the claim transaction and returns no lease.

Only the authenticated holder receives a remote lease. Keep it private. Heartbeat and report require `agent_action_id` and `lease`. A report also carries a `receipt` with the matching `agent_action_id`, an `outcome` of `SUCCEEDED`, `FAILED` or `UNKNOWN`, an evidence reference and an optional safe summary. Keep working only while the heartbeat reports `LEASED` and `cancel_requested` is false. Stop immediately on cancellation. A stopped renewal in `REVIEW` also needs independent evidence. Already transmitted changes can still take effect.

An expired lease, unknown outcome or cancellation in flight means `REVIEW`. Never resend it automatically. An independent administrator verifies the provider log and calls `ReconcileAgentAction` with the action ID, expected version, reason and definitive receipt. The requester, proposer, worker and recorder cannot reconcile their own operation, even when that person holds an administrative role. Use fresh evidence distinct from the action's earlier receipt or late report, including after directory changes; when an earlier stored reference was redacted, use a fresh contact-free reference. A [delayed supplier report](managed-changes.md#record-a-delayed-supplier-reply) adds evidence while preserving the hold and requiring independent verification. See [evidence handling](../domains/actions_evidence.blood).

## Temporary support access

When a company enables `require_jit_for_msp`, a provider owner or operator needs an active ticket to use company operations. Keep the ticket reference supplied by the dispatcher. The access screen cannot look up work for someone who has yet to receive access.

1. Open **Operations**, then **Ticket access** or [check your current access](reference/organization.md#getsupportaccess). Confirm the company and any shift deadline.
2. Enter the ticket ID or display key (up to 128 UTF-8 bytes), a reason (up to 1,000 UTF-8 bytes) and the shortest useful duration. Spaces count before trimming. Leave out personal information. If the protected text exceeds the same limit, shorten it and resubmit. A request covers your usual permissions throughout this company. A ticket does not limit access to its own row.
3. Choose **Request access**. Under the default `CLIENT_CUSTOMER_LOCKBOX` policy, a customer representative must approve. Under `MSP_PEER_DUAL_CONTROL`, another internal reviewer decides. A company administrator can review when no other operator has access. Under `SELF_SERVICE_TICKET_VERIFIED`, a valid active ticket grants immediate access.
4. Refresh a pending decision. The review expires after 15 minutes or at the end of the shift, whichever comes first. The requested access period starts at approval and cannot extend beyond the shift. The default maximum is one hour, configurable through `max_jit_duration_secs`.
5. Choose **Withdraw request** while awaiting review, or **End access** when finished. Closing a ticket cancels outstanding reviews and removes its leases. Reopening it does not restore access.

Use the same actor, role, company and shift throughout a request. A change to the approval mode, requirement or maximum duration invalidates the old terms even if an administrator later restores them. Branding changes leave the lease intact. The server checks current access on reads, writes and cross-company swarm operations. See the [request and withdrawal contracts](reference/organization.md#requestjitelevation) for retry behavior.
