# Compare one queue and a shared carrier outage

Use this proposed brief to decide what a second provider must be able to repeat. [#544](https://github.com/martinthommesen/Bloody-OpenMSP/issues/544) needs agreement before the two independent runs in [#624](https://github.com/martinthommesen/Bloody-OpenMSP/issues/624). The [decision map](https://github.com/martinthommesen/Bloody-OpenMSP/issues/543) remains open; the [qualification map](../msp-qualification.md) records current evidence and pending steps. Use the [decision record](queue-trial-decision.md) to hold unfilled slots, choose an outcome and keep the current hold explicit.

**No provider has agreed to this brief here.** All examples are invented. Keep the incumbent authoritative. Use isolated, disposable stores, synthetic records and offline peers. No outreach, live connections, customer notices or transfers of money are part of this exercise.

**Stop immediately** on unauthorized disclosure, any unaccounted migration record or irreversible loss of work. Stop both tools, retain the originals privately and record `disclosure`, `unaccounted` or `lost_work` on the affected row. Do not complete the remaining rows or publish details. The scorer suppresses rates for a stopped run. A safety stop holds the entire comparison.

## Before timing anyone

Select two unrelated providers operating different networks. Each needs an incumbent desk it can rehearse offline, a representative multi-company queue, a customer reviewer independent of the implementation lead, and someone able to check proposal and settlement evidence. A shared implementation team or a second run of the same network does not establish replication. Recruitment requires separate permission through an approved channel. Keep contact details, private configurations and all customer records out of the public record.

| Provider | Desk operator | Implementation lead | Customer reviewer | Finance reviewer | Review owner | Agreed brief |
| --- | --- | --- | --- | --- | --- | --- |
| A | Unfilled | Unfilled | Unfilled | Unfilled | Unfilled | Pending |
| B | Unfilled | Unfilled | Unfilled | Unfilled | Unfilled | Pending |

Before the first run each owner records privately the agreed cases, build commit, architecture, documented setup revision, incumbent version, input revisions, time limit per case, equipment, permitted aids and judging rules. Use the same build and setup instructions across providers. Record every deviation on the second network. A scorer observes without coaching. The reviewer of a task must be independent of its performer. Use role labels in the shareable record.

Give both tools equivalent sealed inputs with different synthetic identifiers. Freeze the [#622](https://github.com/martinthommesen/Bloody-OpenMSP/issues/622) [carrier network, agreements, operator and witness readings, changed input and answers](decision-carrier-answers.md) before opening either desk. Keep the answer key with the scorer. Alternate which tool goes first on each pair, including setup, and reverse the sequence for B. Use fresh copies for each pair, with the same evidence availability, authority and clock. Carry no edits or cached answers between variants.

Use a separate customer session for each site. Each reviewer sees only their authorized service and customer amount. An independent provider reviewer with the appropriate scope compares sites. Only authorized finance staff check private supplier claims. Check [what the buyer can see](../../tests/decisions/carrier/period.blood) before sharing evidence.

## What to observe

Each row starts when the observer reveals the same task and evidence to the performer. Stop at the verified outcome below or the pre-agreed timeout, whichever comes first. The cases cover the ninth-company outage ([#562](https://github.com/martinthommesen/Bloody-OpenMSP/issues/562)), escalation ([#621](https://github.com/martinthommesen/Bloody-OpenMSP/issues/621)), missed timer poll ([#604](https://github.com/martinthommesen/Bloody-OpenMSP/issues/604)), working backup, stale readings, late supplier reply and a disputed maintenance window. The incumbent column describes the matching task in its isolated training environment. OpenMSP links identify entry points or test fixtures. The separate fixtures below do not constitute a single preloaded nine-company installation. If a workflow cannot be presented in either tool, score it as unavailable. A developer test cannot substitute for a timed operator attempt.

| Case | Incumbent task | OpenMSP route | Scorer and required outcome |
| --- | --- | --- | --- |
| `setup` | Prepare a clean desk, scope one company and enroll two devices. | [Site and service](../service-platform.md#acceptance-journeys), then [readiness](../readiness.md). | First obtain independent customer sign-off. Change a bound installation, check that the old acceptance is invalid and require a new lead review and customer decision. The lead cannot accept on the customer's behalf. Time setup separately. |
| `return` | Import a copy, interrupt delivery, confirm the writer and rehearse a return. | [Queue review and transfer](../incident-queue.md). | Lead checks source IDs, revisions, totals, history and file bytes, one writer and the neighboring queue. Verify a clean return and a held stale return after an edit. Record a gap if offline redelivery or reconciliation is unavailable. |
| `ninth` | Find the most urgent service across nine assigned companies. | [Assigned companies → Service operations](../provider-operations.md). | Place West ninth in the input. The operator finds West first after ranking and checks customer and supplier deadline counts. The owner verifies the underlying deadlines. Neither sees an unrelated company’s records. |
| `escalate` | Follow impairment into outage and verify the first permitted customer update. | [Impact assessment](../assurance.md) and customer case. | Customer reviewer confirms one case with both opening and current severity, explicit priority review, one correct permitted update and no duplicate notice. Time receipt at the customer view. |
| `poll` | Skip the deadline poll and resolve after the target. | [Clock history fixture](../../tests/sla/clock_history.blood) with an independent timeline read. | Lead checks one internal 10:00 UTC breach at 101 active seconds for a 100-second target, with no page for completed work on the next poll. Record a gap if the observer cannot stage the missed poll. |
| `backup` | Separate a failed circuit from a working protected service. | [Carrier exercise](decision-carrier.md) and [service decisions](../service-decisions.md). | Customer reviewer checks warehouse 100% service, no outage notice and no customer credit. Finance keeps the proposed £35 supplier claim separate. |
| `stale` | Assess a clinic with no current reading or April reports and two depot reports from one causal source. | [Compare observations](../service-exercises.md), then the [independence control](decision-carrier.md#independent-comparison). | Provider reviewer verifies that both stay unresolved. Neither missing evidence nor two copies of one signal justify a healthy finding, closure or remedy. |
| `late` | Present a late supplier reply after dispatch authority expires. | [Unconfirmed supplier changes → Verify outcome](../managed-changes.md#record-a-delayed-supplier-reply). | Lead requires independent read-back before accepting the outcome. Do not send another change or equate a delayed reply with settlement. |
| `store` | Recover the store at 11:00 UTC and account for the full loss. | [Period review](../service-decisions.md) and [answer key](decision-carrier-answers.md). | Finance checks 60 of 43,200 minutes, 99.8611% and a proposed £100 credit. Current health cannot erase the interruption. |
| `window` | Compare an eligible window and a disputed one of equal duration outside the loss. | [Customer and resolver walkthrough](decision-run.md#independent-walkthrough-still-required). | Customer reviewer explains who acts next and by when. Finance checks 40 of 43,180 minutes, 99.9074% and £0 when eligible. Reject the outside window and preserve the £100 proposal. |
| `dispute` | Reopen the comparison after only the witness end changes to 11:01. | [Changed carrier input](decision-carrier.md). | Store reviewer checks that no credit is decided. Provider reviewer confirms the contradiction affects only the store. Finance checks the separate £35 warehouse proposal is unchanged. |

## Use the scorecard

The [offline scorer](../../evidence/queue-trial/score.py) uses the Python 3 standard library. It reads observations from standard input and writes the result to standard output. The [optional cost comparison](#compare-costs-for-one-provider) also reads a private JSON file. For externally supplied code, first follow the [review and isolation rules](../../CONTRIBUTING.md#review-external-changes-safely).

From the repository root, run the two arithmetic controls and all three test suites.

```sh
python3 -I evidence/queue-trial/score.py --example A | python3 -I evidence/queue-trial/score.py
python3 -I evidence/queue-trial/score.py --example B | python3 -I evidence/queue-trial/score.py
python3 -I evidence/queue-trial/test_score.py
python3 -I evidence/queue-trial/test_costs.py
python3 -I evidence/queue-trial/test_exercise.py
```

A is the 8 versus 10 control. Two staff hours give 4 versus 5 correct cases per hour, a 25% gain. B is faster but fails the backup case and needs help with the late reply. Both outputs say `example`. They measure arithmetic only. The [synthetic rehearsal](queue-trial-decision.md#synthetic-rehearsal-invented-data-only) checks the complete pipeline on invented providers, cost sheets, settlement evidence, anonymized reports and a safety stop; it is not a provider trial.

Generate a separate packet for each provider in a new private directory. Redirect the output of `python3 -I evidence/queue-trial/score.py --blank A` to a new CSV file. Repeat for B. Keep the headings, identities and row order intact. Feed each completed file separately to `python3 -I evidence/queue-trial/score.py` on standard input. The scorer reads up to 64 KiB of UTF-8 CSV per provider. It refuses missing or repeated pairs, mixed evidence types, unknown columns, impossible times and incomplete decisions. Do not combine providers.

- **Disposition.** Enter `correct` only after the scorer verifies every required outcome. Otherwise enter `incorrect`, `timeout` or `unavailable`. Correctly withholding a decision counts. For a gap, measure the effort to establish it. Leave an unattempted row blank and the packet incomplete.
- **Clocks.** Use whole seconds from a monotonic observer clock. Record wall duration in `elapsed_s`, and time when everyone was blocked in `wait_s`. Record active seconds by role in `lead_s`, `operator_s`, `reviewer_s` and `finance_s`. Use zero for an unused role. When multiple people work in one role, separate their seconds with a vertical bar. Two operators working simultaneously for one minute enter `60|60`, contributing 120 staff seconds. Each person's time counts once. Exclude observers' scoring time. Time spent helping counts as work. Do not use SLA seconds or overlapping incident durations for effort.
- **First update.** Only for `escalate`, enter `first_correct_update_s` from the outage inject until a correct, permitted update is visible to its intended recipient. Leave blank if none arrived and mark that case unsuccessful. A prepared draft, queued send or false notice does not stop this clock.
- **Quality.** Record nonnegative counts for mistakes, false notices, missed impacts, premature closures, reopens and interventions. Exclude the standard task instructions and scheduled changes from intervention counts. Count every hint, repair and manual workaround that helps a participant. Keep a private log of case, role, relative time, intervention, duration and reason. A harmful customer decision precludes a correct disposition even after recovery. Use `none` in the stop column only after checking the three stop rules.

Setup is reported separately. For the ten critical case pairs, divide 3,600 times correct cases by all active staff seconds, including errors, assistance and timeouts. Repeat with only unassisted correct cases in the numerator. Report the counts, failed cases, intervention counts, min/median/max effort and elapsed time, update time and rates per provider. Gain is the difference in rates divided by the incumbent rate. A zero baseline gives `null`. The proposed 25% threshold uses the unrounded rates.

The proposed screen holds a comparison for an incomplete setup, unavailable task, missed or assisted critical case in OpenMSP, increase in any error or help count, slower first correct update, undefined baseline or either gain below 25%. A completed calculation with no blocks still requires independent judgment. Keep the individual records to inspect variation and learning effects.

## Compare costs for one provider

For **each provider and each tool**, use the same horizon and currency. Record deployment and training, integration, desk labor, ongoing topology repairs, support, hosting and exit effort as separate costs. Multiply time by its agreed loaded rate once. Where the same work covers several categories, allocate it once. Keep unknown amounts unknown.

Compare net cost as the sum of those costs and documented losses less recoveries with independent settlement evidence. Report unrecovered loss separately. Track proposed customer credits, proposed supplier claims and estimated errors avoided beside the calculation, without treating them as cash. Keep each party's liability separate. Record the evidence reference and who checked the settlement in the private record.

The optional cost sheet uses the [same offline scorer](../../evidence/queue-trial/score.py). For a real trial, work in a private copy with synthetic cases only and keep real amounts, observations, reference codes and reports out of the repository. The [synthetic rehearsal](../../evidence/queue-trial/synthetic/README.md) contains invented examples only.

1. Run `python3 -I evidence/queue-trial/score.py --blank-costs A` and save its output in a new private JSON file. Use `B` for the other provider. Each file belongs with just one observation packet. Match the build, dates and exercise in the observer's records before scoring. The program can check the provider and evidence type, but it cannot distinguish two runs by the same provider.
2. Set `start` and `end` to dates in `YYYY-MM-DD` format. Include the start date and exclude the end date. Use the same three-letter currency and scale for both tools. With `currency` set to `GBP` and `digits` to 2, enter £35 as 3500. Check the currency and scale with finance. Use whole minor units and explicit zeroes where there is no cost.
3. Enter each role's loaded hourly rate in `hourly_minor`. The scorer prices all active staff seconds, including setup and failed or assisted attempts. It sums across roles before rounding to the nearest minor unit, with halves rounded up. In each tool's `additional_minor`, enter only costs outside that labor. Include training in `deployment` and any additional service desk costs in `desk`. Leave unknown estimates in `excluded_minor` as `null`.
4. Enter `[]` in `losses` if there are no losses. Otherwise enter one record per loss. Use positive integer codes for parties, people, losses and receipts. The same party must have the same code in both tools. A loss without settlement has an empty `recoveries` list. Each receipt applies to one loss, once per tool. The recorder and checker must be different people. Finance must verify their independence and the evidence before entering `true`.

For example, a £16 loss with one independently verified £6 settlement leaves £10 outstanding. The corresponding `losses` value is

```json
[
  {
    "party": 41, "loss_ref": 201, "amount_minor": 1600,
    "recoveries": [
      {
        "receipt": 301, "amount_minor": 600, "status": "settled",
        "recorded_by": 8, "checked_by": 9, "independent_review": true
      }
    ]
  }
]
```

Supply the completed CSV on standard input to `python3 -I evidence/queue-trial/score.py --costs PATH`, replacing `PATH` with the matching private file. The sheet has a 64 KiB UTF-8 limit. A safety stop leaves the sheet unread and returns only the stop record. For a refusal, check the original observations, dates, units and missing or repeated entries before trying again. Keep the original observations unchanged.

The report adds `costs` to the ordinary score. Party numbers in the report follow ascending private codes across both tools. A negative `openmsp_minus_incumbent_minor` means lower cost for this rehearsal. In the [invented controls](../../evidence/queue-trial/test_costs.py) and the [synthetic rehearsal](../../evidence/queue-trial/synthetic/README.md), provider B costs £40.60 less with OpenMSP but still has a missed case, an intervention and a false notice. Keep every quality hold in the decision.

## Decide separately, then compare

Use the [decision record](queue-trial-decision.md) to record each provider's outcome and owner before comparing them. The [synthetic rehearsal](queue-trial-decision.md#synthetic-rehearsal-invented-data-only) shows the accounting and decision fields with invented data only.

| Decision record | Provider A | Provider B |
| --- | --- | --- |
| Build, setup differences and network changes | Unknown | Unknown |
| Correct cases, elapsed and effort variation, quality exceptions | Unmeasured | Unmeasured |
| Incumbent and OpenMSP net cost and outstanding losses | Unknown | Unknown |
| Staff or budget commitment and conditions | Unknown | Unknown |
| Owner, dated decision, reasons and next review | Pending | Pending |

After each owner records a decision, compare the two. Stop for a safety event. Consider narrowing to evidence and decision reporting alongside the incumbent when only that work is repeatable. Consider a supported managed-network deployment only after both independently pass the agreed criteria, accept the operational and financial results, and identify who would support it. Record what provider B had to change. Prioritize failures and repeat the affected pairs on a new build before reconsidering. Leave AI, a visual workflow builder and new industries outside this decision. Revisit a [second workflow](../service-comparison.md) when independent buyers choose it.
