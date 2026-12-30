# Manage integrations

Open **Manage → Integrations** as a tenant administrator. A provider owner first selects a tenant. Every list and command stays within that tenant. The three tabs separate worker configuration, event subscriptions and delivery outcomes. Changing tabs drops the current filter and any unsaved edits.

Use at most 2,048 UTF-8 bytes for a complete worker or callback URL. Count `https://`, the exact hostname, any nondefault port and the path. Each path segment may use up to 128 unreserved ASCII characters. The same limit applies to team paging and [service notices](notice-delivery.md). A rejected edit leaves the previous route in place.

Only register event destinations trusted to handle internal company records. In particular, a TMF642 subscriber receives raw alarms and a work subscriber can receive internal incident details. Use [service notices](assurance.md) for affected customers.

## Register a connector

For named transitions on enrolled equipment see [permitted supplier changes](managed-changes.md#define-the-permitted-change).

1. Choose **Register connector** and select a type. Available families come from the order providers and approved tools, plus supported inbound feeds.
2. Select **Control plane**, or **Edge** with a zone such as `west`. The connector's type, name, plane and zone are fixed after creation. Create a separate connector to change them.
3. Enter an exact HTTPS worker URL and a reference to the credential. For tenant `acme`, examples are `openbao://tenants/acme/actions` on the control plane and `edge-secret://tenants/acme/west/actions` in zone `west`. An inbound feed can omit both outbound fields. An optional inbound signing reference uses the tenant's control-plane store. Recording the reference does not provision a receiver or change authentication on intake routes. Keep secret values outside the workspace.
4. To accept orders, enter one published key per line for a control-plane `catalog.webhook` or `cloud.kubernetes` provider. Each order needs one eligible provider for its key. Blank keys leave the connector out of catalog routing.
5. Save and give the deployment operator the ID, version, URL and reference. A matching [worker profile](worker.md#approve-a-destination) supplies the numeric address, trust policy and actual credential. Registration sends no traffic. The built-in worker requires the [post-quantum transport profile](transport.md) for each remote call.

Opening a connector shows its version, current provider revision, enabled state and settings. Each edit, including pausing or resuming, invalidates prior worker approvals. Review [order ownership](orders.md#connector-changes) before making a change. Edits preserve configuration extensions outside this form. To delete a binding, expand **Delete connector** and type its exact ID. Deleting the connector permanently retires its route.

## Allow specific actions

A compatible connector starts with no tool access. Select the intended tools under **Action permissions**, list exact target URIs one per line and save. Permission applies to any chosen tool on any listed target. Use separate connectors when those sets need different boundaries.

**Allow incident recovery verification** is optional. It authorizes recovery evidence under the existing action and review rules. Select **Clear tool access** to remove all three permissions. Every save requires fresh worker approval. See [tool workers](tool-workers.md) for the provider contract.

## Subscribe to events

Choose **Subscriptions → Register subscription**. Select the event API and optionally a matching event type and text fragment. Enter the callback URL, optional signing reference and [delivery policy](worker.md#event-contract). The form supplies the root path `/` when the URL has no path. Check the callback and policy on the detail page, then approve the event destination in the deployment.

For trouble tickets, choose `TroubleTicketCreateEvent` for openings or `TroubleTicketStatusChangeEvent` for public status changes. Leaving the event type blank can deliver both a ticket notice and a local update for one action. [Compare the choices](protocols.md#subscribe-to-events) with the receiver operator.

The active list can be filtered by API. **View deliveries** filters by subscription ID. The **Deliveries** tab also shows paging outcomes and lets administrators filter by status. Each row shows the attempt count, the last response when available, and retry or lease timing for open attempts. The workspace omits event bodies and lease credentials.

Once the cause of a failure is resolved, review the dead-letter queue for that subscription. **Replay all dead letters** resets attempts for every current dead letter in it and preserves delivery IDs for receiver deduplication. To stop a subscription, type its ID under **Retire subscription**. New work stops, pending deliveries are cancelled and active leases may finish. The delivery history still links to retired subscriptions. Configure paging routes separately through [team paging](on-call.md#send-a-page-outside-the-workspace).

Edits and destructive actions carry a revision and a retry key. After a stale-version warning, reopen the current record before making a new decision. A retry of the original saved submission cannot repeat its effects.

### Resolve a missing callback path

**Missing callback path** means the subscription can queue events, but the built-in worker cannot match the saved URL. The [TMF hub](protocols.md#subscribe-to-events) and `RegisterHubSubscription` preserve the trimmed address. For example, `https://notify.example.test:3443` and `https://notify.example.test:3443/` are distinct. A worker configured for `/` and the first subscription's ID skips it. The [cycle counters](worker.md#read-cycle-counters) include it in `unavailable_subscriptions` only if its credentials pass the worker's checks. An unconfigured subscription can have pending work even when that count is zero.

1. Open **View deliveries** on the original subscription. Check pending work, dead letters and in-flight attempts with the receiver operator. Replaying a dead letter keeps it on the same subscription.
2. Confirm the intended path with the receiver. Choose **register a replacement** and enter the full URL, including `/` for a root receiver. Check the event filter, signing reference and delivery policy. If using the API, use a fresh key. Changing the callback under the original key returns 409.
3. Ask the deployment operator to [approve the new ID and version](worker.md#approve-a-destination) with the exact path, port and signing reference. Check a new matching event at the receiver. Both active subscriptions can queue the same event during the change.
4. Reconcile the original queue before deciding whether to retire it. Existing deliveries do not move to the replacement. Retirement cancels pending deliveries and prevents further retries. In-flight attempts may still finish.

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

- [Workspace routes and forms](../workspace/integrations/) build typed edits and call the ordinary command interface.
- [Connection rules](../domains/integrations/) validate endpoint, reference, catalog and event choices. [Connector revisions](../domains/connectors.blood), [subscription commands](../domains/hub.blood), [event selection](../domains/deliveries/outbox.blood) and [delivery leases](../domains/deliveries.blood) own the state changes.
- [HTTP scenarios](../tests/integrations/) and [finite models](../tests/state/integrations/) exercise account boundaries, edits, restart and retry. See [proof limits](verification.md).
