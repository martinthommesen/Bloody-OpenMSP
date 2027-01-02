# Carrier decision answer key

[Carrier review](decision-carrier.md) · [Network](../../tests/decisions/carrier/fixtures/carrier_network_v1.json) · [Contract](../../tests/decisions/carrier/fixtures/carrier_contract_v1.json) · [Operator stream](../../tests/decisions/carrier/fixtures/operator_stream_v1.json) · [Witness stream](../../tests/decisions/carrier/fixtures/witness_stream_v1.json) · [Changed input](../../tests/decisions/carrier/fixtures/changed_input_v1.json) · [Expected answers](../../tests/decisions/carrier/fixtures/expected_answers_v1.json)

This pre-implementation key pins a synthetic April 2027 UTC month before any OpenMSP run. The 43,200-minute denominator is 30 × 24 × 60. Target 999,000 ppm is 99.9000%; the separate 5% credit rule on £2,000 is £100.00 (10,000 minor units). Supplier claim £35.00 (3,500 minor units) uses a separate clause and is never netted.

| Site / case | Evidence and interval | Unavailable / eligible | Availability | Target | Proposed money | Decision |
| --- | --- | ---: | ---: | --- | ---: | --- |
| Warehouse | Working backup; 0 loss | 0 / 43,200 | 100.0000% | met | £0.00 | `CLOSE_NO_REMEDY`; separate £35 supplier claim `PROPOSED` |
| Store `COUNT_ALL` | Both streams: 10:00 to 11:00 loss | 60 / 43,200 | 99.8611% | missed | £100.00 customer credit | `REMEDY_REVIEW`; separate proposal only |
| Store `APPLY_EXCLUSION` | Notice v1: 10:00 to 10:20 inside loss | 40 / 43,180 | 99.9074% | met | £0.00 | `CLOSED_NO_REMEDY`; keep both calculations |
| Store disputed | 20-minute window 12:00 to 12:20 outside loss | 60 / 43,200 | 99.8611% | missed | £100.00 | Exclude refused; equal duration is not eligibility |
| Clinic | Operator and witness missing | unknown | unknown | unknown | £0.00 | `UNRESOLVED`; no finding |
| Depot | Both report 10:00 to 11:00 from one causal source | unknown | unknown | unknown | £0.00 | `UNRESOLVED`; not independent confirmation |

Recovery samples at 11:00 UTC show current health only and cannot erase the preceding 60-minute loss. Notice v2 changes to 10:40 to 11:00 with the same 20-minute duration; it requires report source version 2 and clears prior selection, vote and pending credit. Reports are stale before completion or after 2027-05-08T00:00:00Z; the supplier deadline is exclusive at 2027-05-15T00:00:00Z. A buyer or named resolver must act explicitly; silence only escalates. Changing the witness end to 11:01 makes intervals contradictory, flags the store mismatch on reopen and yields no credit. These finite synthetic pins do not prove real carrier, legal, billing or payment behavior.
