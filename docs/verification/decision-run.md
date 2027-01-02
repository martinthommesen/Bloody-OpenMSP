# Local verification of service decisions

[Design](../adr/0005-service-decisions.md) · [Walkthrough](../service-decisions.md) · [Reproduce the checks](decision-core.md)

This trial exercised the decision code at `9bfa6648a703de39d5b753d1cdb71d2f8d91c54d` with synthetic records on Linux x86_64 and Blood 0.0.23. Use a **fresh v25 store** and the [matching build](../store-formats.md) for every reader, writer and worker. The [handover case](../../tests/decisions/integrated/onboarding.blood) checks that the lead and customer approvals from #474 still govern the available choices.

## Build and regression checks

| Gate | Pinned base `d4f27932` | Main after #474 `a11875b2` | Service decisions |
| --- | ---: | ---: | ---: |
| CLI methods | 433 | 437 | 479 |
| `ListServiceDecisionScopes` | 404 | 404 | Two purchased items at one accepted site |
| Native state checks | 526 | 529 | 545 |
| Application checks including state | 1,692 | 1,705 | 1,816 |
| Skill checks | 34 | 34 | 34 |
| Types, lint, layer rules, both builds and CLI store replay | Pass | Pass | Pass |

To reproduce these runs, set `BLOOD_NO_VERDICT_CACHE=1` and run `blood run .agents/skills/check.blood` from a clean checkout. Each suite reported zero failures, skips and refusals. Compare `./openmsp methods --json` on both sides. The 437 existing entries retain their route metadata. The new group has five reads and 37 writes. Each write requires an idempotency key.

