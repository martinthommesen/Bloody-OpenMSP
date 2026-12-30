# Check support before writing a case

From the checkout root, run the [reporter scenarios](../../tests/support/availability.blood) with automatic engine selection for the generated version checks. Then run the [availability models](../../tests/state/support/availability.blood) and the surrounding case checks.

```sh
blood test tests/support/availability.blood
blood test tests/state/support/availability.blood --engine native
blood test tests/state/support/workspace.blood --engine native
blood test tests/state/support/authority.blood --engine native
blood test tests/agreements/clocks.blood tests/state/duties/zones.blood --engine native
blood test tests/support/customer.blood
blood test tests/workspace/cases/inbox.blood
```

Require zero skips and refusals. Save the replay token from any generated failure. Require a nonempty exhaustive `Proved` result for each model.

## What to check

[GetSupportCoverage](../reference/agreements.md#getsupportcoverage) and [RequestServiceSupport](../reference/assurance.md#requestservicesupport) use the same [reporting decision](../../domains/support/availability.blood) for one selected delivery and duty. The scenarios check ordinary coverage reads, incomplete options, delivery versions, missing terms and two services at one site. An authorized client gets the same refusal for a missing delivery and one outside that site.

The [command checks](../../tests/commands.blood) compare both the tenant and provider directory after a refusal. A declined first assignment leaves direct support possible. Replacing the sign-off for an accepted assignment blocks that delivery until its acceptance is current.

The [workspace form](../../workspace/components/cases/report.blood) asks for a choice when two duties apply. Withdrawing sign-off after opening the form must hide the composer on the next visit. Submitting the old form must give contact guidance without displaying the draft or internal evidence. The scenario reopens the simulated store to compare the whole tenant partition before and after refusal. Revoking site access must also block the old form.

For a related report, the scenario selects `Repair HVAC` and submits the duty returned by the checked form. The saved case must keep the exact label and the link to the monitored incident. Another support reader at the same site must get 404 for that private case. Repeating the submission must return the same location and leave the stored tenant unchanged.

A supplier schedule can depend on a saved [calendar](../../domains/agreements/coverage.blood) after its live copy is deleted. Withhold only that schedule’s time zone. The ordinary coverage view must remain identical. The checked view adds only `report_available: false` for the affected duty. Another duty stays available. Restore the zone and submit again with the same key.

Withdraw the customer agreement for `Repair HVAC` while the independent supplier promise remains active. The [submission](../../domains/support/intake.blood) must give the same 403, code and message whether the supplier zone is missing or restored. Check that neither the tenant nor the provider directory changes.

Withhold the zone for a saved **customer** calendar instead. Both [coverage reads](../../domains/agreements/customer.blood) must fail with HTTP 400, `invalid_argument` and `invalid time zone`. A fresh submission fails without saving. Restore the zone, compare the original targets and submit with the same key.

In the simulated workspace, open a related report for that duty. Check for provider guidance and **Change duty**, with no form for the report or internal calendar details. The link must preserve the site, delivery and related case. Choose the other duty and check that its form names that case. The tenant must remain unchanged and a viewer without support access must receive 403.

The workspace handles only the exact calendar refusal from the selected coverage query. Check that the same fault at duty listing, a different message, status or code, stale versions, denied access, storage errors and malformed replies still propagate.

## Finite scope

`ReportAvailability` expects **9 states and 24 transitions per run**. The first run uses `repair`. The second publishes an additional duty and selects `Repair HVAC`. Each action starts from a serialized tenant partition and runs the production command through its authorization and receipt checks. One requester, one directly supported delivery, one selected duty and one request key are fixed at a single instant.

- Check or submit at any point. From the signed state, withdraw sign-off or revoke the grant. After withdrawal, restore sign-off through a fresh review and approval.
- A read leaves the partition unchanged. A new submission without sign-off fails without adding work, a binding, a page, a conversation or a receipt. A successful submission, including one after recovery, creates one private report, one message, one linked internal incident, one binding and one receipt.
- With the site grant intact, an exact retry can still return a saved case after sign-off is withdrawn. Losing the grant blocks both the availability check and replay.

`ReportSchedule` requires **15 states and 48 transitions per run**. It exercises each of the same two labels with an independent supplier calendar pinned to `Etc/UTC`. Before or after saving a case, lose or restore the zone and withdraw customer coverage in either order. An eligible fresh submission with a missing zone returns 400. Once coverage ends, a fresh submission returns 403 regardless of the zone. Both refusals leave the store unchanged. A saved report remains retrievable on an authorized retry.

`ReportCalendar` requires **8 states and 24 transitions**. Each state renders the [case workspace](../../workspace/components/cases.blood) with production commands over an isolated transaction. Toggle the customer calendar’s zone, switch between `Repair HVAC` and `repair`, or switch between a reporter and a site viewer. The reporter can compose a request for the selected duty when its zone is available. Only the affected choice shows contact guidance when the zone is missing. A viewer cannot open either form.

Both calendar models supply the zone directly. They vary zone availability while the original sign-off and site grant are intact. All five runs exclude host time zone installation, concurrent writers, advancing time, purchase changes, other tenants and real notification delivery. The [case and agreement checks](agreements.md#support-customers-and-deliver-notices) cover additional audiences and conversations.
