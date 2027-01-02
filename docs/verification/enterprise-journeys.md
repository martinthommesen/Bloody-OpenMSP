# From a private repair request to a verified recovery

[Repair replay](repair-replay.md) · [Carrier answer key](decision-carrier-answers.md) · [Inventory editor](../inventory-workspace.md) · [Decision review](decision-run.md#priority-and-review-header-checks)

**A restored link is not a resolved customer report.** Test the two outcomes separately. Use synthetic identities, disposable stores and offline peers. Keep the executable, key and store together. Never reset an existing store to run this exercise.

## Compare the same request at two sites

Give each reporter a covered delivery, a current site right and the same `repair` request fields: site, delivery and revision, duty, subject and message. Change the reported symptom, not the workflow. Use the [three private reports](repair-replay.md#three-private-reports) and the [shared interruption](../../tests/journeys/outage.blood). These are complementary native exercises, not a recording of one continuous browser session.

| Role and visible information | Next action and evidence needed | Observed result |
| --- | --- | --- |
| Warehouse requester and cold-store manager: own conversation and two customer deadlines | Submit the report twice as if the first reply was lost. Try to read internal work and resolve the case. | One receipt and one private case per report. Neither reporter could read the internal ticket or decide the result. |
| Desk operator: internal work, service and current revision | Reply, assign the ticket and keep checking the original symptom during the interruption. | Both tickets were marked major. Restored monitoring resolved neither private report. |
| Carrier coordinator: one interruption and two connected recipients | Claim the current event, cite the carrier observation and escalate. | One investigation became one escalation. Neither recipient's work ID nor inlet ID was visible. |
| Warehouse requester: connectivity with an alternate path | Check whether the fibre failure actually interrupted access. Require fresh capacity evidence. | Radio protected the site. No automatic case or outage notice. In the [supply model](../../tests/state/journeys/shared.blood), losing both paths caused an outage; stale backup evidence left impact uncertain. |
| Cold-store manager: own outage, acknowledgement and case | Acknowledge the notice. Check power and the monitored service as well as fibre. Wait for fresh evidence after the hold. | Fibre alone, healthy readings before the hold elapsed, elapsed time alone and a missing fresh power reading all left the case open. Confirmation resolved the monitored case. One outage and one restoration notice remained. |
| Provider: work agreement and separate supplier clocks | Check the supplier obligation instead of treating customer recovery as supplier completion. | The 15-minute and one-hour supplier clocks remained open and absent from the customer's view. Withdrawal blocked renewed customer access. Company audit chains verified. |
| Technician: private work revision and retest | Record the finding, then answer the reporter. Try stale work, blank proof and lost replies. | Stale work returned 409 and blank proof 400. Note and resolution retries returned their original receipts. Each reporter saw report, reply and resolution without the internal finding or evidence reference. Only the office example used a separate reviewer, by choice. |

The [third context](../service-comparison.md) was a noisy office air handler with support and a declared monitor but no purchase history. It worked. A second delivery without monitoring or dependencies returned 409 and left no case. A generic ticket did not become a covered repair. Keep service and money rules in the applicable typed agreement, approval and calculation policies, and supplier formats in adapters. This is no reason to require a router, temperature, room or purchase field on every report.

**Browser control.** In a fresh local `openmsp demo`, use a separate profile per identity. Morgan saw both companies. Alex followed Northstar → Services → Resilient internet → Map history: one of two paths was needed and the wireless backup was healthy. Casey had an empty inbox and no confirmed repair terms, so there was no submit button. Noor saw the Frostline outage, then filed a separate display problem with 30-minute response and two-hour resolution targets. Casey opening Noor's private link received 403 without the symptom. The demo is a useful refusal check, **not** the two covered submissions above.

**Approval handoff.** At 390 pixels Morgan opened Northstar's [workflow designer](../service-workflows.md), switched to the structured view and reviewed all four example paths: approval, refusal, timeout and fulfillment failure. The owner stopped before saving. Casey received 403 at the same address. [Native submissions](../../tests/workspace/workflows.blood) retained invalid input, refused step seven and blocked a superseded publication. These are offline plans, not proof that a supplier acted.

## Follow the rest of the work

These are separate native checks. Use the linked fixtures for the exact actor, revision, evidence and denied operation rather than giving an owner every task.

| Starting point | Action and observed boundary |
| --- | --- |
| [Company administrator](../../tests/company_sign_in/policy.blood) and [site delegate](../../tests/sites/access.blood) | Enrol an explicit responder and review access. An overdue review stopped use. A replacement grant could not replay the earlier write. [Shift approval](../../tests/workspace/operator_assignments/shifts.blood) required a separate customer decision; revocation applied in the same session. |
| [Provider operations](../../tests/provider/operations.blood) and [incident response](../../tests/assurance/severity.blood) | Distinguish missing measurements from measured failure. A confirmed outage superseded impairment on the existing case without another interruption notice. [Problem review](../../tests/workspace/problem_links.blood) kept an unconfirmed lead distinct from a mitigation and hid private work. |
| [Requester](../../tests/workspace/guided.blood), [approver](../../tests/workspace/orders.blood) and [installer](../../tests/workspace/service_orders/activation.blood) | Edit a partial catalog answer, review and submit once. Approval bound the order revision and evidence. Cancellation required a reason; an independent administrator reviewed reversal or retention. Changed installation terms were shown before signature. |
| [Service owner](../../tests/decisions/transfer/change.blood) and [configuration reviewer](../../tests/workspace/services/history.blood) | Exercise the signed route and retain the remaining obligation on contingency. A routine change preserved service identity but superseded the earlier link. Revocation denied bookmarked history. |
| [Supplier operator](../../tests/suppliers/desk.blood), [connector administrator](../../tests/integrations/bindings.blood) and [worker](../../tests/worker/scenario.blood) | Review both profiles and the exact reason. An unclaimed proposal expired; an uncertain leased effect stayed open. A rejected binding sent nothing. A missing credential stopped only its destination. [Trace pages](../../tests/actions/trace_pages.blood) resumed without granting access. |
| [Finance owner](../../tests/finance/close/authority.blood) and [accounting reviewer](../../tests/finance/credits/outcomes.blood) | An assignment or customer billing right could not close the month. An accepted credit remained outstanding until separate accounting evidence consumed the balances once. |
| [Investigator](../../tests/workspace/analysis.blood) and [runbook owner](../../tests/workspace/runbooks.blood) | Follow a citation and compare recorded and current revisions. Withdrawing shared guidance removed it from the other organization. These checks do not measure improvement in resolution time. |

## Recover a position on the last page

1. Import reviewed synthetic stock in batches of at most 100. Install each unit at one site and register a source there. As staff, stage the first unit as `rack`. Keep the original source and manifest for comparison.
2. With 1,001 installed units, use **Next units** 50 times. Check the range, each distinct revision, 20 rows per full page including mapped units, and the unchanged staged plan. The last page has **Unit 1001 of 1001**, **Previous units** and no next button.
3. Select the last unit. Enter `rack` in both key fields and `Verified by depot` as the reason. **Add position** must refuse the self-parent with 400. Check the focused error, both keys, checked ID and revision, reason, offset 1,000 and original plan. No installation has been written.
4. Follow **Edit keys**, replace only the source with `tray` and retry. Check `rack` then `tray` under `rack`, with the exact two original unit revisions. The page and reason stay put; the accepted entry is now in the plan, not a second pending addition. Review the whole replacement before saving. The save redirected and the two positions matched manifest revision 1.

On the original 21-unit run, the failure dropped both keys and the checked unit. The corrected browser run retained all three. A requester and a staff session using another company both received 403. The [native 21-unit exercise](../../tests/workspace/inventory/paging.blood) also submits an absent next button, a bad filter and an unfinished save, compares unchanged state, retries the final save and refuses an obsolete manifest. A moved unit returns 409: preserve the correction, **never** select the newer revision on the operator's behalf.

Repeat the rejection with two installed units on one page. Choose **Discard pending position**. Check the focused confirmation, empty keys, unchecked unit, unchanged search, reason and staged rack. Save twice with the same request key and verify a single installation containing only the rack. A late discard against the previous installation must return 409.

The original [paging model](../../tests/state/inventory_ui/paging.blood) covered seven offsets × four edits, 28 states and 308 generated edges. With discard, require exhaustive `Proved` for 35 states and 420 generated edges. The offsets include the largest postable value (`u64.MAX − 20`), its preceding page and invalid neighbours. The model checks the production draft and resubmission rules. The HTTP exercise checks the **last populated** page. [Asset reads](../../domains/assets/read.blood) still visit and sort matches before slicing. These checks do not establish indexed performance or a 1,001-position submission.

## Review the overdue decision

Use [April's two reports](../../tests/decisions/period/fixtures.blood), a signed 20-minute window, and [20 newer completions](../../tests/decisions/period/priority.blood). Inspect the list at 2 May 2027 00:00 UTC and one second later. **Deadline** identifies when action is required; **Updated** is not a deadline. At the boundary the review was due; after it, overdue. It led the authorized page of 20 without changing filters or chronological history.

| Independent view | What came first |
| --- | --- |
| Customer, both reports submitted, revision 4 | **Review this period**. Deadline 2 May 00:00 UTC, not the 1 May update. |
| Independent reviewer after the challenge, revision 5 | **Resolve the evidence**. Same deadline, despite the 2 May 00:00:01 UTC update. Before reports are complete the provider can instead owe **Record provider evidence**. |
| Finance after counting all loss and proposing credit, revision 7 | **Review export · GBP 100.00** before optional correction. Customer read-only. Neither a finding nor a proposal is approval or settlement. |

Count all 60 of 43,200 minutes: **99.8611%**, below 99.9000%, £100 proposed. Exclude 20 eligible minutes from both loss and total: 40 of 43,180, **99.9074%**, no credit. A corrected report reopened review and voided the old proposal; history retained the earlier selection. A stale schedule could be declined, not approved. The [native forms](../../tests/decisions/integrated/server.blood) cover accepted retry and stale conflict. [Priority and order](decision-core.md#finite-bounds) required `Proved` at 32 states / 224 edges and 121 / 2,662 respectively, not proof about arbitrary datasets or comprehension.

Also check when **not** to act. An [open or reopened repair](../../tests/decisions/period/repair.blood) showed waiting, not verification. Completing the right revision exposed **Verify the corrective work**. Early or unrelated attempts returned 409. After reopening, stale resolution and remedy attempts failed. [Optional rework and extra proof](../../tests/decisions/outcome/freshness.blood) did not displace required completion, evidence or acceptance.

## Separate machine observations from participant results

On 1 January 2027 the local checks used Ubuntu 24.04 x86-64, Blood 0.0.23 (`304e45c1`), Chrome 159.0.8154.112 and synthetic data. The demo and inventory server ran `b774effa`, including main `100ed371`. In a disposable copy, 273 selected native checks including the private repair example passed without verdict caching, skips or refusals. A separate fixture captured the decision views. Repeat on the exact proposed build before relying on the result.

* **Keyboard effort, not user time.** Starting at 320 CSS pixels the 1,001-unit exercise took 200 Tabs, two Spaces, 55 Enters, one Shift+Tab and one Ctrl+A, excluding typing. The 50 next-page steps took 201–472 ms each (median 251.5 ms, nearest-rank p95 320 ms), including scripted traversal and loopback rendering on a shared test machine. That is one run, not a capacity estimate. In an earlier 101-unit comparison, focusing the new range cut Tabs from 150 to 65. Prefer **Find units** when the serial is known.
* **Reflow and focus.** All four decision details (local HTTP renders with hidden fields stripped) and the live corrected inventory form fit 320, 390, 768 and 1280 CSS pixels. At 390, decision details also fit with forced colours. Skip to content → **Next actions** → summary → first select gave a visible 3-pixel outline. The customer's read-only view had no action section.
* **Assistive technology.** Orca 46.1 via AT-SPI requested speech for the focused operator row, review actions, finance amount, parent-key error, **Edit keys** and the source entry `rack`. The list row was focused programmatically; detail and error links used keyboard input. Both percentages appeared in the accessibility tree. Speech requests to a test sink do not establish heard audio, correct interpretation or conformance.
* **Independent observation remains open.** Give a new operator and a customer reviewer separate authorized lists, not this answer key. Ask only: “Who must act next, by when, and what changes if the 20 minutes are excluded?” Record the first choice, first correct actor/action/deadline and calculation times, whether separate approval was volunteered, errors, assistance, device and accessibility settings. Keep uncoached, runbook and assisted attempts separate. The [walkthrough protocol](decision-walkthrough.md) defines the prompt, answer key and empty [observation sheet](../../evidence/decision-walkthrough/observations.json); the [validator](../../tests/decisions/period/walkthrough.blood) refuses incomplete or duplicated rows and reports counts by role and mode only. No participant times, error rates or acceptance were measured.

## Trial decisions and remaining checks

The following distinguishes evidence in this exercise from other work needed for the [integrated assessment](https://github.com/martinthommesen/Bloody-OpenMSP/issues/640). A separate candidate is not a result on this build.

| Issues | Evidence and remaining decision |
| --- | --- |
| #544, #623, #624 | Keep the same incident and independent carrier key for both providers. The [four-connection record](../interoperability.md#compatibility-record) keeps browser, identity, monitoring and desk legs separate and end-to-end support open until real installations pass. Compare normal incumbent aids with uncoached, documented and assisted runs separately. Measure elapsed and staff time, misses, errors and cost. No real peer chain, two-provider result or adoption decision here. Stop on disclosure, unaccounted records or irreversible loss. |
| #545, #546 | [Evaluate advice for self-hosting](../adr/0007-support-boundary.md); the MSP retains operations and keys. [Read-only recovery](company-custody.md) denied a withdrawn responder and left the other company readable. Not independent source custody, hosted recovery or a support commitment. |
| #547, #548, #549 | Building repair merits comparison, not mandatory industry fields. Neither a capped flat versus technician quote nor an independently scored recovery exercise establishes buyer acceptance or certification. |
| #556–#561 | Separate work covers queue import, first-site setup, keyboard triage, simulated private channels and local visit drafts. Do not infer one-writer cutover (#557), field-device reliability or live message delivery from the private case here. |
| #562–#567, #621, #622 | The [ninth company's failure](../../tests/provider/ranking.blood) led page one, then disappeared from the responder's view at shift expiry. Map access, escalation from impairment and the [carrier comparison](decision-carrier.md) are controls. [Shadow grouping](../../tests/shadow/alarm_grouping.blood) retained the second fault with ten pages reduced to three, not permission to suppress. Recheck field reconciliation, outage-to-remedy trace and acknowledged handover separately. |
| #568–#571 | The [closed delivery](../../tests/finance/margin/report.blood) stayed at 45,000 minor units until collection raised margin to 47,000 once. The offline workflow needed a different owner for publication. Check allocated usage versus confirmed savings and release changes to accepted orders separately. |
| #572–#576 | [Historical replay](../response-comparison.md) changed only the unknown site, not the working backup. A [lost supplier reply](../supplier-rollout.md) blocked continuation pending reconciliation and fresh verification. Check the exact connector, delay intervals and runbook feedback separately. No live activation, remote compatibility or service gain follows from replay. |
| #577–#582 | Two writers competing for the last [simulated question](../../tests/model_policy/concurrency.blood) used one unit. This is not live inference. Reply quality, forecasts, authorized report answers, generated approval drafts and lost-reply repair recovery were not qualified here. No automatic send, repair, approval or closure. |
| #628–#630 | Snapshot-consistent detail and bounded incident queues need their own writer and paging checks. Neither substitutes for ordering site decisions before paging, nor for observing the two reviewers. |

To repeat the core checks in a clean, trusted checkout with the [matching toolchain](../toolchain.md), run the following. For the three private reports, inspect and copy the single Blood example from [the repair replay](repair-replay.md#three-private-reports) to `tests/journeys/three_services.blood` **in a disposable copy of the revision under review** and run that file too. The replay guide's historical pin is not a test of a new revision.

```sh
blood pkg fetch
blood check
BLOOD_NO_VERDICT_CACHE=1 blood test tests/journeys/outage.blood tests/state/journeys \
  tests/workspace/inventory tests/state/inventory_ui tests/decisions/carrier \
  tests/decisions/period/priority.blood tests/decisions/period/repair.blood \
  tests/state/decisions/priority.blood tests/decisions/integrated/server.blood \
  --engine native --frozen
```
