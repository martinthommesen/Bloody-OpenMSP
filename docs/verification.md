# Verify a change

After [setting up Blood 0.0.23](development.md), run the application checks from the checkout root:

```sh
blood run .agents/skills/check.blood -- app
```

The runner checks [module boundaries](architecture.md#module-boundaries) and [proof calls](../.agents/skills/review-architecture/proofs.blood). It lists the required native tests and checks their IDs, names, engines and completed results in one full run of the same revision. This includes public behavior, persistence, HTTP and generated cases. A test that takes a `std.Tape` parameter needs the VM. A native test can still call `verify.property` with its own seed, as in the [runbook scenarios](../tests/workspace/handover/runbook_revisions.blood).

The [suite runner](../.agents/skills/suite.blood) checks the test counts. To replay a failure:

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

Use the table to find a behavior, the production rule under test and the limits of the evidence. Each guide starts with one focused test and links to the native models. You can also run [a file from your editor](editors.md#run-tests-for-the-file-youre-editing). A count describes one finite model or a named group. Some groups include a model also discussed separately. Avoid adding totals across rows. The checks establish only the listed properties within the declared bounds.

| When changing | Start with |
| --- | --- |
| [Commands, access and encrypted storage](verification/core.md) | Follow a change from role checks to the restored journal. |
| [Attachment evidence](verification/attachment-evidence.md) | Check stored bytes against declarations on download, confirmation and recovery. |
| [Verified source](verification/source.md) | Read a frozen snapshot in order and reject an incomplete transfer. |
| [PostgreSQL client](verification/postgres.md) | Check the peer identity and the outcome of a database transaction. |
| [PostgreSQL preflight](verification/postgres-preflight.md) | Verify the local peer, restricted login and read-only transaction before loading a fixture. |
| [Sealed record envelope](verification/record-encryption.md) | Check record identity, revision binding and separation from v25 storage contexts. |
| [Toolchains and connections](verification/setup.md) | Check local setup, portable clocks, native cryptography and process metrics. |
| [Companies, delegated access and sites](verification/organization.md) | Check company boundaries, temporary access, staffing and site visibility. |
| [Workspace and self-service](verification/workspace.md) | Verify forms, account changes, attachments, navigation and customer access. |
| [Subject resolution](verification/subject-resolution.md) | Check ID and email selection, page boundaries and the visibility of personal data. |
| [Identity, integrations and external APIs](verification/provisioning.md) | Exercise SCIM, TM Forum resources, connectors and subscription delivery. |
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
| [Blast radius targets](verification/blast-targets.md) | Bound the number and size of targets before following dependencies. |
| [Service maps and shared infrastructure](verification/topology.md) | Check service membership, dependency forecasts, shared evidence and reliability. |
| [Parallel monitoring and connections](verification/parallel.md) | Compare independent observations and test topology under different evidence policies. |

The [revision model](../tests/state/revisions.blood) reopens the serialized partition and runs the command boundary for each edge. Rejected transactions discard the working copy. The [database tests](../tests/database.blood) separately exercise persistent commits and rejection through SQLite.

The contributor package’s [changelog model](../.agents/skills/tests/guides/changelog.blood) exercises the [PR check](../.agents/skills/changelog.blood) against a fixed base. Across 14 edits and 196 transitions, only a new or revised Unreleased bullet passes. The model covers malformed sections, duplicate or moved text, whitespace, older releases, rejection and retry. It excludes Git checkout behavior, general Markdown rendering and whether the entry accurately describes the change.

## Adding a state check

The [work filter example](../tests/state/work_filters.blood) compares expected results with actual command responses and checks both partitions after a retry. Its [index entry](verification/collection.md) gives the finite scope and exclusions. The [proof check](../.agents/skills/review-architecture/proofs.blood) reports missing calls in an exploration; only executing the model tests its assertions.
