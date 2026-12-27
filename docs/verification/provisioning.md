# Identity, integrations and external APIs

Exercise SCIM, TM Forum resources, connectors and subscription delivery.

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

Check how the service identifies the credential behind a directory write. Run this command from the checkout root.

```sh
blood test tests/state/scim/credentials.blood --engine native
```

## Provision users and groups

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Provisioning credentials](../../tests/state/scim/credentials.blood) | 24 states and 192 edges vary user and group writes, credential rotation, revocation, expiry, company, a direct administrator and reopening. [Journal tests](../../tests/scim/attribution.blood) verify archived ranges, derived grants, one-time issuance and the original inclusion proof for older evidence. | External directory and rotation records |
| [SCIM documents](../../tests/state/scim/limits.blood) | 90 states and 1,080 edges put both resources and three methods below, at and above each of five limits. Check SCIM status, unchanged journal and resource across reopen, and a corrected write. | Arbitrary document shapes and external clients |
| [SCIM collections](../../tests/state/scim/routing.blood) | 20 states and 140 transitions combine users and groups, two URL spellings and five operations after creation. The header and resource agree on the canonical path. Schema-qualified filters, projections and edits select the same collection. | External identity providers and simultaneous writes |
| [Group edit cost](../../tests/state/scim/member_limits.blood) | 20 states and 140 edges compare repeated and distinct references in two ordered edits across five final operations. [Directory checks](../../tests/scim/limits.blood) exercise the full limit on disk, mapped and independent roles, rejection of the last reference and safe retry. | Concurrent provisioning clients and external roles |
| [SCIM reads](../../tests/state/scim/requests.blood) | 74 states and 738 edges. Twenty filter presence cases, ten length, depth and precedence cases and eleven field selections across both collections and both GET routes. | Arbitrary filter grammar, large directories and non-core extensions |
| [SCIM edits](../../tests/state/scim/requests.blood) | 32 states and 168 edges. Sixteen name edits, eight HTTP results and eight group external ID changes. Checks profile versions, team membership and the journal after repeats and rejections. | Concurrent clients and remote identity providers |
| [Provisioning clients](../../tests/state/scim/protocol.blood) | 40 states and 480 edges over HTTP and simulated storage. Checks request spelling, optional contact, filtering, pagination, malformed requests and atomic PATCH. | Full protocol compliance |
| [Contact changes](../../tests/state/scim/edit.blood) and [filter candidates](../../tests/state/scim/email.blood) | 48 states and 416 transitions cover pathless and explicit updates, promotion, replacement, absence, atomic rejection, profile visibility and comparison with negation across all six operators. | Additional SCIM schemas, simultaneous external directory updates |
| [Contact selectors](../../tests/state/scim/selection.blood) | 32 states and 320 edges over individual name and address edits, profile retrieval after reopening, primary selection, field presence and rollback after a later rejection. | Full SCIM filter syntax, arbitrary name formats and external provisioning clients |
| [Group revisions](../../tests/state/scim/groups.blood) | Sixteen states and 96 edges over member additions with and without a path, including repeated, inactive and unknown members. | Third-party provisioning systems |
| [SCIM membership](../../tests/state/directory.blood) | Ten states and 65 transitions over a managed user, membership, manual and derived role. Covers withdrawal, erasure and an email-shaped login without contact information. | Full identity provider behavior |

