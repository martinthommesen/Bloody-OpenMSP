# Command reference

Find a command by outcome below. Use the exact heading as the argument to `openmsp call` or `openmsp request`, or as the final segment of `POST /rpc/` on an [authenticated connection](transport.md). See [the runtime guide](runtime.md) for setup, [the command guide](commands.md) for retries and [the glossary](../GLOSSARY.md) for record names.

## Choose a task

| Task | Start here |
| --- | --- |
| Record an incident, find a queue, post a note or attach a file | [Work, updates and files](reference/workspace.md) |
| Acknowledge alerts, page a responder or broadcast an update | [Alarms and incident response](reference/incidents.md) |
| Publish terms, check support or follow work deadlines | [Agreements and coverage](reference/agreements.md) |
| Set business calendars, SLA targets, shifts or escalations | [Service hours and on-call response](reference/coverage.md) |
| Publish a service, place an order or settle a provider outcome | [Catalog and fulfillment](reference/fulfillment.md) |
| Configure a tenant, organize staff or grant temporary access | [Organizations, teams and access](reference/organization.md) |
| Receive purchases, transfer equipment or document disposal | [Purchases and physical assets](reference/assets.md) |
| Publish a site offer, request a purchase or approve the terms | [Site offers and customer orders](reference/site-orders.md) |
| Assign purchased items to a delivery and obtain customer sign-off | [Service activation](reference/service-activation.md) |
| Choose an accepted service, inspect decisions or compare revisions | [Service decisions](reference/decision-core.md) |
| Agree a schedule, challenge a measure or resolve missing evidence | [Period review](reference/decision-period.md) |
| Authorize a change, compare bills or rehearse an exit | [Service changes and continuity](reference/decision-transfer.md) |
| Forecast a renewal, verify the result or replay signed terms | [Supplier commitments](reference/decision-renewals.md) |
| Track completion, independent checks, rework and a single fee | [Service outcomes](reference/decision-outcome.md) |
| Authorize a packet, record settlement or correct an earlier amount | [Decision finance](reference/decision-finance.md) |
| Price a service, track entitlements, amend subscriptions or issue bills | [Subscriptions and site billing](reference/subscriptions.md) |
| Close a company month, compare statements and record transfer receipts | [Billing controls and external receipts](reference/finance.md) |
| Provision and deprovision users or groups | [Directory provisioning](reference/directory.md) |
| Inspect an execution, review a proposal or confirm recovery | [Agent execution, approval and dispatch](reference/automation.md) |
| Limit a company's offline questions or ask for cited passages | [Local model policy](reference/model-policy.md) |
| Bind a destination, subscribe to events or retry delivery | [Connectors and event delivery](reference/delivery.md) |
| Map a delivery, reconstruct an incident, explain a failure or check recovery evidence | [Service inventory and impact](reference/service-map.md) |
| Resolve identifiers or explain which services a change affects | [Service context and impact](reference/context.md) |
| Refresh a view, inspect a journal or verify monthly usage | [Discovery, synchronization and evidence](reference/evidence.md) |
| Find, cite, review or share a runbook or suggest a service | [Knowledge and intent](reference/knowledge.md) |
| Collect measurements, inspect equipment health or acknowledge alerts | [Monitoring and performance](reference/performance.md) |
| Compare installed equipment with enrolled reports | [Inventory observations and reconciliation](reference/inventory.md) |
| Compare independent monitoring streams and review their evidence | [Parallel monitoring](reference/shadow.md) |
| Check support coverage and sign off a site | [Site readiness](reference/readiness.md) |
| Accept, inspect and revoke bounded risks | [Inventory exceptions](reference/exceptions.md) |
| Approve and verify a planned asset substitution | [Observed replacements](reference/replacements.md) |
| Connect an external service signal and follow a shared outage | [Shared infrastructure](reference/sharing.md) |
| Investigate an interruption and verify recovery | [Service impacts](reference/impacts.md) |
| Compare physical reports with expected connections | [Observed connections](reference/observed-links.md) |
| Measure service availability and evidence gaps | [Service reliability](reference/reliability.md) |
| Authorize service response and follow customer cases | [Service cases and notices](reference/assurance.md) |

## Read an entry

Each entry gives the operation's effect, required access, primary partition, retry policy and main request and response fields. A write can change several records. A read can return a new projection as time passes. Use `openmsp methods --json` to discover the [same route metadata](commands.md) from your executable.

| Access | Roles with this capability |
| --- | --- |
| `owner` | `owner` |
| `admin` | `owner`, `admin` |
| `operations` | `owner`, `admin`, `operator`, `provider_operator` |
| `staff` | `owner`, `admin`, `operator`, `provider_operator`, `client` |
| `any` | `owner`, `admin`, `operator`, `provider_operator`, `client`, `requester` |
| `audit` | `owner`, `admin`, `auditor` |
| `ingest` | `owner`, `admin`, `operator`, `worker` |
| `worker` | `owner`, `worker` |
| `edge` | `owner`, `edge` |
| `scim` | `owner`, `admin`, `scim` |

