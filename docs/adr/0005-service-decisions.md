# Keep a decision history for each accepted service obligation

A carrier reports a circuit outage. One store lost service, a warehouse ran on backup and a clinic supplied no reading. The three buyers need separate explanations. The provider may have one claim against its supplier. A repaired circuit settles none of those questions.

## Decision

Use the [existing service boundaries](0003-service-boundaries.md) and [application transaction](0004-command-orchestration.md). A **service decision** is a review of one obligation. It pins a delivery, a purchased item, a customer duty and their effective revisions. The activation and accepted support handover give the decision its service identity. An alias, replacement or invoice never assigns that identity. The readiness domain owns the approval chain, including any required onboarding review.

- The provider selects a current scope. The server resolves the service graph, signed support, subscription term and applicable agreement clause in one tenant. It checks the selected revisions again on submission. A changed term requires a new interval or a fresh review.
- Each command decodes a typed action. A common handler checks the actor, site rights, version, review token and current scope. Domain rules check independence, evidence and permitted transitions. A receipt can report an old acknowledgement after another transition. It cannot reinstate authority. A stale scope remains readable for correction and reconciliation.
- Save the current decision and an immutable revision together with the command receipt and audit changes. Give the business obligation a stable identity that also rejects duplicates under a fresh request key. Keep input chronology separate from the facts inferred at review time.
- Project customer details from an allowlist on each read, including history and portable extracts. A company administrator can be a buyer. That role alone conveys no access to supplier terms, costs or provider notes. A portable extract has a named purpose and scope. Revocation cannot recall a downloaded copy.
- Keep supplier effects and customer charges separate. The owner authorizes a specific financial proposal. A receipt describes what another system acknowledged. Settlement needs its own evidence. Preserve the issued statement and all earlier amounts. Offline exercises write no vendor accounts or ledger entries.

A single generic workflow editor would allow transitions that make sense for one obligation and are unsafe for another. Five independent queues would repeat the revision and audience rules. Use one service history and keep the five sets of transition rules typed separately. Retaining bounded revisions costs additional space in each encrypted tenant partition. This design targets small synthetic evaluations.

## Verification

Use the [acceptance scenarios](../service-decisions.md) on a new disposable store. Compare the same decision as an operator, customer and finance owner. Revoke a grant before retrying, change a term before authorizing, lose a reply and reopen the store. Check that a second service can reuse a supplier event without creating a second claim. Exercise the same process for an offboarding service whose acceptance depends on independent proof.
