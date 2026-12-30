# Check support before writing a case

From the checkout root, run the [reporter scenarios](../../tests/support/availability.blood) with automatic engine selection for the generated version checks. Then run the [availability model](../../tests/state/support/availability.blood) and the surrounding case checks.

```sh
blood test tests/support/availability.blood
blood test tests/state/support/availability.blood --engine native
blood test tests/state/support/workspace.blood --engine native
blood test tests/state/support/authority.blood --engine native
blood test tests/support/customer.blood
blood test tests/workspace/cases/inbox.blood
```

Require zero skips and refusals. Save the replay token from any generated failure. Require a nonempty exhaustive `Proved` result for each model.

## What to check

[GetSupportCoverage](../reference/agreements.md#getsupportcoverage) and [RequestServiceSupport](../reference/assurance.md#requestservicesupport) use the same [reporting decision](../../domains/support/availability.blood) for one selected delivery and duty. The scenarios check ordinary coverage reads, incomplete options, delivery versions, missing terms and two services at one site. An authorized client gets the same refusal for a missing delivery and one outside that site.

The [command checks](../../tests/commands.blood) compare both the tenant and provider directory after a refusal. A declined first assignment leaves direct support possible. Replacing the sign-off for an accepted assignment blocks that delivery until its acceptance is current.

The [workspace form](../../workspace/components/cases/report.blood) asks for a choice when two duties apply. Withdrawing sign-off after opening the form must hide the composer on the next visit. Submitting the old form must give contact guidance without displaying the draft or internal evidence. The scenario reopens the simulated store to compare the whole tenant partition before and after refusal. Revoking site access must also block the old form.

For a related report, the scenario selects `Repair HVAC` and submits the duty returned by the checked form. The saved case must keep the exact label and the link to the monitored incident. Another support reader at the same site must get 404 for that private case. Repeating the submission must return the same location and leave the stored tenant unchanged.

## Finite scope

`ReportAvailability` expects **9 states and 24 transitions per run**. The first run uses `repair`. The second publishes an additional duty and selects `Repair HVAC`. Each action starts from a serialized tenant partition and runs the production command through its authorization and receipt checks. One requester, one directly supported delivery, one selected duty and one request key are fixed at a single instant.

- Check or submit at any point. From the signed state, withdraw sign-off or revoke the grant. After withdrawal, restore sign-off through a fresh review and approval.
- A read leaves the partition unchanged. A new submission without sign-off fails without adding work, a binding, a page, a conversation or a receipt. A successful submission, including one after recovery, creates one private report, one message, one linked internal incident, one binding and one receipt.
- With the site grant intact, an exact retry can still return a saved case after sign-off is withdrawn. Losing the grant blocks both the availability check and replay.

The model excludes concurrent writers, advancing time, commercial changes, other tenants and real notification delivery. The [case and agreement checks](agreements.md#support-customers-and-deliver-notices) cover additional audiences and conversations.
