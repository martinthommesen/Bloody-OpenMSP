# Exercise scheduled team edits

Use the [team fixture](../../adapters/qualification/teams.blood) for interactive [SetTeamMember](../reference/organization.md#setteammember) offers. An administrator reverses the lead flag of one existing operator. This keeps membership count and the command path fixed when more requests land on one company. Adding and removing responders, directory provisioning and on-call escalation are separate workloads.

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

```sh
blood test tests/state/qualification/teams.blood --engine native
blood test tests/qualification/teams.blood
```

## Install and prepare

1. Choose a [schedule](workloads.md#select-the-load) and install its synthetic companies with `install_workload_company(path,secret,plan,customer,start)?`. Use a fresh isolated store per run. Keep company and team setup outside the measured offers.
2. Install one local team per site. For each zero-based index below `plan.shape.records / 100`, keep the `InstalledTeam` returned by `install_workload_team(path,secret,plan,customer,index)?`. The administrator [creates the team](../reference/organization.md#upsertteam) at revision 1 and installs the company's operator as its sole responder at revision 2. The two setup commands have separate retry keys. Repeating setup reads the current roster after replaying the original receipts. It preserves later leadership changes and fails if the responder has left.
3. For a scheduled `.Team(index)`, retrieve the binding by company and index. Call `prepare_team_member(path,secret,plan,slot,team)?` once for the intent. It checks the exact slot, reads the team through [ListTeams](../reference/organization.md#listteams) and captures the revision, store epoch and minimum sequence. The returned `TeamOffer` holds the original row and a `call` with the administrator, operation and input.
4. Dispatch `offer.call` at the scheduled time, preserving the [scheduled authority](workloads.md#execute-with-the-scheduled-authority). Reuse the exact prepared call after a lost response. Preparing again can invert the intended edit. If another edit won the revision race, keep that conflict in the results.

## Confirm the effect

Pass the response to `confirm_team_member(path,secret,offer,reply)?`. This opens a fresh read of the selected team. Count preparation and confirmation reads in resource costs. A replay, either read and the setup commands earn no additional business credit.

| Result | Interpretation |
| --- | --- |
| `.Verified(1)` | The reply and live row agree on one new revision with only the intended leadership change and edit metadata. The reply's sequence advanced in the same store and agrees with the audit seal. |
| `.Verified(0)` | The revision advanced but the role stayed the same. Count a no-op miss. |
| `.Unresolved` | A later revision superseded the saved reply before confirmation. The current roster alone cannot establish the earlier effect. |
| `.Incorrect` | The reply or current evidence is missing, malformed or inconsistent. Investigate before using the results. |

A failed read propagates its error. Keep the intent unresolved until an authorized check succeeds. Use the [outcome reducer](outcomes.md#choose-the-final-evidence) once per slot. The comparison checks the receipt's reported sequence and hash format. A full journal and store verification remains a separate step.

## Reproduce a hot team

Use Medium, one hour, seed 214. Interactive indices 188 and 225 select team 36 at 1,880,471 and 2,252,518 microseconds. With concentration both select customer 15. Prepared in sequence, they promote and then demote the same operator. Prepared together, the second carries the stale revision and must fail unchanged after the first commits. The distributed pair promotes the operators of customers 18 and 27 independently.

## What the checks establish

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Team offer](../../tests/state/qualification/teams.blood) | Small distributed, one hour, seed 42. Indices 29 and 32 select team 20. Two initial leadership states, seven attempts and an optional in-memory partition round trip give 28 states and 252 transitions. Check exact replay, stale revisions, unauthorized roles, changed retry input, no-op writes, wrong replies and misplaced bindings. Preserve one responder and credit only the confirmed role change. | Concurrent writers, durable restart, other teams, other seeds and throughput |

The [behavior tests](../../tests/qualification/teams.blood) exercise the encrypted command store with a simulated clock and filesystem. They compare snapshots, receipt and journal counts, paired placements, resumed setup and conflicting retries. Generated cases check the installation bounds across tiers. These checks establish no service-level or capacity result.
