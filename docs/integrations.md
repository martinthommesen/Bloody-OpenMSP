# Manage integrations

Open **Manage**, then **Integrations** as a tenant administrator. A provider owner first selects a tenant. Every list and command stays within that tenant. The three tabs separate worker configuration, event subscriptions and delivery outcomes. Changing tabs drops the current filter and any unsaved edits.

Use at most 2,048 UTF-8 bytes for a complete worker or callback URL. Count `https://`, the exact hostname, any nondefault port and the path. Each path segment may use up to 128 unreserved ASCII characters. The same limit applies to team paging and [service notices](notice-delivery.md). A rejected edit leaves the previous route in place.

Only register event destinations trusted to handle internal company records. In particular, a TMF642 subscriber receives raw alarms and a work subscriber can receive internal incident details. Use [service notices](assurance.md) for affected customers.

For a disposable company, [search and qualify an offline connector](connector-catalog.md) through the command interface. This separate sandbox cannot register a worker, load a package or contact a remote desk.

[Private case email and chat](support.md#try-email-and-chat-offline) are offline simulations only. Neither is an available connector binding or webhook destination.

## Register a connector

For named transitions on enrolled equipment see [permitted supplier changes](managed-changes.md#define-the-permitted-change).

1. Choose **Register connector** and select a type. Available families come from the order providers and approved tools, plus supported inbound feeds and topology observation sources.
2. Select **Control plane**, or **Edge** with a zone such as `west`. The connector's type, name, plane and zone are fixed after creation. Create a separate connector to change them.
3. Enter an exact HTTPS worker URL and a reference to the credential. For tenant `acme`, examples are `openbao://tenants/acme/actions` on the control plane and `edge-secret://tenants/acme/west/actions` in zone `west`. Outbound bindings require both fields. An inbound feed or topology observation source can omit both outbound fields; supplying only one is rejected. An optional inbound signing reference uses the tenant's control-plane store. Credential references are scoped placeholders, not secret values; inline credential material, including compact, nested or array field names, is rejected in configuration and at the top level of connector commands, and never echoed or saved. Raw `config_payload_json` passes the shared embedded JSON structural and Unicode budget before contract checks; benign metadata descriptors such as `metadata.secret_rotation_policy`, `metadata.token_rotation_policy`, `metadata.credential_store_name` and `metadata.secret_ref_uri` are preserved. Recording the reference does not provision a receiver or change authentication on intake routes. Keep secret values outside the workspace. A stored legacy binding that predates this contract can be disabled or have its action scope cleared as a reduction even when its stored configuration is malformed; deletion is always available. For a supported-family legacy row, replacing the full configuration with a valid endpoint and enabling it remediates the row; typed `connection_settings` cannot parse malformed stored configuration. An unsupported `connector_type` is immutable, so endpoint and credential changes cannot remediate that row: disable, clear scope or delete it and recreate it with a supported family.
4. To accept orders, enter one published key per line for a control-plane `catalog.webhook` or `cloud.kubernetes` provider. Each order needs one eligible provider for its key. Blank keys leave the connector out of catalog routing.
5. Save and give the deployment operator the ID, version, URL and reference. A matching [worker profile](worker.md#approve-a-destination) supplies the numeric address, trust policy and actual credential. Registration sends no traffic. The built-in worker requires the [post-quantum transport profile](transport.md) for each remote call.

Opening a connector shows its version, current provider revision, enabled state and settings. Each edit, including pausing or resuming, invalidates prior worker approvals. Review [order ownership](orders.md#connector-changes) before making a change. Edits preserve configuration extensions outside this form. To delete a binding, expand **Delete connector** and type its exact ID. Deleting the connector permanently retires its route.

## Allow specific actions

A compatible connector starts with no tool access. Select the intended tools under **Action permissions**, list exact target URIs one per line and save. Permission applies to any chosen tool on any listed target. Use separate connectors when those sets need different boundaries.

**Allow incident recovery verification** is optional. It authorizes recovery evidence under the existing action and review rules. Select **Clear tool access** to remove all three permissions. Every save requires fresh worker approval. See [tool workers](tool-workers.md) for the provider contract.

## Subscribe to events

Choose **Subscriptions**, then **Register subscription**. Select the event API and optionally a matching event type and text fragment. Enter the callback URL, optional signing reference and [delivery policy](worker.md#event-contract). The form supplies the root path `/` when the URL has no path. Check the callback and policy on the detail page, then approve the event destination in the deployment.

The active list can be filtered by API. **View deliveries** filters by subscription ID. The **Deliveries** tab also shows paging outcomes and lets administrators filter by status. Each row shows the attempt count, the last response when available, and retry or lease timing for open attempts. The workspace omits event bodies and lease credentials.

Once the cause of a failure is resolved, review the dead-letter queue for that subscription. **Replay all dead letters** resets attempts for every current dead letter in it and preserves delivery IDs for receiver deduplication. To stop a subscription, type its ID under **Retire subscription**. New work stops, pending deliveries are cancelled and active leases may finish. The delivery history still links to retired subscriptions. Configure paging routes separately through [team paging](on-call.md#send-a-page-outside-the-workspace).

Edits and destructive actions carry a revision and a retry key. After a stale-version warning, reopen the current record before making a new decision. A retry of the original saved submission cannot repeat its effects.

## Use the commands

The workspace uses the same tenant-scoped commands as other clients. Read the current record before submitting an edit. Keep its `expected_version` and the same `idempotency_key` for a retry of the identical action.

| Command | Input and result |
| --- | --- |
| `RegisterConnectorBinding` | Supply `name`, `connector_type`, `execution_plane` and credentials by reference. `EDGE_MTLS` requires an exact `edge_zone`. Save the returned `binding.id` and `binding.version`. |
| `UpdateConnectorBinding` | Supply `connector_binding_id` and `expected_version`. Set `enabled` to pause or resume. Use `connection_settings` to update the worker URL and catalog keys together. Other saved configuration fields survive. |
| `DeleteConnectorBinding` | Supply `connector_binding_id` and `expected_version`. Recreate a deleted connector under a new ID if needed. |
| `RegisterHubSubscription` | Supply an event API, exact callback, optional filter, signing reference and [delivery policy](worker.md#event-contract). Retain the returned `subscription.id` and `subscription.version`. |
| `ListWebhookDeliveries` | Filter by `subscription_id` and `status`. Valid outcomes are `pending`, `sending`, `delivered`, `dead_letter` and `cancelled`. |
| `ReplayDeadLetterDeliveries` and `UnregisterHubSubscription` | Supply `subscription_id`. Include `expected_version` to reject decisions made on an earlier revision. The workspace always supplies it. |

The strict `connection_settings` object contains `endpoint_url` and a `catalog_keys` array. An empty array removes order routing. Clients that administer additional configuration may instead replace the entire configuration through `config_payload_json`. Supplying both formats fails. For tools, supply `action_scope` with `tools`, `target_uris` and optional `verify_incident_recovery` or send `clear_action_scope` set to true. Combining a grant and a revocation fails.

## Trace and verify

[Workspace routes and forms](../workspace/integrations/) build typed edits and call the ordinary command interface. The [binding contract](../domains/integrations/binding_contract.blood) checks the connector's purpose, credential references and destination before saving. The [integration proofs](verification/provisioning.md#deliver-events-and-manage-subscriptions) cover connector, subscription and delivery behavior, including retries, restarts and access limits.
