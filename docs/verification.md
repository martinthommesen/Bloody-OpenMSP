# Verify a change

Use [Blood 0.0.23](toolchain.md) from the package root with the [prerequisites for your operating system](development.md). The compiler checks ownership and effects as well as types. Read the [pinned verification library](https://github.com/anomalyco/blood/tree/v0.0.23/pkg/verify) for the distinction between a proof, a bounded walk and samples. A clean checkout needs a normal `blood check` before commands that assume a frozen compiler store.

```sh
blood pkg fetch
blood check
git diff --exit-code -- package.lock
blood lint
blood test tests/state --engine native
blood test
```

The first test command runs the state suite and its companion checks with the native engine. The full suite also covers public behavior, persistence, HTTP and generated cases. Let Blood choose the engine for that run. A test that takes a `std.Tape` parameter needs the VM. A native test can still call `verify.property` with its own seed, as in the [runbook scenarios](../tests/workspace/handover/runbook_revisions.blood).

Inspect the picked, executed, cached, skipped and refused counts. Keep the evidence needed to reproduce a failure.

- For a test with a seed parameter, run `blood test --replay TOKEN` with the runner’s token before renaming the test.
- For `verify.property`, add `replay: "TOKEN"` to the property options. Keep the property name unchanged and rerun its test. Remove `replay` afterward to restore the full set of trials.
- For a model counterexample, keep the model name, inputs and failing invariant. Reduce the counterexample to a focused regression at the same public entry.

Build the CLI with `blood build --dev -o openmsp` on macOS or Linux and `blood build --dev -o openmsp.exe` on Windows. Stop any running copy before rebuilding. Follow the [contributor guide](development.md#build-and-test) to check both packages.

Find scenarios and reviewed changes by GitHub issue number in the [first 108 reports](acceptance.md) and [later regressions](regressions.md).

## Rerun unchanged tests

Blood can reuse verdicts when the inputs match. For a fresh run, set the environment variable in your current shell. Close that shell to restore the default.

| Shell | Command |
| --- | --- |
| Bash or Zsh | `export BLOOD_NO_VERDICT_CACHE=1` |
| PowerShell | `$env:BLOOD_NO_VERDICT_CACHE = '1'` |

Pass a directory or an explicit filename to Blood. The same command works in either shell. For example, run `blood test tests/state/knowledge --engine native` to explore the article and catalog models. A wildcard such as `*.blood` depends on shell expansion and can reach Blood as a literal path on Windows.

## What the proofs cover

Use the table to find a behavior, the production rule under test and the limits of the evidence. Model guides link to the Blood checks and their bounds. Operational guides name the required host, tools and fixtures. You can also run [a file from your editor](editors.md#run-tests-for-the-file-youre-editing). A count describes one finite model or a named group. Some groups include a model also discussed separately. Avoid adding totals across rows. The checks establish only the listed properties within the declared bounds.

| When changing | Start with |
| --- | --- |
| [Commands, access and encrypted storage](verification/core.md) | Follow a change from role checks to the restored journal. |
| [Verified source](verification/source.md) | Read a frozen snapshot in order and reject an incomplete transfer. |
| [PostgreSQL client](verification/postgres.md) | Check the peer identity and the outcome of a database transaction. |
| [PostgreSQL preflight](verification/postgres-preflight.md) | Verify the local peer, restricted login and read-only transaction before loading a fixture. |
| [Sealed records](verification/records.md) | Check identity, revision and tenant binding for individual records. |
| [Private PostgreSQL exercise](verification/postgres-runner.md) | Compare alarm commands with the local store and replay saved results after restart and logical restore. |
| [Tenant progress](verification/progress.md) | Compare a blocked company writer with an independent transaction. |
| [Ordered transfer](verification/record-order.md) | Reconcile the frozen source, original order, generations and saved replies. |
| [Prepare the database](verification/prepare-stage.md) | Create and stop an isolated PostgreSQL target. Check ownership and empty tables before importing. |
| [Stage a test copy](verification/stage-cli.md) | Run the command against a private cluster and verify its inputs. |
| [Transfer completion](verification/record-completion.md) | Reject commands on an incomplete copy and reconcile each owner before reuse. |
| [Resume an import](verification/stage-stream.md) | Save each confirmed position, recover after lost output and [test interrupted transfers](verification/record-stream.md). |
| [Restore after a late receipt](verification/stream-runner.md) | Check an [unanswered alarm acknowledgement](verification/return-acknowledgement.md) before retrying. Compare [records and memberships](verification/return-records.md) before and after reopening and restoring five scopes, including the provider. |
| [Promote a local standby](verification/record-standby.md) | Distinguish receipt of the write-ahead log from replay, stop the original writer and check both fingerprints. |
| [Staging receipt](verification/record-stage.md) | Check the result after a retry or lost response. |
| [Compare a completed transfer](verification/verify-stage.md) | Read the isolated target without installing anything. [Check every scope as the owner](verification/stage-owner.md) against the same transfer fingerprint. |
| [Rehearse a failed handoff](verification/stage-fence.md) | Block a late write and reopen the original only after checking both copies and shutting down the target. |
| [Record commands](verification/record-commands.md) | Check which commands can start, the selected company and the write lock requirement. |
| [Delayed order evidence](verification/record-order-effects.md) | Compare the step and order with the full v25 outcome and check that the private adapter refuses the write. |
| [Company lists](verification/record-company-lists.md) | Verify six ordered lists, empty counts, access and smaller retries for large records. |
| [Read a frozen alarm](verification/checked-alarm.md) | Withdraw write access, verify the caller and [repeat the read from the CLI](verification/checked-alarm-cli.md) without opening the source. |
| [Detail selections](verification/record-detail-index.md) | Check the counts and order of display keys, site grants and topology facts. |
| [Ticket detail](verification/record-work-detail.md) | Compare visibility, support access and timer projection for ID and display key reads. |
| [Note subject lookup](verification/note-subjects.md) | Find the same addressed profiles during lookup and tokenization. |
| [Ticket notes](verification/record-note.md) | Check a new entry and its saved reply against current ticket and audience rules. |
| [Ticket history](verification/record-timeline.md) | Page the entries visible to the current reader and reject inconsistent counts or ranks. |
| [Ticket files on PostgreSQL](verification/record-files.md) | Commit a file with its ticket link and retry receipt. Recheck access after an operator’s shift ends. |
| [Note recovery](verification/record-note-recovery.md) | Check a keyed note after a confirmed commit, a database restart and a logical restore. |
| [Asset detail](verification/record-asset-detail.md) | Verify the asset, its site hierarchy and the reader’s current grants. |
| [Site inventory](verification/record-asset-page.md) | Check page boundaries and which assets and fields each audience can see. |
| [Inventory selections](verification/record-asset-selection.md) | Verify both counts for every site and reconcile asset IDs in order. |
| [Site inventory trial](verification/record-asset-trial.md) | Compare a named site across the two stores and confirm the reads leave both unchanged. |
| [Published work, alarms and roles](verification/record-published-detail.md) | Check the saved work item, alarm or party role selected by a typed detail request. |
| [Published inventory](verification/record-inventory-detail.md) | Resolve one service or resource and check its current layer under the list permission. |
| [Topology detail](verification/record-node-detail.md) | Resolve one SID, its aliases and its current facts. |
| [Observation batches](verification/record-assertion-writes.md) | Authorize the source, resolve aliases and verify journal entries and replies. |
| [Assertion history](verification/record-assertion-history.md) | Check node and outgoing observations in the original journal order before reversing and paging. |
| [Assertion counts](verification/record-fact-counts.md) | Advance ordered subject histories without changing unrelated selections. |
| [Observation trial](verification/record-assertion-ingest.md) | Compare projections, retries and rollback after a late refusal. |
| [Regional inventory](verification/inventory-region.md) | Stage sites, purchases and feeds, then verify 1,900 observations through restart and restore. |
| [Inventory recovery](verification/inventory-recovery.md) | Install 3,000 resources and 6,000 dependencies, then check every node and history after restart and restore. |
| [Service links and ticket visibility](verification/record-services.md) | Check which tickets remain visible to each actor after restoring a company. |
| [Issued bills](verification/record-finance.md) | Reconcile the signed amount, history and saved replies across a transfer. |
| [Database row visibility](verification/record-scope.md) | Check the application role before and after selecting a company and rolling back provisional writes. |
| [Projected time zones](verification/record-zones.md) | Require the same calendar and roster time zones for fresh commands and retries. |
| [Sealed field capacity](verification/record-capacity.md) | Reserve space for alarm acknowledgements, nested payloads and delivery leases. |
| [Selection reconciliation](verification/record-members.md) | Detect omitted, surplus or misplaced members across every indexed collection. |
| [Delivery leases](verification/record-deliveries.md) | Check the active queue, stale destinations, lease replacement and exact completion retries. |
| [Lease recovery](verification/record-lease-recovery.md) | Check the first committed grant after restart, then test acknowledgement replay and lease replacement at expiry. |
| [Paired command measurements](verification/record-measure.md) | Time seven alarm, ticket and delivery requests in both orders and keep refusal evidence. |
| [Independent company reads](verification/record-competition.md) | Compare four read transactions with their local results and check which company intervals overlapped. |
| [Read session reuse](verification/record-read-cycles.md) | Check current authorization and cleared scopes on fresh and reused connections. |
| [Membership query plans](verification/record-plan.md) | Inspect the work needed to return 25 members near the end of a large selection. |
| [Toolchains and connections](verification/setup.md) | Check local setup, portable clocks, native cryptography and process metrics. |
| [Companies, delegated access and sites](verification/organization.md) | Check company boundaries, temporary access, staffing and site visibility. |
| [Workspace and self-service](verification/workspace.md) | Verify forms, account changes, attachments, navigation and customer access. |
| [Attachment recovery](verification/attachment-evidence.md) | Check staged and verified files against their work items and declarations. |
| [Affected service](verification/request-service.md) | Select a service across pages, keep a rejected draft and retry a saved request. |
| [Support availability](verification/support-availability.md) | Check the selected duty before composing a report and recheck it on submission. |
| [Subject resolution](verification/subject-resolution.md) | Check ID and email selection, page boundaries and the visibility of personal data. |
| [Identity, integrations and external APIs](verification/provisioning.md) | Exercise SCIM, TM Forum resources, connectors and subscription delivery. |
| [TM Forum field selection](verification/tmf-fields.md) | Check cached item reads, selected fields and full revision tags before a patch. |
| [Reported ticket type](verification/ticket-type.md) | Verify the public label through ticket creation, replay and visibility changes. |
| [Ticket events](verification/ticket-status-events.md) | Match opening and status notifications to journal entries and confirm delivery to each active subscriber. |
| [TM Forum errors](verification/tmf-errors.md) | Check HTTP status, error fields and unchanged records after rejection. |
| [Worker queue selection](verification/delivery-candidates.md) | Check lease order, retirement, malformed rows and allocations during an idle poll. |
| [Requests, incidents and response times](verification/service-desk.md) | Exercise ticket changes, prioritization, duty clocks, paging and technician schedules. |
| [Service agreements, cases and notices](verification/agreements.md) | Follow a service promise through entitlement, impact, outreach and recovery. |
| [Automation, suppliers and approvals](verification/actions.md) | Trace a proposal through review, dispatch and reconciliation. |
| [Knowledge, catalog and fulfillment](verification/orders.md) | Review publication, reservation, dependency and supplier outcomes. |
| [Assets, discovery and activation](verification/equipment.md) | Trace equipment from purchase through handover, repair and replacement. |
| [Subscriptions and site orders](verification/commerce.md) | Check customer offers, revisions, installation controls and included units. |
| [Shared service decisions and period reviews](verification/decision-core.md) | Check access, evidence, escalation, rework, receipts and the executable acceptance matrix. |
| [Three sites on one carrier](verification/decision-carrier.md) | Compare a protected site, confirmed interruption and missing evidence with one upstream claim. |
| [Service changes and exit exercises](verification/decision-transfer.md) | Check line acceptance, scope, timed exercises and retests. |
| [Supplier commitments](verification/decision-renewals.md) | Trace offer, independent eligibility, execution evidence and read-only terms replay. |
| [Outcome units](verification/decision-outcome.md) | Follow proof and finality across attempts, reopening and a proposed charge. |
| [Charges, invoices and usage](verification/finance.md) | Check meter rates, reversals, exact totals, delivery and usage statements. |
| [Collection, performance and alarms](verification/collection.md) | Check collection schedules, evidence quality and condition lifecycles. |
| [Service impact](verification/service-impact.md) | Check ordered services, graph evidence, policy decisions and failures at the JSON depth limit. |
| [Blast radius targets](verification/blast-targets.md) | Bound the number and size of targets before following dependencies. |
| [Service maps and shared infrastructure](verification/topology.md) | Check service membership, dependency forecasts, shared evidence and reliability. |
| [Parallel monitoring and connections](verification/parallel.md) | Compare independent observations and test topology under different evidence policies. |
| [Inventory fixtures](verification/inventory-workloads.md) | Generate and check every item and dependency from Small through Stress. |
| [Workload schedules](verification/workloads.md) | Offer the same commands, roles and timing to distributed and concentrated tenants. |
| [Mixed workload pilot](verification/workload-pilot.md) | Run a disposable trial, reconcile the delivery queue and account for late, unconfirmed or dropped work. |
| [Pilot setup](verification/workload-setup.md) | Reconcile time spent building the fixture before the first offer. |
| [Concurrent offers](verification/workload-batches.md) | Preserve company order and keep related broadcasts together when selecting work. |
| [Parallel pilot](verification/workload-parallel.md) | Account for each dispatched offer even when a second company stops the run. |
| [Confirmation reads](verification/workload-snapshot.md) | Wait for the snapshot after a busy write without repeating a command. |
| [Company outcomes](verification/workload-customers.md) | Check the schedule against each company’s results, including companies with no offers. |
| [Outcome accounting](verification/outcomes.md) | Count confirmed operations once and include missed offers in latency results. |

The [revision model](../tests/state/revisions.blood) reopens the serialized partition and runs the command boundary for each edge. Rejected transactions discard the working copy. The [database tests](../tests/database.blood) separately exercise persistent commits and rejection through SQLite.

## Adding a state check

Choose a finite set of representative inputs or a transition system with a clear end to exploration. Specify allowed outcomes independently. Reuse a production decision or check implementation conformance, including refusal and recovery. When observing side effects, compare a typed protocol to the actual adapter in an isolated test. Include states that reach the interesting action. Check counts or a reachability condition to guard against a vacuous pass.

Place application models in `tests/state` so the native command above runs them. Keep VM-only generated properties in separate scenario files. Run `verify.spec(...).try_explore(...)` in a native test and call `verdict.assert_proved()`. Bounds should allow a complete walk of the declared model. A budget stop fails this gate. Keep model assumptions, exclusions and recovery actions beside the check. Update the matching [proof guide](#what-the-proofs-cover) with the tested behavior, source link and current bounds. Link each file in `tests/state`, including shared fixtures, or link its immediate suite directory. The [guide tests](../.agents/skills/tests/guides/) flag missing references. Check the stated counts against the model when editing a proof. Add a separate generated test where input variation extends beyond that finite space.
