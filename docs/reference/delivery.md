# Connectors and event delivery

[Command reference](../reference.md) · [Access and retries](../commands.md)

Use a binding to identify a service integration and a subscription to select events to deliver. Registration alone grants no network access. Approve peers in the [worker profile](../worker.md#approve-a-destination) and use the [required transport](../transport.md). Keep credentials out of JSON configuration and URLs. See [Manage integrations](../integrations.md) for the workspace flow.

## ListConnectorCatalog

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Inspect the [offline desk catalog](../connector-catalog.md). Optional `search` matches a case-insensitive substring of the manifest. Standard `page` controls apply to `entries`. Each entry includes its exact `target` and any qualification for this company. The separate `binding`, if present, shows the current revision and last or pending update regardless of the search.

## QualifySandboxConnector

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Pass the exact `target` object from the catalog and an `idempotency_key`. Run the in-process suite against the built-in peer. Save `qualification.evidence_id` for this company and version. A fresh command cannot replace existing evidence or reinstate a withdrawn version.

## InstallSandboxConnector

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Pass the reviewed `target`, its `evidence_id`, an `idempotency_key` and `expected_version` (zero for a first install, otherwise the current `binding.version`). Withdraw the previous version and reconcile unresolved work before replacing it. This binds only the built-in offline example, not a worker. Every successful sandbox change returns a new `binding.version` except qualification, which changes only the evidence.

## WithdrawSandboxConnector

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Pass `expected_version` and an `idempotency_key`. Disable the current binding and permanently withdraw that version's qualification in this company. Keep the original update and destination available for reconciliation.

## QueueSandboxUpdate

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Pass `expected_version`, `target`, an `idempotency_key` and `update` containing `request_id`, `case_id` and `note`. Both IDs are lowercase slugs of 1 to 64 bytes. Use one line of 1 to 256 UTF-8 bytes without padding for the note. Only one update can be pending. A `not_applied` retry must match the original update exactly.

## DispatchSandboxUpdate

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Pass `expected_version`, `target`, `request_id`, an `idempotency_key` and `simulation` (`success`, `timeout` or `lost_ack`). The in-process peer accepts only a queued update for the installed, qualified destination. Read `binding.status`: `applied` is final, `uncertain` requires reconciliation. A keyed replay returns the saved response without another send.

## ReconcileSandboxUpdate

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Pass `expected_version`, `request_id` and an `idempotency_key` for an `uncertain` update or a withdrawn `queued` update. Compare the saved request and original target with the local peer ledger. `applied` forbids another queue of that ID; `not_applied` permits an explicit unchanged retry. This command never sends an update.

## RegisterConnectorBinding

Write · Access `admin` · Scope `tenant` · Retry `replay`

Supply `name`, `connector_type` and `execution_plane`. Choose `CONTROL_PLANE` or `EDGE_MTLS` with a matching `edge_zone`. Use a supported connector family: outbound bindings require both an exact HTTPS worker URL (at most [2,048 bytes](../integrations.md)) and a tenant-scoped credential reference (`openbao://tenants/<tenant>/...` on the control plane or `edge-secret://tenants/<tenant>/<zone>/...` in an edge zone). Inbound feeds and topology observation sources can omit both outbound fields. Optional fields include `inbound_hmac_ref`, `config_payload_json` and `action_scope`. For a worker URL and catalog keys, use `connection_settings` instead of the full configuration. Raw `config_payload_json` passes the shared embedded JSON structural and Unicode budget before contract checks. Inline credential material is rejected in nested, array and top-level command fields without echoing or saving the rejected value; benign metadata descriptors such as `secret_rotation_policy`, `token_rotation_policy`, `credential_store_name` and `secret_ref_uri` inside metadata remain valid. New bindings default to enabled. Save `binding.id` and `binding.version`.

## GetConnectorBinding

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Supply `connector_binding_id` to retrieve `binding`, including its current version and settings. Secret references identify deployment-managed credentials.

## ListConnectorBindings

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Read a page of `bindings` for the tenant. Check the execution plane, enabled state and version before selecting a binding.

## UpdateConnectorBinding

Write · Access `admin` · Scope `tenant` · Retry `replay`

Pass `connector_binding_id` and `expected_version`. The command can change `enabled`, secret references, configuration and action scope. Use `connection_settings` to edit `endpoint_url` and `catalog_keys` together while preserving other settings. To remove permissions, send `clear_action_scope` set to true. Returns the revised `binding`. A rejected edit preserves the previous binding and revision; its diagnostic omits the rejected value and sends no request. A stored legacy binding that fails the contract may still be disabled or have its action scope cleared, even when its stored configuration is malformed; deletion is always available. Enabling it or publishing another invalid change is refused. A supported-family legacy row with malformed configuration can be remediated by replacing the full `config_payload_json` with a valid endpoint (and enabling it); typed `connection_settings` cannot parse malformed stored configuration. An unsupported `connector_type` is immutable, so endpoint and credential changes cannot remediate that row; disable, clear scope or delete it and recreate with a supported family. Check pending work and update deployment approvals when a pinned revision changes.

## DeleteConnectorBinding

Write · Access `admin` · Scope `tenant` · Retry `replay`

Pass `connector_binding_id` and `expected_version` to remove the record. Existing jobs that require this binding lose their dispatch destination. This operation cannot undo an effect at a provider.

## RegisterHubSubscription

Write · Access `admin` · Scope `tenant` · Retry `replay`

Pass `tmf_api_code` and an HTTPS `callback_url` of at most [2,048 bytes](../integrations.md) with an exact lowercase host and a plain path. Omit port 443, user information, query and fragment. Optional `query_filter` is a string, such as `eventType=io.openmsp.v1.work_item.upserted&contains=VPN`. Add `hmac_secret_ref_uri` for signing. The default `delivery_policy` allows five attempts with a 60-second lease and a retry delay starting at five seconds. A request for 31 seconds records an effective 32-second lease. A required webhook over 4,194,304 serialized UTF-8 bytes rejects the originating command. [Review size and timing](../worker.md#event-contract) before retrying. Returns `subscription`.

## GetHubSubscription

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Pass `subscription_id` for the saved `subscription`, including its active flag. Team paging and service notice routes stay with the team and service that own them. Both return 404 here.

## ListHubSubscriptions

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Read a page of active `subscriptions`, optionally filtered by `tmf_api_code`. The list excludes team paging and service notice routes.

## UnregisterHubSubscription

Write · Access `admin` · Scope `tenant` · Retry `replay`

Pass `subscription_id` to deactivate this destination and retire undeliverable work. Include `expected_version` to reject a stale edit. Already delivered messages remain at their recipients.

## ListWebhookDeliveries

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Returns a page of `deliveries` with attempts, status, last HTTP code and scheduling information. Filter by `subscription_id` and `status`, such as `dead_letter`. The list excludes the event body, lease and service notice deliveries. Use [GetServiceNoticeRoute](assurance.md#getservicenoticeroute) for those.

## ClaimDelivery

Write · Access `worker` · Scope `tenant` · Retry `no_receipt`

Supply approved `destinations` for the worker, or explicit `subscription_ids` for a direct claim. Service notice routes always require the exact `destinations` entry and approved worker actor. With neither selector, no delivery is selected. Returns one `delivery` with a lease, or `idle`.

Each successful claim returns the saved delivery's `version` and `updated_at` for that attempt. Reclaiming an expired lease advances the delivery version. Use `subscription_version` to check the approved destination and the current `lease` to [complete the attempt](#completedelivery).

The lease expires at `next_attempt_at` in Unix seconds. Start only when the remaining seconds exceed the request timeout rounded up to whole seconds. Check `unavailable` and `expired_deliveries`. Do not put the lease in logs.

## CompleteDelivery

Write · Access `worker` · Scope `tenant` · Retry `replay`

As the claimant, send `delivery_id`, the current `lease` and `http_status` before expiry. Use zero for a transport failure or a skipped send while the lease is still live. The claim consumes one attempt either way. Status zero on the last active attempt creates a dead letter. Once expired, claim again using the same route and discard late responses. A 2xx response completes delivery. Other outcomes can schedule a retry, cancel delivery or move it to the dead-letter queue. Read the returned `status`.

## ReplayDeadLetterDeliveries

Write · Access `admin` · Scope `tenant` · Retry `replay`

Select an active `subscription_id` after correcting its delivery problem. Include its `expected_version` to reject a stale edit. Eligible dead letters return to pending with their attempts reset. For team paging, you can retry a failed delivery through this command even though the route stays off the hub list. A triggered page must still be current, within its deadline and assigned to an available responder. The worker [rechecks eligibility](../../domains/deliveries_commands.blood) when claiming it. Superseded notices stay out of the queue. Service notices use [RetryServiceNoticeDelivery](assurance.md#retryservicenoticedelivery) instead. Returns `requeued_count`.
