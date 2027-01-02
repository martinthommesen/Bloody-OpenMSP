# Verify service decisions

[Run the walkthrough](../service-decisions.md) · [Read the contracts](../reference/decision-core.md) · [See the design](../adr/0005-service-decisions.md) · [Local results and screenshots](decision-run.md)

Use [Blood 0.0.30](../toolchain.md) on a disposable checkout. From the repository root, run the integrated case first. The second command includes generated examples, so let Blood choose its engine. Require a nonempty exhaustive proof for each native model and check that nothing was skipped or refused.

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
| Decision priority and header | [Priority, exact deadline, stale and corrected period cases](../../tests/decisions/period/priority.blood) seed one overdue response behind 20 completed decisions for provider and customer, preserve filters and history, and retain both calculations with separate finance. | Human comprehension, assistive-technology behavior and observed time to identify the next action; use the [walkthrough protocol](decision-walkthrough.md) and empty [observation sheet](../../evidence/decision-walkthrough/observations.json) |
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
| [Reduction review](../../tests/state/decisions/reduction.blood) | Fee and credit corrections × three finance actors × seven buyer records (42 states, 294 transitions). Only an independent actor may consider an approved reduction. [Command cases](../../tests/decisions/period/reduction.blood) distinguish stale approval from missing authority, and [purchase tests](../../tests/decisions/period/purchases.blood) check schedule retries and buyer confirmation. | Grant changes beyond the tested revocation, delivery to accounting or actual payment |
| [Period purchase](../../tests/state/decisions/period/purchase.blood) | Same, overlapping or adjacent two-day windows × two subscriptions × pending or declined; approved or declined retries × credit on or off × five replacement grants (32 states, 1,024 transitions). Each check starts from a fresh copy of the two purchases. | Arbitrary windows, multiple concurrent edits or evidence of collection |
| [Signed activation](../../tests/state/decisions/period/readers.blood) | Switch between staff, buyer, witness and subscriber before or after withdrawing the activation (8 states, 36 transitions). The live version advances; the list, detail and both history entries retain the reviewed version within each reader's rights. | Reassigning the delivery or withdrawing several activations at once |
| [Period lifecycle](../../tests/state/decisions/period/stages.blood) | Decisions, corrections and repair: corrections preserve open repairs; a credit proposal follows a reviewed finding. | Live work records, agreement and amount validation |
| [Challenge deadline](../../tests/state/decisions/period/deadlines.blood) | Pending, approved and declined schedules with and without a response at the deadline: only an approved, unanswered review becomes due. | Worker scheduling, arbitrary clock jumps and delivery of notices |
| [Worker counts](../../tests/state/decisions/period/tick.blood) | Before and at a review deadline and sample expiry, with or without a reload before retry: one new assignment and one changed impact each count once; an immediate retry preserves the partition and adds no journal entries. | Other timer actions, concurrent workers, disk I/O and arbitrary times |
| [Finance](../../tests/state/decisions/finance.blood) | Approval, refusal, cancellation of a pending proposal, export authority, uncertainty, acknowledgement, rejection and settlement; an uncertain export cannot be reissued or settled. | Exact amounts, invoice identity and external accounting behavior |
| [Decision priority](../../tests/state/decisions/priority.blood) | 32 states, 224 edges. Four action states cross overdue, due-now and dated bits. Actionable work keeps the 0 to 3 priority band, due waiting work uses 4 to 5, future waiting uses 6, and held and read-only share 7 so previous update order remains. | Real decision records, clock jumps and audience projections |
| [Decision order](../../tests/state/decisions/priority.blood) | 121 states, 2,662 edges. Two positions cross 11 review keys covering action priorities, deadlines, update times and IDs. The comparator agrees with independent ranks, respects exact ties and is transitive over all triples. Deadline ordering applies only through priority 5. | Arbitrary record counts, page boundaries and string collation outside the named keys |

The [generated period test](../../tests/decisions/period/generated.blood) checks comparison before display rounding, integer amounts and eligible units. The [workspace guide](workspace.md) covers navigation, return links, roles and form review. The [registry test](../../tests/state/reference.blood) checks every documented command name and route. These checks complement direct use of the CLI, browser and worker.

The priority and order models call the production `decision_review_priority` and `decision_order` rules. The behavior test checks the public list/detail projections, exact deadline boundary, deterministic paging, preserved filters, separate chronological history and unchanged state after refusal. Layout assertions in Blood tests are source-level checks only; they do not establish observed operator or customer comprehension, keyboard order, focus visibility or assistive-technology behavior. Record those human acceptance observations separately with the [walkthrough protocol](decision-walkthrough.md); the checked-in [observation sheet](../../evidence/decision-walkthrough/observations.json) has no participants.
