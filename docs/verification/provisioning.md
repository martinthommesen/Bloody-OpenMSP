# Identity, integrations and external APIs

Exercise SCIM, TM Forum resources, connectors and subscription delivery.

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

Check how the service identifies the credential behind a directory write. Run this command from the checkout root.

```sh
blood test tests/state/scim/credentials.blood --engine native
```

## Provision users and groups

To check what survives [login withdrawal](../reference/directory.md#deleteuser), run the subject scenarios and model together.

```sh
blood test tests/scim/subject_profile.blood tests/state/scim/subject_profile.blood --engine native
blood test tests/scim/retained_login.blood tests/state/scim/retained_login.blood --engine native
```

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Retained subjects](../../tests/state/scim/retained_login.blood) | Two models: 32 states / 288 transitions for linked, withdrawn and erased people; 20 states / 220 transitions for renames, restoration, authority and uniqueness. Check existing references and unchanged partitions on refusal. [Command and SCIM scenarios](../../tests/scim/retained_login.blood) reopen disposable stores and exercise two companies. | External directories, independent verification of identity and concurrent writers |
| [Subject profiles](../../tests/state/scim/subject_profile.blood) | Require `Proved`. Cover linked, withdrawn and erased profiles across updates, retries and refusals before and after partition reload. An edit keeps all five sealed directory fields on a surviving profile; erasure leaves the old marker intact and refusals preserve both partitions. [Command scenarios](../../tests/scim/subject_profile.blood) also cover privileged retention, unreadable profiles and provisioning a new login. | One synthetic directory identity, selected contact fields and a local partition reload. No external identity provider or concurrent writes. |
| [Provisioning credentials](../../tests/state/scim/credentials.blood) | Vary user and group writes across credential rotation, revocation, expiry, company and administrator changes and reopening. [Journal tests](../../tests/scim/attribution.blood) verify archived ranges, derived grants, one-time issuance and the original inclusion proof for older evidence. | External directory and rotation records |
| [SCIM documents](../../tests/state/scim/limits.blood) | Check limits, SCIM status, unchanged journal and resource across reopen, and a corrected write. [Native cases](../../tests/scim/limits.blood) include duplicate ignored attributes on POST, PUT and PATCH and isolated surrogates on POST. | Arbitrary document shapes and external clients |
| [Provisioning controls](../../tests/state/scim/controls.blood) | Cover account activity, group membership, assignments, replacements and repeated patches across resources; rejections preserve both partitions and check the target, label, team, mapped and independent grants. [RPC and SCIM scenarios](../../tests/scim/controls.blood) reopen the store after rejection and correction. | Multiple users or groups, concurrent clients and external directories |
| [SCIM collections](../../tests/state/scim/routing.blood) | Cover users and groups, URL spellings and operations after creation. The header and resource agree on the canonical path; schema-qualified filters, projections and edits select the same collection. | External identity providers and simultaneous writes |
| [Group edit cost](../../tests/state/scim/member_limits.blood) | Compare repeated and distinct references across ordered edits. [Directory checks](../../tests/scim/limits.blood) exercise the full limit on disk, mapped and independent roles, rejection of the last reference and safe retry. | Concurrent provisioning clients and external roles |
| [SCIM reads](../../tests/state/scim/requests.blood) | Check filter presence, length, depth, precedence and field selections across both collections and GET routes. | Arbitrary filter grammar, large directories and non-core extensions |
| [SCIM edits](../../tests/state/scim/requests.blood) | Check name edits, HTTP results and group external ID changes for profile versions, team membership and the journal after repeats and rejections. | Concurrent clients and remote identity providers |
| [Provisioning clients](../../tests/state/scim/protocol.blood) | Cover request spelling, optional contact, filtering, pagination, malformed requests and atomic PATCH over HTTP and simulated storage. | Full protocol compliance |
| [Contact changes](../../tests/state/scim/edit.blood) and [filter candidates](../../tests/state/scim/email.blood) | Cover pathless and explicit updates, promotion, replacement, absence, atomic rejection, profile visibility and comparison with negation across all six operators. | Additional SCIM schemas, simultaneous external directory updates |
| [Contact selectors](../../tests/state/scim/selection.blood) | Cover individual name and address edits, profile retrieval after reopening, primary selection, field presence and rollback after a later rejection. | Full SCIM filter syntax, arbitrary name formats and external provisioning clients |
| [Group revisions](../../tests/state/scim/groups.blood) | Cover member additions with and without a path, including repeated, inactive and unknown members. | Third-party provisioning systems |
| [Group removal](../../tests/state/scim/group_removal.blood) | Cover deleting a group and revoking a local role in either order, retries and rejected calls. Only teams referenced by work, a schedule or an escalation policy survive, with empty rosters. [Store checks](../../tests/scim/group_removal.blood) reopen the directory, verify the other group's grant and update the retained team at its new revision. | Concurrent clients, multiple members and external directories |
| [SCIM membership](../../tests/state/directory.blood) | Cover a managed user, membership, manual and derived role, including withdrawal, erasure and an email-shaped login without contact information. | Full identity provider behavior |

