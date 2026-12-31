# Verify service decisions

[Run the walkthrough](../service-decisions.md) · [Read the contracts](../reference/decision-core.md) · [See the design](../adr/0005-service-decisions.md) · [Local results and screenshots](decision-run.md)

Use [Blood 0.0.23](../toolchain.md) on a disposable checkout. From the repository root, run the integrated case first. The second command includes generated examples, so let Blood choose its engine. Require a nonempty exhaustive proof for each native model and check that nothing was skipped or refused.

```sh
blood test tests/decisions/integrated --engine native
blood test tests/decisions
blood test tests/state/decisions --engine native
blood run .agents/skills/check.blood
```

The [fixture](../../tests/decisions/integrated/fixture.blood) uses the ordinary approval, handover, subscription and agreement commands. The [server test](../../tests/decisions/integrated/server.blood) puts all five reviews in the same encrypted store. It exercises the workspace as two customers, submits a signed challenge, retries the confirmation and rejects a stale form. It checks the RPC list, sync snapshot, deltas, versioned download, two worker cycles, reopened data and journal. The timer assigns a reviewer to the other site without approving its silent period.

The [replacement handover](../../tests/decisions/integrated/onboarding.blood) starts with the approved lead decision. Withdraw the customer handover and try every proposal with its earlier scope. The original takeover remains readable. A new lead vote, independent customer acceptance and delivery activation are all necessary before fresh choices return.

The [authority cases](../../tests/decisions/integrated/authority.blood) withdraw access between decisions, change an operator assignment and inspect a private supplier event from the customer side. The [atomicity case](../../tests/decisions/integrated/rollback.blood) introduces a revision collision in a disposable store. Compare the complete persisted partition before and after rejection. Submit the same receipt twice on an intact store and require exactly one accounting event after reopening.

## Acceptance matrix

| Capability | Evidence to inspect | What the local check cannot establish |
| --- | --- | --- |
| Period review | [Three sites](decision-carrier.md), [quiet and missing reports](../../tests/decisions/period/absences.blood), [two calculations](../../tests/decisions/period/comparison.blood), [term changes and upstream standing](../../tests/decisions/period/boundaries.blood), [historical coverage](../../tests/decisions/period/history.blood), [notice revisions](../../tests/decisions/period/provenance.blood), [reconciliation at the revision limit](../../tests/decisions/period/limits.blood), [reopened work](../../tests/decisions/period/repair.blood) and [frozen line](../../tests/decisions/period/credit.blood) | Actual service performance, legal entitlement or payment |
| Service change | [Transfer scenarios](decision-transfer.md) compare old and incoming lines, exercise support, keep a contingency and present the original charges to a separate reviewer. | Transfer of operational control or credentials |
| Supplier commitment | [Renewal scenarios](decision-renewals.md) check protected seats, ambiguous feeds, deadlines, acknowledgement, independent observation and read-only service promise replay. | Supplier availability, cancellation or savings |
| Supplier exit | [Continuity scenarios](decision-transfer.md) reconstruct an authorized packet, record gaps, assign corrective work and retest against the clock. | A live switchover or certification of resilience |
| Outcome | [Outcome scenarios](decision-outcome.md) keep one obligation across retries and rework. [Adjustments](../../tests/decisions/adjustment.blood) require fresh authority. [Reconciliation](../../tests/decisions/reconciliation.blood) preserves the journal, invoice and original amount. | Independent quality of a real provider, a final invoice or release of funds |

## Finite bounds

The checks call the production transition or projection rule. The model scope excludes arbitrary network failures, calendar ranges and organizational policy outside the named inputs.

| Model | Bounds and invariant | Additional exclusions |
| --- | --- | --- |
| [Audience](../../tests/state/decisions/authority.blood) | Four explicit parties (Customer, CompanyAdmin, Desk and Finance) with four independent rights flags are checked against every decision kind and registered decision operation. Customer rights never confer an operator action or authority to export. Each operation checks the ordinary and reconciliation boundaries at revisions 511, 512, 703 and 704. | Actual directory validity, assignment times and site grant chains |
| [Availability evidence](../../tests/state/decisions/period/evidence.blood) | Report variants on each side cover a quiet service, different losses, missing samples, gaps, noise, stale data and a denominator mismatch; no unsupported pair yields a determination. | Other interval sets, lengths and evidence provenance |
| [Source revisions](../../tests/state/decisions/period/provenance.blood) | Source roles, revision orders and a change of window: only an unchanged notice can repeat a revision; no reference can change roles. | Arbitrary interval lengths and source authenticity |
| [Period lifecycle](../../tests/state/decisions/period/stages.blood) | Decisions, corrections and repair: corrections preserve open repairs; a credit proposal follows a reviewed finding. | Live work records, agreement and amount validation |
| [Challenge deadline](../../tests/state/decisions/period/deadlines.blood) | Pending, approved and declined schedules with and without a response at the deadline: only an approved, unanswered review becomes due. | Worker scheduling, arbitrary clock jumps and delivery of notices |
| [Worker counts](../../tests/state/decisions/period/tick.blood) | Before and at a review deadline and sample expiry, with or without a reload before retry: one new assignment and one changed impact each count once; an immediate retry preserves the partition and adds no journal entries. | Other timer actions, concurrent workers, disk I/O and arbitrary times |
| [Finance](../../tests/state/decisions/finance.blood) | Approval, refusal, cancellation of a pending proposal, export authority, uncertainty, acknowledgement, rejection and settlement; an uncertain export cannot be reissued or settled. | Exact amounts, invoice identity and external accounting behavior |

The [generated period test](../../tests/decisions/period/generated.blood) checks comparison before display rounding, integer amounts and eligible units. The [workspace guide](workspace.md) covers navigation, return links, roles and form review. The [registry test](../../tests/state/reference.blood) checks every documented command name and route. These checks complement direct use of the CLI, browser and worker.