The [16 decision models](decision-core.md#finite-bounds) returned nonempty `Proved` results over 1,164 states and 19,407 generated edges across separate spaces. For individual bounds, see the linked models and the [transfer](decision-transfer.md), [renewal](decision-renewals.md) and [outcome](decision-outcome.md) guides. All 106 native checks for the five paths passed, including those models. To repeat the 320 generated examples, run `blood test tests/decisions -k "generated " --seeds 20261227:64`.

The toolchain checks and all 26 native Linux host checks also passed with `blood run .agents/skills/guide-setup/doctor.blood` and `blood run .agents/skills/check.blood -- host`. Host checks overlap the application suite.

## Review by commit

Start at `ecf67d23` for the design and acceptance scenarios. The following commits build on one another. Each intermediate tree passed `blood check`, `blood lint` and four guide checks. The counts below include only focused checks on that tree. Review the individual diffs here and run the complete candidate for a trial.

| Commit | Review focus | Native registry, navigation and state | Workflow tests |
| --- | --- | ---: | ---: |
| `95731627` | Signed scope, period evidence, credits and supplier claims | 12 | 32 |
| `cd279824` | Reviewed change, support route, portable record and exit retest | 15 | 50 |
| `e24c36e7` | Protected quantities, approval, supplier state and replay | 21 | 72 |
| `1be0710e` | Outcome proof, rework, finance and reductions | 22 | 89 |

Commit `9bfa6648` exercises the shared history and tests withdrawal of the approved handover from #474. The review branch starts at `a11875b2`. The first implementation commit includes the v25 store protection.

## Why a fresh store is required

On disposable copies of the same trial history, the initial v24 development build showed £1,900 left to correct after a £100 credit. Main at `a11875b2` reported £2,000. Both passed `verify-store`. A v24 process could therefore overlook the reservation.

The [store model](../../tests/state/encryption.blood) failed on the added v24 rejection case before the format change. It now covers 160 states and 3,200 edges. The following checks used disposable database copies, each with its own original key.

| Database | Executable | Result |
| --- | --- | --- |
| v24 from `a11875b2` | Matching v24 | Opened the synthetic tenant, original ticket and one receipt. |
| v24 from `a11875b2` | Candidate v25 | All five operations refused. Database bytes unchanged. |
| Candidate v25 | v24 from `a11875b2` | All five operations refused. Database bytes unchanged. |
| Candidate v25 | Matching v25 | Reopened all eight reviews and the original bill reservation. |

For each mismatch, `verify-store`, `ListWorkItems`, `CreateWorkItem`, `VerifyAuditChain` and one timer-only worker cycle exited with code 1. All ten returned this fault.

```json
{"status":409,"code":"aborted","message":"unsupported store format, select a new OPENMSP_DB"}
```

The trial build used the shorter message shown. Current builds keep `409 aborted` and add recovery steps; follow [When the format check fails](../store-formats.md#when-the-format-check-fails) instead of the historical wording.

After each series the matching build passed `verify-store --expect` against its original snapshot ID and reported an intact audit chain.

### Preserve a v24 evaluation

1. Stop the listener, writers and workers. Use the original v24 executable and key to run `verify-store`. Keep the snapshot ID with the exact build revision.
2. Make a [consistent backup and verify the restored copy](../store-recovery.md#record-a-checkpoint). Preserve the original v24 database and matching executable. Protect its original key separately. Keep outstanding actions with their original build until reconciled.
3. For a v25 trial, choose an unused `OPENMSP_DB` and a fresh [store key](../runtime.md#select-the-store-key). Run every reader, writer and worker from the same build. There is no migration. Never relabel or replace the old store.
4. To return to v24, stop the trial processes. Reopen the preserved v24 store with its original build and key. Confirm the expected snapshot before resuming. Changes in a separate trial stay in that trial.

## Recorded walkthrough

A local fixture supplied an approved synthetic service and a resolved November incident. The executable served separate users over loopback. Chromium 156 exercised desktop and phone layouts at 1440 × 960 and 390 × 844. From the sign-in page, the owner chose **Organizations**, then **Open queue**. The customer started in **Overview**. Each followed **Site services**, then **Service decisions**, opened the office and checked all 64 revisions across 13 pages of history. Only the owner saw the second site. Both followed the delivery link and returned to its filtered queue. The worker ran twice in timer-only mode. It assigned one overdue period, never decided it and submitted no external work.

| Path | What the operator and customer observed | Negative check |
| --- | --- | --- |
| [Period](decision-carrier.md) | The customer challenged a 20-minute exclusion. Both 99.8611% and 99.9074% remained visible. A later correction reopened the review. Counting all 60 minutes produced a separate £100 credit proposal. | A stale confirmation returned 409 and an unrelated reader received 403. A one-penny balance discrepancy blocked export. The frozen £2,000 statement stayed identical through acknowledgement and settlement. The £35 supplier claim remained uncertain and private. |
| [Change](decision-transfer.md) | After a support exercise, the buyer accepted one item and assigned the other to contingency. A finance owner flagged a £50 difference. | The second line showed an overlap, wrong date, missing support and orphaned evidence. It offered contingency only and no portable packet. |
| [Renewal](decision-renewals.md) | The buyer chose 80 of 100 seats. The provider kept ten additional seats for reserves and spares. A separate operator verified the 90-seat result and first charge. | The supplier reply alone left the case uncertain. Replay compared 41 minutes with 60 and 30, retained the independent two-hour supplier target and left missing evidence unknown. |
| [Exit](decision-transfer.md) | A timed exercise recorded a rehearsed escalation, owner and correction. An independent reviewer verified six demonstrated steps after the retest. The exercise produced a scoped risk record. | Rehearsal alone left a gap. An outdated or cross-site download failed in the [server test](../../tests/decisions/integrated/server.blood). |
| [Outcome](decision-outcome.md) | The same departure went through reopening, manual rework, fresh proof and a finality period. One £45 fee was acknowledged and settled. The buyer and finance owner separately approved a £5 reduction. | The synthetic handoff and a contradicted check earned nothing. Customer views excluded performer costs and the private draft. |

Reopening the encrypted store preserved eight decisions, 145 rows, 230 journal entries and 107 command receipts. Both `verify-store` and `VerifyAuditChain` passed. The [rollback test](../../tests/decisions/integrated/rollback.blood) checks that a failed decision write leaves no partial accounting event.

On a separate copy, the next routine change refused an obsolete alias with HTTP 409 and kept the store unchanged. A support exercise and customer signature on the latest alias kept the delivery ID. The buyer could read the old decisions and download the replacement record. Both earlier download links returned HTTP 403.

[Provider queue](images/service-decisions.png) · [Customer's two calculations](images/period-review.png) · [Read-only replay](images/terms-replay.png) · [Customer outcome on a phone](images/outcome-review.png)

At `21d0731b` a five-column result table split "Finding" and "Verified" across several lines at 390 pixels. The follow-up uses a labeled list for each result, attempt and observation. The [report check](../../tests/decisions/outcome/workspace.blood) and [outcome model](../../tests/state/decisions/outcome/unit.blood) failed on the old layout and passed on the new one. In Chromium, both readers could inspect the results at nine widths from 320 to 1440 pixels without horizontal page overflow. All seven provider links reached the matching sources.

## Priority and review header checks

The [period tests](../../tests/decisions/period/priority.blood) put one overdue response ahead of 20 newer completed decisions. They check both sides of the deadline, filters, ties, chronological history, refusal of a stale decision and correction of a disputed period. A new report voids the pending £100 proposal and reopens review. A later finding selects 99.9074% with no credit. The earlier 99.8611% finding and proposal remain in history. The [renewal tests](../../tests/decisions/renewals/priority.blood) check that private supplier activity cannot change the customer's review and that an expired planning option is withdrawn. See the [priority models](decision-core.md#finite-bounds) for ordering bounds.

The [outcome checks](../../tests/decisions/outcome/freshness.blood) follow one unit from scope approval to acceptance. The queue and detail page keep optional rework, extra attempts and further proof under **Other available actions** while waiting. A required completion, independent observation or acceptance takes priority only for an eligible viewer. The [repair check](../../tests/decisions/period/repair.blood) withholds verification for an open or reopened incident. The reviewer can verify a later completed revision of the same work.

### Automated browser check

For #630, the workspace rendered four synthetic period views with its normal document and styles. Helium opened those static pages over loopback. At 320, 390, 768 and 1280 CSS pixels, each page's scroll width matched the viewport. At 390 × 844 the review header ended 479 to 623 pixels from the top. The customer and reviewer views included an overdue deadline of 2 May 2027 at 00:00 UTC. The accessibility tree exposed the service and review headings, role, date and reason.

Using Tab and Enter, **Next actions** focused the action section, followed by the form summary and its first select. Focused controls had a visible 3-pixel outline. The customer reached **Review this period**, the independent reviewer **Resolve the evidence**, and the finance owner **Review export · GBP 100.00**. The first finance check had led to an optional report correction; the repeat reached the proposal first. In the read-only customer view, **Identifiers and agreement** and **Review history** followed **All decisions**. These checks cover rendered navigation. Native tests cover posting the forms and rechecking authority.

### Independent walkthrough still required

Give a new operator and a customer reviewer the dispute separately, without coaching. Ask: "Who must act next, by when, and what changes if the 20 minutes are excluded?" Record each person's role, device and assistive technology, time to identify the action and deadline, errors and whether they recognized the separate financial approval. Score against 60 of 43,200 minutes (99.8611%, £100 proposed) and 40 of 43,180 (99.9074%, no credit). Use the [walkthrough protocol](decision-walkthrough.md) and the empty [observation sheet](../../evidence/decision-walkthrough/observations.json) to record each attempt, and validate a completed copy with `tests/decisions/period/walkthrough.blood`. The checked-in sheet contains no participants. The [later keyboard and Orca checks](enterprise-journeys.md#separate-machine-observations-from-participant-results) are automated. Participant timings, comprehension and observed screen-reader use remain unmeasured.

## Remaining gates

Hosted CI, independent product acceptance and review of the store transition remain separate gates. This local run covers Linux only. This exercise provides no production approval, market validation, compliance assessment, live supplier action, account migration or evidence of actual funds moving.
