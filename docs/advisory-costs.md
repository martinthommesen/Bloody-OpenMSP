# Compare a year of advisory costs

**Test a capped flat subscription against a charge per technician.** Only flat caps the adviser's bill as staffing and ticket volumes grow. Per-technician billing could save a small provider money. Charging per ticket risks discouraging incident reports.

This [working decision](https://github.com/martinthommesen/Bloody-OpenMSP/issues/548) is an exercise, not an offer or approved pricing. All amounts are fictional cost units (CU), before tax. No market prices enter the calculation.

**What the project documents.** Under the [advisory boundary](adr/0007-support-boundary.md), the managed service provider (MSP) runs the installation, pays for hosting, applies patches and handles incidents and notices. It controls customer data, keys and backups, approves the recovery point, restores and verifies before reopening. The adviser sees only a redacted example. Essential controls stay open. [Usage statements](usage.md) measure activity, not fees.

## Try the comparison

**Assumptions.** Each MSP runs one installation. Use the same monthly inputs for all three options: ordinary → peak (July and August). All allow **unlimited requester accounts at no charge**, not unlimited capacity.

| MSP | Requesters | Technicians T | New tickets V | Advice hours H | MSP host hours before upgrades | Compute + storage + backups (CU) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Small | 200 → 400 | 5 → 8 | 450 → 1,400 | 1 → 3 | 4 → 6 | 80 + 25 + 15 |
| Larger | 2,000 → 3,500 | 18 → 30 | 1,800 → 4,200 | 2 → 5 | 10 → 16 | 260 + 90 + 50 |

| Monthly base (CU) | Counting rule |
| --- | --- |
| Flat: `500` | Per installation. |
| Technician: `50 × max(6, T)` | Count each named person authorized to work tickets that month once across companies, including seasonal staff. No proration. Use the roster, not profiles. Exclude requester-only, read-only and machine accounts. |
| Usage: `260 + 0.20 × max(0, V − 300)` | Pool new trouble tickets across companies before deducting the monthly 300. Include automated creations, not edits or exact retries. No carryover. |

For usage, agree the company list and sum `trouble_tickets_count` from one [verified revision](usage.md#export-verified-usage) per company per closed UTC month. Never sum revisions. Pause disputed charges and agree any correction against the previous calculation.

Assume troubleshooting and patch guidance on weekdays, 09:00–17:00 Europe/Oslo excluding agreed holidays. No on-call duty, hands-on fixes or guaranteed response.

1. **Recurring invoice:** Two advice hours are included monthly, with no carryover. Up to three extra whole hours require prior MSP approval. Further work needs a new agreement. All extras here are approved, so add `100 × max(0, H − 2)` to the base.
2. **Year-one bill:** Add ten ordinary and two peak invoices plus 600 for six hours of setup advice in January. One hour of upgrade planning each March, June, September and December is included separately from H.
3. **MSP budget:** Add monthly infrastructure plus 60 per MSP host hour, including two additional hours per upgrade. Exclude ordinary service-desk payroll.
4. **Exit:** No mandatory fee. Optional handover advice adds 300 for three hours in December. Migration and third-party data transfer are outside the estimate.

**Stop here for an unaided check.** Record each peak invoice and budget, then annual totals with and without assisted exit. Add 100 requester-only accounts in each peak, then 100 extra tickets per peak. Hold everything else fixed. Where do the options tie? Save your calculations and any unclear terms before comparing.

## Check your figures

Peak means **each** of July and August, not necessarily the largest payment month. Only budgets include hosting. Only the last column includes assisted exit. All figures are CU.

| MSP / option | Ordinary invoice | Peak invoice | Peak budget | Year-one bill | Year-one budget | Budget with exit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Small / flat | 500 | 600 | 1,080 | 6,800 | 11,840 | 12,140 |
| Small / technician | 300 | 500 | 980 | 4,600 | 9,640 | 9,940 |
| Small / usage | 290 | 580 | 1,060 | 4,660 | 9,700 | 10,000 |
| Larger / flat | 500 | 800 | 2,160 | 7,200 | 20,400 | 20,700 |
| Larger / technician | 900 | 1,800 | 3,160 | 13,200 | 26,400 | 26,700 |
| Larger / usage | 560 | 1,340 | 2,700 | 8,880 | 22,080 | 22,380 |

**Larger MSP, usage.** July costs `260 + 0.20 × (4,200 − 300) + 100 × (5 − 2) = 1,340`. With hosting: `1,340 + 400 + 16 × 60 = 2,700`. Year one: `10 × 560 + 2 × 1,340 + 600 = 8,880` invoiced. Add `12 × 400 + 140 × 60 = 13,200` for operations and 300 for handover to reach 22,380. The small MSP adds `12 × 120 + 60 × 60 = 5,040` for operations.

## What could change the choice?

- **Requesters:** Accounts alone change nothing. With 100 more tickets in each peak, only usage rises: 20 per peak, 40 per year for either MSP.
- **Monthly ties:** At equal advice hours, flat matches 10 technicians or 1,500 tickets. Usage matches technician at `V = 250 × max(6, T) − 1,000`: 500 → 1,000 tickets for the small MSP and 3,500 → 6,500 for the larger one. Below each threshold usage costs less.
- **Seasonal hiring:** The small MSP saves 60 annually with technician over usage. A ninth technician in both peaks adds `2 × 50 = 100`, making usage cheaper by 40.
- **Predictability:** Flat costs the small MSP 2,200 more than technician in year one but costs least for the larger MSP. Its monthly invoice of 500–800 gives a first-year range of `12 × 500 + 600 = 6,600` to `12 × 800 + 600 = 10,200` before optional exit. Neither variable base nor the MSP's own operating costs have a ceiling.

An independent computation matched all 36 results. That checks arithmetic, not buyer understanding or willingness to pay. A commercial decision still needs an unaided buyer's calculations and budget, a year of monthly rosters, ticket counts and approved hours, staffing for upgrades and demand beyond five hours, and measured hosting, exit and advisory costs. Reconsider flat if small buyers reject the premium or renewals cannot fund delivery and core maintenance.
