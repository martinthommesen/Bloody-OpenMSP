# Run the operations worker

The worker advances clocks, processes approved [order steps](orders.md) and [agent actions](tool-workers.md), delivers subscription events and collects [enrolled measurements](monitoring.md#schedule-collection), [inventory](inventory-worker.md) and [connections](observed-links.md#poll-a-known-source). Give it a tenant, a distinct worker actor and the same private database path and key as the service. Local file access grants administrative power. Keep that account on the database host. Each transaction still uses the tenant-scoped worker role.

## Try a single cycle

Start with a fresh `acme` tenant. Stop after `CreateTenant` in the [setup guide](../README.md#try-a-private-local-database). In the same shell, run only `ApplyBlueprint` and `CreateWorkItem` from the [local order example](orders.md#run-an-order-without-an-external-account), once each. Leave `ClaimOrderStep` to the worker. Save the following as a private file called `worker.json`.

```json
{"tenant_id":"acme","actor":"dispatcher"}
```

```sh
./openmsp worker worker.json --once
./openmsp worker worker.json --once
./openmsp call GetWorkItem '{"tenant_id":"acme","id_or_display_key":"ORD-1"}'
```

The first cycle reports one `order_changes`. The second reports zero. The order is complete. Without peers the worker makes no network requests. Remove `--once` to repeat. Stop the process and restart to reload configuration or keys.

The defaults enable `timers`, `orders` and `actions`. Set individual flags to false to dedicate a worker. Each cycle ticks once, then polls eligible order steps, event deliveries, agent actions, due monitors, inventory and connection sources, up to `max_per_cycle` of each (1–128, default 8). The worker waits `interval_ms` after each cycle (100–60000, default 5000). Give time-sensitive work its own timers-only worker if provider latency matters. A tick advances page schedules and updates SLA milestones. For each signed [measurement period](reference/decision-period.md) still awaiting a customer response at its deadline, the first tick creates a private escalation. Check `decision_escalations` on `Tick`, `timer_changes` on the worker and the assigned reviewer on the service decision. An escalation cannot approve a finding or release money. An idle tick leaves form revisions unchanged. Item detail, the queue and usage statements include active time through the instant of the read. The next tick can still claim any unrecorded milestone.

Use [direct RESTCONF collection](restconf.md) for enrolled IETF or OpenConfig resources. Other sources follow the feed envelope in their collection guide.

## Wait for other writers

Set `store_wait_ms` in a local worker profile to control how long each command can wait for a busy database. The default is 5000 ms. Use 0 to try once or choose up to 10000 ms. The timeout covers opening a transaction, independently for the claim and the report. It never repeats a device request or a database commit. HTTP and interactive commands keep their one-second budget.

Allow time for the report as well as the request when sizing leases. Waiting consumes real lease time. An expired lease still goes through its usual refusal or review checks. If you see `store_busy` repeatedly, check writer latency, space out collection and reserve CPU time for the worker. Inspect the lease before retrying. A refused claim made no request, while a refused report may follow an actual external effect.

## Poll several monitors at once

Start with the [single-source profile](monitoring.md#schedule-collection). Add the approved peers, set `monitor_concurrency` to 4 and `max_per_cycle` to 10. If ten monitors are due, the worker reserves up to four in the first round, four in the next and two in the last. Idle slots stay unused. A refusal still consumes a claim. The limit applies separately to each queue.

For continuous monitoring, run `./openmsp worker worker.json` without `--once`. A cycle stops at its limit or when no eligible monitor is due. It never waits for a later deadline inside the cycle. Each monitor keeps its own [polling schedule](monitoring.md#choose-the-polling-schedule). Set `interval_ms` short enough to check again before your freshness and comparison deadlines. Include time spent waiting for responses and recording them.

Reserve 1–16 monitors per round. The default of 1 uses individual claims. A larger value enables [poll sweeps](monitoring.md#settle-a-poll-sweep). It leaves inventory and connection reads, tool calls, event delivery and order dispatch serial. Actual overlap also depends on Blood's task pool and host capacity. For several interfaces on the same device, [share one RESTCONF reading](restconf.md#share-one-device-reading) within the round.

The [worker](../worker/feeds/parallel.blood) resolves credentials locally, closes the transaction before starting any requests and waits for the group before reporting. Each task receives just its own peer, request and source binding. Check that the slowest reply and the write fit within the 45-second leases. A worker refuses to start a request whose configured timeout reaches the deadline. A delayed report may still miss it. Reduce concurrency or separate slow sources if failures rise.

Run `blood test tests/worker/concurrent.blood tests/worker/feed_network.blood tests/state/concurrent_feeds.blood tests/state/monitoring/staggered.blood --engine native`. The first scenario requires two simultaneous reads to pass. The second serves three synthetic feeds over the authenticated channel. The state models check limits across cycles and [two groups with different due times](../tests/state/monitoring/staggered.blood), including a restart.

## Approve a destination

A tenant administrator registers a subscription or connector. A deployment operator separately pins its routing, credential source and trust policy in the worker profile. Registration alone permits no outbound traffic. Replace the example ID and version with the actual record. See the [transport guide](transport.md) for secret mounts, certificate issuance and the required post-quantum profile.

```json
{
  "tenant_id": "acme",
  "actor": "dispatch-a",
  "max_per_cycle": 4,
  "peers": [{
    "kind": "event",
    "id": "replace-with-subscription-id",
    "version": 1,
    "path": "/events",
    "secret_ref_uri": "openbao://tenants/acme/notifications",
    "credential_env": "OPENMSP_WORKER_KEY_NOTIFICATIONS",
    "client": {
      "address": "127.0.0.1:3443",
      "identity": {
        "trust_root": "/run/private/root.der",
        "certificate": "/run/private/worker.der",
        "private_key": "/run/private/worker.key.der",
        "peer_name": "notify.example.test"
      },
      "timeout_ms": 10000
    }
  }]
}
```

This entry matches a `RegisterHubSubscription` record with `callback_url` equal to `https://notify.example.test:3443/events` and `hmac_secret_ref_uri` equal to the profile reference. A [TMF hub registration](protocols.md#subscribe-to-events) saves no signing reference. For that registration, remove both `secret_ref_uri` and `credential_env` from the example. Keep mutual TLS. Use [GetHubSubscription](reference/delivery.md#gethubsubscription) to check the exact callback, subscription ID and version before starting the worker.

For event, order and tool peers, the complete HTTPS URL must fit in 2,048 UTF-8 bytes. Count the scheme, hostname, optional port and path. Omit port 443. Paths must be absolute and contain only unreserved segments. Queries, fragments, redirects, wildcard peers and DNS lookups are unsupported. The numeric address, port, DNS identity, trust root, path and timeout (100–30000 ms) all come from the deployment. Use at most 128 entries. Profiles are strict JSON, read from regular files up to 64 KiB.

For a provider, use `kind` equal to `order`, the enabled control-plane binding's ID and version, its exact `secret_ref_uri` and a URL matching the binding's `config_payload_json.endpoint_url`. The claim verifies these fields in the storage transaction. The sender checks the returned task again before opening a connection. A database change cannot redirect this worker. An existing reservation can finish after disabling a destination. Stop the worker and revoke the peer for an immediate shutdown.

Supply credentials through a trusted launcher. The OpenBao URI identifies a secret in the tenant's namespace. An external operator maps it to an environment variable beginning with `OPENMSP_WORKER_KEY_`. The worker never resolves that URI over the network. Do not place values in the profile. Use separate random credentials per device and purpose, independent of the database key. Share a credential across interface peers only for the same device and read permission.

## Provider contract

- Require mutual TLS and an opaque bearer (24–1024 characters). Accept JSON via POST for add, PATCH for modify and DELETE for removal. Every request includes the stable operation ID in the body and `X-OpenMSP-Idempotency-Key`. Record that ID durably before applying a change. Only the order payload leaves the host. Leases stay local.
- Return a [typed receipt](../domains/orders/journal.blood) of at most 16 KiB with the exact operation ID. A 2xx response must carry `applied` or `partial` with a nonempty reference. An explicit 4xx `rejected` confirms no change. Example success body follows.

```json
{"operation_id":"replace-with-operation-id","outcome":"applied","reference":"request-487"}
```

The worker checks the order payload against its dispatch digest before sending. A definitive reply that crosses the reservation deadline goes through [delayed evidence review](orders.md#preserve-a-delayed-reply) with the original worker identity and both current revisions. If a competing claim freezes the step between the progress read and the evidence write, the worker checks the original dispatch again. It retries the evidence write once with fresh revisions only while the operation is still unresolved. A prior report, a reviewer’s decision or a second conflict stops the retry. Inspect the journal before taking further action. No provider write is retried.

Missing, ambiguous or inconsistent responses freeze fulfillment for [independent reconciliation](orders.md#cancel-and-reconcile). An expired worker reservation has the same effect. Network calls happen outside database transactions. The provider must enforce its own idempotency and keep evidence for recovery.

## Event contract

Register an event callback through `RegisterHubSubscription` with `tmf_api_code` and `callback_url`. The matching TMF hub accepts `callback`. Both paths validate the [destination](#approve-a-destination) before saving the trimmed address. Hostless addresses, URL credentials, explicit port 443, numeric hosts, HTTP and unsafe paths return 400. Registration does not contact the receiver.

If the receiver accepts events at `/`, register `https://notify.example.test/`. The command and the TMF hub also accept `https://notify.example.test` and save it without the slash. That address cannot match the worker’s configured destination. The [workspace form](integrations.md#subscribe-to-events) adds the root path for you.

Use `query_filter` on the command or `query` on the TMF hub. Omit the filter or send an empty string for every event on the chosen API. Otherwise supply a URL-encoded query string with at most one `eventType` and one `contains`. Both tests must match when combined. `eventType` matches the exact wire name, including case. An unknown name receives no events. `contains` compares the serialized event case-insensitively. For instance, `eventType=io.openmsp.v1.work_item.upserted&contains=Print%20%26%20Scan` matches a ticket event containing “Print & Scan”. Objects, arrays, numbers, booleans, null, duplicate names and strings containing only separators return 400. Use the field name for the selected interface. A failed registration creates no subscription or queued delivery.

Before upgrading, review [TMF621 subscriptions](protocols.md#subscribe-to-events) and receiver capacity. An existing `eventType=TroubleTicketCreateEvent` filter starts matching new tickets. An unfiltered receiver gets two deliveries for each new ticket. The two share a journal sequence and timestamp but have different event IDs. Deduplicate attempts by delivery ID. No earlier ticket is backfilled.

The receiver must check `eventType` before parsing `event`. The [ticket notices](verification/ticket-status-events.md) omit the title. A text filter matches just the local update if the search term appears only in the title. To receive just those updates, select `eventType=io.openmsp.v1.work_item.upserted`.

Use a [trusted company destination](integrations.md#subscribe-to-events) for ticket events. A company hub can receive internal incidents. Work linked to a site order or service case stays off that hub. Use [service notices](assurance.md) to reach affected customers.

Use an event destination for [team pages](on-call.md#send-a-page-outside-the-workspace) as well as service integrations.

The final event must fit in 4 MiB (4,194,304 UTF-8 bytes). This includes the envelope, multibyte characters and JSON escapes. Headers are separate. Only matching destinations require an event. When a required body is larger, the original command returns 400 and rolls back the entire change, including any staged pages, deliveries and retry receipt. Shorten the source record and submit the corrected command with the same key. Replaying that successful request leaves one delivery per matching subscription for each changed event.

The worker POSTs the exact queued JSON, with `X-OpenMSP-Tenant-Id`, `X-OpenMSP-Subscription-Id`, `X-OpenMSP-Idempotency-Key` (the delivery ID) and `X-OpenMSP-Delivery-Timestamp` (Unix seconds). With HMAC enabled, the credential is 32 random bytes encoded as 64 lowercase hex digits. Verify `X-OpenMSP-Signature-256` as `sha256=` plus the lowercase hex HMAC-SHA-256 of timestamp, a single dot and the exact body bytes, using the decoded key. Check timestamp freshness and deduplicate by delivery ID. Omit both credential fields for mutual TLS alone.

Only 2xx acknowledges delivery. Other responses and timeouts retry on an active route. Unregistering a hub immediately cancels unsent work. An in-flight attempt can report success until its original lease expires. A failed reply on the retired route is cancelled. A timer tick or claim closes expired leases even after a worker stops advertising that destination. Registration accepts an optional `delivery_policy`.

| Field | Default | Allowed |
| --- | ---: | --- |
| `max_attempts` | 5 | 1–25 |
| `lease_seconds` | 60 | 31–300, with 31 rounded up to 32 |
| `retry_base_seconds` | 5 | 1 through the limit |
| `retry_limit_seconds` | 3600 | 1–86400 |

Claims record whole seconds. A fresh 32-second lease leaves room to cross one second boundary and still use the maximum 30,000 ms timeout. Immediately before dispatch, including after signing, the worker requires strictly more time than the timeout rounded up to whole seconds. After that check, the [endpoint deadline](transport.md) includes loading TLS credentials and encoding the HTTP request.

Each claim consumes an attempt, even if the worker never starts the request. When a live lease is too short to send, the worker records status zero without contacting the receiver. On an active route this schedules a retry, or sends the delivery to the dead-letter queue immediately on the final attempt. If the lease has expired, the worker discards late replies and continues processing other routes. The next eligible claim checks authority again, marks an exhausted delivery as a dead letter or issues a new lease for the same delivery ID. Check receiver records before replaying an expired attempt that might have reached it.

The delay is the base multiplied by the square of the attempt number, capped at the limit. Use `ListWebhookDeliveries` to inspect attempts and status. After correcting a failed subscription's environment, an administrator can run `ReplayDeadLetterDeliveries` with `subscription_id`. Replay preserves delivery IDs. With `ClaimDelivery`, a manually integrated worker selects event destinations explicitly. For [service notices](notice-delivery.md), pass pinned `destinations` and use the approved worker account. Other events also accept `subscription_ids`. Only the same actor can use the returned lease with `CompleteDelivery` before expiry.

## Read cycle counters

- `links_collected` counts new neighbour snapshots. `link_duplicates` counts exact repeats. `unavailable_link_sources` counts stale or ineligible bindings. `link_poll_failures` counts failed claims or reads. A reported connection cannot change a dependency.
- `inventory_collected` counts newly retained equipment snapshots. `inventory_duplicates` counts exact repeats that leave freshness unchanged. `unavailable_inventory_sources` covers outdated pins, disabled or direct sources and mismatched accounts. `inventory_poll_failures` includes a refused connection, rejected evidence or loss of a lease. [Check the source](inventory-worker.md#interpret-a-collection) for an actionable status.
- `collected` counts new monitoring snapshots. `repeat_samples` counts duplicate observations. `unavailable_monitors` counts mismatched or paused monitor registrations. `poll_failures` includes failed reads, rejected evidence and a lease that became unusable before completion. No failed GET can establish recovery.
- `local_lookups` counts actions completed entirely inside the database transaction. `tool_calls` counts calls attempted on pinned [tool peers](tool-workers.md). `tool_failures` counts definitive failures, including a dispatch window too short to send. `unavailable_tools` reports the highest [claim](reference/automation.md#claimagentaction) count of mismatched pins and blocked local lookups in any poll this cycle. Check the pins and look for a ready discovery whose graph is too deep to save. Correct the observation before retrying. Uncertain results contribute to `reviewed_later`. A tool stopped at renewal increments `cancelled` without a send. If the gateway reports `REVIEW`, the same cycle also counts one `reviewed_later`. These counters describe the current cycle. See [edge polling](edge.md#after-an-interruption) for restart behavior.
- `submitted` counts requests handed to the provider channel. `order_changes` counts progress including local publication. `reviewed_later` calls for independent evidence. `blocked` points to a guard or binding that prevents progress.
- `timer_changes` counts [timer actions](reference/workspace.md#tick), including page actions, work revisions, new service period escalations and each impact opened, changed or recovered. `impact_changes` gives the impact portion of that total. `timer_journal_changes` counts every journal entry from that pass. One changed impact can produce several entries.
- `impact_investigations` counts new investigations during the tick. `impact_reviews_pending` counts active findings awaiting operator review at the end of that assessment. An idle tick can still report pending reviews. With timers disabled these counters stay at zero. Later feed collection runs separately.
- `delivered`, `deferred`, `cancelled` and `dead_letters` count notifications by outcome. `deferred` includes retries after a missed send window and attempts whose lease expired before completion. `cancelled` includes pending notices suppressed before dispatch, retirements observed on a tick or claim, and cancellations received during completion. See [service deadlines](deadlines.md) for the escalation rules.
- `missing_credentials`, `unavailable_orders` and `unavailable_subscriptions` indicate skipped destinations. Correct the environment, endpoint, record status, reference or version. Healthy peers keep running.
- With `--once`, a skipped destination, failed poll, failed tool, blocked local discovery, blocked order or any `reviewed_later` entry gives exit code 2. This includes tool and order reviews. Command and configuration errors give exit code 1. Exit 0 means this cycle reported none of those conditions. An idle cycle can exit 0 while an earlier action still needs review. Check [ListAgentActions](reference/automation.md#listagentactions) with `status` set to `REVIEW` for outstanding actions. Check `deferred` separately for event retries.
- [Opening each worker transaction](architecture.md#from-caller-to-commit) has a separate wait budget. Configure it in [the local worker profile](#wait-for-other-writers). A persistent worker logs `store_busy` and tries the next cycle. With `--once`, that fault returns 1. Before repeating external work, check the last recorded delivery, claim or receipt. Other fatal errors require a restart.

## Trace a worker cycle

Start at [run_cycle](../worker/runner.blood). The [profile](../worker/profile.blood) selects the [peers](../worker/peers/bindings.blood). The [route checks](../domains/destinations.blood) decide which configured destinations are eligible.

- **Collect a reading.** The [polling round](../worker/feeds/round.blood) chooses the next queue. A [feed request](../worker/feeds/read.blood) binds the reservation to the configured peer. Follow [parallel reads](../worker/feeds/parallel.blood) for a monitor sweep.
- **Call a tool.** The [dispatcher](../worker/actions.blood) owns the lease. The [MCP client](../worker/mcp/client.blood) checks the binding and sends the prepared call.
- **Send an order or event.** The [sender](../worker/delivery.blood) interprets the provider response. The [delivery rules](../domains/deliveries.blood) decide when an event can be retried.

The [channel](../worker/peers/channel.blood) sends requests. Only the coordinator uses [local commands](../worker/local/commands.blood) to claim work or record a result. The [network test](../tests/worker/network.blood) runs a disposable receiver over the mutually authenticated channel.
