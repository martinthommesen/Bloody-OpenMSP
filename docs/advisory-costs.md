# Compare a year of advisory costs

**Test a capped flat subscription against a charge per technician.** Only flat caps the adviser's bill as staffing and ticket volumes grow. Per-technician billing could save a small provider money. Charging per ticket risks discouraging incident reports.

**Status: illustrative only; no commercial model is chosen.** This [working decision](https://github.com/martinthommesen/Bloody-OpenMSP/issues/548) is an exercise, not an offer, approved price or customer quote. All amounts are fictional cost units (CU), before tax. No market prices enter the calculation. A commercial owner must authorize any price separately; see [decision status and missing evidence](#decision-status-and-missing-evidence).

## Published inputs and assumptions

### Published inputs

These come from project documents, not a price list or market survey. They define scope, counters and workload shape; they do not set a fee.

| Published input | Source | How this comparison uses it |
| --- | --- | --- |
| Advisory scope. The managed service provider (MSP) runs the installation, pays for hosting, applies patches and handles incidents and notices. It controls customer data, keys and backups, approves the recovery point, restores and verifies before reopening. The adviser sees only a redacted example. Essential controls stay open. | [Advisory boundary](adr/0007-support-boundary.md) | Fixes what advice covers. Hosting, incidents, recovery and customer data stay in the MSP budget, not the advice fee. |
| Annual workload. Ten ordinary months, two peak months and four upgrades; advice 26 small / 40 larger hours, including six hours of administration and one hour per upgrade review; MSP operations 60 / 140 hours, including two hours per upgrade. | [Who does the work?](adr/0007-support-boundary.md#who-does-the-work) | Gives both examples the same seasonal shape and annual hours. The monthly split below is an assumption. |
| Usage counter. Sum `trouble_tickets_count` from one verified statement revision per company per closed UTC month. Never sum revisions. | [Export verified usage](usage.md#export-verified-usage) | Defines the usage option's ticket volume V. Usage statements measure activity, not fees. |
| Reference server budget. USD 137.40 infrastructure plus USD 120 staff per month and USD 240 setup, checked 1 January 2027 for one private server. | [Monthly budget](deployment/single-server-reference.md#monthly-budget) | Order-of-magnitude check only. It is a dated USD cost comparison, not a CU rate or a tested service. |

### Illustrative assumptions

All rates, monthly staffing and usage, infrastructure and exit amounts below are assumptions in fictional CU. Third-party list prices are not copied because plans and currencies change and do not match these workloads. Each MSP runs one installation. Use the same monthly inputs for all three options: ordinary and peak (July and August). All options allow **unlimited requester accounts at no charge**, not unlimited capacity.

| MSP | Requesters | Technicians T | New tickets V | Advice hours H | MSP host hours before upgrades | Compute + storage + backups (CU) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Small | 200 to 400 | 5 to 8 | 450 to 1,400 | 1 to 3 | 4 to 6 | 80 + 25 + 15 |
| Larger | 2,000 to 3,500 | 18 to 30 | 1,800 to 4,200 | 2 to 5 | 10 to 16 | 260 + 90 + 50 |

The monthly split adds up to the published annual hours: advice `10 × 1 + 2 × 3 + 6 + 4 = 26` small and `10 × 2 + 2 × 5 + 6 + 4 = 40` larger; MSP operations `10 × 4 + 2 × 6 + 4 × 2 = 60` small and `10 × 10 + 2 × 16 + 4 × 2 = 140` larger.

| Monthly base (CU) | Counting rule |
| --- | --- |
| Flat: `500` | Per installation. |
| Technician: `50 × max(6, T)` | Count each named person authorized to work tickets that month once across companies, including seasonal staff. No proration. Use the roster, not profiles. Exclude requester-only, read-only and machine accounts. |
| Usage: `260 + 0.20 × max(0, V − 300)` | Pool new trouble tickets across companies before deducting the monthly 300. Include automated creations, not edits or exact retries. No carryover. |

For usage, agree the company list and sum `trouble_tickets_count` from one [verified revision](usage.md#export-verified-usage) per company per closed UTC month. Never sum revisions. Pause disputed charges and agree any correction against the previous calculation.

Assume troubleshooting and patch guidance on weekdays, 09:00 to 17:00 Europe/Oslo excluding agreed holidays. No on-call duty, hands-on fixes or guaranteed response.

1. **Support and overages:** Two advice hours are included monthly, with no carryover. Up to three extra whole hours require prior MSP approval; further work needs a new agreement. All extras here are approved, so add `100 × max(0, H − 2)` to the base.
2. **Year-one bill and upgrades:** Add ten ordinary and two peak invoices plus 600 for six hours of setup advice in January (the six hours of administration in the published annual workload). The published annual advice hours include four hours of upgrade review. Assume one hour of upgrade planning in each of March, June, September and December is covered by the recurring base at no extra invoice charge, separate from H.
3. **MSP budget and infrastructure:** Add monthly infrastructure plus 60 per MSP host hour, including two additional hours per upgrade. Exclude ordinary service-desk payroll.
4. **Exit:** No mandatory fee. Optional handover advice adds 300 for three hours in December. Migration and third-party data transfer are outside the estimate.

**Stop here for an unaided check.** Give a second reader the same staffing, usage and seasonal peak for each option. Ask them to reproduce each ordinary and high-usage (peak) invoice, the peak budget and annual totals with and without assisted exit. Then add 100 requester-only accounts in each peak without adding technicians, and separately add 100 extra tickets per peak. Hold everything else fixed. Record which charges move, where the options tie, and which input could reverse the recommendation. Save calculations and any unclear terms before comparing.

## Check your figures

Peak means **each** of July and August, not necessarily the largest payment month. Only budgets include hosting. Only the exit columns include assisted exit. All figures are CU. For usage, split the monthly base into the fixed `260` and the ticket overage `0.20 × max(0, V − 300)`. MSP host cost uses 60 CU per hour: 6 small / 16 larger peak hours, and 60 / 140 annual hours including four upgrades.

**Monthly invoices and high-usage month budget.**

| MSP / option | Ordinary invoice | Peak fixed base | Peak ticket overage | Peak advice overage | Peak invoice | Peak infrastructure | Peak MSP host cost | Peak budget |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Small / flat | 500 | 500 | 0 | 100 | 600 | 120 | 360 | 1,080 |
| Small / technician | 300 | 400 | 0 | 100 | 500 | 120 | 360 | 980 |
| Small / usage | 290 | 260 | 220 | 100 | 580 | 120 | 360 | 1,060 |
| Larger / flat | 500 | 500 | 0 | 300 | 800 | 400 | 960 | 2,160 |
| Larger / technician | 900 | 1,500 | 0 | 300 | 1,800 | 400 | 960 | 3,160 |
| Larger / usage | 560 | 260 | 780 | 300 | 1,340 | 400 | 960 | 2,700 |

No upgrade falls in July or August. Upgrade planning and the two MSP host hours per upgrade fall in March, June, September and December and appear in year one.

**Year-one bill, MSP budget and exit.**

| MSP / option | 10 ordinary + 2 peak invoices | Setup advice | Year-one bill | Infrastructure (12 months) | MSP host cost (incl. 4 upgrades) | Year-one budget | Optional exit | Budget with exit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Small / flat | 6,200 | 600 | 6,800 | 1,440 | 3,600 | 11,840 | 300 | 12,140 |
| Small / technician | 4,000 | 600 | 4,600 | 1,440 | 3,600 | 9,640 | 300 | 9,940 |
| Small / usage | 4,060 | 600 | 4,660 | 1,440 | 3,600 | 9,700 | 300 | 10,000 |
| Larger / flat | 6,600 | 600 | 7,200 | 4,800 | 8,400 | 20,400 | 300 | 20,700 |
| Larger / technician | 12,600 | 600 | 13,200 | 4,800 | 8,400 | 26,400 | 300 | 26,700 |
| Larger / usage | 8,280 | 600 | 8,880 | 4,800 | 8,400 | 22,080 | 300 | 22,380 |

**Sample quote to reproduce (illustrative).** For the larger MSP on usage, July costs `260 + 0.20 × (4,200 − 300) + 100 × (5 − 2) = 1,340` invoiced. Add infrastructure `260 + 90 + 50 = 400` and `16 × 60 = 960` for MSP host hours to reach a peak budget of `2,700`. Year one is `10 × 560 + 2 × 1,340 + 600 = 8,880` invoiced. Add `12 × 400 = 4,800` infrastructure and `(10 × 10 + 2 × 16 + 4 × 2) × 60 = 8,400` host hours to reach `22,080`; optional three-hour handover in December adds `300` for `22,380`. The small MSP adds `12 × 120 + 60 × 60 = 5,040` for infrastructure and host hours.

## What could change the choice?

- **Requesters:** Accounts alone change nothing. With 100 requester-only accounts in each peak and no additional technicians, all six ordinary, peak and annual totals stay unchanged. With 100 more tickets in each peak, only usage rises: `0.20 × 100 = 20` per peak, `40` per year for either MSP.
- **Monthly ties:** At equal advice hours, flat matches technician at `T = 10` technicians (`50 × 10 = 500`); flat costs less above 10 and technician costs less below. Flat matches usage at `V = 1,500` tickets (`260 + 0.20 × 1,200 = 500`); usage costs less below and flat costs less above. Usage matches technician at `V = 250 × max(6, T) − 1,000`: 500 to 1,000 tickets for the small MSP (T = 5 to 8) and 3,500 to 6,500 for the larger one (T = 18 to 30). Below each threshold usage costs less; above it technician costs less.
- **Seasonal hiring:** The small MSP saves 60 annually with technician over usage (`4,660 − 4,600`). A ninth technician in both peaks adds `2 × 50 = 100`, making technician `4,700` and usage cheaper by 40. For the small MSP at ordinary ticket volume 450, peak volume of 1,250 makes technician and usage tie for the year; lower peak volume favours usage.
- **Predictability:** Flat costs the small MSP 2,200 more than technician in year one (`6,800 − 4,600`) but costs least for the larger MSP (`7,200` bill versus `8,880` usage and `13,200` technician). Its monthly invoice of 500 to 800 gives a first-year bill range of `12 × 500 + 600 = 6,600` to `12 × 800 + 600 = 10,200` before optional exit. Neither variable base nor the MSP's own operating costs have a ceiling.
- **Uncertainty:** The small MSP's choice between technician and usage turns on one additional seasonal technician or about 150 fewer peak tickets. The flat option depends on small buyers accepting a 2,200 CU first-year premium and on renewals funding delivery and core maintenance. The larger MSP's flat advantage holds across the assumed volumes and staffing, but depends on actual advice demand beyond five hours per month, which needs a new agreement, and on measured hosting, advisory and exit costs for the MSP budget.

## Decision status and missing evidence

This record names the missing evidence instead of claiming a commercial choice. Prices remain illustrative until a commercial owner approves them separately.

| Item | Status |
| --- | --- |
| Working hypothesis | Test a capped flat subscription against a per-technician charge, with usage as the metered alternative and unlimited requester accounts at no charge. |
| Commercial owner choice | Pending human authorization. No model, rate, discount or customer quote is approved. |
| Prices and quotes | Fictional CU only. Not an offer, published price or commitment. |
| Arithmetic check | A separate computation matched every figure in the tables and sensitivity checks. This checks arithmetic only, not buyer understanding. |
| Buyer reproduction | Pending. A second reader must reproduce the peak invoice and annual total unaided and show which charges move when requesters are added without technicians. |

**Missing evidence before a commercial owner can choose:**

- An unaided buyer's calculation and budget for both MSP profiles, including willingness to pay the flat premium (small: 2,200 CU more than technician in year one; larger: 1,680 CU less than usage and 6,000 CU less than technician) and whether charging per ticket discourages incident reports.
- Twelve months of actual monthly rosters (named people authorized to work tickets, including seasonal staff), ticket counts by company from verified usage statement revisions, approved advice hours, demand beyond five hours per month, and upgrade staffing and timing.
- Measured hosting, storage, backup and off-host recovery costs from dated provider quotes; measured advisory and handover minutes; actual exit effort and third-party transfer costs; payment terms, currency and tax treatment.
- The commercial owner's recorded choice, rationale and approval date. Until recorded, keep prices illustrative and quote nothing as approved.

**Review trigger.** Revisit after a second reader reproduces the quotes and operators rehearse recovery (#553), or sooner if custody, coverage or funding assumptions fail.
