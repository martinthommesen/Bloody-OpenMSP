# Record the one-queue trial decision

[Trial brief](queue-trial.md) · [Scorer](../../evidence/queue-trial/score.py) · [Synthetic rehearsal](../../evidence/queue-trial/synthetic/README.md) · [#544](https://github.com/martinthommesen/Bloody-OpenMSP/issues/544) · [#624](https://github.com/martinthommesen/Bloody-OpenMSP/issues/624) · [#543](https://github.com/martinthommesen/Bloody-OpenMSP/issues/543)

## Current decision record

**Status: hold. No independent provider has agreed to the [trial brief](queue-trial.md), no outreach has been authorized, and no trial has been run with real participants.** This record contains no provider observations, private configuration, customer records, staff commitments, budgets or settlement evidence. Both provider slots remain unfilled and expansion is not authorized.

| Decision record | Provider A | Provider B |
| --- | --- | --- |
| Build, setup differences and network changes | Unknown — slot unfilled | Unknown — slot unfilled |
| Correct cases, unassisted cases, rates, variation, quality exceptions and first correct update | Unmeasured | Unmeasured |
| Incumbent and OpenMSP net cost, unrecovered loss and independently settled recoveries | Unknown | Unknown |
| Proposed credits, proposed supplier claims and estimated errors avoided (not cash) | Unknown | Unknown |
| Staff or budget commitment and conditions | Unknown | Unknown |
| Outcome, owner, date, reasons and next review | Hold; owner unassigned; no expansion | Hold; owner unassigned; no expansion |

**Owner:** unassigned. A provider owner must be named under [#544](https://github.com/martinthommesen/Bloody-OpenMSP/issues/544) before any timed attempt; publish only a role label. Repository maintainers cannot record a provider's decision on its behalf. Separate authorization is required for outreach, contacting organizations, live migrations or using any real data.

## Choose one outcome

Record each provider's outcome before comparing them. Use one of these outcomes and record the owner, date, reasons and next review:

| Outcome | When to choose | Effect on expansion |
| --- | --- | --- |
| Stop | Any safety stop (unauthorized disclosure, unaccounted migration record or irreversible loss of work), inability to run or verify the agreed cases, or an unfilled role. | No expansion. Retain originals privately; do not publish details of a disclosure or loss. |
| Narrow to decision reporting alongside the incumbent | Only decision reporting and evidence work is repeatable with the incumbent authoritative; the queue itself is not ready to replace. | Keep the incumbent authoritative; record conditions and a new review date. |
| Supported managed-network deployment | Both independent providers pass every agreed criterion: setup complete, all ten critical cases correct and unassisted, no quality or help increase, first correct update not slower, at least 25% gain on both total and unassisted rates, acceptable net value after costs, and named staff, budget and support owners. | Only then consider a supported deployment. Record what provider B had to change. |

Keep AI, a visual workflow builder and further industries outside the trial. Revisit expansion when independent buyers choose a [second workflow](../service-comparison.md).

## Accounting fields

Use the [cost sheet](queue-trial.md#compare-costs-for-one-provider) for each provider and tool. Keep these separate:

- **Net cost** is labor plus deployment and training, integration, additional desk costs, ongoing topology repairs, support, hosting, exit effort and documented losses, less recoveries with settlement evidence.
- **Unrecovered loss** is the part of a loss without an independently verified settled receipt.
- **Proposed credits, proposed supplier claims and estimated errors avoided** appear beside the calculation and are never treated as cash.
- **Party liability** stays separate. Reports renumber parties in ascending private code order and omit private loss, receipt and person codes.
- **Unknown amounts** stay `null`; explicit zero is `0`.

## Synthetic rehearsal (invented data only)

The [synthetic rehearsal](../../evidence/queue-trial/synthetic/README.md) checks the complete pipeline on two invented providers with no names, private configuration or customer records. It uses the scorer's `example` evidence type and is **not a provider trial**. Reproduce it from the repository root:

```sh
python3 -I evidence/queue-trial/test_exercise.py
python3 -I evidence/queue-trial/score.py --costs evidence/queue-trial/synthetic/costs-a.json < evidence/queue-trial/synthetic/provider-a.csv
python3 -I evidence/queue-trial/score.py --costs evidence/queue-trial/synthetic/costs-b.json < evidence/queue-trial/synthetic/provider-b.csv
```

The checked-in [provider A report](../../evidence/queue-trial/synthetic/report-a.json) and [provider B report](../../evidence/queue-trial/synthetic/report-b.json) show how quality holds survive lower cost. The [synthetic decision record](../../evidence/queue-trial/synthetic/decision-record.md) demonstrates the required fields without recording a real decision.

| Invented item | Provider A | Provider B |
| --- | --- | --- |
| Arithmetic screen | 8 incumbent versus 10 OpenMSP correct cases in two staff hours each: 4 versus 5 per hour, 25% gain on total and unassisted rates, no blocks. | 125% total and 100% unassisted gain, blocked by a missed backup case, one intervention on the late reply and one false notice. |
| Quality | Incumbent has 2 mistakes on poll and window; OpenMSP has none. First correct update 180 s for both. | Incumbent has 2 mistakes on poll and window; OpenMSP has 1 intervention, 1 false notice and 9/10 correct, 8/10 unassisted. First correct update 180 s for both. |
| Net cost (GBP, invented) | Incumbent £113.50, OpenMSP £112.50, difference -£1.00. | Incumbent £113.50, OpenMSP £72.90, difference -£40.60. |
| Losses and settlements | Outstanding £12.00 across two invented parties; £6.00 settled with independent review. | Outstanding £12.00 across two invented parties; £6.00 settled with independent review. |
| Excluded from net cost | Proposed credits £20.00, proposed claims £60.00, avoided errors unknown. | Proposed credits £20.00, proposed claims £60.00, avoided errors unknown. |
| Synthetic outcome | Clears the arithmetic and quality screen only; still needs real provider judgment, commitments and a support owner. | Blocked; repeat the failed cases on a new build before reconsidering. |

The [stopped packet](../../evidence/queue-trial/synthetic/stopped-a.csv) shows a safety stop during the first critical case: the scorer returns only the [stop record](../../evidence/queue-trial/synthetic/report-stopped-a.json) and does not open the cost sheet.

## Record a real decision

1. Confirm the [#544](https://github.com/martinthommesen/Bloody-OpenMSP/issues/544) participation agreement and separate authorization for outreach. Name roles privately; publish only role labels.
2. Run the paired exercise with fresh copies, alternating order and the [#622](https://github.com/martinthommesen/Bloody-OpenMSP/issues/622) answer key. Retain private originals.
3. Score each provider separately with the [offline scorer](../../evidence/queue-trial/score.py) and its cost sheet. Check safety stops and quality blocks first.
4. Each provider owner records the outcome, owner, date, reasons and next review before comparing providers.
5. Compare only after both records exist. Stop on a safety event, publish only anonymized results and revisit a second workflow when independent buyers choose it.

## Remaining gates

No independent provider, desk operator, implementation lead, customer reviewer, finance reviewer or review owner is named. No outreach authorization, real observations, signed costs, settlement evidence, staff or budget commitment or operator acceptance exists. The synthetic rehearsal verifies only the offline mechanics; it does not establish replication, market validation, savings or an adoption decision.
