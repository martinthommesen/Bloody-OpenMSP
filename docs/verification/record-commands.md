# Check the record transaction boundary

The [PostgreSQL comparison](../adr/0006-record-storage.md) has a narrow entry point. Run the offline controls from the checkout root with the [pinned toolchain](../toolchain.md).

```sh
blood test tests/postgres/directory_pair.blood tests/state/record_directory_pair.blood --engine native
blood test tests/postgres/records.blood tests/postgres/zones.blood tests/state/record_commands.blood tests/state/record_points.blood --engine native
blood test tests/postgres/descriptors.blood tests/state/record_descriptors.blood --engine native
blood test tests/postgres/settings_detail.blood tests/state/record_mixed_hubs.blood --engine native
blood test tests/inventory/polling.blood tests/postgres/inventory_source.blood tests/state/record_inventory_source.blood --engine native
blood test tests/inventory/retention.blood tests/postgres/retained_inventory.blood tests/state/record_retained_inventory.blood --engine native
blood test tests/postgres/link_detail.blood tests/state/record_link_detail.blood --engine native
blood test tests/postgres/work_detail.blood tests/postgres/review_details.blood tests/state/record_reviews.blood --engine native
blood test tests/postgres/action_detail.blood tests/postgres/action_links.blood tests/state/record_actions.blood tests/state/worker_view.blood --engine native
blood test tests/postgres/order_progress.blood tests/state/record_order_progress.blood tests/orders/delayed tests/state/orders/delayed.blood --engine native
blood test tests/postgres/knowledge_detail.blood tests/state/record_knowledge_detail.blood --engine native
blood test tests/postgres/site_detail.blood tests/state/record_site_detail.blood --engine native
blood test tests/postgres/bill_detail.blood tests/state/record_bill_detail.blood --engine native
blood test tests/postgres/command_rollback.blood tests/state/record_command_rollback.blood --engine native
```

