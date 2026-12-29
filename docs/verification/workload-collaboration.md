# Confirm approval votes and incident broadcasts

Use the [confirmation adapter](../../adapters/qualification/collaboration_result.blood) after a [scheduled write](workloads.md#execute-with-the-scheduled-authority) returns. A vote must give the proposing operator the access that the administrator approved. A broadcast must reach just the participating requester, once.

Keep the original slot, fixture, principal, operation and input together through every attempt. Match the reply to that exact dispatch before calling the helpers. A broadcast reply describes the recipients but omits the submitted message and retry key. The reply alone cannot identify its offer.

## Check a vote

[Prepare one pending review per offer](workload-approval.md#prepare-one-review-per-offer). Vote before the 900-second deadline. Pass the retained review and reply to `confirm_workload_approval(path,secret,plan,slot,review,reply)?` while the five-minute lease is still active.

1. Check the approved revision, payload, independent customer vote and quorum. The company auditor reads the [journal entry](../reference/evidence.md#listauditentries) at the reported sequence. The entry must identify the administrator, command and approval.
2. The administrator [rereads the decision](../reference/automation.md#getapprovalrequest). The saved approval must match the full returned record.
3. The proposing operator [checks current access](../reference/organization.md#getsupportaccess). Check the policy, read permission and expiry exactly 300 seconds after the decision. The withdrawal token binds this grant to the original request. Another grant issued to the same operator in the same second can have the same expiry. Keep tokens and store keys out of reports.

## Check a broadcast

[Prepare one swarm per master company](workload-swarm.md#prepare-the-incidents) after installing both companies. Reserve its three tickets for the trial. Keep membership, consent and lifecycle fixed. Small keeps all three tickets local. Other sizes deliver to the next company, wrapping to index zero.

Pass the retained fixture and reply to `confirm_workload_swarm(path,secret,plan,slot,swarm,reply)?` for a broadcast. A list offer cannot earn broadcast credit.

1. Check both reported outcomes and the updated count. The master company's auditor checks the owner's committed broadcast ID. The owner [rereads both memberships](../reference/incidents.md#listswarmchildren).
2. Each ticket's requester [reads its public timeline](../reference/workspace.md#listtimelineentries). The master and opted-out child must have no entries. The participating child must have exactly one copy of the scheduled text with the correct incident, company, owner and broadcast time. Other scheduled messages can coexist on that child.
3. Use fresh tickets for each trial. One 20,000-slot interactive window spans at most 51 blocks of 400 offers, each with one broadcast. Each read requests up to 500 entries. A further page leaves delivery unresolved because it could hide a duplicate.

## Record one outcome

Record [one logical outcome](outcomes.md#choose-the-final-evidence) per slot, including any replay. `.Verified(1)` confirms one write. An expired grant or an incomplete delivery page yields `.Unresolved`. Contradictory evidence, a changed roster, a replacement grant or an extra copy yields `.Incorrect`. A failed application read propagates its fault. Withhold credit until the outcome is established.

Account for three verification reads per vote and five per broadcast, separately from the timed attempt. The audit query selects one entry but loads the complete company journal. It compares the entry hash with the reply and the recorded change. Source observations may advance past the committed position in the same store epoch. A peer has its own epoch and sequence. These reads use separate transactions. Keep the fixtures stable during confirmation.

## Reproduce the checks

Run from the checkout root.

```sh
blood test tests/qualification/collaboration_result.blood --engine native
blood test tests/state/qualification/collaboration_result.blood --engine native
```

The [native scenarios](../../tests/qualification/collaboration_result.blood) use an encrypted disposable store, simulated disk and simulated time. Small with seed 42 checks two reviews, replacement at the same instant, a missing store, and access at 299 and 300 seconds. Small and Medium with seed 1735 check offers 467 and 4909, peer suspension and recovery, duplicate delivery and public comments on excluded tickets. The scenarios compare snapshots across verification and replay.

Require a nonempty exhaustive `Proved` result for the [model](../../tests/state/qualification/collaboration_result.blood). Eleven vote observations and fourteen local delivery observations give 25 states and 317 transitions. Each family can retry any observation, including the original and exact replay. The model calls the application in memory and checks the production comparisons against altered seals, positions, grants, rosters, comments, private metadata and pagination. Only intact results and replays earn one write. The model excludes persistence, peers and simultaneous edits. These checks establish no capacity, crash-recovery or external delivery guarantee.
