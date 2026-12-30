# Connectors and event delivery

[Command reference](../reference.md) · [Access and retries](../commands.md)

Use a binding to identify a service integration and a subscription to select events to deliver. Registration alone grants no network access. Approve peers in the [worker profile](../worker.md#approve-a-destination) and use the [required transport](../transport.md). Keep credentials out of JSON configuration and URLs. See [Manage integrations](../integrations.md) for the workspace flow.

## RegisterConnectorBinding

Write · Access `admin` · Scope `tenant` · Retry `replay`

Supply `name`, `connector_type` and `execution_plane`. Choose `CONTROL_PLANE` or `EDGE_MTLS` with a matching `edge_zone`. Optional fields include `secret_ref_uri`, `inbound_hmac_ref`, `config_payload_json` and `action_scope`. For a worker URL (at most [2,048 bytes](../integrations.md)) and catalog keys, use `connection_settings` instead of the full configuration. New bindings default to enabled. Save `binding.id` and `binding.version`.

## GetConnectorBinding

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Supply `connector_binding_id` to retrieve `binding`, including its current version and settings. Secret references identify deployment-managed credentials.

## ListConnectorBindings

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Read a page of `bindings` for the tenant. Check the execution plane, enabled state and version before selecting a binding.

## UpdateConnectorBinding

Write · Access `admin` · Scope `tenant` · Retry `replay`

Pass `connector_binding_id` and `expected_version`. The command can change `enabled`, secret references, configuration and action scope. Use `connection_settings` to edit `endpoint_url` and `catalog_keys` together while preserving other settings. To remove permissions, send `clear_action_scope` set to true. Returns the revised `binding`. Check pending work and update deployment approvals when a pinned revision changes.

## DeleteConnectorBinding

Write · Access `admin` · Scope `tenant` · Retry `replay`

Pass `connector_binding_id` and `expected_version` to remove the record. Existing jobs that require this binding lose their dispatch destination. This operation cannot undo an effect at a provider.

## RegisterHubSubscription

Write · Access `admin` · Scope `tenant` · Retry `replay`

Pass `tmf_api_code` and an HTTPS `callback_url` of at most [2,048 bytes](../integrations.md) with an exact lowercase host and a plain path. Omit port 443, user information, query and fragment. Include the final `/` when the receiver accepts events at the root path. The worker must match the saved address [exactly](../worker.md#event-contract).

Optional `query_filter` is a string, such as `eventType=io.openmsp.v1.work_item.upserted&contains=VPN`. An unfiltered TMF621 subscription receives both the local update and a notice when a ticket opens. [Select the ticket event](../protocols.md#subscribe-to-events) to limit deliveries. Add `hmac_secret_ref_uri` for signing. The default `delivery_policy` allows five attempts with a 60-second lease and a retry delay starting at five seconds. A request for 31 seconds records an effective 32-second lease. A required webhook over 4,194,304 serialized UTF-8 bytes rejects the originating command. [Review size and timing](../worker.md#event-contract) before retrying. Returns `subscription`.

## GetHubSubscription

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Pass `subscription_id` for the saved `subscription`, including its active flag. This command also returns retired subscriptions. The [TMF621 hub GET](../protocols.md#subscribe-to-events) shows only active trouble ticket subscriptions and omits the signing reference and delivery policy. Team paging and service notice routes stay with the team and service that own them. Both return 404 here.

## ListHubSubscriptions

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Read a page of active `subscriptions`, optionally filtered by `tmf_api_code`. The list excludes team paging and service notice routes.

## UnregisterHubSubscription

Write · Access `admin` · Scope `tenant` · Retry `replay`

Pass `subscription_id` and the reviewed `expected_version` to deactivate this destination and retire undeliverable work. Already delivered messages remain at their recipients.

## ListWebhookDeliveries

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Returns a page of `deliveries` with attempts, status, last HTTP code and scheduling information. Filter by `subscription_id`, `status` or both. Use the exact subscription ID and one of `pending`, `sending`, `delivered`, `dead_letter` or `cancelled`. Omit unused filters. Empty, padded or non-string values and unknown statuses return 400.

The list excludes the event body, lease and service notice deliveries. Use [GetServiceNoticeRoute](assurance.md#getservicenoticeroute) for those.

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

Select an active `subscription_id` after correcting its delivery problem. Include its `expected_version` to reject a stale edit. Eligible dead letters return to pending with their attempts reset. For team paging, you can retry a failed delivery through this command even though the route stays off the hub list. A triggered page must still be current, within its deadline and assigned to an available responder. The worker [rechecks eligibility](../../domains/deliveries.blood) when claiming it. Superseded notices stay out of the queue. Service notices use [RetryServiceNoticeDelivery](assurance.md#retryservicenoticedelivery) instead. Returns `requeued_count`.
