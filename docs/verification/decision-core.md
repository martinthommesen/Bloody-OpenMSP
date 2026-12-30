# Verify service decisions

[Run the walkthrough](../service-decisions.md) · [Read the contracts](../reference/decision-core.md) · [See the design](../adr/0005-service-decisions.md) · [Local results and screenshots](decision-run.md)

Use [Blood 0.0.23](../toolchain.md) on a disposable checkout. From the repository root, run the integrated case first. The second command includes generated examples, so let Blood choose its engine. Require a nonempty exhaustive proof for each native model and check that nothing was skipped or refused.

```sh
blood test tests/decisions/integrated --engine native
blood test tests/decisions
blood test tests/state/decisions --engine native
blood run .agents/skills/check.blood
```

The [fixture](../../tests/decisions/integrated/fixture.blood) uses the ordinary approval, handover, subscription and agreement commands. The [server test](../../tests/decisions/integrated/server.blood) puts all five reviews in the same encrypted store. It reads the supplier receipt reference as the provider and checks that the customer cannot see it in the workspace, RPC list, renewal detail, sync snapshot, deltas or versioned download.

The test exercises the workspace as two customers, submits a signed challenge, retries the confirmation and rejects a stale form. It checks two worker cycles, reopened data and the journal. The timer assigns a reviewer to the other site without approving its silent period.

The [two-purchase workspace test](../../tests/decisions/period/assignment.blood) proposes the same period on two activations. It checks each queue entry, the link to the current assignment, the review history and the signed confirmation. After the buyer approves the second proposal, reopening the store must show the first still awaiting approval.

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

The checks call the production transition or projection rule. Counts are states and generated edges in each finite space. The model scope excludes arbitrary network failures, calendar ranges and organizational policy outside the named inputs.

| Model | Bounds and invariant | Additional exclusions |
| --- | --- | --- |
| [Audience](../../tests/state/decisions/authority.blood) | 64 states, 512 edges. Four role groups and four rights bits are checked against every decision kind and registered decision operation. Customer rights never confer an operator action or authority to export. Each operation checks the ordinary and reconciliation boundaries at revisions 511, 512, 703 and 704. | Actual directory validity, assignment times and site grant chains |
| [Availability evidence](../../tests/state/decisions/period/evidence.blood) | 242 states, 5,566 edges. Eleven report variants on each side and two grids cover a quiet service, different losses, missing samples, gaps, noise, stale data and a denominator mismatch. No unsupported pair yields a determination. | Other interval sets, lengths and evidence provenance |
| [Source revisions](../../tests/state/decisions/period/provenance.blood) | 54 states, 540 edges. Cross three source roles on each side, three revision orders and a change of window. Only an unchanged notice can repeat a revision. No reference can change roles. | Arbitrary interval lengths and source authenticity |
| [Period lifecycle](../../tests/state/decisions/period/stages.blood) | 14 states, 196 edges. Fourteen signals cover decisions, corrections and repair. Corrections preserve open repairs. A credit proposal follows a reviewed finding. | Live work records, agreement and amount validation |
| [Period scope](../../tests/state/decisions/period/scope.blood) | 32 states, 1,024 edges. Twelve proposals cross identical, partially overlapping and adjacent two-day periods with two subscriptions and a pending or declined first schedule. The pending schedule blocks overlap on its own subscription. Twenty retries cross five remaining grants and both votes with and without a credit rule. Only sufficient current rights allow recovery. The [command cases](../../tests/decisions/period/scope.blood) check unchanged history, reject reuse of either the supplier event or its evidence across purchases and accept a distinct claim. | Other terms and agreement revisions, arbitrary grant chains, disk I/O and concurrent writers |
| [Period assignment](../../tests/state/decisions/period/assignment.blood) | 8 states, 36 edges. A provider, buyer, signatory without billing and subscriptions-only reader inspect one approved period before and after release. The list, detail and both decision revisions retain the original activation ID and version for authorized readers. A subscription alone gives no period access. Customer reads exclude private scope and supplier evidence. The signatory sees no credit amounts. Reads and denials leave the partition unchanged. | Other grant combinations, reassignments, concurrent writes and browser rendering |
| [Challenge deadline](../../tests/state/decisions/period/deadlines.blood) | 18 states, 126 edges. Pending, approved and declined schedules cross a response bit and three clock positions. Only an approved, unanswered review becomes due. | Worker scheduling, arbitrary clock jumps and delivery of notices |
| [Worker counts](../../tests/state/decisions/period/tick.blood) | Eight states and 24 edges cross the instants just before and at a review deadline and sample expiry, with or without a reload before retry. One new assignment and one changed impact each count once. An immediate retry preserves the partition and adds no journal entries. | Other timer actions, concurrent workers, disk I/O and arbitrary times |
| [Finance](../../tests/state/decisions/finance.blood) | 9 states, 72 edges. Eight signals cover approval, refusal, cancellation of a pending proposal, export authority, uncertainty, acknowledgement, rejection and settlement. An uncertain export cannot be reissued or settled. | Exact amounts, invoice identity and external accounting behavior |
| [Reduction review](../../tests/state/decisions/adjustment_authority.blood) | 12 states, 60 edges. For one approved fee reduction, cross three owner identities with a live or revoked buyer grant and two finance choices. Check the detail view, workspace choices and command together. Only the independent owner can decline. Authorization also requires the live grant. A refusal preserves both partitions. A corrected review and its retry produce one revision. Compare the choices and alerts at revisions 511 and 512. At 512 the workspace explains the limit and closes both choices. | The model varies the revision without building the history. Separate tests cover [credit reductions](../../tests/decisions/reconciliation.blood), [invalid votes and refused edits at 512](../../tests/decisions/adjustment.blood) and [receipt reconciliation at 513 and 514 after a full history](../../tests/decisions/period/limits.blood). Other grant changes, browser submission, concurrent writes and external accounting are outside the model. |

The [generated period test](../../tests/decisions/period/generated.blood) checks comparison before display rounding, integer amounts and eligible units. The [workspace guide](workspace.md) covers navigation, return links, roles and form review. The [registry test](../../tests/state/reference.blood) checks every documented command name and route. These checks complement direct use of the CLI, browser and worker.
