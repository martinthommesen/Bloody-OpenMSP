# Workspace routes and command boundaries

Use this inventory to replace one view at a time and compare its behavior with [OpenMSP at `6ce6a3490ba50269d2caabe71659f22bf1528ca5`](https://github.com/martinthommesen/Bloody-OpenMSP/tree/6ce6a3490ba50269d2caabe71659f22bf1528ca5). The matrix records source behavior. Runtime parity still needs independent verification. The existing renderer remains the default.

The [gateway](../gateway/http.blood) registers [31 method and path pairs](../adapters/endpoints.blood). Eleven belong to the workspace. Two of those dispatch **28 screen paths** through [navigation](../workspace/navigation.blood) and [layout](../workspace/layout.blood). All 28 have a GET renderer. Two deny screen POST, one handles a read-only POST and 25 can reach a write. [Component sources](../workspace/components/) span 327 Blood files, including 36 under [styles](../workspace/components/styles/). Follow each linked renderer into its subviews before changing a shared element.

## Browser entry points

| Method and path | Contract to retain |
| --- | --- |
| `GET /` | Prompt for a private access key or offer personas in demo mode. A valid session gets a 303 to the role’s home with its tenant selector. |
| `POST /login` | Accept `key` or a demo `persona` in the corresponding mode. [Sign-in](../workspace/http/start.blood) issues a process-local session and redirects home. Keep [attempt limits](../workspace/login.blood), 401 on refusal, 429 with `Retry-After` on pause, and [device and total capacity errors](../workspace/sessions.blood) of 429 and 503. |
| `POST /logout` | Withdraw the handle, expire the session cookie and redirect to `/` with 303. |
| `POST /preferences` | Persist system, light or dark theme and comfortable or compact density in [the appearance cookie](../workspace/preferences.blood). Recheck destination and tenant, then redirect using only [retained fields](../workspace/navigation/context.blood). |
| `GET /workspace.css` | Only the exact `v=<digest>` query gets one year of public immutable caching. All other workspace responses use `no-store`. |
| `GET /favicon.svg` | Return the workspace mark as SVG. |
| `GET /app/{screen}` | Parse [query fields](../kernel/query.blood), authorize the page and tenant, load organization context and [select the response](../workspace/http/screens.blood). Three screens have special downloads below. |
| `POST /app/{screen}` | Parse the form, check session and CSRF, enforce page and tenant access and run the linked submit handler. Keep its redirects, review pages and inline errors. |
| `POST /files` | Submit an [attachment](../workspace/attachments.blood) as multipart with `action=upload`, work item `id`, `visibility` and `file`. Redirect to the item. |
| `POST /files/delete` | Submit `action=delete`, attachment `id` and `work_item_id` after the permanent deletion disclosure. Redirect to the item. |
| `GET /files/objects/{tenant}/{id}/{expires}/{signature}` | [Object delivery](../adapters/objects.blood) needs the current session and a valid signed link. Preserve the encoded filename, disposition, media type and same-origin resource policy. |

Keep [the HTTP boundary](../workspace/http.blood) responsible for exact Origin checks on every POST, the Secure, HttpOnly, SameSite=Strict `__Host-openmsp` cookie and the session-bound CSRF check on authenticated forms. After the Origin check, a missing session on a protected page returns the sign-in prompt. All three file routes return 401 without a session. Keep `harden` on workspace responses, including failures. The current content security policy allows same-origin forms, stylesheets, images and fonts. It excludes scripts, inline styling and framing.

The other 20 bindings stay with their existing handlers. Health and specifications use `GET /healthz`, `/livez`, `/readyz`, `/openapi/tmf/{document}` and `/tmf-api/schema/v5/{resource}`. Bearer routes include `POST /ingest/v1/cloudevents`, `POST /rpc/{method}`, GET and PUT on `/objects/{tenant}/{id}/{expires}/{signature}`, and GET and POST on both `/scim/v2/{collection}` and `/tmf-api/{service}/v5/{resource}`. Both collections accept GET, PATCH and DELETE at `/{id}`, with PUT also available on SCIM records. Keep those credentials and URLs separate from browser forms.

## Which screen can this person use?

[Workspace roles](../workspace/sessions.blood) and [access classes](../kernel/access.blood) give the first checks. These tables cover the six classes used by workspace commands. The full API also has machine access classes. Workers, edge devices, SCIM and unknown roles cannot start a workspace session.

| Signed-in role | Home under `/app/` | Classes and limits |
| --- | --- | --- |
| `owner` | `organizations` | Any, Staff, Operations, Admin, Audit, Owner. Provider scope `*`. Choose an explicit company for tenant work. |
| `provider_operator` | `organizations` | Any, Staff, Operations. Provider scope `_provider`. The special organizations view lists assigned companies. Recheck the assignment for each company. |
| `admin` | `queue` | Any, Staff, Operations, Admin, Audit within the bound company. |
| `operator` | `queue` | Any, Staff, Operations within the bound company. |
| `client` | `overview` | Any, Staff. Work may include organization-internal and requester-visible material. Provider-only content stays private. |
| `requester` | `overview` | Any. Work must be requester-visible and belong to that requester. Check note and file visibility separately. |
| `auditor` | `audit` | Audit only. Use the bound company slug without directory access. |

Use `can_visit` for both navigation and direct requests. The site staff restriction means owners, admins and both operator roles. Support actors are owners and both operator roles. For billing, exclude both operator roles. [Site rights](../domains/sites/authority.blood), active assignments, independent decisions, time windows and record visibility remain [server decisions](../application/authorization.blood). Even an allowed page can contain unavailable actions.

[Load organization context](../workspace/administration/context.blood) once per request. Organizations uses `GetProvider`. Other screens use `GetTenant` and require an active company, except for auditors. A 403 from rendering may send a support actor to ticket access only when `GetSupportAccess` confirms `requires_ticket` and denies `may_read`. Exclude Organizations and Ticket access from that redirect. Keep denied submissions, failed downloads and missing assignments as failures.

## Screen matrix

Target [Blood Web Tier 0](https://github.com/anomalyco/blood-web/tree/328759dad33720f41270fd8295c7d2e09df8872e/pkg/web) for **every screen**. Render typed views on the server within the existing authenticated request. Native links, forms, disclosure controls and popovers cover the interactions below. Preserve direct file responses. No screen here requires static generation, a client router, an island, a stream or a new listener. Revisit a higher tier only for a measured need with separate review of the script policy and a functioning native path.

Keep [the document and form elements](../workspace/components/elements.blood) and [the shared layout](../workspace/components/layout.blood) around each view. Preserve branding, role-specific page titles, the current rail item, breadcrumbs, scoped search, refresh, profile and mobile menu. Keep visible labels, focus targets, table structure, alerts and status announcements. The current `Choice` renderer emits restricted option elements inside selects. Check selected values, escaping and keyboard behavior in rendered HTML.

The tables follow the rail groups. New and Item keep Queue selected. The provider view has separate navigation. The bold labels in the workflow column give the default titles. Follow the GET and POST links to the source files, then consult the [command matrix](#command-matrix) for the complete operation names.

### Respond

| Screen path | Page access | GET component | POST controller | Title and workflow to preserve |
| --- | --- | --- | --- | --- |
| `/app/overview` | Any | [`overview_page`](../workspace/components/overview.blood) | Denied | **Overview** · Show service health as of the report time. Retain site, focus and search filters, 15-site pages, no matches, and open work when no sites are available. |
| `/app/queue` | Any | [`queue_page`](../workspace/components/queue.blood) | Denied | **Work queue** · Requesters see **My requests**. Retain counts, sorting, filters, search, paging, SLA and distinct empty states. Order reviews require Admin access. |
| `/app/new` | Any | [`new_work`](../workspace/components/work.blood) | [`work_submit`](../workspace/work.blood) | **New work** · Requesters see **New request**. Keep guided drafts separate. Staff may select type and SLA. Restrict [supplier and restore planning](../workspace/suppliers/planning.blood) to site staff. |
| `/app/item` | Any | [`work_detail`](../workspace/components/work.blood) | [`work_submit`](../workspace/work.blood) | **Work item** · Requesters see **Request**. Open by ID or display key. Preserve the audience for each update, 25-entry activity pages, attachments, assignment, transitions, analysis, supplier review, order cancellation and reconciliation. |
| `/app/help` | Any | [`help_start`](../workspace/components/help/views.blood) | [`help_submit`](../workspace/help/protocol.blood) | **Get help** · Read-only POST. Ask, choose, review, revise or draft a ticket with citations. Recheck the catalog digest and retain the draft key. Preserve 400, 404 and 409 recovery. Submit through New or Catalog. |
| `/app/cases` | Any | [`case_workspace`](../workspace/components/cases.blood) | [`case_submit`](../workspace/cases.blood) | **Cases and notices** · Select a site. Keep unread notices and acknowledgments separate from support cases. Clients and requesters can report privately. Recheck support rights, message visibility and both work and case versions on staff resolution. |
| `/app/approvals` | Staff | [`approval_page`](../workspace/components/reviews.blood) | [`decide_form`](../workspace/reviews.blood) | **Approvals** · List pending or all decisions. Keep proposal digest, version, amendments and independent voting. Show the caller’s receipt even when a second reviewer is still needed. |
| `/app/alerts` | Operations | [`alert_page`](../workspace/components/operations.blood) | [`operational_submit`](../workspace/operations.blood) | **Alerts** · Page through active or cleared alarms and open related work. Acknowledge by version. Require `confirm_clear=yes` before clearing the alarm and resolving linked pages. |
| `/app/on-call` | Staff | [`on_call_page`](../workspace/components/operations.blood) | [`operational_submit`](../workspace/operations.blood) | **On call** · Show who is on call. Trigger, acknowledge and resolve pages. Keep admin schedules, overrides, escalation policies, calendars and SLA policies. Adding a draft row must leave the plan unchanged. |

### Site services

| Screen path | Page access | GET component | POST controller | Title and workflow to preserve |
| --- | --- | --- | --- | --- |
| `/app/sites` | Any | [`sites_page`](../workspace/components/sites.blood) | [`site_submit`](../workspace/sites/submit.blood) | **Sites** · Browse site health and access. Admins create, edit, suspend or restore sites. Preserve the invalid time zone draft. Respect expiring delegated grants, company-wide confirmation and revocation. |
| `/app/services` | Any | [`service_workspace`](../workspace/components/services.blood) | [`service_editor_submit`](../workspace/services/editor/controller.blood) | **Services** · Select an active site and delivery. Keep technical resources, topology, map import review, observed links, change forecasts and monitoring evidence restricted. Retain objectives, periods and reliability export. |
| `/app/assets` | Any | [`equipment_page`](../workspace/components/assets.blood) | [`equipment_submit`](../workspace/assets/submit.blood) | **Assets** · Show units, movements and replacement status. Keep site staff purchase review, receipts, transitions and swaps. Preserve admin space changes. A replacement needs independent customer review and subsequent observation. |
| `/app/handover` | Any | [`handover_page`](../workspace/components/handover.blood) | [`handover_submit`](../workspace/handover/submit.blood) | **Handover** · Show readiness and exceptions. Keep preparation, lead approval, evidence history, submission and independent company sign-off distinct. Check review tokens against current evidence. |
| `/app/knowledge` | Any | [`knowledge_page`](../workspace/components/knowledge.blood) | [`knowledge_submit`](../workspace/knowledge.blood) | **Knowledge** · Search, read and warn when a cited version has changed. Staff edit company articles. Only owners can promote a reviewed, sanitized copy or withdraw a shared publication. |

### Purchasing

| Screen path | Page access | GET component | POST controller | Title and workflow to preserve |
| --- | --- | --- | --- | --- |
| `/app/catalog` | Any | [`catalog_page`](../workspace/components/catalog.blood) | [`order_submit`](../workspace/catalog.blood) | **Service catalog** · Resolve the visible offering. Keep `field.*` answers, placeholders, empty strings and `revision` distinct. On 400 revalidate the same specification before redisplay. Success opens the item. |
| `/app/service-orders` | Any | [`commerce_page`](../workspace/components/service_orders.blood) | [`commerce_submit`](../workspace/service_orders/submit.blood) | **Service orders** · Select an active site and check rights per tab. Keep owner publication of plans and offers, independent order decisions, replacement, cancellation, activation, sign-off, entitlement usage and subscription changes. |
| `/app/agreements` | Any | [`agreements_page`](../workspace/components/agreements/controller.blood) | [`agreements_submit`](../workspace/agreements/controller.blood) | **Agreements** · Show **Support coverage** and work deadlines to non-owners. Reserve party and agreement management, drafts, publication, withdrawal, supplier duties and work bindings for the owner. |
| `/app/finance` | Any except operators | [`finance_page`](../workspace/components/finance.blood) | [`finance_submit`](../workspace/finance/submit.blood) | **Billing** · Require site billing access. Preserve previews, bills, line details and corrections with separate customer and provider decisions. Owners handle meter imports, charges, issuance, credit, monthly close and transfers. |

### Operations

| Screen path | Page access | GET component | POST controller | Title and workflow to preserve |
| --- | --- | --- | --- | --- |
| `/app/monitoring` | Staff + site staff | [`monitoring_page`](../workspace/components/monitoring.blood) | [`monitoring_submit`](../workspace/monitoring/editor/submit.blood) | **Monitoring** · Retain site filters, metric history, firing and recovered alerts and acknowledgment. Keep admin monitor and maintenance changes, enrollment preview, shadow comparisons, coverage and report review. |
| `/app/impacts` | Staff + site staff | [`impact_workspace`](../workspace/components/impacts.blood) | [`submit_impact`](../workspace/impacts.blood) | **Service impacts** · Show queue, episode evidence, assessment and investigation ownership. Preserve admin response settings, owner action policy, independent notice route consent, revocation and retry. |
| `/app/sharing` | Admin | [`sharing_page`](../workspace/components/sharing.blood) | [`sharing_submit`](../workspace/sharing/submit.blood) | **Shared supply** · Keep received and sent offers distinct. Owners offer a signal and coordinate shared outages. A separate receiving admin decides. Both parties have scoped revocation paths. |
| `/app/inventory` | Staff + site staff | [`inventory_page`](../workspace/components/inventory.blood) | [`inventory_submit`](../workspace/inventory/submit.blood) | **Inventory checks** · Retain sources, expected installation preview, observation history and open or resolved reviews. Admins manage sources. Closing a discrepancy requires the latest matching sequence and review version. |
| `/app/automation` | Staff | [`automation_page`](../workspace/components/reviews.blood) | [`operational_submit`](../workspace/operations.blood) | **Automation** · Inspect executions, supplier proposals and trace snapshots on refresh. Stop a running execution or use the admin reconciliation and recovery paths. `StreamAgentTrace` supplies frames to this page. |
| `/app/support-access` | Operations + support actor | [`support_access_page`](../workspace/components/support_access.blood) | [`ticket_submission`](../workspace/support_access.blood) | **Ticket access** · Distinguish standard, ticket required, pending and active access. Preserve signed terms, time limits, justification, confirmation, pending withdrawal and early termination. |

### Manage

| Screen path | Page access | GET component | POST controller | Title and workflow to preserve |
| --- | --- | --- | --- | --- |
| `/app/directory` | Admin | [`directory_page`](../workspace/components/administration/directory.blood) | [`directory_submit`](../workspace/administration/directory.blood) | **Directory** · Keep tenant settings, branding, autonomy policy, departments, reporting, teams and membership. Owners propose operator assignments. Preserve company review and revocation. |
| `/app/integrations` | Admin | [`integrations_page`](../workspace/components/integrations/navigation.blood) | [`integration_submit`](../workspace/integrations/submit.blood) | **Integrations** · Retain connector versions, enablement, scopes and subscriptions. Confirm removal with the exact ID. Recheck the subscription before replay of dead-letter deliveries. |
| `/app/audit` | Audit | [`audit_page`](../workspace/components/evidence/controller.blood) | [`audit_submit`](../workspace/evidence/controller.blood) | **Audit** · Show journal, anchors, inclusion proofs, monthly usage, revisions and signature status. Auditors can read and export. Sealing a bounded range or issuing and revising statements requires Admin access. |

### Provider

| Screen path | Page access | GET component | POST controller | Title and workflow to preserve |
| --- | --- | --- | --- | --- |
| `/app/organizations` | Owner or assigned list | [`organizations_page`](../workspace/components/administration/provider.blood) | [`organization_submit`](../workspace/administration/provider.blood) | **Organizations** · Give provider operators [their assigned list](../workspace/components/administration/assignments/companies.blood). Owners compare operations, inspect structure and groups, manage provider settings, recover duplicate company IDs, confirm suspension by slug and restore access. Distinguish unavailable data from zero. |

## Queue to request and back

Start with a disposable requester and the ordinary sign-in flow. Compare the same links and submitted controls on the candidate and current renderer.

1. From Overview choose **My requests** to open `/app/queue?tenant=…`. Preserve the default `tab=open`, `sort=priority`, trimmed `q`, `kind`, `priority`, `state` and `offset`. `ListWorkItems` supplies 25 rows per page, authorized totals and current SLA state. Keep Open and Closed for requesters. Other roles also see Mine and Unassigned. Clearing filters keeps tab, search and sort. [Order reviews](../workspace/components/orders/queue.blood) use `tab=fulfillment`, a separate search and status filter, 20 rows and links to `#order-log`.
2. Choose **New request** on **My requests**. Keep the tenant in the form. Post `action=create`, `csrf`, `action_key`, required `title` (maximum 250 characters), `description_md` (maximum 20,000), `priority`, `kind=TROUBLE_TICKET` and `visibility=PUBLIC_REQUESTER`. The browser selects **P3**. Omitting the field would use [the command default of P2](reference/workspace.md#createworkitem). Preserve Cancel, catalog and help links. A guided ticket goes back to Help on cancel.
3. Let `work_submit` commit `CreateWorkItem`. Success returns a 303 to `/app/item?tenant=…&id=…` using the returned display key. Refresh that GET. Check one visible item after an identical retry and no new item after rejection. Preserve the existing renderer for the detail page until that workflow passes separately.
4. When an item opens from a queue row, preserve the seven [queue return fields](../workspace/work/return.blood) with `from_` prefixes. Activity paging has its own offset and resets if the history shrinks. Comments, assignment and edits return to the scoped item. Keep [edit recovery](../workspace/work/edit.blood) for a missing transition or unconfirmed assignee (400) and a stale version (409), showing the draft alongside current data.

## Form, download and failure contracts

- **Decode once.** Use [the existing form parser](../workspace/http/forms.blood). The URL-encoded default is UTF-8, 128 fields and 256 KiB. Preserve screen-specific field counts, the 1 MiB limits for Inventory and Assets and the 512 KiB Services limit. Reject malformed, duplicate and unnamed fields. Keep multipart parsing specific to stock, layout, monitor enrollment, meter imports and the separate file upload route.
- **Preserve the submitted controls.** Keep `tenant`, `csrf`, `action`, `action_key`, record IDs, expected versions, named submit buttons, confirmations, revision digests and checked or absent options as emitted. Retain the controller’s allowed fields per action. [Review seals](../workspace/form_review.blood) bind the person, role, company, session, purpose, key and exact payload. Keep `review` and `proof` in the POST body. [Agreement forms](../workspace/agreements/approval.blood) use `proposal` and `signature` or a withdrawal `approval`. Preserve all twelve review protocols, including publication, order revision, purchase, site space, service map, connection, monitor enrollment, finance, assignment, ticket access and notice routes.
- **Keep effects scoped.** [SessionQueries and SessionActions](../workspace/commands.blood) call the existing command boundary. Rendering may read and prepare signed forms. Only screen submission and file changes receive `FormActions`. Reads reject writes and commits reject reads. The server scopes input to the selected tenant. Shared knowledge withdrawal omits that selector from its directory command.
- **Retry without duplicating.** The submitted `action_key` becomes `idempotency_key`. A matching retry rechecks current authority. A different body with the same key returns 409. Resolve stale data before making a fresh decision. For `store_busy` (503), pause and retry the unchanged request with its original key. Leave [receipt checks](../application/receipts.blood), [transactions](../adapters/database/transactions.blood) and rollback with the backend. A failed command must leave no partial write or new receipt.
- **Retain failure semantics.** Preserve handler-specific drafts and statuses. Otherwise [the failure page](../workspace/components/elements.blood) keeps the error status, announces it and provides a route home. It distinguishes forbidden, missing, conflict and rate-limit cases and hides internal 5xx details except the explicit session capacity guidance. Keep router-level 404 and 405 handling outside the renderer.

| Download | Inputs and response |
| --- | --- |
| [Work item files](../workspace/components/attachments.blood) | Use `upload_visibilities` and `deletable_attachment_ids` from the listing. Show pending or expired upload states. Only verified files get [signed links](../domains/attachments/grants.blood). Refresh the page to renew the [five-minute links](../domains/attachments.blood). |
| [Audit usage](../workspace/evidence/usage.blood) | `tab=usage`, `month` and `download=month` without `id`, or `download=revision` with `id`. Return statement CSV. |
| [Service reliability](../workspace/reliability/export.blood) | `tab=reliability`, `site`, `id`, `period` and `download=csv`. Keep optional day range and reject `goal`. Return the fixed CSV fields without free text. |
| [Billing](../workspace/finance/approval.blood) | `site`, `id` and case-sensitive `download=CSV` or `download=JSON`. Owner delivery uses `download=delivery` and `version`. Use the returned filename, content type and body. |

## Command matrix

The screen handlers and browser file routes reference **332 distinct operations** from the [438 registered commands](../kernel/operation.blood). The [route registry](../kernel/routes.blood) classifies 182 as `read_only`, 45 as `replay` and 105 as `require_key`. The 150 operations with `replay` or `require_key` can write. [The command reference](reference.md) gives field and result contracts. The access label beside each group is the command minimum. Apply the screen and record restrictions above as well.

This inventory includes conditional reads, POST reviews and downloads. Call only the operations the current workflow needs. The first row covers common organization and denial checks. File actions have a separate row. The count excludes demo setup, bearer-only PUT and the local `ProviderEdit.DeleteGroup` action, which dispatches `DeleteCompanyGroup`. Shared handlers are split by the selected screen. A repeated operation counts once overall.

These 12 operations use directory scope. The other 320 use tenant scope.

`CreateCompanyGroup`, `CreateTenant`, `DeleteCompanyGroup`, `GetProvider`, `GetTenant`, `ListAuthorizedTenants`, `ListCompanyGroups`, `ListProviderStructure`, `UpdateCompanyGroup`, `UpdateProvider`, `UpdateTenant`, `WithdrawSharedKnowledgeEntry`.

| Screen or shared path | Retry policy | Operations by access class |
| --- | --- | --- |
| Common checks | `read_only` | **Any** `GetProvider`, `GetTenant` · **Operations** `GetSupportAccess` |
| Files | `read_only` | **Any** `ReadAttachment` |
| Files | `replay` | **Any** `DeleteAttachment`, `UploadAttachment` |
| `overview` | `read_only` | **Any** `GetCompanyOverview`, `ListWorkItems` |
| `queue` | `read_only` | **Any** `ListWorkItems` · **Admin** `ListOrderReviews` |
| `new` | `read_only` | **Staff** `GetMonitor`, `ListAgentActions`, `ListSlaPolicies` |
| `new` | `replay` | **Any** `CreateWorkItem` |
| `item` | `read_only` | **Any** `GetServiceCase`, `GetSiteOrder`, `GetWorkItem`, `ListAttachments`, `ListTimelineEntries`, `ResolveEffectiveCatalog` · **Staff** `ListSupplierOptions`, `ListTeams`, `PreviewIncidentAnalysis`, `PreviewSupplierChange` · **Admin** `GetOrderJournal` |
| `item` | `replay` | **Any** `AppendTimelineEntry`, `CancelServiceOrder` · **Staff** `TransitionWorkItem`, `UpdateWorkItem` · **Admin** `ReconcileOrderStep` |
| `item` | `require_key` | **Any** `CancelSiteOrder` · **Staff** `RequestSupplierChange` |
| `help` | `read_only` | **Any** `ListSites`, `ResolveEffectiveCatalog`, `RouteConversationalIntent` |
| `cases` | `read_only` | **Any** `GetServiceCase`, `GetServiceDelivery`, `GetSite`, `ListServiceCases`, `ListServiceDeliveries`, `ListServiceNotices`, `ListSites`, `ListSupportDuties` |
| `cases` | `require_key` | **Any** `AcknowledgeServiceNotice`, `PostServiceCaseMessage`, `RequestServiceSupport` · **Staff** `ResolveReportedCase` |
| `approvals` | `read_only` | **Staff** `GetApprovalRequest`, `ListApprovalRequests` |
| `approvals` | `replay` | **Staff** `DecideApprovalRequest` |
| `alerts` | `read_only` | **Operations** `ListAlarms` |
| `alerts` | `replay` | **Operations** `AcknowledgeAlarm`, `ClearAlarm` |
| `on-call` | `read_only` | **Any** `ListWorkItems` · **Staff** `ListBusinessCalendars`, `ListEscalationPolicies`, `ListIncidentPages`, `ListOnCallOverrides`, `ListOnCallSchedules`, `ListSlaPolicies`, `ListTeams`, `ResolveCurrentOnCall` · **Operations** `ListAlarms` |
| `on-call` | `replay` | **Staff** `AcknowledgeIncidentPage`, `TriggerIncidentPage` · **Admin** `CreateOnCallOverride`, `DeleteBusinessCalendar`, `DeleteEscalationPolicy`, `DeleteOnCallOverride`, `DeleteOnCallSchedule`, `DeleteSlaPolicy`, `UpsertBusinessCalendar`, `UpsertEscalationPolicy`, `UpsertOnCallSchedule`, `UpsertSlaPolicy` |
| `sites` | `read_only` | **Any** `GetSite`, `GetSiteHealth`, `ListSiteAccess`, `ListSites` · **Admin** `ListCompanyStructure` |
| `sites` | `require_key` | **Any** `GrantSiteAccess`, `RevokeSiteAccess` · **Admin** `RegisterSite`, `UpdateSite` |
| `services` | `read_only` | **Any** `GetServiceDelivery`, `GetServiceReliability`, `GetSite`, `ListServiceDeliveries`, `ListServiceObjectives`, `ListSites` · **Staff** `ForecastServiceImpact`, `GetServiceInputs`, `GetServiceMapImport`, `GetServiceResource`, `GetServiceTopology`, `ListServiceMapImports`, `ListServiceResources`, `ListServiceResponses`, `PreviewServiceChange`, `PreviewServiceMapImport` · **Operations** `CompareServiceExercise`, `GetLinkSnapshot`, `GetLinkSource`, `GetObservedTopology`, `GetServiceMonitoringEvidence`, `ListLinkHistory`, `ListLinkSources` · **Admin** `PreviewLinkSource` |
| `services` | `require_key` | **Staff** `ImportServiceMap`, `RegisterServiceDelivery`, `RegisterServiceResource`, `UpdateServiceDelivery`, `UpdateServiceResource` · **Operations** `AcceptObservedLink`, `WithdrawExpectedLink` · **Admin** `EndServiceObjective`, `RegisterLinkSource`, `StartServiceObjective`, `UpdateLinkSource` |
| `assets` | `read_only` | **Any** `GetAsset`, `GetSite`, `ListAssetReplacements`, `ListAssets`, `ListSites` · **Staff** `GetAssetPurchase`, `ListAssetHistory`, `ListAssetPurchases`, `PreviewAssetDelivery`, `PreviewAssetPurchase`, `PreviewAssetReplacement` · **Operations** `GetSiteSpace`, `ListSiteSpaces` |
| `assets` | `require_key` | **Any** `CancelAssetReplacement`, `DecideAssetReplacement` · **Staff** `ImportAssetPurchase`, `PlanAssetReplacement`, `ReceiveAssetPurchase`, `SwapAssets`, `TransitionAsset` · **Admin** `RegisterSiteSpace`, `UpdateSiteSpace` |
| `handover` | `read_only` | **Any** `GetSite`, `GetSiteReadiness`, `ListInventoryExceptions`, `ListKnowledgeEntries`, `ListSites` · **Staff** `CheckSiteReadiness`, `GetInventoryReview`, `GetSiteOnboarding`, `ListMonitors`, `ListOnboardingHistory`, `ListReadinessHistory`, `ListServiceResources`, `ListTeams` |
| `handover` | `require_key` | **Any** `DecideInventoryException`, `DecideSiteReadiness`, `RevokeInventoryException`, `WithdrawSiteReadiness` · **Staff** `DecideSiteOnboarding`, `PrepareSiteOnboarding`, `RequestInventoryException`, `SubmitSiteReadiness` |
| `knowledge` | `read_only` | **Any** `GetKnowledgeEntry`, `ListKnowledgeEntries`, `SearchKnowledgeEntries` |
| `knowledge` | `replay` | **Staff** `UpsertKnowledgeEntry` · **Owner** `PromoteKnowledgeEntry` |
| `knowledge` | `require_key` | **Owner** `WithdrawSharedKnowledgeEntry` |
| `catalog` | `read_only` | **Any** `ResolveEffectiveCatalog` |
| `catalog` | `replay` | **Any** `CreateWorkItem` |
| `service-orders` | `read_only` | **Any** `GetServiceActivation`, `GetSite`, `GetSiteOrder`, `GetSiteReadiness`, `GetSubscription`, `GetSubscriptionChange`, `GetSubscriptionEntitlements`, `ListEntitlementUsage`, `ListServiceActivations`, `ListServiceDeliveries`, `ListSiteOfferings`, `ListSiteOrders`, `ListSites`, `ListSubscriptionChanges`, `ListSubscriptionPlans`, `ListSubscriptions`, `PreviewSiteOrderReplacement`, `PreviewSubscriptionChange` · **Staff** `ListServiceActivationHistory` · **Owner** `PreviewSiteOffering`, `PreviewSubscriptionPlan` |
| `service-orders` | `require_key` | **Any** `CancelSiteOrder`, `DecideServiceActivation`, `DecideSiteOrder`, `PlaceSiteOrder`, `ReplaceSiteOrder`, `RequestSubscriptionChange`, `WithdrawServiceActivation`, `WithdrawSubscriptionChange` · **Staff** `ProposeServiceActivation` · **Owner** `ChangeSubscription`, `ConfigureSiteOffering`, `ConfigureSubscriptionPlan`, `DecideSubscriptionChange`, `RecordEntitlementUsage`, `RevokeSubscriptionChange` |
| `agreements` | `read_only` | **Any** `GetSite`, `GetSupportCoverage`, `GetWorkDeadlines`, `GetWorkItem`, `ListAssets`, `ListServiceDeliveries`, `ListSites`, `ListSupportDuties` · **Staff** `ListBusinessCalendars`, `ListServiceResources` · **Owner** `GetAgreement`, `GetWorkAgreement`, `ListAgreementDeadlines`, `ListAgreementParties`, `ListAgreements`, `ListBindingDuties`, `PreviewAgreement`, `ResolveAgreement` |
| `agreements` | `require_key` | **Owner** `AddSupplierDuties`, `BindWorkAgreement`, `PublishAgreement`, `RegisterAgreementParty`, `TransitionSupplierDuty`, `WithdrawAgreement` |
| `finance` | `read_only` | **Any** `ExportSiteBill`, `GetSiteBill`, `GetSiteBillCredit`, `GetSiteBillLine`, `GetSiteBillingStatus`, `GetSubscription`, `ListBillingAdjustments`, `ListSiteBills`, `ListSites`, `ListSubscriptionCharges`, `ListSubscriptions`, `PreviewSiteBill`, `ReconcileSiteBill` · **Owner** `DownloadSiteBillDelivery`, `GetCompanyClose`, `GetMeterImport`, `GetSiteBillDelivery`, `ListCompanyBilling`, `ListMeterImports`, `ListSiteCreditTargets`, `PreviewCompanyClose`, `PreviewMeterImport`, `PreviewSubscriptionCharge`, `ReconcileCompanyBills` |
| `finance` | `require_key` | **Any** `DecideBillingAdjustment`, `ProposeBillingAdjustment` · **Owner** `ConfirmSiteBillDelivery`, `ImportMeterUsage`, `IssueCompanyBills`, `IssueSiteBill`, `PrepareSiteBillDelivery`, `RecordSiteBillCredit`, `RecordSubscriptionCharge` |
| `monitoring` | `read_only` | **Any** `GetSite`, `GetWorkItem`, `ListSites` · **Staff** `GetMonitor`, `GetPerformanceHistory`, `ListMaintenanceWindows`, `ListMonitorAlerts`, `ListMonitors` · **Operations** `GetShadowComparison`, `GetShadowCoverage`, `ListShadowComparisons` · **Admin** `GetMonitorEnrollment`, `PreviewMaintenanceWindow`, `PreviewMonitorEnrollment` |
| `monitoring` | `replay` | **Admin** `CancelMaintenanceWindow`, `UpsertMaintenanceWindow` |
| `monitoring` | `require_key` | **Staff** `AcknowledgeMonitorAlert` · **Operations** `ReviewShadowReport`, `SealShadowComparison` · **Admin** `CancelShadowComparison`, `EnrollMonitors`, `RegisterMonitor`, `StartShadowComparison`, `UpdateMonitor` |
| `impacts` | `read_only` | **Any** `GetServiceDelivery`, `GetSite`, `GetSiteReadiness` · **Staff** `GetImpactInvestigation`, `GetServiceAction`, `GetServiceImpact`, `ListImpactQueue`, `ListServiceResponses` · **Admin** `GetServiceNoticeRoute`, `ListServiceNoticeRoutes`, `PreviewServiceResponse` · **Owner** `GetServiceActionPolicy`, `PreviewServiceActionPolicy` |
| `impacts` | `require_key` | **Staff** `AssessServiceImpacts`, `ClaimImpactInvestigation`, `ConcludeImpactInvestigation`, `ReviewServiceImpact` · **Admin** `ConfigureServiceResponse`, `DecideServiceNoticeRoute`, `RetryServiceNoticeDelivery`, `RevokeServiceNoticeRoute` · **Owner** `ProposeServiceNoticeRoute`, `SetServiceActionPolicy` |
| `sharing` | `read_only` | **Any** `GetSite`, `ListAuthorizedTenants`, `ListSites` · **Staff** `GetServiceResource`, `ListServiceResources` · **Admin** `ListSharedOffers` · **Owner** `GetSharedExposure`, `GetSharedOutage`, `ListSharedExports`, `ListSharedOutageUpdates`, `ListSharedOutages` |
| `sharing` | `require_key` | **Admin** `DecideSharedOffer`, `RevokeSharedOffer` · **Owner** `ClaimSharedOutage`, `OfferSharedResource`, `UpdateSharedOutage` |
| `inventory` | `read_only` | **Any** `GetAsset`, `GetSite`, `ListAssets`, `ListSites` · **Staff** `GetInventoryReconciliation`, `GetInventoryReview`, `GetInventorySnapshot`, `GetInventorySource`, `ListInventoryHistory`, `ListInventoryReviews`, `ListInventorySources`, `PreviewExpectedInventory` |
| `inventory` | `require_key` | **Staff** `DecideInventoryReview`, `SetExpectedInventory` · **Admin** `RegisterInventorySource`, `UpdateInventorySource` |
| `automation` | `read_only` | **Staff** `GetAgentExecution`, `ListAgentActions`, `ListAgentExecutions`, `StreamAgentTrace` |
| `automation` | `replay` | **Staff** `CancelAgentExecution` · **Admin** `ReconcileAgentAction` |
| `automation` | `require_key` | **Admin** `ConfirmIncidentRecovery` |
| `support-access` | `read_only` | **Operations** `GetSupportAccess` |
| `support-access` | `require_key` | **Operations** `RequestJitElevation`, `RevokeJitElevation` |
| `directory` | `read_only` | **Staff** `ListDepartments`, `ListTeams` · **Admin** `GetOperatorAssignment`, `ListCompanyStructure`, `ListOperatorAssignments` |
| `directory` | `replay` | **Admin** `DeleteDepartment`, `DeleteTeam`, `SetTeamMember`, `UpdateTenant`, `UpsertDepartment`, `UpsertTeam` |
| `directory` | `require_key` | **Admin** `AssignTeamDepartment`, `DecideOperatorAssignment`, `RevokeOperatorAssignment` · **Owner** `ProposeOperatorAssignment` |
| `integrations` | `read_only` | **Admin** `GetConnectorBinding`, `GetHubSubscription`, `ListConnectorBindings`, `ListHubSubscriptions`, `ListWebhookDeliveries` |
| `integrations` | `replay` | **Admin** `DeleteConnectorBinding`, `RegisterConnectorBinding`, `RegisterHubSubscription`, `ReplayDeadLetterDeliveries`, `UnregisterHubSubscription`, `UpdateConnectorBinding` |
| `audit` | `read_only` | **Audit** `ExportTenantUsageStatements`, `GetMerkleProof`, `ListAuditEntries`, `ListMerkleAnchors`, `ListTenantUsageStatements`, `VerifyUsageStatementSignature` |
| `audit` | `replay` | **Admin** `GenerateTenantUsageStatement`, `SealMerkleAnchor` |
| `organizations` | `read_only` | **Any** `GetCompanyOverview`, `GetTenant`, `ListAuthorizedTenants` · **Owner** `GetCompanyOperations`, `ListCompanyGroups`, `ListProviderStructure` |
| `organizations` | `replay` | **Admin** `UpdateTenant` · **Owner** `CreateTenant`, `UpdateProvider` |
| `organizations` | `require_key` | **Owner** `CreateCompanyGroup`, `DeleteCompanyGroup`, `UpdateCompanyGroup` |

The matrix above remains pinned to `6ce6a3490ba50269d2caabe71659f22bf1528ca5` (332 distinct operations from 438 registered commands). Commands added later are documented in the [command reference](reference.md); for example, [`PreviewProblemLink`](reference/workspace.md#previewproblemlink) is not part of this matrix or its counts.

## Review order

1. Prove the requester Queue and direct New path through the existing shell and backend. Stop for review before expanding the candidate.
2. Cover the rest of the request lifecycle, including Overview, role-specific Queue and New variants, Item, files, Help, Catalog and Knowledge. Compare direct links, validation, stale edits, retry and return navigation.
3. Establish site selection, delegated access and private case visibility before porting technical resources, assets, inventory, monitoring, handover and impact evidence. Keep provider-only details out of customer views.
4. Verify independent approvals, ticket access, alerts, on-call response, sharing and automation before enabling their dependent changes. Prove plan and offer revision checks before moving orders, agreements and billing.
5. Check cross-company navigation, assignments, Directory, Integrations, Audit and all downloads with disjoint roles. Review shared sign-in, preferences, errors and layout across the whole matrix. Retain the current path until accessibility, performance, install and recovery acceptance also pass.

Refresh this inventory from the accepted base before each slice. Follow the [integration checklist](blood-web.md#reconcile-changes-after-merge) for setup, provider, portal, asset, inventory and UX work. After a merge, record its exact revision, changed paths, role and command effects, and new regression cases against the affected rows before approving parity.
