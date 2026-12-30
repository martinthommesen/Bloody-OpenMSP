# Automation, suppliers and approvals

Trace a proposal through review, dispatch and reconciliation.

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

Check how the edge worker recovers a completed tool call without submitting it twice. Run this command from the checkout root.

```sh
blood test tests/state/edge_zone.blood --engine native
```

## Reach a worker or supplier

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Edge worker](../../tests/state/edge_zone.blood) | 28 states and 420 edges cover two response formats, scope, cancellation before and after claim, inconsistent renewal, expiry and connection loss around each commit. [Single-cycle checks](../../tests/edge/regression.blood) compare printed counts and exit codes with the stored action and measured sends before and after restart. The [native test](../../tests/edge/network.blood) checks four post-quantum calls end to end. | Network timing, clock skew and deployment credentials |
| [Action reconciliation](../../tests/state/reconciliation_text.blood) | 40 states and 320 edges compare deployment and supplier decisions on both planes. Each checks 999, 1,000 and 1,001 bytes, correction, privacy, retry and reopen. [Supplier scenarios](../../tests/suppliers/evidence.blood) also check exact references after expiry, unknown and delayed results. | Authenticity of independent observations |
| [Review text](../../tests/state/review_text.blood) | 90 states and 2,070 edges compare 18 inputs across five field policies. [Approval tests](../../tests/actions/decisions.blood) check rejection, withdrawal, stale decisions and multilingual text. [Supplier checks](../../tests/suppliers/evidence.blood) reject a second reference made by inserting invisible marks. | Meaning, authenticity, every writing system and rendering in individual fonts |
| [Tool workers](../../tests/state/tool_sessions.blood) | Four proofs each pair two formats with 23 conditions (46 states and 1,150 edges). JSON and a progress stream form one pair. LF, CRLF and CR each run with and without an initial UTF-8 mark. Each state restores an approved action configured for a 2- or 60-second lease on a fresh simulated disk. The worker restarts on that disk. The checks count sends, verify saved evidence and rule out repeat dispatch after missing, malformed, truncated, duplicate or mismatched replies and invisible evidence. The [network test](../../tests/tools/network.blood) adds a native MCP server and actual post-quantum sockets. | Arbitrary service schemas, provider durability, power loss and live deployments |
| [Managed profiles](../managed-changes.md#verify-the-boundary) | Four [proofs](../../tests/state/profiles/) explore 160 states and 1,816 transitions. They check direct and upstream monitors, permission pairs, private work and maintenance windows, approval through dispatch and supplier receipts across restart and reconciliation. A [loopback receiver](../../tests/profiles/transport.blood) checks successful and missing confirmations. | Supplier implementation, independent read-back and physical recovery |
| [Delayed supplier receipts](../../tests/state/profiles/delayed.blood) | 192 states and 4,416 edges combine both worker planes, six dispatch moments and sixteen reports. [Worker scenarios](../../tests/profiles/delayed_worker.blood) advance a simulated clock, count outbound calls and reopen the store. [Review checks](../../tests/profiles/delayed.blood) cover exact replay, privacy, a stale decision and independent read-back. | Supplier truth, delivery after worker loss or a gateway outage |
| [Supplier restoration](../managed-changes.md#restore-a-previous-profile) | [40 states and 840 edges](../../tests/state/suppliers/compensation.blood) exercise 20 evidence, role and timing choices after an immediate or delayed confirmation. Only current linked requests reach approval. [Native scenarios](../../tests/suppliers/compensation/) check separate votes, dispatch, conflicting evidence, ordering and history. | The truth of a supplier read-back and physical service recovery |
| [Staff supplier requests](../managed-changes.md#request-a-change-as-a-provider) | The [planning](../../tests/state/suppliers/planning.blood), [review](../../tests/state/suppliers/review.blood) and [outcome](../../tests/state/suppliers/outcomes.blood) models explore 118 states and 1,656 transitions covering direct and upstream controllers, private work, actor-bound review, approval, UTC windows, mismatched evidence and expiry. [Workspace tests](../../tests/suppliers/desk.blood) exercise the form data and review queue. | External read-back and physical rollback |

## Enforce approvals and environment rules

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Service environments](../../tests/state/service_environment.blood) | 48 states and 672 edges compare 12 inputs with client signoff and explicit denial independently enabled. Check atomic intake and conservative treatment of unknown stored labels. [Review scenarios](../../tests/actions/permissions.blood) cover amendment, reclassification, cancellation before dispatch and a fresh proposal. | Accuracy of a connector’s labels and provider execution |
| [Tool policy](../../tests/state/agent_policy.blood) | All 21 tools across five tiers, 105 states and 2,310 edges. Compare the decision with a separate table. Check protected targets, request trust, execution caps, exact tool names and the name in each remote request. | Live connector behavior and external accounts |
| [Change budget](../../tests/state/action_budget.blood) | 48 states and 432 transitions combine six policy choices with trust, reservation ownership and the expiry second. Verify the reported reasons, outcome and cost of a proposal. | Provider execution and concurrent writers |
| [Worker action views](../../tests/state/worker_view.blood) | 40 states and 480 edges compare exact worker and reviewer fields, authorization changes, both execution planes, denial, expiry, completion, replay and reopening. [Filter cases](../../tests/suppliers/desk.blood) check rejection before collection reads and counts after filtering. | External provider effects and credential management |
| [Action reviews](../../tests/state/action_review.blood) | 56 states and 896 edges across amendments, two voter roles, stale inputs, hidden work, replay and restart. Checks decision controls and the committed action. | Arbitrary input schemas and real browsers |
| [Approval previews](../../tests/state/approval_preview.blood) | 336 states and 10,080 edges vary all 21 tools, eight input conditions and recovery intent. Incomplete proposals have no decision controls. [Signed form checks](../../tests/workspace/approval_retries.blood) exercise both submission orders, retries, stale forms and a vote after amendment. | Accuracy of the provider revision and actual remote effect |
| [Action dispatch](../../tests/state/action_claims.blood) | 48 states and 672 edges cover both planes before and after dispatch, lease ownership, ticket closure, stale impact, cancellation, renewal status, evidence and lost responses. | Provider-side guarantees and network faults |
| [Execution links](../../tests/state/execution_links.blood) | 56 states and 560 edges check ticket identity, visibility, list membership, detail reads and current or stale cancellation. The execution, approval and action lists return 400 for a Boolean work reference and 404 for a hidden or missing ticket. A Boolean status takes precedence over that 404 and returns 400. | Simultaneous changes after a page was read |

## Check list filters

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Execution, action, approval, delivery, space and coverage filters](../../tests/state/list_filters.blood) | 364 states and 10,192 edges vary 13 filters, 14 inputs and empty or single-row lists. Check both action IDs, Unicode padding, an embedded line separator and a JSON object keyed by a valid value. Verify counts and matches, repeated rejection, correction and unchanged tenant and directory data. | Arbitrary strings, concurrent edits, multiple rows and live delivery |

[Command scenarios](../../tests/list_filters.blood) combine filters with paging, expiry and subscription retirement. [Site spaces](../../tests/spaces/structure.blood) and [shadow coverage](../../tests/shadow/coverage.blood) each start with two rows and a one-row page. After a rejected object, an exact string selects the second row with no continuation. Company coverage totals stay the same.

## Trace activity and control usage

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Agent observations](../../tests/state/observations.blood) | Eight cases and 64 edges through the command boundary. Checks clock-only expiry, equivalent and distinct trace instants, and a targets-only local lookup. | Higher than nanosecond precision, unrelated sync collections and external peers |
| [Execution traces](../../tests/state/agent_trace.blood) | 20 states and 220 edges check ordering, duplicate evidence, token totals, redaction, revision visibility and a serialized restart. Another 32 states and 224 edges cover reserved IDs and phases with and without surrounding whitespace, corrected batches and replay. | Arbitrary sensitive content and parallel writers |
| [Monthly token limits](../../tests/state/monthly_frames.blood) | 48 states and 336 edges cross both counters at the last three values around the limit with one or two executions, late events and duplicate frames. [Reopened statements](../../tests/usage/traces.blood) compare the first signature, corrected receipt and two adjacent UTC months. | Reconciliation of external invoices |
| [Cache reconciliation](../../tests/state/sync_clock.blood) | 108 states and 1,404 edges. Reconcile new and resumed clients at six instants across response, warning, breach and subscription expiry. Include repeated subscriptions and [canonical, alias and combined service references](../../tests/sync/alias_health.blood). Check that reads leave the partition unchanged. | Many concurrent clients, clock rollback and multiple business calendars |
| [Worker](../../tests/state/worker.blood) | Two destinations and eight peer conditions give 16 states and 144 edges. Runs two real cycles on simulated storage with a clock advance and restored configuration. Healthy work proceeds, lost order replies freeze and failed events retry. | Concurrent workers, external credential rotation and the network. The [native receiver test](../../tests/worker/network.blood) checks mutual TLS separately. |
