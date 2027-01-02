# Agent execution, approval and dispatch

[Command reference](../reference.md) · [Access and retries](../commands.md)

An execution groups observations and action proposals for one work item. A policy decision can refuse a proposal, require review or make it ready. Only a separate claim authorizes dispatch. Follow [the decision walkthrough](../actions.md), [tool worker](../tool-workers.md), [edge worker](../edge.md) and [recovery](../recovery.md) guides for complete examples.

## PreviewIncidentAnalysis

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Send `work_item_id` for a visible, active incident. Get a local `brief` with the work ID and revision, a suggested next step, supporting references and an evidence digest. The command takes no caller-supplied observations or tool inputs. A service case adds its delivery and any directly linked impact. If `brief.reading_limited` is true, the library exceeded the search budget and citations are unavailable. See [investigating an incident](../analysis.md) for evidence limits, role boundaries and freshness.

## CreateAgentExecution

Write · Access `staff` · Scope `tenant` · Retry `replay`

Send `work_item_id` for active work, optionally recording `llm_provider_model`. Input defaults to untrusted. Non-provider staff cannot clear `tainted_untrusted_input`. Returns a running `execution` with the effective autonomy tier. Creating it does not contact a model or a tool.

## GetAgentExecution

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Supply `agent_execution_id` to read `execution`. The underlying work must still be visible. If supplying `work_item_id` as an extra check, use the stable work ID or the display key.

## ListAgentExecutions

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Returns a page of visible `executions`. Filter by `work_item_id` (ID or display key) or `status` (`RUNNING`, `CANCELLED` or `COMPLETED`).

## CancelAgentExecution

Write · Access `staff` · Scope `tenant` · Retry `replay`

Pass `agent_execution_id`, `expected_version` and an optional `reason`. Include `work_item_id` to check the linked ID or display key. Returns the cancelled `execution`. Pending dispatch stops. An action already sent can require independent review.

## CompleteAgentExecution

Write · Access `worker` · Scope `tenant` · Retry `replay`

Pass `agent_execution_id`, `expected_version` and an optional `reason` for a running execution. The command checks outstanding actions before returning the completed `execution`. It does not close the linked work item.

## AppendAgentTraceFrames

Write · Access `worker` · Scope `tenant` · Retry `replay`