| Commands | What to verify |
| --- | --- |
| [`Schema`](../reference/evidence.md#schema), [`GetScimServiceProviderConfig`](../reference/directory.md#getscimserviceproviderconfig), [`GetGroup`](../reference/directory.md#getgroup) | Check [discovery and group projection](record-descriptors.md) under current company access. The SCIM comparisons require an owner or company administrator. |
| `ListAlarms`, `GetAlarm` | Read an [ordered page](alarm-index.md) or a single row. |
| `ListConnectorBindings`, `ListPartyRoles` | Check administrative access to [company lists](record-company-lists.md) before paging. |
| `ListSlaPolicies`, `ListBusinessCalendars` | Return policies and calendars in insertion order for staff. |
| `ListAgreementParties` | Require an owner and an explicit company. Validate fields before paging. |
| `ListTenantBlueprintOverrides` | Check operations access. Include disabled overrides. |
| [`GetSlaPolicy`](../reference/coverage.md#getslapolicy) | Check staff access and return the requested policy. |
| [`GetConnectorBinding`](../reference/delivery.md#getconnectorbinding), [`GetHubSubscription`](../reference/delivery.md#gethubsubscription) | Check administrative access and return the binding or hub in this company. The [transfer limits](record-deliveries.md) still apply. |
| [`ListHubSubscriptions`](../reference/delivery.md#listhubsubscriptions) | Require an administrator and read the [ordered selection](record-members.md) of up to 128 active TMF621 and TMF642 hubs, including those with no jobs. Filter by `tmf_api_code` before applying `page`. |
| [`GetMonitorEnrollment`](../reference/performance.md#getmonitorenrollment), [`GetOperatorAssignment`](../reference/organization.md#getoperatorassignment) | Check administrative access and the exact ID. Derive the assignment state and eligibility for a review token at read time. |
| `GetWorkItem`, `GetAsset`, `GetNode` | Check [ticket visibility](record-work-detail.md), [site grants](record-asset-detail.md) and [current topology](record-node-detail.md) on selected records. |
| `ListAssets` | Supply `site_id` and an optional `page`. Check the [inventory order and visible count](record-asset-page.md) for staff and site viewers. Other asset filters and company-wide listings remain outside the comparison. |
| [`GetInventorySource`](../reference/inventory.md#getinventorysource) | Check the [source summary](#check-an-inventory-source) against the current site, collection schedule and expected installation. |
| [`GetInventorySnapshot`](../reference/inventory.md#getinventorysnapshot), [`ListInventoryHistory`](../reference/inventory.md#listinventoryhistory) | Check [retained observations](#read-retained-observations) by source and sequence. |
| [`GetLinkSource`](../reference/observed-links.md#getlinksource), [`ListLinkHistory`](../reference/observed-links.md#listlinkhistory), [`GetLinkSnapshot`](../reference/observed-links.md#getlinksnapshot) | Compare [one connection observer and its reports](record-link-detail.md) for an owner or company administrator. Check current site access on each read. |
| [`GetApprovalRequest`](../reference/automation.md#getapprovalrequest), [`GetAgentExecution`](../reference/automation.md#getagentexecution) | Read [a review or execution](#check-linked-reviews) only when its ticket is visible. |
| [`GetAgentAction`](../reference/automation.md#getagentaction) | Check [worker and owner views](#check-action-status) of a private action before and at lease expiry. |
| [`GetOrderDispatchProgress`](../reference/fulfillment.md#getorderdispatchprogress) | Check the [original worker and dispatch details](#check-order-dispatch-progress) before returning the step and order revisions. |
| [`GetKnowledgeEntry`](../reference/knowledge.md#getknowledgeentry) | Resolve a [cited article](record-knowledge-detail.md) and check its source work or the approved provider copy. |
| [`GetSite`](../reference/organization.md#getsite), [`GetSubscription`](../reference/subscriptions.md#getsubscription) | Compare [site rights and saved contract terms](record-site-detail.md) for owners, administrators, clients and requesters. Check each request independently. |
| [`GetSiteBill`](../reference/subscriptions.md#getsitebill), [`ExportSiteBill`](../reference/subscriptions.md#exportsitebill) | Check [the issued bill and both exports](record-bill-detail.md) for owners, administrators, clients and requesters with current billing rights. |
| `ListNodeAssertions` | Return [observations for one subject](record-assertion-history.md), including withdrawals of outgoing relationships. |
| `IngestAssertions`, [`StreamEdgeAssertions`](../reference/automation.md#streamedgeassertions) | Check the [source, aliases and batch](record-assertion-writes.md). Save [both assertion selections](record-fact-counts.md) with the journal, row order and any receipt. |
| `ListTimelineEntries` | Recheck access to the ticket and [page its visible history](record-timeline.md) in reverse posting order. |
| `AppendTimelineEntry` | Verify the [ticket, audience and tokenized note](record-note.md) before committing the entry and its memberships. Replay the original entry only after checking current visibility. |
| `UploadAttachment` | [Store both file records](record-files.md) with their journal entries and any receipt. Recheck the saved ticket on retry. |
| `CreateAttachmentDownloadUrl`, `ReadAttachment` | Check the ticket and audience. Verify the download grant before loading bytes. |
| [`AcknowledgeServiceNotice`](../reference/assurance.md#acknowledgeservicenotice) | Check [current visibility and the original acknowledgement](record-notice.md). Save each new reply under the company lock. |
| `AcknowledgeAlarm` | Lock the checkpoint, save effects together and replay only under current authority. |
| `ClaimDelivery`, `CompleteDelivery` | Lock the checkpoint and verify [worker scope and lease ownership](record-deliveries.md). A claim writes even though it has no saved reply. |

A [published detail](../../application/details.blood) uses the matching list command and a separate typed selector. A selector can load one alarm with `ListAlarms`, one published kind of work with `ListWorkItems`, one [service or resource](record-inventory-detail.md) with `ListNodes` or one [party role](record-published-detail.md#compare-a-party-role) with `ListPartyRoles`. Check current access and the requested work kind or layer. The result is the individual record. Only `ListWorkItems` and `ListNodes` require a selector. A request for `ListPartyRoles` without a selector reads the administrator’s [company page](record-company-lists.md).

The private [`run_record_command` entry point](../../adapters/database/postgres/transactions.blood) uses a serializable transaction for each admitted command, including reads. The separate [read cycle](record-read-cycles.md) explicitly requests a read-only transaction. Use a disposable database for the [alarm comparison](postgres-runner.md#exercise-the-private-database). Run the [ticket file comparison](record-files.md#install-once) separately on its own fresh cluster.

## Handle a failed command

Before connecting, `run_record_command` returns 400 for an unsupported command or a mismatched detail selector. A principal restricted to one company gets 403 when selecting another company. Inside the transaction the adapter resolves the company again. Missing or invalid [transfer completion evidence](record-completion.md) returns 409 before company selection. Commands that pass this check still require current access. A domain refusal keeps its status, code and message only after a confirmed rollback. If rollback fails, expect 503 `store_unavailable`. Never count that response as evidence of an ordinary access denial, version conflict or rejected retry.

Only a successful command can reach commit. After a commit attempt, the client releases the session without sending a rollback. An uncertain commit stays uncertain. Each retry uses a fresh session.

The adapter reports three [database client failures](../../adapters/database/postgres/client/protocol.blood) with status 503.

| Code | What to do |
| --- | --- |
| `store_busy` | The database confirmed a conflict. Retry the same command with the same input and key, if any. The retry requires current authorization. |
| `store_unavailable` | The client could not complete the operation. Investigate the store failure before retrying. |
| `commit_unknown` | The client could not confirm the commit. Reconcile the outcome or replay the exact request with its original key where supported. |

If the commit for [`ClaimDelivery`](record-deliveries.md) is uncertain, discard the provisional lease. Never send a delivery on an unconfirmed claim.

## Check route coverage

The [route model](../../tests/state/record_commands.blood) crosses every operation with four inputs. Omit the tenant, specify West, name East or supply conflicting company fields. From each case try every input again. Require an exhaustive `Proved` result with four states and 16 transitions per operation, currently 1,920 states and 7,680 transitions. At every state try the command alone and with each of the eleven published collections.

Of 480 commands, the table covers 48 without a detail selector, comprising 40 reads and eight writes. The remaining 432 fail that check. Eight of the eleven detail collections can pass with the correct read-only command. Two command names require a selector, bringing the total to 50 distinct names and leaving 430 outside the comparison. The `ListAssets` cases include a site. The native tests also reject a missing site and unsupported filters.

The adapter calls `record_read` both when checking scope and when loading records. The model independently maps each of the 40 read names to one of 20 paths, including the exact company collection, document kind, connection report or site detail where applicable. The read selector must reject the other 440 operations with 400, including the eight commands admitted separately as writes. Matching a path cannot establish that the database loaded the right rows. Use the staged comparisons below to check the replies.

The model uses an administrator for nine administrative reads, `GetSite`, `GetSubscription`, both bill reads and the three connection reads. It uses a worker for `GetAgentAction`, `GetOrderDispatchProgress` and both delivery commands, a requester for `AcknowledgeServiceNotice`, an edge principal for `StreamEdgeAssertions`, an owner for `ListAgreementParties` and an operator otherwise. The owner must select one company and can name West or East. Other principals can use only West. All calls must preserve the input. The TMF669 detail adds an administrator check and requires the operator to be denied. The model excludes login, assignment validity, SQL, domain decisions and recovery. The [native controls](../../tests/postgres/records.blood) also check that an operator cannot use the administrative or worker paths.

For a hub list, require a sealed count even for zero hubs. [Readback](record-members.md) checks the physical totals. A list reads the declared members in order. It does not recount the table or qualify delivery history. `ListWebhookDeliveries` remains closed because the staged queue can omit completed jobs.

## Check which failure takes precedence

- On Linux the offline entry point test uses an invalid port. Unsupported commands and mismatched selectors must still return 400. A forbidden role or company must return 403. An admitted alarm read reaches the connection error before parsing a malformed ID or checking the requested sequence.
- In the [fresh alarm trial](postgres-runner.md#exercise-the-private-database), the [partial transfer](../../tests/postgres/scope_progress.blood) has no valid completion binding. A staged call with the wrong company must return 403. Correct the company and require 409 on the same session. The previously selected scope must remain unchanged.
- The [zone check](../../tests/postgres/zones.blood) removes a calendar’s time zone from a simulated filesystem. The ordinary alarm list must fail, while a published detail using the same list command must still return the bare alarm. The offline test checks v25. The [command controls](postgres-runner.md#check-the-temporary-comparisons) repeat the check inside a staged PostgreSQL transaction.

## Check a single document

The [transaction](../../adapters/database/postgres/transactions.blood) checks authority and consistency before selecting the requested document. The handler still determines what the caller may see. A policy, hub or binding uses the supplied identifier as written. An alarm trims surrounding space. An enrollment or assignment rejects padding and unknown fields. A [SCIM group](record-descriptors.md) has a separate check for field selection before the ID lookup.

Require an exhaustive `Proved` verdict for [RecordPoint](../../tests/state/record_points.blood) with 54 states and 486 transitions. Each of six commands starts with a selected row and an unrelated row. Try an existing, missing, omitted, numeric or padded ID, an extra field, another company, a suspended company and a requester. From each state, try each input again. Compare the reply or complete fault with the full handler. A valid request must select exactly one unchanged row. Rejections must select none. The directory, journal and receipts must remain unchanged.

The model uses synthetic records and a fixed clock. It excludes encryption, database I/O, concurrent changes and provider login. A separate test checks retired hubs and hidden paging and service routes after selection. The transfer still rejects these subscription shapes.

One additional example combines a suspended company, a requested sequence ahead of the store and a numeric alarm ID. Restore access, then remove the sequence requirement. The full and projected reads must return the same faults in order, first 403, then 409 and finally 400. The alarm projection must stay empty and the stored evidence must remain unchanged on each refusal. Correct the ID and require the same alarm from both reads.

## Check the provider directory

The [directory query](../../adapters/database/postgres/directory_pair.blood) reads the provider checkpoint and the selected company's settings in one serializable snapshot. The checkpoint can occupy the full 4 MiB field allowance. Settings up to 16,384 bytes travel with it. Larger settings require a second lookup at the same address and revision. A missing company still passes through the provider assignment check before the command requires settings.

Require an exhaustive `Proved` verdict for [DirectoryPair](../../tests/state/record_directory_pair.blood) with 40 states and 520 edges. Cross five checkpoint cases with eight settings cases. Replace either input, including a corrected retry. Check the authenticated position, inline settings, deferred revision or absence, the first fault and unchanged input rows. This model covers decoding. It excludes SQL execution, the second lookup and authorization.

Run the [private assertion controls](postgres-runner.md#check-the-temporary-comparisons) to exercise those paths. The [comparison](../../tests/postgres/directory_pair.blood) checks the directory against separate lookups at 16,384 and 16,385 bytes and with two 4 MiB fields. These sizes include padding outside the envelopes. It compares staff and provider reads with the local store, including an unassigned actor and the instant an assignment ends. For a missing company, expect 403 for the unassigned provider and 404 for the local operator. The fixture checks a subsequent valid read and rolls back the entire import. It excludes changes to an assignment during a lock wait and makes no latency claim.

## Compare company settings on both stores

Run [the private database trial](postgres-runner.md#exercise-the-private-database) with timing and streaming off. Check the first group of [temporary comparisons](postgres-runner.md#check-the-temporary-comparisons). The [settings comparison](../../tests/postgres/settings_detail.blood) uses the same principals, requests and clock on the local store and on a staged copy. Check the [hub list](record-deliveries.md) once before the first registration and 12 more times after it has both a ticket and an alarm subscription. The first transfer must include a sealed zero for the company that exists only in the directory. On the second transfer, check the order, continuation token, empty results, malformed requests and access failures. With a page size of one, filtering for TMF642 must return the second subscription on the first page.

For the five individual lookups, require 38 matching replies or faults before the shift ends and two at its exact end. The proposal must then show as expired without a review token. The assigned operator must lose access to the SLA policy.

For each transfer, check that the records, memberships and three progress rows stay unchanged. Closing each session rolls back its staged copy. A fresh connection must find an empty target. Recheck the populated source against its original snapshot pin. This tests reads inside the staging transaction. It excludes committed recovery and concurrent writers. The two offline tests check the local replies and the limits on which subscriptions can enter the trial.

## Check an inventory source

Before opening [an earlier report](#read-retained-observations), check the current site and the collection status. The [source reader](../../adapters/database/postgres/inventory_source.blood) requires site staff. Even a client with site access must get 403 before any source lookup. For staff, reject an unexpected field before looking up the trimmed `source_id`. The two history commands below check source existence first.

A successful source detail needs four or five lookups after authorization. Read the source, its site and the latest header if present. Only an active scheduled source needs the poll for its current revision. A disabled source or suspended site pauses scheduled collection. A missing poll or a poll from a previous site revision gives `PENDING`. Check the manifest last and return it when present. An invalid current poll must stop the read before that lookup.

Require a nonempty exhaustive `Proved` verdict for [InventorySource](../../tests/state/record_inventory_source.blood). Cross three readers (administrator, operator and client), five requests (exact, padded, absent source, extra field and numeric ID) and 15 evidence cases. These cover direct submission, paused collection, poll outcomes, a resumed site, missing site data and malformed intervals and polls. Change any one dimension at a time, including repeats. Expect 225 states and 5,175 transitions. Check the ordered lookups. Compare the reply or fault with the complete handler and require unchanged input and stored state. The model uses synthetic records at a fixed time. It excludes database I/O, encryption and concurrent changes.

The first [offline scenario](../../tests/postgres/inventory_source.blood) creates a synthetic installation through the ordinary commands. Check a change to scheduled polling, the instant a lease expires, suspension and resumption. A second scenario corrects a stale consistency request and a malformed ID and checks the end of a provider assignment.

The [ordinary read controls](postgres-runner.md#check-the-temporary-comparisons) add three matching source replies and seven matching faults to the retained observations trial below. Two sources use direct submission. Check the latest header on one and its absence on the other. The [scheduled source](../../tests/postgres/retained_inventory.blood) has a five-second interval, one installed unit and a newly claimed poll. Require the exact manifest, `COLLECTING`, the 45-second lease expiry and the final consistency position. The reply must omit the lease and its hash. These comparisons exclude reconciliation and review decisions.

## Read retained observations

A technician can check which equipment a collector found on an earlier visit. The [record reader](../../adapters/database/postgres/retained_inventory.blood) uses the same [source and sequence checks](../../domains/inventory/observations.blood) as the local store. The staff route admits a client, but inventory requires site staff. Reject the client before reading even the source. For site staff, check that the source exists before checking extra fields or the requested sequence.

- A snapshot needs the source and one numbered slot. Only return the equipment if the saved sequence matches. After 17 captures, sequence 1 must be unavailable even though its slot now contains sequence 17.
- For history, check the source, the latest marker and up to 16 slots in descending order before paging. Return headers without equipment. A missing marker means no history. A missing expected slot fails the read even if it is outside the requested page.

Require a nonempty exhaustive `Proved` verdict for [RetainedInventory](../../tests/state/record_retained_inventory.blood) with 30 states and 450 transitions. For each command, switch among 15 inputs and compare the selected records with the complete handler. Check replies, faults, row counts, unchanged data and directory, including empty, short, wrapped and incomplete histories, the largest sequence, a suspended company and another tenant. Clients must be denied with or without a source ID and the projection must remain empty. The model uses synthetic rows and a fixed clock. It excludes encryption, database I/O and concurrent writes.

Run the [ordinary read controls](postgres-runner.md#check-the-temporary-comparisons) to compare the [17 captures](../../tests/postgres/retained_inventory.blood) with the encrypted store. Capture 16 repeats the equipment from capture 15 and keeps its evidence revision. Require five matching successes and 18 matching faults. Check both retained endpoints, the seven and nine headers on successive pages, an empty source, a client with site access, and a stale consistency position. Both owner images and the three progress rows must remain unchanged. After rollback, check the empty target and the original source checkpoint.

## Check linked reviews

After checking current authority and consistency, load the approval or execution by ID. Follow its stored ticket ID exactly. If the ticket is missing or hidden, return the same 404 as for an absent subject. Stop before loading an action or parsing an optional filter.

- For an approval, calculate the status at the transaction time. Only a pending action proposal needs its action. A broken link or stale proposal leaves the review visible with `preview_blocked`. An unreadable database record fails the transaction.
- For an execution, resolve an optional `work_item_id` by ID first, then by a unique display key. Reject a different visible ticket with 403, an absent or hidden ticket with 404 and an invalid filter with 400.

Require a nonempty exhaustive `Proved` result for [LinkedReview](../../tests/state/record_reviews.blood) with 108 states and 2,376 transitions. Switch between operator and client, select a visible, internal or detached ticket and try each of 18 proposal or filter cases. A different ticket can itself be visible or hidden. Check the requested records against the expected selection and compare complete replies and faults with the full handler. Check the input, directory and stored state for changes. The model includes synthetic broken links. It excludes database I/O, concurrent edits and provider calls.

Run the [ordinary read controls](postgres-runner.md#check-the-temporary-comparisons) for the [paired reads](../../tests/postgres/review_details.blood). Require 12 matching replies and 18 matching faults. Check both sides of the five-minute support lease and one-hour proposal deadlines, both owners and all three progress rows. Verify rollback, an empty target on a fresh connection and an unchanged source checkpoint. These checks cover individual reads. Lists, votes and dispatch remain outside this comparison.

## Check action status

After a lost reply, a worker with the action ID can [check its status](../actions.md#worker-contract). The [staged reader](../../adapters/database/postgres/action_detail.blood) checks the imported snapshot at the transaction time. It cannot report later commits elsewhere. A status read never issues a grant, renews the lease or authorizes another send. The worker process continues to use the local store.

After checking current access and consistency, trim `agent_action_id` and load that action. Check the [recorded role and actor](../../domains/actions/worker_view.blood) before following any link.

- The proposing or assigned worker must match a recorded worker identity in this company. Follow the action’s execution and then the execution’s exact ticket ID. A missing execution gives 404 `execution not found`. An unrelated worker, a different linked ticket or an absent ticket gives 404 `action not found`. At lease expiry the worker sees `REVIEW` without `leased_until`. Keep `expires_at`, the policy outcome and the original connector pin. Exclude the payload, history and lease secret.
- An owner must select the company. Follow the action’s ticket directly, even when the execution is missing. If temporary support access is required, check its separate lease and ticket first. The owner can inspect the stored payload and decision. Exclude `lease_hash`, `delayed_fingerprint`, `proposer_role` and `dispatch_role`.

Require exhaustive `Proved` for [RecordAction](../../tests/state/record_actions.blood) with 60 states and 720 transitions. Cross the proposer, dispatcher, another worker, owner and edge caller with intact links, a missing execution, a conflicting ticket and a missing ticket. Check one second before the deadline, at equality and one second after. Change one dimension at a time, including repeats. Compare the ordered lookup attempts and exact replies or faults with independent expectations and the full handler. Require unchanged requests, directory, journal, receipts and stored documents. The model excludes SQL, encryption, concurrent changes and login. [Additional examples](../../tests/postgres/action_links.blood) cover malformed links, namesakes under other roles, a local result and delayed evidence after cancellation.

The [ordinary read controls](postgres-runner.md#check-the-temporary-comparisons) compare [seven replies and nine faults](../../tests/postgres/action_detail.blood) with v25, including the 60-second worker deadline and five-minute support deadline. Check both owners’ data and all three progress rows for changes.

In that same disposable transaction, insert a copy of the action with fresh action and execution IDs. Keep its ticket and worker identities. The proposer must first get 404 `execution not found`. Insert the matching execution with document version one sealed at revision two. The proposer must now get 409 on the copy and still succeed on the imported action. Before and after the second insert, require 404 `action not found` for the unrelated worker and the full owner response with the two new IDs. Each group of reads must leave the staged data unchanged. After rollback, check the empty target and unchanged source snapshot.

## Check order dispatch progress

Use the [original dispatch fields](../reference/fulfillment.md#getorderdispatchprogress) to check whether a worker can report a delayed provider reply. The [record reader](../../adapters/database/postgres/order_progress.blood) checks the imported snapshot at the transaction time. The worker still uses v25. Claims, provider calls and delayed receipt writes remain outside the record comparison.

After current access and consistency checks, validate the request fields, worker role and exact operation ID. Load the company’s `order_step` by that ID. An absent step, another actor, a mismatched operation or an empty stored payload digest gives 403. Only then load the linked `work_item` by its exact stored ID. These are the only two dispatch lookups. A missing order gives 404. The [order handler](../../domains/orders/delayed.blood) checks the active line, original connector ID and version, payload digest and outcome. A still-active reservation gives 409. At the deadline or in a review awaiting evidence, expect only the two revisions and the consistency position.

Require exhaustive `Proved` for [RecordProgress](../../tests/state/record_order_progress.blood) with 192 states and 4,416 transitions. Cross application and reversal with six stages and 16 probes. The stages cover an active reservation, deadline equality, a frozen step, an unknown reply, a definitive reply and publication. Change one dimension at a time, including repeated probes. Check the ordered lookup attempts, full reply or fault, unchanged request, directory, rows, journal and receipts. Remove the current connector, damage the step, omit its review time or order, change dispatch fields or withdraw access. Compare with the full handler and independent expectations. A separate test checks refusal after a delayed receipt in both directions. The model excludes SQL, encryption, login and concurrent changes.

The [ordinary controls](postgres-runner.md#check-the-temporary-comparisons) stage [one real v25 dispatch](../../tests/postgres/order_progress.blood) without sending it. Compare two successful reads and 15 faults around the 120-second deadline. Check both owners’ data and all three transfer progress rows, then repeat those checks after [12 separate published work reads](record-published-detail.md#check-service-orders-changes-and-problems).

Use the same restricted role to read back the step, service order and an unrelated ticket. Match each saved revision and document before trying to advance it. All three updates must return the stale-record fault (409) and leave both owners’ records and memberships unchanged. A missing row or an outdated revision would give the same fault.

Advance the Acme checkpoint from generation 1 to 2 in the same transaction. Confirm the new value and reject a second update from generation 1 without losing the first. Recheck the transfer progress rows, roll back and require an empty target and the original source snapshot. The [offline comparison](record-order-effects.md) checks the effects of accepting a delayed reply in v25 and the private adapter’s refusal to run that command.

## Check command completion

The [offline test](../../tests/postgres/command_rollback.blood) takes a saved alarm acknowledgement, changes its input or suspends the company and checks the refusal with and without a confirmed rollback. The [completion model](../../tests/state/record_command_rollback.blood) requires a nonempty exhaustive `Proved` verdict with 12 states and 144 transitions. Each state allows all twelve attempts again.

- A replay can commit, fail, conflict or lose the commit response. Only a confirmed commit may return the saved answer.
- Suspended access, a changed request, an unavailable sequence and a query conflict each have two rollback outcomes. A clean rollback preserves the fault. A failed rollback must report store unavailability.

The checks use real alarm handlers and the [command result check](../../adapters/database/postgres/transactions.blood) with typed database outcomes. They require unchanged requests and stored evidence. They exclude SQL, concurrent writers, wire failures and durable recovery. The [driver checks](postgres.md) cover the permitted transaction states and replies.

## Observe a failed rollback

The [alarm runner](postgres-runner.md#exercise-the-private-database) checks rollback once after reading the reopened source and before creating the archive. A failure at `Phase.Reopen Stage.Rollback` stops the comparison and withholds any timing report. The runner keeps the test output private. The stream trial uses its own checks.

To inspect the server log, run a separate manual trial. In a fresh Bash shell, follow the [private cluster procedure](stage-lab.md) from tool preparation through the preflight and `require_layout` after restart. Stay in that Bash shell with the same unprivileged account, socket and matching client library. Keep other sessions out of this trial. Run the [three temporary checks](postgres-runner.md#check-the-temporary-comparisons) in sequence on the empty target.

```sh
(
    set -eu
    unset OPENMSP_TEST_MEASURE OPENMSP_TEST_CYCLES OPENMSP_TEST_STREAM
    unset OPENMSP_TEST_INVENTORY OPENMSP_TEST_CHECKED_ALARM
    export OPENMSP_TEST_SOCKET="$SOCKET" OPENMSP_TEST_USER="$ACCOUNT"
    export BLOOD_NO_VERDICT_CACHE=1 BLOOD_TOOLCHAIN_AUTO=0 LD_LIBRARY_PATH="$CLIENT_LIB"
    export OPENMSP_TEST_RECOVERY=controls
    timeout 7200s blood test tests/postgres/read_controls.blood --engine native --show-output --format=compact --color=never || exit "$?"
    timeout 7200s blood test tests/postgres/assertion_controls.blood --engine native --show-output --format=compact --color=never || exit "$?"
    timeout 7200s blood test tests/postgres/command_controls.blood --engine native --show-output --format=compact --color=never || exit "$?"
)
```

**Stop before installing the fixture** unless all three commands exited 0 and each printed its own [ordinary test title, alarm marker and uncached pass](postgres-runner.md#check-the-temporary-comparisons). A missing or unexpected line invalidates this trial.

On the same cluster, install the synthetic alarm fixture once. The [timeout test](../../tests/postgres/rollback_timeout.blood) then needs that populated target. Here `reopen` selects the existing fixture without restarting the server between commands.

```sh
(
    set -eu
    unset OPENMSP_TEST_RECOVERY OPENMSP_TEST_MEASURE OPENMSP_TEST_CYCLES
    unset OPENMSP_TEST_STREAM OPENMSP_TEST_INVENTORY OPENMSP_TEST_CHECKED_ALARM
    export OPENMSP_TEST_SOCKET="$SOCKET" OPENMSP_TEST_USER="$ACCOUNT"
    export BLOOD_NO_VERDICT_CACHE=1 BLOOD_TOOLCHAIN_AUTO=0 LD_LIBRARY_PATH="$CLIENT_LIB"
    timeout 7200s blood test tests/postgres/live.blood --engine native --show-output --format=compact --color=never || exit "$?"
    OPENMSP_TEST_RECOVERY=reopen timeout 7200s blood test tests/postgres/rollback_timeout.blood --engine native --show-output --format=compact --color=never || exit "$?"
)
```

Require exit 0 and one uncached passing test without skips or refusals for each command. Check for `PostgreSQL fresh alarms verified.` from installation and `PostgreSQL command rollback timeout verified.` from the timeout test. Without its database profile, either command can pass offline.

The test requests a sequence ahead of Acme’s alarm list and first confirms 409 `replica behind requested sequence`. It repeats that request with a 12-second pause after reading the checkpoint. The local consistency check still rejects the request. The server’s 10-second idle limit now prevents confirmation of the rollback. The test requires two clock readings, more than 10 and less than 30 seconds for the delayed call, 503 `store_unavailable`, an identical read in a fresh session and an unchanged [digest of Acme records and memberships](../../tests/postgres/stage_resume/inventory.blood).

A 503 alone cannot identify a timeout. Check the private `$SOCKET/server.log` for a connection terminated by the idle-in-transaction timeout during that run. Keep the log private. If the timing or evidence differs, retain the trial for diagnosis. [Stop the cluster](stage-lab.md#stop-the-cluster) afterward.
