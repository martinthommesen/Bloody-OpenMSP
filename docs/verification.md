# Verify a change

Use Blood 0.0.23 from the package root with the [native prerequisites](transport.md#dependencies). The compiler checks ownership and effects as well as types. Read the [pinned verification library](https://github.com/anomalyco/blood/tree/v0.0.23/pkg/verify) for the distinction between a proof, a bounded walk and samples. A clean checkout needs a normal `blood check` before commands that assume a frozen compiler store.

```sh
blood pkg fetch
blood check
git diff --exit-code -- package.lock
blood lint
blood test tests/state --engine native
blood test
blood build --dev -o /tmp/openmsp-check
```

The first test command isolates finite models. The complete run lets Blood select the engine because generated `std.Tape` properties require the Blood VM. It includes those models, public behavior tests, persistence, HTTP and generated cases. Inspect the picked, executed, cached, skipped and refused counts. Use `BLOOD_NO_VERDICT_CACHE=1` to re-execute unchanged tests. For a failing generated case keep the replay token and run `blood test --replay TOKEN`. For a model counterexample keep the model name, discriminating inputs and failing invariant. Reduce the witness to a focused regression at the same public entry.

## What the proofs cover

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Tool workers](../tests/state/tool_sessions.blood) | 36 states and 684 edges. Both JSON and finite event streams across drift, lost replies, malformed evidence and a worker restart. The [network test](../tests/tools/network.blood) adds a native MCP server and actual post-quantum sockets. | Arbitrary service schemas, provider durability and live deployments |
| [Tool policy](../tests/state/agent_policy.blood) | All 20 tools across five tiers, 100 states and 2,100 edges. Compares the allowed outcome with a separate table and checks protected targets, request trust and execution caps. | Live connector behavior and external accounts |
| [Action reviews](../tests/state/action_review.blood) | 56 states and 896 edges across amendments, two voter roles, stale inputs, hidden work, replay and restart. Checks decision controls and the committed action. | Arbitrary input schemas and real browsers |
| [Action dispatch](../tests/state/action_claims.blood) | 48 states and 672 edges cover both planes before and after dispatch, lease ownership, ticket closure, stale impact, cancellation, evidence and lost responses. | Provider-side guarantees and network faults |
| [Agent observations](../tests/state/observations.blood) | Eight cases and 64 edges through the command boundary. Checks clock-only expiry, equivalent and distinct trace instants, and a targets-only local lookup. | Higher than nanosecond precision, unrelated sync collections and external peers |
| [Execution traces](../tests/state/agent_trace.blood) | 20 states and 220 edges check ordering and duplicate evidence, redaction, revision visibility and a serialized restart. | Arbitrary sensitive content and parallel writers |
| [Temporary access](../tests/state/elevation.blood) | 40 states and 480 edges check policy changes, cancellation, expiry, approval and work closure across the three support modes. | Real identity providers |
| [Command scope](../tests/state/access.blood) | Each registered command, ten role strings, five scope situations. Checks the real resolver against a capability matrix including missing actors, wildcard bindings, tenant disagreement and conflicting selectors. The test requires 50 states and 40 transitions per command. | Per-record visibility, token expiry, JIT requirements and correctness of the route's declared access class |
| [Page delivery](../tests/state/paging.blood) | 21 states and 126 edges. Primary and backup timeouts, delivery leases, late replies, stale forms, acknowledgement and resolution. | Delayed network packets and more than one worker |
| [Page routes](../tests/state/notice_route.blood) | 20 states and 220 edges. Ten configuration or access changes with and without a reserved notice. Routes cannot inherit another queue. | Actual external receipt. The [network test](../tests/oncall/network.blood) verifies a signed page through a local post-quantum peer. |
| [Priority signals](../tests/state/priority.blood) | 60 states and 180 edges. Assignment, severity, maintenance and repeat events determine which team gets a page. | Simultaneous alarms and arbitrary policy combinations |
| [Rotation](../tests/state/rotation.blood) | 36 states and 144 edges. Three responder kinds, availability, temporary cover, editing a pinned policy and up to two repeats. | Multi-zone rosters and longer rotations |
| [Business hours](../tests/state/business_hours.blood) | 196 cases, 784 edges. Seven start offsets, seven budgets, two holiday choices and both New York clock changes in 2026 with overlapping windows. | Other zones, future changes and host calendar data quality |
| [Schedule handoff](../tests/state/handoff.blood) | Three assignments, two calendar links, two shifts, two pause choices and five elapsed times. 120 states and 1,080 transitions test real switches, clears, edits, serialized recovery, receipt replay and unchanged rejection. | Longer outages, concurrent edits and a change of host time zone database |
| [Deadline lifecycle](../tests/state/deadline.blood) | 63 cases, 315 edges. Every second through a twenty-second target in Open, Held and Resolved. Reconstruct work and check reopening, polling, rejections, milestones and revisions. | Arbitrary clock drift, concurrent administrative edits and outages |
| [Deadline escalation](../tests/state/escalation.blood) | 96 cases, 288 edges. Two clocks cross together at eight poll times, three page thresholds and four destinations. Reads preserve alerts and a repeat poll adds no history. | External delivery and multiple simultaneous actors |
| [Live duration](../tests/state/usage.blood) | 17 states and 29 edges over 11 clock readings for an open incident. Work, filters and usage agree even when the worker has persisted only the first breach. | Other schedules, clock changes and closed periods |
| [Worker](../tests/state/worker.blood) | Two destinations and eight peer conditions give 16 states and 144 edges. Runs two real cycles on simulated storage with a clock advance and restored configuration. Healthy work proceeds, lost order replies freeze and failed events retry. | Concurrent workers, external credential rotation and the network. The [native receiver test](../tests/worker/network.blood) checks mutual TLS separately. |
| [Event retry](../tests/state/delivery.blood) | 16 states and 112 edges. All five attempts, immediate and due polls, successful and failed reports, actor changes, expiry and administrative replay. | Nondefault policy values and multiple subscriptions |
| [Order settlement](../tests/state/order_outcomes.blood) | All 121 pairs of line outcomes and 1,331 transitions. Settlement is independent of line order. Waiting siblings defer closure unless a rollback failed. | Provider receipts, authority and order scheduling |
| [Order execution](../tests/state/fulfillment.blood) | Seven states and 19 edges over one remote line. Reopen a serialized partition and test second claims, actor mismatch, expiry, missing responses, application, refusal and operator review. At most one dispatch, publication and target owner. | Remote provider behavior, actual outage timing and competing processes |
| [Order dependencies](../tests/state/order_graph.blood) | Every directed graph with three distinct lines, 64 states and 384 edges. Creation rejects cycles and puts prerequisites before dependents. | Larger graphs, service authorization and remote execution |
| [Work lifecycle](../tests/state/lifecycle.blood) | Four kinds reach 55 states. Three sources and 22 possible destinations exercise 3,630 edges against a separate table. Accepted moves create exactly one history entry and rejected moves leave the item unchanged. | Pinned blueprint conditions, per-line order evidence, calendars, external providers and actual users |
| [Competing updates](../tests/state/revisions.blood) | A real work item with two competing edits, suspended access, different tenant and bad priority. Every ordering and retry among the five actions must stay within three snapshots and 15 transitions. Replays preserve saved bytes and only one revision wins. | Real concurrency, disk failures and operations beyond the two version-1 edits |
| [Command retries](../tests/state/retry.blood) | Three access states and 16 edges. Submit, reorder or change a request, hide or restore the ticket, send a bad key or suspend the tenant. Only a matching, still visible request can replay. | Full range of records, external side effects and concurrent writers |
| [Encryption context](../tests/state/encryption.blood) | Two tenants, two keys, two use contexts and six read attempts. The production seal and open paths accept only matching contexts in 48 states and 288 edges. | Statistical strength, primitive correctness or production key custody |
| [Stored depth](../tests/state/record_depth.blood) | Five depths and 25 transitions exercise the decoder boundary after wrapping one record in a partition. Every accepted seal opens. | Other record shapes and exhaustion of memory |
| [Durability](../tests/state/storage.blood) | Two committed snapshots and five actions, including a full disk, retry and a wrong key. Reopens the actual SQLite adapter on Blood's simulated filesystem. | Kernel failures, arbitrary crash timing and physical media |
| [SCIM membership](../tests/state/directory.blood) | Ten states and 65 transitions over a managed user, membership, manual and derived role. Covers withdrawal, erasure and an email-shaped login without contact information. | Full identity provider behavior |
| [Discovery](../tests/state/discovery.blood) | Eleven service resources, 55 states and 44 transitions. Discovery and method dispatch agree on permitted verbs. | Conformance to a full external schema |
| [Event intake](../tests/state/transport.blood) | Three alarm states and 16 transitions through HTTP, SQLite, the alarm view and event outbox. Rejects unmapped severities, conflicting retries and incorrect tenant selection. | External delivery, load and unrelated alarms |
| [Browser session](../tests/state/session.blood) | Login, replacement, sign-out, expiry, machine accounts and rejected form submissions in three states and 21 edges. | Browser cookie implementations |
| [Workspace](../tests/state/workspace.blood) | 390 role, screen and scope cases with 260 edges. Four queue states and 17 transitions use HTTP and simulated SQLite to cover creation, stale edits, assignment, resolution and replay. | Arbitrary interleavings across processes or new record types |
| [Operational forms](../tests/state/demo.blood) | Five actions, each before and after commit. Ten states and 15 edges check successful submit, identical replay and a stale edit through the seeded demo. | External effects and browser layout |
| [Channel](../tests/state/tls.blood) | Four peer states and 20 transitions. Observations taken from two native peers include sending before authentication, a refused client, reply, closure and restart. | Cryptographic correctness or exhaustive protocol traces |
| [Gateway deadlines](../tests/state/gateway.blood) | Three budgets and five queue delays give 15 states and 12 edges, including the last live nanosecond and the expiry boundary. | OS scheduling and duration of an application transaction |
| [Credential configuration](../tests/state/credentials.blood) | Five principal bindings and six credential shapes give 30 states and 25 edges through the configuration decoder and bearer checks. | Actual randomness and custody of keys |

The revision model reopens the serialized partition and runs the command boundary for each edge. Rejected transactions discard the working copy. The [database tests](../tests/database.blood) separately exercise persistent commits and rejection through SQLite.

## Adding a state check

Choose a finite set of representative inputs or a transition system with a clear end to exploration. Specify allowed outcomes independently. Reuse a production decision or check implementation conformance, including refusal and recovery. When observing side effects, compare a typed protocol to the actual adapter in an isolated test. Include states that reach the interesting action. Check counts or a reachability condition to guard against a vacuous pass.

Run `verify.spec(...).try_explore(...)` in a native test and call `verdict.assert_proved()`. Bounds should allow a complete walk of the declared model. A budget stop fails this gate. Keep model assumptions, exclusions and recovery actions beside the check. Add a separate generated test where input variation extends beyond that finite space.