[Access](../kernel/access.blood) is the first check. A handler can restrict visibility, require an independent actor, or check the current state of the selected records. A requester can see their own requester-visible work. A client can see requester-visible and organization-internal work. Provider-only content stays restricted.

A [provider operator](administration.md#assign-a-provider-operator) needs a current assignment for each company. Directory access is limited to `GetProvider`, `ListAuthorizedTenants` without a group filter and `GetTenant` for an assigned company. Ingestion requires a different role.

## Common fields

- **Scope** — A `tenant` call uses one active organization. Supply `tenant_id` as the owner or a provider operator. A bound principal defaults to its own tenant. A `directory` call addresses the provider partition. The operation can still require a tenant selector. A supplied selector must be an exact lowercase tenant slug; null, empty, malformed or conflicting selectors return an error instead of falling back to the principal tenant. The reserved `_provider` value is accepted only as the primary `tenant_id` of a directory call by an owner or provider operator; tenant calls, alias selectors and `tenant_ids` reject it. Do not combine selectors that name different tenants.
- **Revision** — Copy the saved record's `version` into `expected_version` when an edit requires it. A supplied numeric revision or expectation control must be an unsigned JSON integer; a quoted, fractional, negative, null or overflowing value returns 400. This includes numeric `expected_revision` on `GenerateTenantUsageStatement` and `expected_sequence` on `DecideInventoryReview`; string revision controls such as `DeleteEntityAlias.expected_revision` keep their exact string form. A well-formed stale revision returns 409. Reread the result after a conflict and review the change before resubmitting. Some operations require additional revisions, such as the current team and schedule.
- **Retry** — For `replay` and `omit_secret`, a fresh `idempotency_key` is optional. For `require_key` it is mandatory. A `503 commit_unknown` requires stopping writers and inspecting the result. Use the original key and body to recover a saved response. Inspect current state for unkeyed and `no_receipt` commands. See [receipt behavior](commands.md#retry-a-command).
- **Pagination** — Operations using [standard pagination](../kernel/state.blood) take a `page` object containing only `page_size`, `page_token` and `offset`. Send `page_size` as an unsigned integer. Omit it or send zero for 100 rows. The maximum is 500 unless the command sets a lower limit. Copy `page.next_page_token` into `page.page_token` as a string and keep filters unchanged. A nonempty token takes precedence over an unsigned `offset`, which defaults to zero. An invalid page, unknown member, size, token or selected offset returns 400. These offsets can shift when rows change. For a consistent local projection follow [synchronization](sync.md).
- **[Timestamp inputs](reference/timestamps.md)** — When a command accepts Unix seconds, supply a positive integer. Omit an optional field to use its default. Check the command for stricter date formats.
- **Consistency** — Set `consistency.min_jetstream_seq` to the minimum committed position you need, an unsigned 64-bit JSON integer including zero. To require the same epoch, copy `consistency.store_epoch_id` from a prior reply into `consistency.expected_store_epoch_id` exactly. Both fields are optional and are the only accepted members of `consistency`. A non-object `consistency`, an unknown member, an invalid minimum such as a quoted number or a non-string epoch returns 400. A position below the minimum or any different epoch string returns 409. Malformed supplied controls and consistency members are validated before consistency comparisons and receipt lookup, so a malformed control returns 400 even with a stale consistency guard.

Protocol adapters normalize their own member spellings before the shared command boundary. Core commands accept only the snake_case control names above; aliases such as `tenantId`, `pageSize` or `maxBatchEntries` return 400. A TMF query `tenantId` must be exact; surrounding whitespace returns 400. TMF creation body `tenantId` and CloudEvents `data.tenantId` are typed and trimmed before comparison with another identity.

An epoch belongs to one scope. Use a provider response for directory commands and a company response for that company's commands. The provider directory's first journal entry supplies the epoch seed. Reopening the store and subsequent edits keep it stable. A replacement with a different first entry invalidates the old guard before receipt lookup. Empty directories and copies with the same first entry and key can share an epoch. The first write changes the empty directory's epoch; [inspect its result](verification/directory-epoch.md) before making a subsequent change.

## Example

As a local owner with the [sample organization](../README.md#try-a-private-local-database), read the first incident and its visible comments.

```sh
./openmsp call GetWorkItem '{"tenant_id":"acme","id_or_display_key":"INC-1"}'
./openmsp call ListTimelineEntries '{"tenant_id":"acme","work_item_id":"INC-1","page":{"page_size":10}}'
```

The first result contains `work_item`. A new incident without comments can have an empty `entries` array. Its creation still appears in the audit journal.
