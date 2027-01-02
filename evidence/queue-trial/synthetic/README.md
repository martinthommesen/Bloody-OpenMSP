# Anonymized synthetic one-queue rehearsal

**Every observation, cost, settlement and decision in this directory is invented. This is not a provider trial.** No independent MSP, provider operator, implementation lead, customer reviewer or finance reviewer participated. No real names, contact details, private configuration, customer records, supplier claims or payments are present. The scorer labels these files `example`, not `exercise`; do not present them as provider results or an adoption decision.

The [trial brief](../../../docs/verification/queue-trial.md) defines the cases and scoring. The [decision record](../../../docs/verification/queue-trial-decision.md) records the current hold and the allowed outcomes. This directory checks the offline mechanics only.

## Files

| File | Purpose |
| --- | --- |
| `provider-a.csv` / `provider-b.csv` | Invented paired observation packets for providers A and B. Both use role labels only and counterbalance which tool runs first. |
| `costs-a.json` / `costs-b.json` | Invented cost sheets with GBP minor units, loaded role rates, separate cost categories, two losses, one independently verified £6 settlement, and proposed credits and claims kept outside net cost. Party, person, loss and receipt codes are invented integers. |
| `report-a.json` / `report-b.json` | Scorer output for each packet with its matching cost sheet. Party codes are renumbered and private codes are omitted. |
| `stopped-a.csv` / `report-stopped-a.json` | Invented partial packet stopped on `unaccounted`; the scorer returns only the stop record and leaves the cost sheet unread. |
| `decision-record.md` | Anonymized synthetic decision record showing how to record a decision before comparing providers. |
| [`../test_exercise.py`](../test_exercise.py) | Reproduces the reports and checks anonymization and safety-stop handling. |

## Reproduce

From the repository root:

```sh
python3 -I evidence/queue-trial/test_exercise.py
python3 -I evidence/queue-trial/score.py --costs evidence/queue-trial/synthetic/costs-a.json < evidence/queue-trial/synthetic/provider-a.csv
python3 -I evidence/queue-trial/score.py --costs evidence/queue-trial/synthetic/costs-b.json < evidence/queue-trial/synthetic/provider-b.csv
python3 -I evidence/queue-trial/score.py --costs /nonexistent/costs.json < evidence/queue-trial/synthetic/stopped-a.csv
```

## What the invented data shows

- **Provider A:** 8 incumbent versus 10 OpenMSP correct critical cases in two staff hours each, 4 versus 5 per hour, a 25% gain on both total and unassisted rates with no blocks. Invented net cost is £113.50 for the incumbent and £112.50 for OpenMSP, a difference of -£1.00.
- **Provider B:** 125% total and 100% unassisted gain, blocked by a missed backup case, one intervention on the late reply and one false notice. Invented net cost is £113.50 for the incumbent and £72.90 for OpenMSP, a difference of -£40.60; the lower cost does not clear the quality holds.
- **Both:** outstanding losses are £12.00 across two invented parties. One £6.00 recovery is settled with independent review. Proposed customer credits of £20.00, proposed supplier claims of £60.00 and unknown avoided errors stay outside net cost.
- **Stopped packet:** returns `status: stopped`, `stop: unaccounted`, provider A and evidence `example`, with no rates and no cost comparison.

## Limits

These files do not establish replication, market validation, savings, operator acceptance, staff or budget commitment or an adoption decision. The scorer cannot verify witness independence, truthful timekeeping or settlement evidence. A real trial needs the [#544](https://github.com/martinthommesen/Bloody-OpenMSP/issues/544) participation agreement, separate authorization for outreach, two unrelated providers on different networks and private role records. Keep real observations, names, private configuration and customer records out of the repository.
