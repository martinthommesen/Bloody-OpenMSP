# Outcome verification

[Verification guide](../verification.md) · [Outcome command contracts](../reference/decision-outcome.md)

From the checkout root with Blood 0.0.23, run the [outcome scenarios](../../tests/decisions/outcome/) and the [finite model](../../tests/state/decisions/outcome/unit.blood).

```sh
blood test tests/decisions/outcome tests/state/decisions/outcome
blood test tests/state/decisions/outcome --engine native
```

The model requires a nonempty `Proved` verdict, **600 states and 10,800 generated edges**. It varies five attempt kinds, five evidence sets, three work states, four clock boundaries and two approval conditions. Each state exercises the production proof calculation and transition rules for approval, attempts, verification, acceptance, proposal, authorization eligibility and rework. Only complete, current proof after manual or workflow completion may advance a charge. The two-effect case checks a 10-second rework window and 30-second proof lifetime. A later positive observation cannot override a contradiction in the same attempt.

Each state also checks whether the current scope permits acceptance. Replacing that scope removes the actions for a new attempt, proof, acceptance and rework. The model treats authority as a current or revoked input. It excludes directory lookup, cryptographic seals, transport, concurrent database writers, unbounded histories and external accounting.

The same 600 states exercise the customer report. Handover and assignment return must each appear once, in either order. Each row must show its own decision revision or a dash when that effect lacks evidence. The synthetic witness and private source references must stay out of that report. Screen layout needs a browser check.

Open the [phone view](images/outcome-review.png) and compare it with the provider’s **Service outcome** page. At 390 pixels wide the labels sit beside their values. At 1440 pixels each observation occupies a single row. Follow each link under **Private draft from the local assistant** as a provider. Check that it highlights the matching attempt or observation. Sign in as the customer and confirm the observations remain visible without the private links or costs.

[Permission and refusal tests](../../tests/decisions/outcome/guards.blood) use real grants, a revoked operator assignment and public commands. [Generated cases](../../tests/decisions/outcome/proof.blood) vary observation delay, finality and freshness across exact second boundaries. [Workspace tests](../../tests/decisions/outcome/workspace.blood) submit the form schema, check role-specific choices and inspect the rendered customer and staff reports. [Action checks](../../tests/decisions/outcome/freshness.blood) compare both roles after a purchase changes or accounting rejects an export. They also exercise expired proof after acceptance and the approval path after rework.

## Replay the synthetic departure

The [departure scenario](../../tests/decisions/outcome/departure.blood) starts with an accepted GBP service and its active customer duty. Use the [fixture](../../tests/decisions/outcome/fixture.blood) for exact calls. All identifiers and observations are synthetic.

1. An owner binds an active incident to the service and proposes a GBP 45 unit with two effects, a 60-second rework window and a 300-second evidence lifetime. A customer reviewer approves it.
2. A technician reports a 37p AI handoff, an assertion and a retry. No proof is eligible. After the incident is resolved, a 19p workflow attempt still needs independent checks.
3. A witness confirms handover and reports a missing assignment. The contradiction survives the waiting period. The customer requests rework and staff reopen and resolve the original incident.
4. A manual attempt and two independent checks restart the window. The customer sees GBP 45 and both findings. Staff see 56p of costs and source links. Reload the saved partition and accept at the exact window boundary.
5. A separate operator proposes GBP 45. A second proposal fails. Reopening and resolving the work in the same second also blocks authorization on a pending proposal. Rework and new proof recover the same decision ID and leave the original revision intact.
6. In the separate authorization case, the finance owner checks the GBP 45 proposal. Expired proof, revoked approval, the wrong amount and a non-owner all fail. The authorized export pins the completed incident revision. Repeating the successful request leaves the journal unchanged.

The human reporting a synthetic observation is responsible for its truth. This workflow checks identity, independence, scope, revision, freshness and chronology. It has no external source connector, live language model, account management or payment capability.