## Serve external APIs

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [TM Forum API discovery](../../tests/state/discovery.blood) | Cover 11 resources: the [collection read](../../application/details.blood) binds the published command and result key; detail lookup returns 403 for empty ID/wrong command and 404 for a missing record with the right command. Work kinds, collection parameters, conditional reads, event filters and outbound resource selection exclude site orders and service cases. The [HTTP test](../../tests/transport.blood) compares live discovery with the [integration guide](../protocols.md#integrate-a-service-client). | Conformance to a full external schema |
| [Inventory links](../../tests/state/tmf_cache.blood) | Link targets, segment and cache conditions. The [inventory detail model](../../tests/state/inventory_detail.blood) compares direct reads with full projections across stored nodes, update, retirement, layer change, future fact, absence and reopen; a missing/unrelated candidate stops the read. [Two-company tests](../../tests/tmf/detail.blood) count snapshots/candidates; [HTTP scenarios](../../tests/tmf/read.blood) cover companies, oversized SIDs, reserved prefixes and duplicates; [generated strings](../../tests/tmf_inventory_generated.blood) combine delimiters, controls and Unicode. | Time-based expiry between reads, proxy path rewriting and request heads beyond the server limit |
| [TMF document limits](../../tests/state/tmf_limits.blood) | Check creates, merge patches and ordered edits at document bounds. Compare the whole partition on refusal and the representation and validator across reopen. [Write scenarios](../../tests/tmf/limits.blood) check a corrected keyed retry, nested numeric precision and invalid intermediate assignments. | Arbitrary documents and remote service order clients |
| [Ticket patches](../../tests/state/tmf_patch.blood) and [conditional reads](../../tests/state/tmf_cache.blood) | Real requests over simulated storage cover missing vs present values, atomic edits, stale preconditions, invisible tickets, strong and weak validators, lists and wildcard matches. | Remote proxy behavior, nested JSON pointers and multi-field header normalization |

## Deliver events and manage subscriptions

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Event registration](../../tests/state/registration.blood) | Cross API codes, callback forms, padding and a text filter. Rejection leaves the partition unchanged. Accepted rows retain the trimmed callback and match delivery counts. [HTTP tests](../../tests/tmf/subscriptions.blood) compare journal positions across both entry points. | Arbitrary API strings, peer trust and remote delivery |
| [Connector revisions](../../tests/state/integrations/binding.blood) | Cover both execution planes, actor permissions, stale revisions and edits. Check provider continuity, dispatch approval, rollback and receipt replay across restart. | Arbitrary tool payloads and live worker configuration |
| [Subscription revisions](../../tests/state/integrations/subscription.blood) | Cover delivery phases, replay or retirement, stale input and role changes. Check queue visibility, restart, retry, completion and a new claim. | Multiple leases, network behavior and browser rendering |
| [Page retries](../../tests/state/page_replay.blood) | Cover page outcomes, current and stale revisions and a restart. Only the current dead letter can be queued again. Preserve earlier results on replay and omit payloads and leases from history. | Provider acknowledgment after a lost response |
| [Integration pages](../../tests/state/integrations/audience.blood) | Compare server-rendered views, audiences and registration states. Check access and status against the saved records. | Browser layout, network requests to providers and concurrent sessions |
| [Hub input](../../tests/state/registration.blood) | Send filter forms through the TMF and RPC handlers. Check status, journal position, stored filters and the exact queue after matching tickets. [Adapter scenarios](../../tests/tmf/subscriptions.blood) include additional malformed values. | Network delivery, peer trust and arbitrary URL encodings |
| [Event routing](../../tests/state/subscriptions.blood) | Compare registered codes, delivery counts and simulated collection and detail reads across existing layers, APIs and padded or canonical codes. | External receiver delivery and connector outages |
| [Event retry](../../tests/state/delivery.blood) | Cover all five attempts, immediate and due polls, successful and failed reports, actor changes, expiry and administrative replay. | Receiver behavior after a lost acknowledgment |
| [Delivery revisions](../../tests/state/delivery_revision.blood) | Cover queued, expired, retrying and withdrawn deliveries after a partition reload. Direct and approved routes poll at the due second or seven seconds later. Each claim returns the saved revision and timestamps without the lease hash. Withdrawal cancels the due attempt and rejects its late report. [Command tests](../../tests/worker/leases.blood) check tenant scope and stale completion after reclaim. | One subscription, two attempts, no concurrent workers or network delivery |
| [Webhook deadlines](../../tests/state/delivery.blood) | A requested 31-second lease rounds up to 32 seconds; with a 30,000 ms timeout, dispatch requires more than 30 seconds left, and a one-second delay still permits a send. A 503 after subscription retirement cancels delivery without retry. Reports from another worker or under an expired lease return 403 without writing; reacquisition invalidates the earlier lease. [Worker cycles](../../tests/worker/event_window.blood) cover a second event, signing delays and replay. | Clock drift between processes and real network latency |
| [Webhook size](../../tests/state/delivery.blood) | Cross the [serialized sizes](../../tests/state/event_envelopes.blood) (4 MiB ± 1 byte and exactly 4 MiB) with registered, filtered and matching routes. Check atomic rejection, corrected retry, receipts and intact dispatch. [Native fixtures](../../tests/worker/event_body.blood) reopen the encrypted store and [loopback](../../tests/worker/event_network.blood) verifies all four MiB. | Third-party body limits and processing after acknowledgment |