## Serve external APIs

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Inventory links](../../tests/state/tmf_cache.blood) | 84 states and 1,512 edges check two targets, fourteen segment cases and three cache conditions. [144 states and 1,872 edges](../../tests/state/inventory_detail.blood) compare direct reads with a full projection for stored nodes, a competing update, retirement, changed layer, future fact, absence and reopen. A missing or unrelated candidate must stop the whole read. [Two-company tests](../../tests/tmf/detail.blood) count snapshots and candidate records at sizes 3 and 501. [HTTP scenarios](../../tests/tmf/read.blood) cover two companies, oversized SIDs, reserved prefixes and duplicate candidates. [Generated strings](../../tests/tmf_inventory_generated.blood) combine delimiters, controls and Unicode. | Time-based expiry between reads, proxy path rewriting and request heads beyond the server limit |
| [TMF document limits](../../tests/state/tmf_limits.blood) | 45 states and 495 edges put creates, merge patches and ordered edits on each side of and at all five bounds. Compare the whole partition on refusal and the representation and validator across reopen. [Write scenarios](../../tests/tmf/limits.blood) check a corrected keyed retry, nested numeric precision and invalid intermediate assignments. | Arbitrary documents and remote service order clients |
| [Ticket patches](../../tests/state/tmf_patch.blood) and [conditional reads](../../tests/state/tmf_cache.blood) | 88 states and 1,432 edges. Real requests over simulated storage cover missing vs present values, atomic edits, stale preconditions, invisible tickets, strong and weak validators, lists and wildcard matches. | Remote proxy behavior, nested JSON pointers and multi-field header normalization |

## Deliver events and manage subscriptions

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Event registration](../../tests/state/registration.blood) | 112 states and 1,456 edges cross four API codes, seven callback forms, padding and a text filter. Rejection leaves the partition unchanged. Accepted rows retain the trimmed callback and match delivery counts. [HTTP tests](../../tests/tmf/subscriptions.blood) compare journal positions across both entry points. | Arbitrary API strings, peer trust and remote delivery |
| [Connector revisions](../../tests/state/integrations/binding.blood) | 80 states and 1,040 edges cover two planes, actor permissions, stale revisions and ten edits. Check provider continuity, dispatch approval, rollback and receipt replay across restart. | Arbitrary tool payloads and live worker configuration |
| [Subscription revisions](../../tests/state/integrations/subscription.blood) | 32 states and 224 edges cover four delivery phases, replay or retirement, stale input and two roles. Check queue visibility, restart, retry, completion and a new claim. | Multiple leases, network behavior and browser rendering |
| [Page retries](../../tests/state/page_replay.blood) | 24 states and 192 transitions combine six page outcomes, current and stale revisions and a restart. Only the current dead letter can be queued again. Preserve earlier results on replay and omit payloads and leases from history. | Provider acknowledgment after a lost response |
| [Integration pages](../../tests/state/integrations/audience.blood) | 24 states and 192 edges compare three server-rendered views, four audiences and two registration states. Check access and status against the saved records. | Browser layout, network requests to providers and concurrent sessions |
| [Hub input](../../tests/state/registration.blood) | 14 states and 112 edges send seven filter forms through the TMF and RPC handlers. Check status, journal position, stored filters and the exact queue after two tickets. [Adapter scenarios](../../tests/tmf/subscriptions.blood) include additional malformed values. | Network delivery, peer trust and arbitrary URL encodings |
| [Event routing](../../tests/state/subscriptions.blood) | 12 states and 60 edges. Compare registered codes, delivery counts and simulated collection and detail reads across three existing layers, two APIs and padded or canonical codes. | External receiver delivery and connector outages |
| [Event retry](../../tests/state/delivery.blood) | 16 states and 112 edges. All five attempts, immediate and due polls, successful and failed reports, actor changes, expiry and administrative replay. | Receiver behavior after a lost acknowledgment |
| [Webhook deadlines](../../tests/state/delivery.blood) | Ten scenarios and 100 transitions check a 31-second request at a 30,000 ms timeout across a clock tick, missed windows, expiry, delayed reports, foreign workers, retirement and reacquisition. [Worker cycles](../../tests/worker/event_window.blood) exercise a second event, signing delays and replay. | Clock drift between processes and real network latency |
| [Webhook size](../../tests/state/delivery.blood) | 12 states and 144 transitions cross three [serialized sizes](../../tests/state/event_envelopes.blood) (4 MiB ± 1 byte and exactly 4 MiB) with zero registered, filtered, one or two matching routes. Check atomic rejection, corrected retry, receipts and intact dispatch. [Native fixtures](../../tests/worker/event_body.blood) reopen the encrypted store and [loopback](../../tests/worker/event_network.blood) verifies all four MiB. | Third-party body limits and processing after acknowledgment |
