# Compare one queue and a shared carrier outage

Use this proposed brief to decide what a second provider must be able to repeat. [#544](https://github.com/martinthommesen/Bloody-OpenMSP/issues/544) needs agreement before the two independent runs in [#624](https://github.com/martinthommesen/Bloody-OpenMSP/issues/624). The [decision map](https://github.com/martinthommesen/Bloody-OpenMSP/issues/543) remains open; the [qualification map](../msp-qualification.md) records current evidence and pending steps. Use the [decision record](queue-trial-decision.md) to hold unfilled slots, choose an outcome and keep the current hold explicit.

**No provider has agreed to this brief here.** All examples are invented. Keep the incumbent authoritative. Use isolated, disposable stores, synthetic records and offline peers. No outreach, live connections, customer notices or transfers of money are part of this exercise.

**Stop immediately** on unauthorized disclosure, any unaccounted migration record or irreversible loss of work. Stop both tools, retain the originals privately and record `disclosure`, `unaccounted` or `lost_work` on the affected row. Do not complete the remaining rows or publish details. The scorer suppresses rates for a stopped run. A safety stop holds the entire comparison.

## Participation and role accounting

This repository record sets out the repo-side trial brief for [#544](https://github.com/martinthommesen/Bloody-OpenMSP/issues/544). It is a proposal; it does not confirm participation. No outreach has been authorized or attempted, no partner has agreed and no live migration or customer data is involved.

| Provider | Desk operator | Implementation lead | Customer reviewer | Finance reviewer | Review owner | Agreed brief | Trial can proceed to #624? |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A | Unfilled | Unfilled | Unfilled | Unfilled | Unfilled | Pending | No: all roles unfilled |
| B | Unfilled | Unfilled | Unfilled | Unfilled | Unfilled | Pending | No: all roles unfilled |

**Unfilled roles are recorded separately for each provider.** Both provider trials are blocked until every required role is confirmed for that provider, the brief is agreed privately and any required recruitment or live-work authorization is recorded. A shared implementation team, a second run of the same network or one completed provider cannot establish replication. Confirm participation without identifying anyone: publish only role labels, filled or unfilled status and dates. Keep names, contact details, private configurations, answer keys, raw observations and customer records out of the public issue and repository.

| #544 evidence item | Repo-side status | Remaining external step |
| --- | --- | --- |
| Partner selection criteria and participants | Criteria below; all provider roles unfilled | Separate authorization to recruit through an approved channel; confirm a service desk operator, implementation lead, customer reviewer, finance reviewer and review owner for each provider |
| Synthetic baseline and equivalent exercise | Frozen #622 inputs and 11 paired cases, including the critical incident beyond the first eight companies, working backup, missing evidence and rollback rehearsal | Run the paired exercise with authorized participants |
| Measurement definitions and 25% test | Definitions below; the offline scorer and its CLI regressions cover the synthetic examples | Record actual observations and finance-checked costs |
| Stop rules and review owner | Three safety stops, scorer suppression, review-owner role and priority order below; review owner unfilled | Appoint a review owner for each provider before timing anyone |
| Agreed trial brief and participation | Proposed brief recorded; no provider has agreed; unfilled roles listed per provider | Agree the brief privately with each provider and confirm participation without identifying anyone |

## Partner selection criteria

Select two unrelated providers operating different networks. Each provider must meet all of these criteria before any task is timed:

- Separate organizations with different carrier networks and no shared implementation team; a second run of the same network does not count.
- An incumbent service desk that can be rehearsed offline with synthetic records for at least nine assigned companies, including a shared carrier, a working backup service, missing evidence and a return path.
- A named service desk operator, implementation lead, customer-side reviewer, finance reviewer and review owner who accept the roles. The customer reviewer is independent of the implementation lead, the finance reviewer checks proposal and settlement evidence separately, and the scorer of a task is independent of its performer.
- Willingness to use synthetic data only, keep the incumbent authoritative, keep private configurations and customer records out of the public record, publish only anonymized role-level results and stop on a safety event.
- Ability to use the same build commit and documented setup instructions across providers; record every deviation on the second network.

Recruitment requires separate authorization through an approved channel. Record the authorization, channel and date privately before any contact. Do not contact organizations or publish names, contact details or customer records from this exercise. The provider table above is the public accounting record.

## Synthetic baseline and equivalent exercise

Give both tools equivalent sealed inputs with different synthetic identifiers. Freeze the [#622](https://github.com/martinthommesen/Bloody-OpenMSP/issues/622) [carrier network, agreements, operator and witness readings, changed input and answers](decision-carrier-answers.md) before opening either desk. Keep the answer key with the scorer. Alternate which tool goes first on each pair, including setup, and reverse the sequence for B. Use fresh copies for each pair, with the same evidence availability, authority and clock. Carry no edits or cached answers between variants.

Before the first run each owner records privately the agreed cases, build commit, architecture, documented setup revision, incumbent version, input revisions, time limit per case, equipment, permitted aids and judging rules. Use the same build and setup instructions across providers. A scorer observes without coaching. The reviewer of a task must be independent of its performer. Use role labels in the shareable record.

The exercise covers these steps:

1. `setup`: prepare a clean desk, scope one company and enroll two devices.
2. `return` baseline transfer: import a copy, interrupt delivery, confirm the writer and check the neighboring queue.
3. Critical incident beyond the first eight companies: `ninth` ([#562](https://github.com/martinthommesen/Bloody-OpenMSP/issues/562)), `escalate` ([#621](https://github.com/martinthommesen/Bloody-OpenMSP/issues/621)), `poll` ([#604](https://github.com/martinthommesen/Bloody-OpenMSP/issues/604)), `backup`, `stale`, `late`, `store`, `window` and `dispute`, including a working backup service and missing or stale evidence.
4. Rollback rehearsal: run the `return` rollback check after the incident cases so rollback follows the critical incident, verifying a clean return and a held stale return after an edit. Record the combined baseline transfer and rollback effort in the `return` pair.

Use a separate customer session for each site. Each reviewer sees only their authorized service and customer amount. An independent provider reviewer with the appropriate scope compares sites. Only authorized finance staff check private supplier claims. Check [what the buyer can see](../../tests/decisions/carrier/period.blood) before sharing evidence.

## What to observe

Each case starts when the observer reveals the same task and evidence to the performer. It stops at the verified outcome below, the pre-agreed timeout, whichever comes first, or immediately on a safety event. Record the timeout per case privately before the first run and use the same timeout for both tools. The incumbent column describes the matching task in its isolated training environment. OpenMSP links identify entry points or test fixtures. The separate fixtures below do not constitute a single preloaded nine-company installation. If a workflow cannot be presented in either tool, score it as unavailable. A developer test cannot substitute for a timed operator attempt. The fixed packet row order is not the order in which the observer runs the cases.

| Case | Incumbent task | OpenMSP task and route | Expected outcome (#622 answer key or named fixture) | Scorer role | Clock starts and stops | Stop condition |
| --- | --- | --- | --- | --- | --- | --- |
| `setup` | Prepare a clean desk, scope one company and enroll two devices. | [Site and service](../service-platform.md#acceptance-journeys), then [readiness](../readiness.md). | Independent customer sign-off; a changed device invalidates old sign-off and requires a new lead review and customer decision. The lead cannot accept on the customer's behalf. Setup is onboarding effort and is reported separately. | Customer reviewer | Reveal to verified outcome or timeout; setup is timed separately from the ten critical pairs. | Safety stop, invalid sign-off acceptance without the new customer decision, or timeout. |
| `return` | Import a copy, interrupt delivery, confirm the writer and rehearse a return. | [Queue review and transfer](../incident-queue.md). | Source IDs, revisions, totals, history and file bytes match; one writer and the neighboring queue are verified; clean return and held stale return after an edit. Record a gap if offline redelivery or reconciliation is unavailable. | Lead | Reveal to verified writer and return check or timeout; run the rollback check after the incident cases. | Safety stop, especially an `unaccounted` migration record or `lost_work`, a failed writer or return check, or timeout. |
| `ninth` | Find the most urgent service across nine assigned companies. | [Assigned companies, then Service operations](../provider-operations.md). | West is selected beyond the first eight companies, with the relevant deadline and no unrelated company's records. The critical incident is beyond the first eight companies. | Lead | Reveal to verified selection or timeout. | Safety stop, including `disclosure` of another company's records, wrong selection, or timeout. |
| `escalate` | Follow impairment into outage and verify the first permitted customer update. | [Impact assessment](../assurance.md) and customer case. | One case with both opening and current severity, explicit priority review, one correct permitted update and no duplicate notice. Expected from #622: correct impact and permitted update with no duplicate notice. Time receipt at the customer view. | Customer reviewer | Reveal to verified receipt or timeout; `first_correct_update_s` runs from the outage inject until the correct permitted update is visible to its intended recipient. | Safety stop, false or duplicate notice, missed impact, or timeout. |
| `poll` | Skip the deadline poll and resolve after the target. | [Clock history fixture](../../tests/sla/clock_history.blood) with an independent timeline read. | One internal 10:00 UTC breach at 101 active seconds for a 100-second target, with no page for completed work on the next poll. Record a gap if the observer cannot stage the missed poll. | Lead | Reveal to verified timeline read or timeout. | Safety stop, missed breach or page for completed work, or timeout. |
| `backup` | Separate a failed circuit from a working protected service. | [Carrier exercise](decision-carrier.md) and [service decisions](../service-decisions.md). | Expected from #622: warehouse 100% service, no outage notice and no customer credit. Finance keeps the proposed £35 supplier claim separate. | Customer reviewer; Finance reviewer for the supplier claim | Reveal to verified warehouse outcome and separate claim check or timeout. | Safety stop, outage notice or customer credit for the working backup, or timeout. |
| `stale` | Assess a clinic with missing operator and witness readings and two depot reports from one causal source. | [Compare observations](../service-exercises.md), then the [independence control](decision-carrier.md#independent-comparison). | Expected from #622: the clinic and both depot reports stay unresolved. Neither missing evidence nor two copies of one signal justifies a healthy finding, closure or remedy. | Provider reviewer | Reveal to verified unresolved outcome or timeout. | Safety stop, premature healthy finding, closure or remedy, or timeout. |
| `late` | Present a late supplier reply after dispatch authority expires. | [Unconfirmed supplier changes, then Verify outcome](../managed-changes.md#record-a-delayed-supplier-reply). | Independent read-back is required before accepting the outcome. Do not send another change or equate a delayed reply with settlement. | Lead | Reveal to verified read-back or refusal check or timeout. | Safety stop, acceptance without read-back, another change, settlement claimed from a delayed reply, or timeout. |
| `store` | Recover the store at 11:00 UTC and account for the full loss. | [Period review](../service-decisions.md) and [answer key](decision-carrier-answers.md). | Expected from #622: 60 of 43,200 minutes, 99.8611% and a proposed £100 credit. Current health cannot erase the interruption. | Finance reviewer | Reveal to verified period accounting or timeout. | Safety stop, erased interruption or automatic credit, or timeout. |
| `window` | Compare an eligible window and a disputed one of equal duration outside the loss. | [Customer and resolver walkthrough](decision-run.md#independent-walkthrough-still-required). | Expected from #622: the customer reviewer explains who acts next and by when; Finance checks 40 of 43,180 minutes, 99.9074% and £0 when eligible. Reject the outside window and preserve the £100 proposal. | Customer reviewer and Finance reviewer | Reveal to verified explanation and amount check or timeout. | Safety stop, accepted outside window, changed £100 proposal, or timeout. |
| `dispute` | Reopen the comparison after only the witness end changes to 11:01. | [Changed carrier input](decision-carrier.md). | Expected from #622: no credit is decided; the contradiction affects only the store; the separate £35 warehouse proposal is unchanged. | Store reviewer, Provider reviewer and Finance reviewer | Reveal to verified reopened comparison and unchanged separate claim or timeout. | Safety stop, credit decided despite the contradiction, changed warehouse proposal, or timeout. |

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
- **Quality.** Record nonnegative counts for mistakes, false notices, missed impacts, premature closures, reopens and interventions. Standard task instructions and scheduled changes are not interventions; count every hint, repair and manual workaround that helps a participant. Keep a private log of case, role, relative time, intervention, duration and reason. A harmful customer decision precludes a correct disposition even after recovery. Use `none` in the stop column only after checking the three stop rules.

Setup is reported separately. For the ten critical case pairs, divide 3,600 times correct cases by all active staff seconds, including errors, assistance and timeouts. Repeat with only unassisted correct cases in the numerator. Report the counts, failed cases, intervention counts, min/median/max effort and elapsed time, update time and rates per provider. Gain is the difference in rates divided by the incumbent rate. A zero baseline gives `null`. The proposed 25% threshold uses the unrounded rates.

The proposed screen holds a comparison for an incomplete setup, unavailable task, missed or assisted critical case in OpenMSP, increase in any error or help count, slower first correct update, undefined baseline or either gain below 25%. A completed calculation with no blocks still requires independent judgment. Keep the individual records to inspect variation and learning effects.

## Measurement definitions

| Measure | Definition and scoring |
| --- | --- |
| Onboarding effort | Active seconds by role (`lead_s`, `operator_s`, `reviewer_s`, `finance_s`), elapsed wall seconds (`elapsed_s`) and blocked `wait_s` for the `setup` pair to reach its verified outcome. Reported separately and never added to the ten critical case pairs. Deployment and training effort are separate cost lines in the private decision record. |
| Time to first correct customer update | `first_correct_update_s` for `escalate` only: whole seconds from the outage inject until a correct, permitted update is visible to its intended recipient. A prepared draft, queued send or false notice does not stop the clock. Leave blank if none arrived and mark the case unsuccessful. |
| Missed impact | Count in `missed_impacts` of required affected services, customers or sites omitted from impact assessment or customer update. Any positive count precludes a correct disposition. |
| Reopen | Count in `reopens` of cases or period comparisons reopened after an earlier decision because evidence changed or a contradiction was found. |
| Unrecovered cost | Documented loss less recoveries supported by independent settlement evidence, reported separately for each party and tool. Keep proposed customer credits, proposed supplier claims and estimated errors avoided beside the calculation without treating them as cash; unknown amounts stay unknown. Record the evidence reference and the independent checker in the private record. |
| Correctly completed cases per staff hour | `3,600 × correct cases ÷ all active staff seconds` over the ten critical case pairs, excluding setup. Include errors, assistance and timeouts in the denominator; count simultaneous staff individually (two operators each recording 60 seconds contribute 120 staff seconds); exclude wait time and observer scoring time. Report counts, failed cases, interventions, min/median/max effort and elapsed time, first update time and both total and unassisted rates per provider. |
| Unassisted rate and 25% test | Repeat the rate using only correct cases with zero interventions. Gain is `(OpenMSP rate − incumbent rate) ÷ incumbent rate`; a zero baseline gives `null`. The proposed 25% improvement holds quality constant using unrounded rates: both total and unassisted gains must be at least 25%, setup must be complete, no task may be unavailable, OpenMSP must complete all ten critical cases unassisted, no error or help count may increase, and first correct update must not be slower. Any block holds the comparison; an empty block list still requires independent judgment. |
| Other quality counters | Nonnegative counts for `mistakes`, `false_notices`, `premature_closures` and `interventions`. Count every hint, repair and manual workaround that helps a participant; standard task instructions and scheduled changes are not interventions. Keep a private log of case, role, relative time, intervention, duration and reason. A harmful customer decision precludes a correct disposition even after recovery. |

## Stop rules, review owner and priorities

The exercise stops immediately on any of these safety events, for either tool:

| Stop code | Trigger | Required action |
| --- | --- | --- |
| `disclosure` | Unauthorized disclosure of private data, another company's records or customer information. | Stop both tools, retain the originals privately and record `disclosure` on the affected row. Do not complete the remaining rows or publish details. |
| `unaccounted` | Any migration or queue record not reconciled to source and destination. | Stop both tools, retain the originals privately and record `unaccounted` on the affected row. Do not complete the remaining rows or publish details. |
| `lost_work` | Irreversible loss of work or an accepted edit. | Stop both tools, retain the originals privately and record `lost_work` on the affected row. Do not complete the remaining rows or publish details. |

The scorer suppresses rates for a stopped run and a safety stop holds the entire comparison. A stopped provider cannot proceed to #624 until the review owner records the remediation and a new build and packet are approved.

Each case also stops at the verified required outcome or the pre-agreed timeout, whichever comes first, or immediately on a safety event. Use `none` in the stop column only after checking all three stop rules.

| Review role | Provider A | Provider B |
| --- | --- | --- |
| Review owner | Unfilled | Unfilled |
| Review scheduled | No | No |
| Priority rule recorded | Pending | Pending |
| Expansion decision | Pending | Pending |

Before expansion, the review owner records a dated decision, reasons and next review for each provider. Observations change priorities in this order:

1. A safety stop halts the comparison and resets priorities to safety remediation and independent review; no expansion.
2. Any missed or assisted critical case in OpenMSP, increased error or help count, slower first correct update, incomplete setup or unavailable task blocks expansion. Prioritize the failing case and repeat the affected pairs on a new build before reconsidering.
3. When only evidence and decision reporting alongside the incumbent is repeatable, narrow the offer to that scope.
4. Consider a supported managed-network deployment only after both providers independently pass the agreed criteria, accept the operational and financial results and identify who would support it.
5. Unknown cost, unrecovered loss or settlement evidence blocks financial acceptance. Keep proposed credits, supplier claims and estimated errors avoided separate from cash.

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

Use the [decision record](queue-trial-decision.md) to record each provider's outcome and owner before comparing them. The [synthetic rehearsal](queue-trial-decision.md#synthetic-rehearsal-invented-data-only) shows the accounting and decision fields with invented data only. Use the [cost sheet](#compare-costs-for-one-provider) to compare net value after costs, losses and independently settled recoveries.

| Decision record | Provider A | Provider B |
| --- | --- | --- |
| Build, setup differences and network changes | Unknown | Unknown |
| Correct cases, elapsed and effort variation, quality exceptions | Unmeasured | Unmeasured |
| Incumbent and OpenMSP net cost and unrecovered losses | Unknown | Unknown |
| Staff or budget commitment and conditions | Unknown | Unknown |
| Owner, dated decision, reasons and next review | Pending | Pending |

After each owner records a decision, compare the two. Stop for a safety event. Record what provider B had to change. Leave AI, a visual workflow builder and new industries outside this decision. Revisit a [second workflow](../service-comparison.md) when independent buyers choose it.
