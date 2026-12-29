# Service changes and supplier exit exercises

[Command contracts](../reference/decision-transfer.md) · [State checks](../verification.md)

## Acceptance criteria

A service decision concerns one purchased item on a signed, active delivery. The service, subscription, support agreement and existing cases retain their identifiers. Opening a change under a different role must never let a proposer sign off their own line.

* Take over two purchased items in one batch. Reconcile a staffed line with an open duty and exercise its support route before customer acceptance. Hold a line with missing coverage, double responsibility, an orphaned evidence link or an unmatched open case in a named contingency. Recheck the approved handover, active terms, current authority, roster and case revisions before relying on them.
* Compare both imported customer charges to the signed monthly amount. A separate finance owner must review differences. No line decision may start or stop a subscription, issue a bill, move money, send a page or assign a real case.
* Follow an accepted line through a routine change. Keep previous identifiers and sign-off evidence in history. Withhold private supplier identifiers, people, case correspondence and prices from the portable record. An unapproved, revoked, outdated or different line cannot supply a new exercise.
* Have an authorized alternate reconstruct the approved service, dependencies, next duty, outstanding work, evidence and escalation role on a server clock. Distinguish missing and tabletop steps from demonstrated ones. Require a separate reviewer, an assigned remedy and evidence before retrying any incomplete exercise. Preserve every attempt and release only a scoped decision for risk review.
* Reject wrong actors, obsolete review tokens, changed source evidence and repeated transitions without partial writes. Retry a committed request unchanged. Restore persisted state between commands.

The workflows use synthetic imports and local decision records. They make no external transfer and give no assurance of compliance, resilience or financial entitlement.

## Reproduce the decision checks

Run these commands from the repository root with Blood 0.0.23. Native tests exercise provider and customer decisions in the same tenant through `execute`. The form tests render workspace controls and submit an approval through the HTTP router on a simulated filesystem. Reopening the serialized partition checks command replay and exercise timing. Use the platform acceptance procedure for the persistent store, listener and worker.

```sh
blood test tests/decisions/transfer/routes.blood tests/decisions/transfer/change.blood tests/decisions/transfer/dates.blood tests/decisions/transfer/exit.blood tests/decisions/transfer/checks.blood tests/decisions/transfer/deadlines.blood tests/decisions/transfer/notes.blood tests/decisions/transfer/workspace.blood tests/state/decisions/transfer --engine native
blood test tests/decisions/transfer/generated.blood --engine vm --seeds 0:64
```

The [change scenarios](../../tests/decisions/transfer/change.blood) carry an open synthetic support case and compare two purchased items. A customer can accept the verified line and hold another in contingency. Compare the signed GBP 2,000 monthly price to an incoming GBP 2,050 charge. The finance owner must be independent of the signatories, proposer and both responders. The [date and cross-reference checks](../../tests/decisions/transfer/dates.blood) cover the effective second and a conflicting alias in another line of the same batch.

The [exit scenarios](../../tests/decisions/transfer/exit.blood) record a 61-second incomplete attempt, a correction and a second exercise at exactly the 60-second objective. The [packet checks](../../tests/decisions/transfer/checks.blood) distinguish the customer preview, alternate's running attempt and independent review. A case update invalidates the exercise packet.

The [form scenarios](../../tests/decisions/transfer/workspace.blood) check a signatory without billing access and follow the scoped portable record through a clean exercise. A padded vote must fail before the workspace signs a preview. A corrected vote must retain its exact reference and trimmed reason after reopening. An extra reference on confirmation must fail without a write. Retrying the signed confirmation must return the redirect without another write. The form decoder also distinguishes optional aliases, fresh evidence and literal answers. These checks exclude browser behavior and live network delivery.

The [deadline scenarios](../../tests/decisions/transfer/deadlines.blood) use an additional open case on the same service. A 60-second target pauses at one second in one run and at 61 seconds in another. The latter retains its overdue deadline. A calendar providing one minute a week cannot accommodate a full day of work in the forecast horizon. That missing forecast blocks a positive review.

## Finite proofs

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Service line decisions](../../tests/state/decisions/transfer/change.blood) | 13 states and 65 edges. Both clear and unresolved lines traverse every authorization, refusal, exercise, acceptance and contingency action, including retries. The production transition must require a prior authorized exercise and clear operational findings for acceptance. | Identity, grant expiry, source comparison, prices and command replay |
| [Transfer evidence](../../tests/state/decisions/transfer/notes.blood) | 48 states and 672 edges pair six commands with eight inputs. The six padded cases also exercise the workspace field decoder and corrected submission. Rejection must leave the tenant and directory unchanged. After correction with the same key, the current record and revision must retain the exact reference and checked text. Reloading the partition permits exact replay and rejects changed reason padding. [Command scenarios](../../tests/decisions/transfer/notes.blood) also check customer history and the risk download. | Other strings, concurrent revocation, process restart and network delivery |
| [Exit exercise decisions](../../tests/state/decisions/transfer/exit.blood) | 9 states and 72 edges. Complete and incomplete submissions, every decision stage, repeated steps and the correction cycle use the production transition. A positive decision requires consent and a complete current attempt. The phase check releases the exercise packet to the alternate only while running and the reviewer only on submission. Submitted states check the elapsed time label at 0, 1, 20 and 60 seconds. | Clocks, actual answer text, identity lookup, reviewer availability and exported content |
| [Outstanding deadlines](../../tests/state/decisions/transfer/deadlines.blood) | 16 states and 128 edges. Every pair of running, paused, overdue-paused and unforecastable clocks exercises the production deadline selector. A missing forecast blocks a definitive date. Otherwise a pause cannot hide a breach. | Calendar calculation, case updates, time zones and more than two clocks |

The [generated checks](../../tests/decisions/transfer/generated.blood) vary timestamps, staffing, counts and prices independently. They also cover absent, incorrect and tabletop answers. They complement the finite proofs and do not extend their bounds.
