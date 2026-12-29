# Verify scheduled approval decisions

The [interactive schedule](workloads.md#execute-with-the-scheduled-authority) assigns four administrator votes per 400 offers. Each vote decides one real request for five minutes of support access. Run the [scenarios](../../tests/qualification/approval.blood) and [finite model](../../tests/state/qualification/approval.blood) from the checkout root.

```sh
blood test tests/qualification/approval.blood tests/state/qualification/approval.blood --engine native
```

## Prepare one review per offer

Use a disposable store and synthetic identities. Install the scheduled company and operator shift before measurement. Use the [approval adapter](../../adapters/qualification/approval.blood) from the in-package Blood harness.

1. Call `install_workload_approval(path,secret,plan,slot)?` for a scheduled `DecideApprovalRequest` offer. Keep the returned binding with that offer. Account for setup separately.
2. The operator reads [current support terms](../reference/organization.md#getsupportaccess). The company must use customer lockbox review and allow at least 300 seconds. The fixture leaves company policy unchanged.
3. A requester [opens an incident](../reference/workspace.md#createworkitem). A distinct operator [requests access](../reference/organization.md#requestjitelevation) for that incident. Each offer has its own operator because one person can hold only one pending request or active lease per company.
4. The scheduled customer administrator [reads the approval](../reference/automation.md#getapprovalrequest). The adapter checks the ticket, operator, policy, requested duration, exact payload digest, version and pending status. A previously voted or edited request cannot supply a fresh offer.

Prepare each proposal close enough to dispatch for the administrator to vote **before the 900-second review deadline**. Preparing an entire hour at once can expire later reviews. Record setup work that overlaps a run. Never move an offer's due time to hide late preparation.

## Measure one decision

Build `workload_approval_call(plan,slot,review)?`. Retain its principal, operation and complete input for retries. Dispatch that one [decision](../reference/automation.md#decideapprovalrequest) through `run_command`. An owner cannot substitute for the scheduled administrator.

Count success only if `workload_approval_result(plan,slot,review,reply)?` confirms the approved revision, one independent vote on the reviewed payload, satisfied quorum and matching audit position. Verify the operator's active lease separately after the vote. An exact retry returns the original decision even after access expires. Recheck access before using it. A changed vote under the same key must fail.

## Evidence and limits

The native scenarios prepare all four reviews for one Small customer, retry setup, reject a swapped binding and an owner, then reread the pending request and operator state after self-review and a wrong digest fail. They compare store inspections across refusals and retries, check the grant expires after 300 seconds and reject replies with false quorum or the wrong voter.

Require a nonempty exhaustive `Proved` result for 4 states and 17 generated edges. The model uses the first scheduled approval in a concentrated Reference block with seed 42. It exercises approval, refusal and a fresh fixture from pending, granted, declined and expired states. Pending reviews also face self-review, stale version, changed digest, a reduced policy limit and exclusive expiry. It compares real command effects, including the lease, against the expected outcome and requires unchanged state on rejection and replay. The model excludes concurrent reviewers, process failure, delivery to external systems and throughput.