For a running `agent_execution_id`, send 1 to 128 `frames` with `frame_id`, `phase` and `summary`. OpenMSP trims the ID and phase first. Both must be nonempty, at most 160 and 80 bytes respectively. Replace any ID beginning with `openmsp.recovery/` or phase beginning with `RECOVERY_` and retry the rejected batch. For a new frame, a supplied `step_index` must be next in sequence. A repeated ID must describe the [same observation](../actions.md#observe-a-decision). Keep `tokenized_detail_json` redacted and within [monthly limits](../usage.md#read-the-counters). The append returns the execution head as `latest_step_index`. After the execution ends, an exact keyed retry returns the saved reply; a new append returns 409.

The [limits](../../domains/actions_trace.blood) are cumulative for one execution:

| Evidence | Distinct frames | Encoded bytes |
| --- | ---: | ---: |
| Worker submissions | 1,024 | 1,048,576 |
| System recovery only | 2 | 2,048 |

Both limits in each row apply independently and include the exact boundary. The two recovery slots cover a waiting or unverified finding and a later verified resolution. Workers cannot spend that allowance. Count the UTF-8 bytes of each complete stored JSON record after normalization and redaction, including JSON escaping, generated IDs, tenant, step, version and timestamps. Do not count the enclosing array, index, encryption, journal, receipt or database framing. The input size alone cannot predict the charge.

Identical observations, including duplicates within a batch, count once. A changed observation, gap, monthly overflow or capacity conflict returns 409. No part of a rejected batch is recorded or billed. Retain the original evidence and correct the rejected input before retrying with the unused request key. At capacity, stop submitting new observations to that execution. No earlier frame is evicted and the execution does not automatically end.

## StreamAgentTrace

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Supply `agent_execution_id`. Each call returns at most 16 `frames` in increasing `step_index` order. `page.page_size` can request fewer; zero or omission selects 16 and larger sizes are clamped. `latest_step_index` is the last step delivered, or the requested position on an empty page (zero at the beginning). After processing the whole page, pass it back as `since_step_index`. `page.total_count` is the execution head at this read, **not** a continuation.

For the first page omit the position. To continue, send the returned `page.next_page_token` as `page.page_token` on the same execution. It is the canonical positive decimal step as a string, at most four digits. Alternatively send `since_step_index` or `page.offset` as an unsigned JSON integer (zero starts at the beginning). Supply only one position. A malformed position returns 400 before [consistency comparisons](../reference.md#common-fields). After access checks, a position past the current head also returns 400.

The next page starts strictly after that step. After an interruption, resume from the last **processed** step, even mid-page. At the head, `frames` is empty and there is no next token. Refresh from the same step to see later arrivals. Each call checks current tenant access and visibility of the linked work; a token grants no access. See [a worked example](../actions.md#observe-a-decision).

## EvaluateAgentAction

Write · Access `worker` · Scope `tenant` · Retry `require_key`

Supply `agent_execution_id`, `mcp_tool_name`, typed `tool_input` and a fresh `idempotency_key`. Remote calls also need `connector_binding_id`. Optional `model_reported_confidence` ranges from zero to one. Check `outcome`. Workers see `DENY`, `REQUIRE_HUMAN_APPROVAL` or `ALLOW_AUTO`. A denial has no action fields. Otherwise the result includes `agent_action_id`, effective `status`, `expires_at`, `payload_digest` and any `approval_request_id`. Remote actions include `connector_binding_id` and `connector_binding_version`. Leased actions include `leased_until`.

A keyed retry rechecks access and returns the current worker view of the same proposal. The audit seal identifies the original commit. Consistency reflects the current read. Repeating the request never duplicates an action or a charge. See [worker and reviewer visibility](../actions.md#worker-contract).

If service evidence makes the action policy exceed the JSON nesting limit once stored in the action, approval or saved approval reply, expect 400. The proposal creates no action, approval or charge. [Correct the observation](context.md#ingestassertions) and retry with the same key.

For `service.changeProfile` see [permitted inputs and approval](../managed-changes.md#submit-for-approval-from-an-agent). An exact return to the previous profile at the last confirmed revision requires a [separate staff change](../managed-changes.md#restore-a-previous-profile).

## ListApprovalRequests

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Read a page of visible `items`. Filter by `work_item_id` (ID or display key), `agent_execution_id`, `subject_kind` or `status`. Eligibility and expiry can change while a form is open. A pending action with missing or inconsistent records has `preview_blocked` set to true. Withhold decisions and request a new proposal.

## GetApprovalRequest

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Use `approval_request_id` for the current `approval`, including the version, proposed payload and digest. Review all three before deciding. The same `preview_blocked` rule applies as on the [list](#listapprovalrequests).

## DecideApprovalRequest

Write · Access `staff` · Scope `tenant` · Retry `replay`

Send `approval_request_id`, `expected_version` and `expected_payload_digest`. For a vote, add `approved` and a [visible reason](../actions.md#reasons-and-independent-evidence) in `decision_reason` of at most 1,000 UTF-8 bytes. To amend an action, send `modified_input` separately with its own retry key. Review the [effect and exact parameters](../actions.md#review-a-tools-effect) again after any edit. A stale version or digest returns 409. Reload the approval before deciding. Check the returned `approval` and `quorum_fully_satisfied`. One vote may leave review pending.

If the revised policy exceeds the JSON nesting limit, the amendment returns 400. The pending proposal keeps its original payload, digest and policy; a corrected amendment can reuse the rejected request key.

## ListAgentActions

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Read a page of `actions`. Supply exact nonempty strings for the filters you want. Omit the rest. A malformed filter returns 400 even on an empty collection. An unmatched action or execution ID gives zero matches. A `work_item_id` must identify visible work by ID or display key. Missing or hidden work returns 404. Visible work without matching actions gives an empty page. Visibility and all filters apply before counting and pagination.

| Filter | Accepted values |
| --- | --- |
| `agent_action_id`, `agent_execution_id` | Exact ID without surrounding spaces |
| `work_item_id` | Exact work ID or display key without surrounding spaces or line breaks |
| `mcp_tool_name` | Registered [tool name](../../domains/actions_tools.blood) |
| `execution_plane` | `LOCAL`, `CONTROL_PLANE`, `EDGE_MTLS` |
| `status` | `PENDING`, `READY`, `LEASED`, `SUCCEEDED`, `FAILED`, `CANCELLED`, `EXPIRED`, `REJECTED`, `REVIEW` |

The effective status changes to `REVIEW` at lease expiry. Use `status=REVIEW` with `mcp_tool_name=service.changeProfile` for uncertain supplier changes. Check unresolved evidence before closing an incident.

Provider staff see `restoration` on a confirmed supplier action. `AVAILABLE` means the recorded action can be used to plan a separate change. `OUTSTANDING` means another action holds the resource. `SUPERSEDED`, `CONSUMED` or `UNORDERED` indicate a later result, a spent revision or missing order evidence. `TARGET_CHANGED`, `BINDING_CHANGED` and `DIRECTION_MISSING` require a review of the monitored resource and supplier permissions. Planning a return grants no dispatch authority.

## GetAgentAction

Read · Access `worker` · Scope `tenant` · Retry `read_only`

Use `agent_action_id` for the current `action` after a proposal, lost reply or lease timeout. A worker must be the recorded proposer or the assigned worker in the active tenant. The [response type](../../domains/actions_worker_view.blood) exposes `id`, `agent_execution_id`, `version`, `mcp_tool_name`, `execution_plane`, `policy.outcome`, effective `status`, `expires_at`, `payload_digest` and any approval, connector and active lease fields described above. A lookup never renews a lease or grants permission to send.

## ClaimAgentAction

Write · Access `worker` · Scope `tenant` · Retry `no_receipt`

Supply worker-approved `destinations` or a `bindings` array of ID and version pairs for remote claims; optionally select `agent_action_id`. For local discovery, `agent_action_id` alone is sufficient. Check `has_action`. A remote claim returns `action` and a private `lease`. The grant contains the pinned payload, digest, tool, connector identity and revision, action and tenant IDs, version, status and lease deadline. A local discovery completes during the claim. Workers receive the same limited action fields as a detail read. Reviewers can inspect the service list in [ListAgentActions](#listagentactions).

Local discovery saves the full [impact graph](context.md#getblastradius) in the action. If authorization still holds but the graph would exceed the stored document's nesting limit, the action stays ready. A claim for that ID returns 400. A poll without an ID skips the blocked lookup and continues to the next eligible action. The reply's `unavailable` count includes mismatched destination pins and each blocked lookup encountered during this poll, even when `has_action` is true. Correct the nested observation and retry. If dispatch re-evaluation cannot represent the current impact, the ready action is cancelled without a lease. A change to the approved policy also cancels the pending dispatch and requires a new proposal.

## HeartbeatAgentAction

Write · Access `worker` · Scope `tenant` · Retry `no_receipt`

As the claimant, send `agent_action_id` and `lease`. Stop work on `cancel_requested`. Read the returned action `status`. A stopped renewal in `REVIEW` requires independent verification. A heartbeat cannot extend the action's overall authorization deadline. A successful renewal returns the current action `version` and `leased_until`.

## ReportAgentAction

Write · Access `worker` · Scope `tenant` · Retry `no_receipt`

Send `agent_action_id`, `lease` and the provider `receipt` with matching action ID, outcome and [evidence reference](../actions.md#reasons-and-independent-evidence). The returned `action` reports the recorded state. An unknown outcome requires review before any further change.

Only `service.changeProfile` accepts `profile` evidence. An unexpected confirmation returns 400. A wrong worker or lease returns 403. For a matching lease, this command and [CompleteEdgeTask](#completeedgetask) return 409 with `action_lease_ended` at expiry or `action_stopped` after a recorded stop. These codes replace `aborted` for those two cases. The refused report changes no receipt or revision. Inspect the action and [reconcile](#reconcileagentaction) without repeating the tool call. Other conflicts do not establish that the lease ended.

## RecordDelayedSupplierReceipt

Write · Access `worker` · Scope `tenant` · Retry `no_receipt`

The original control-plane worker may submit one delayed `service.changeProfile` result for an action in `REVIEW`. Send the original `agent_action_id`, `connector_binding_id`, `connector_binding_version` and `payload_digest`, the action's `expected_version` and a definitive `receipt`. Use the latest acknowledged heartbeat version or the review version when reporting after an unknown result. Omit leases and idempotency keys. The [evidence rules](../managed-changes.md#record-a-delayed-supplier-reply) also apply after a restart.

The response contains `action.id`, `action.status` and `action.version`. The action stays in `REVIEW`. An identical submission at the same resulting revision returns the same acknowledgement. Changing the input or submitting after a newer action revision fails.

For this command and [RecordDelayedEdgeReceipt](#recorddelayededgereceipt), another writer may have advanced the action since the last successful grant or heartbeat. For the same worker, dispatch revision, execution plane, binding, binding version and payload digest, 409 distinguishes `action_stopped` (stop), `supplier_reported` (competing delayed report) and `supplier_decided` (independent decision). A decision still takes precedence after an intervening stop or report. The refused write adds no evidence. Other conflicts and access failures still require investigation. Inspect the current action before reporting against a later review revision. See [how to recover the reply](../tool-workers.md#recover-a-reply-when-another-writer-wins).

## ReconcileAgentAction

Write · Access `admin` · Scope `tenant` · Retry `replay`

An independent administrator checks the provider evidence and sends `agent_action_id`, `expected_version`, `reason` and a definitive `receipt`. This settles uncertainty about a previous dispatch. Reconciliation never retransmits the tool call. The reviewer must be independent of the requester, proposer, worker and recorder, even when that person holds an administrative role. Pass `mcp_tool_name` to require an exact match before recording evidence. For a [supplier profile](../managed-changes.md#check-the-result), include the verified transition and supplier revisions on success. For every tool, `reason` must have visible text and fit in 1,000 UTF-8 bytes after trimming. Internal line breaks are allowed. For either supplier outcome, use a new `evidence_reference` of at most 512 UTF-8 bytes without whitespace, control characters or `@`. The service preserves its exact spelling. Use a reference distinct from any earlier or late report, even after an unknown result. For ordinary tools, comparison remains stable across directory subject creation, erasure and email changes; if an earlier stored reference was redacted, a contact-bearing reference is refused conservatively and a fresh reference without `@` is required. For a reversal, it must also differ from the pre-change read-back in `compensation` and from every earlier effect in the linked restoration chain, including each source action's initial result, delayed reply and independent decision; both confirmed success and confirmed failure need that fresh outcome. A rejected decision leaves the action in review. Correct the input and retry with the same key.

## ConfirmIncidentRecovery

Write · Access `admin` · Scope `tenant` · Retry `require_key`

An independent administrator supplies `agent_action_id`, `expected_version`, `work_item_id`, `expected_work_version`, `target_uri`, `observed_revision`, `evidence_reference`, `reason` and an `idempotency_key`. Either the stable ID or the display key identifies the work. Only a successful action awaiting confirmation qualifies. The service rechecks the pinned incident and returns the updated `action` with recovery evidence.

## PollEdgeTask

Write · Access `edge` · Scope `tenant` · Retry `no_receipt`

Claim work for the authenticated edge zone using the approved `destinations` and `zone`, or direct `bindings`. A zone mismatch fails. Check `has_action` before using the returned `action` and `lease`.

## HeartbeatEdgeTask

Write · Access `edge` · Scope `tenant` · Retry `no_receipt`

Use the claiming zone's identity, `agent_action_id` and `lease`. A true `cancel_requested` means the worker must stop. Read the returned `status` to distinguish a pending `REVIEW` from a completed cancellation. Never start a second send after losing contact. Successful renewal includes the new action `version` and `leased_until`.

## CompleteEdgeTask

Write · Access `edge` · Scope `tenant` · Retry `no_receipt`

Submit `agent_action_id`, `lease` and the matching `receipt` through the claiming zone. The result follows the same evidence rules as `ReportAgentAction`.

## RecordDelayedEdgeReceipt

Write · Access `edge` · Scope `tenant` · Retry `no_receipt`

Use the original authenticated edge zone and the [delayed receipt fields](#recorddelayedsupplierreceipt). If present, `zone` must match the original zone exactly. The edge worker may only submit evidence for its own action. The action remains under independent review.

## StreamEdgeAssertions

Write · Access `edge` · Scope `tenant` · Retry `replay`

Send a chunk of `assertions` with `connector_binding_id`, `connector_binding_version` and `chunk_index`. The binding must belong to the authenticated edge zone. Inspect `total_accepted` and `last_acked_chunk_index`. See [assertion fields](context.md#ingestassertions).

A retry rechecks the enabled binding, its company and exact revision, the `EDGE_MTLS` execution plane and the authenticated zone. A disabled or reassigned binding cannot return saved progress. A successful retry leaves progress and observation times unchanged.

Supply `chunk_index` as an unsigned 64-bit JSON integer. Zero is valid. An invalid index or `valid_to` rejects the whole chunk without acknowledging progress. If you supplied an `idempotency_key`, you can correct the chunk and retry with that key.

## ListSupplierOptions

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Supply a private, open change or incident in `work_item_id`. Page the enabled transitions for its monitored resource or service inputs. Optionally filter by `search`. An option identifies a possible change. Support readiness, current authority and timing are checked at preview and again on submission. A matching return option on a separate change includes `compensation` with `source_action_id`, `source_version`, `source_work_key`, `source_execution_id` and `confirmed_revision`. These identify the prior effect for independent verification.

## PreviewSupplierChange

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Supply `work_item_id`, `expected_version`, `connector_binding_id`, `binding_version`, `target_uri`, `from_profile`, `to_profile`, `supplier_revision` and `reason`. Inspect the exact proposal, affected scope and required votes in `review`. The preview creates no execution and sends nothing to the supplier. For a [restoration](../managed-changes.md#restore-a-previous-profile), add `compensation` containing only `source_action_id`, numeric `source_version` and a separate `evidence_reference`. Enter the verified current revision in `supplier_revision`.

## RequestSupplierChange

Write · Access `staff` · Scope `tenant` · Retry `require_key`

Repeat the preview fields, including any `compensation`, with `reviewed_at` and `review_token` from the same staff member's review. The review lasts less than 15 minutes and expires earlier if the window closes or the evidence changes. Supplier reasons are trimmed of surrounding ASCII whitespace and CRLF/CR line endings are normalized to LF before review binding and storage; internal spacing and multibyte text are preserved. The keyed receipt binds the raw request text, so repeat the exact submitted form for a retry; changing only outer spacing or line endings under the same key conflicts. On success use `request.agent_execution_id` to follow the single proposal. A separate reviewer must authorize dispatch.
