# Verify a change

After [setting up Blood 0.0.30](development.md), run the application checks from the checkout root:

```sh
blood run .agents/skills/check.blood -- app
```

The runner checks [module boundaries](architecture.md#module-boundaries) and [proof calls](../.agents/skills/review-architecture/proofs.blood); [Build and test](development.md#build-and-test) describes the selections and native verification. Leave engine selection automatic for mixed files. Blood 0.0.30 selects the VM for the project's generated `std.Tape` cases by default but also accepts `--engine native` for them. A native test can call `verify.property` with its own seed, as in the [runbook scenarios](../tests/workspace/handover/runbook_revisions.blood).

To replay a failure:

- For a test with a seed parameter, run `blood test --replay TOKEN` with the runner’s token before renaming the test.
- For `verify.property`, add `replay: "TOKEN"` to the property options. Keep the property name unchanged and rerun its test. Remove `replay` afterward to restore the full set of trials.
- For a model counterexample, keep the model name, inputs and failing invariant. Reduce the counterexample to a focused regression at the same public entry.

Build the CLI with `blood build --dev -o openmsp` on macOS or Linux and `blood build --dev -o openmsp.exe` on Windows. Stop any running copy before rebuilding. Follow the [contributor guide](development.md#build-and-test) to check both packages.

Find scenarios and reviewed changes by GitHub issue number in the [first 108 reports](acceptance.md) and [later regressions](regressions.md).

## Rerun unchanged tests

For a fresh run, set the environment variable in your current shell. Close that shell to restore the default.

| Shell | Command |
| --- | --- |
| Bash or Zsh | `export BLOOD_NO_VERDICT_CACHE=1` |
| PowerShell | `$env:BLOOD_NO_VERDICT_CACHE = '1'` |

Pass a directory or an explicit filename to Blood. The same command works in either shell. For example, run `blood test tests/state/knowledge --engine native` to explore the article and catalog models. A wildcard such as `*.blood` depends on shell expansion and can reach Blood as a literal path on Windows.

## What the proofs cover

Use the table to find a behavior, the production rule under test and the listed scope and limits. Each guide starts with one focused test and links to native models; the test sources are the authority for exact state and edge counts. Named groups can overlap, so do not add counts across rows. You can also run [a file from your editor](editors.md#run-tests-for-the-file-youre-editing). The checks establish only the listed properties within the declared bounds.

| When changing | Start with |
| --- | --- |
| [Commands, access and encrypted storage](verification/core.md) | Follow a change from role checks to the restored journal. |
| [Service report questions](service-reports.md#verify-the-answers) | Reconcile totals, change finance access and recheck a selected delivery through the CLI and RPC. The [report model](../tests/state/service_reports.blood) covers 24 states and 144 transitions. |
| [Attachment evidence](verification/attachment-evidence.md) | Check stored bytes, private uploader principal bindings, public projection and declarations on download, confirmation and recovery. |
| [Restored delivery queue](verification/recovery-direction.md) | Compare the restored checkpoint, a later edit and receipts with an independent destination ledger before authorizing a restart. |
| [Verified source](verification/source.md) | Read a frozen snapshot in order and reject an incomplete transfer. |
| [Offline release evidence](deployment/release-evidence.md) | Distinguish artifact verification, installed identity and independent review. Check the signed graph, expiry and unchanged files on Linux. |
| [Store format rehearsal](verification/store-format.md) | Reconcile an incident, its service credit and pending notices across two different v25 layouts. Hold a return after a destination edit. |
| [Single-server rehearsal](verification/private-install.md) | Check a private installation and compare an actual incident across restart, compatible upgrade and recovery. |
| [Kubernetes qualification](verification/kubernetes.md) | Separate the disconnected `verify-runtime` Job from service failover. On-premises Kubernetes, EKS, AKS and GKE remain unqualified until authorized cluster trials and measurements exist. |
| [Patch rehearsal record](verification/patch-rehearsal.md) | Check a synthetic patch incident, role handoffs, missing permissions and what still requires another engineer or a real release decision. |
| [Return to a fresh v25 copy](verification/v25-return.md) | Check the one-use release decision, retain later work and hold stale backups with two companies on the indexed trace layout. |
| [PostgreSQL client](verification/postgres.md) | Check the peer identity and the outcome of a database transaction. |
| [Database profile decision](database-profiles.md) | Check the selected production store, one row per PostgreSQL deployment profile, security requirements, unavailable environments and owner decisions still needed. |
| [PostgreSQL profile trials](verification/postgres-profiles.md) | Reproduce local limits and promote a caught-up standby after stopping a disposable primary. |
| [PostgreSQL preflight](verification/postgres-preflight.md) | Verify the local peer, restricted login and read-only transaction before loading a fixture. |
| [PostgreSQL incident recovery](verification/record-incident.md) | Race two resolutions, commit an independent reply, interrupt the winner's commit response and reconcile after a real restart. |
| [Incident process failover](verification/incident-failover.md) | Stop an application before and after commit, replace a worker after lease expiry and check an uncertain send against an independent synthetic peer. |
| [Local commit outcome](verification/command-commit.md) | Check confirmed rollback, uncertain commit guidance, store initialization uncertainty, keyed replay, no-receipt reconciliation, edge 503 classification and workspace failure guidance on local stores. |
| [Directory epochs](verification/directory-epoch.md) | Compare provider and company guards before and after replacing only the directory. Check the first write and the limits of detecting identical initial states. |
| [Sealed record envelope](verification/record-encryption.md) | Check record identity, revision binding and separation from v25 storage contexts. |
| [Company recovery](verification/company-custody.md) | Restore a read-only company copy, reconcile a withdrawn assignment and test placement, hold and deletion decisions. |
| [Sealed records](verification/records.md) | Check identity, revision and tenant binding for individual records. |
| [Provider directory](verification/record-directory.md) | Check settings and operator assignments during a concurrent edit, through rollback and after restart. |
| [Staged PostgreSQL runner](verification/record-linux.md) | Compare alarm commands with the local store and replay saved results after restart and logical restore on a disposable Linux cluster with sealed prefixes, private locked package cache, bounded stages and fail-closed cleanup. |
| [Tenant progress](verification/progress.md) | Compare a blocked company writer with an independent transaction. |
| [Ordered transfer](verification/record-order.md) | Reconcile the frozen source, original order, generations and saved replies. |
| [Service links and ticket visibility](verification/record-services.md) | Check which tickets remain visible to each actor after restoring a company. |
| [Issued bills](verification/record-finance.md) | Reconcile the signed amount, history and saved replies across a transfer. |
| [Credit reservation and inventory](verification/record-credit.md) | Compare approval, stale refusal, stock assignment, concurrent resolution and receipt recovery against v25. |
| [Business transactions](verification/record-business.md) | Change access, inventory, configuration, service links, orders and billing. Reconcile a private attachment and check refusal at the copy boundary. |
| [Held order and notification](verification/record-held.md) | Preserve released order locks, an enrolled responder and a pending ticket notification without enabling dispatch. |
| [Database row visibility](verification/record-scope.md) | Check the application role before and after selecting a company and rolling back provisional writes. |
| [Projected time zones](verification/record-zones.md) | Require the same calendar and roster time zones for fresh commands and retries. |
| [Sealed field capacity](verification/record-capacity.md) | Reserve space for alarm acknowledgements, nested payloads and delivery leases. |
| [Stored tenant workload](verification/stored-load.md) | Compare a fixed command schedule across companies, check restored receipts and separate late outcomes from extra attempts. |
| [Stored scale preparation](verification/stored-scale.md) | Check bounded fixtures through Stress, modeled working-space components, mixed-domain tenant isolation and reconciled stored-load accounting without claiming dedicated-capacity runs. |
| [Selection reconciliation](verification/record-members.md) | Detect omitted, surplus or misplaced members of an alarm page or active delivery list. |
| [Delivery leases](verification/record-deliveries.md) | Check the active queue, stale destinations, lease replacement and exact completion retries. |
| [Lease recovery](verification/record-lease-recovery.md) | Check the first committed grant after restart, then test acknowledgement replay and lease replacement at expiry. |
| [Paired command measurements](verification/record-measure.md) | Time the same six alarm and delivery requests in both orders and keep refusal evidence. |
| [Toolchains and connections](verification/setup.md) | Check local setup, portable clocks, native cryptography and process metrics. |
| [Companies, delegated access and sites](verification/organization.md) | Check company boundaries, temporary access, staffing and site visibility. |
| [Workspace and self-service](verification/workspace.md) | Verify forms, account changes, attachments, navigation and customer access. |
| [Strict workspace embedded JSON](verification/workspace-json.md) | Check embedded workspace payload limits, publication-only agreement value ceiling and entry alignment, duty defaults and production handler refusals. |
| [Strict domain embedded JSON](verification/embedded-input.md) | Check command-visible domain embedded payload limits, preserved domain diagnostics, stored-reader separation, corrected retries and deferred envelope/binding joins. |
| [Subject resolution](verification/subject-resolution.md) | Check ID and email selection, page boundaries and the visibility of personal data. |
| [TM Forum entry and identity](verification/tmf-entry.md) | Check route role before query decoding, explicit-query provider assignment, known-tenant status, tenant precheck, document bounds and PATCH replay on the TM Forum HTTP adapter. |
| [Query and form budgets](verification/query-budgets.md) | Bound decoded query and form names, pair counts, duplicate ordering and SCIM normalization before field maps. |
| [Listener exercise and allocation evidence](verification/listener-evidence.md) | Exercise strict inputs on real loopback and mutual-PQ gateway listeners and collect bounded, baseline-correlated allocation evidence around `http.App.handle`. |
| [Identity, integrations and external APIs](verification/provisioning.md) | Exercise SCIM, TM Forum resources, connectors and subscription delivery. |
| [Worker delivery outcomes and callback roots](verification/worker-outcomes.md) | Check offline receiver outcomes, retirement cleanup and root callback normalization. |
| [Requests, incidents and response times](verification/service-desk.md) | Exercise ticket changes, prioritization, duty clocks, paging and technician schedules. |
| [Enterprise journeys](verification/enterprise-journeys.md) | Compare private requests, shared interruptions and recovery across services and roles. Check site edit recovery, on-call and asset navigation context, service order views, inventory paging, expiry and high-volume lists separately from automated accessibility checks and participant acceptance. |
| [Service agreements, cases and notices](verification/agreements.md) | Follow a service promise through entitlement, impact, outreach and recovery. |
| [Automation, suppliers and approvals](verification/actions.md) | Trace a proposal through review, dispatch and reconciliation. |
| [Knowledge, catalog and fulfillment](verification/orders.md) | Review publication, reservation, dependency and supplier outcomes. |
| [Assets, discovery and activation](verification/equipment.md) | Trace equipment from purchase through handover, repair and replacement. |
| [Subscriptions and site orders](verification/commerce.md) | Check customer offers, revisions, installation controls and included units. |
| [Shared service decisions and period reviews](verification/decision-core.md) | Check access, evidence, escalation, rework, receipts and the executable acceptance matrix. |
| [Decision walkthrough](verification/decision-walkthrough.md) | Record uncoached operator and customer answers for the disputed maintenance period separately from layout and assistive-technology checks. The checked-in sheet has no participants. |
| [Carrier outage](verification/decision-carrier.md) | Check protected, interrupted, missing and shared-source reports against [independent answers](verification/decision-carrier-answers.md). Compare credit and supplier proposals after reopen. |
| [Paired queue exercise](verification/queue-trial.md) | Compare equivalent tasks with an incumbent desk, account for staff effort, record unfilled roles and stop on lost work, disclosure or missing records. |
| [One-queue trial decision](verification/queue-trial-decision.md) | Record costs, settlement evidence, unfilled roles and the expansion decision; rehearse the mechanics with [invented providers](../evidence/queue-trial/synthetic/README.md). |
| [Interoperability trial](interoperability.md) | Compare the four proposed connections and check the reproducible compatibility record keeps end-to-end support open until real installations pass. |
| [Release review rehearsal](verification/review-rehearsal.md) | Check recorded merge decisions for checks alone, independent approval, a change after approval and separate operator acceptance; the local checker validates synthetic records only. |
| [Service changes and exit exercises](verification/decision-transfer.md) | Check line acceptance, scope, timed exercises and retests. |
| [Supplier commitments](verification/decision-renewals.md) | Trace offer, independent eligibility, execution evidence and read-only terms replay. |
| [Outcome units](verification/decision-outcome.md) | Follow proof and finality across attempts, reopening and a proposed charge. |
| [Charges, invoices and usage](verification/finance.md) | Check meter rates, reversals, exact totals, delivery and usage statements. |
| [Collection, performance and alarms](verification/collection.md) | Check collection schedules, evidence quality and condition lifecycles. |
| [Dependency and restart checks](verification/dependencies.md) | Rebuild with test-only proof dependencies, check exact polling and supplier assertions, and compare a partition reload with a process restart. |
| [Blast radius targets](verification/blast-targets.md) | Bound the number and size of targets before following dependencies. |
| [Service maps and shared infrastructure](verification/topology.md) | Check service membership, dependency forecasts, shared evidence and reliability. |
| [Service impact](verification/service-impact.md) | Check intake limits, projected evidence, the affected services and their required signers through approval and dispatch. |
| [Parallel monitoring and connections](verification/parallel.md) | Compare independent observations and test topology under different evidence policies. |
| [Outside contributor route](verification/contributor-route.md) | Check the collaborators-only proposal route, private reporting, maintainer sponsorship and the controlled synthetic exercise record. |
| [Blood upgrade qualification](verification/blood-upgrade-qualification.md) | Compare portable incident lost-reply and shared-carrier business values, reject mismatches or failed candidate builds, return to the verified baseline and review component ownership decisions. An independent second-engineer rehearsal remains pending. |

The [revision model](../tests/state/revisions.blood) and [database tests](../tests/database.blood) cover command-boundary replay and persistent SQLite commits; their sources define the exact cases and exclusions.

The contributor package’s [changelog model](../.agents/skills/tests/guides/changelog.blood) exercises the [PR check](../.agents/skills/changelog.blood) against a fixed base. It checks new or revised Unreleased bullets and excludes Git checkout behavior, general Markdown rendering and whether the entry accurately describes the change.

## Adding a state check

The [work filter example](../tests/state/work_filters.blood) is a focused command and partition check; its [index entry](verification/collection.md) gives the finite scope and exclusions. The [proof check](../.agents/skills/review-architecture/proofs.blood) reports missing calls in an exploration; only executing the model tests its assertions.
