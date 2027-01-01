# Compare a response rule against a past outage

A delivery on a working radio backup still meets its requirement. A second delivery has no fresh reading. Would asking for a case and customer notice when the state is unknown change the response at both sites?

Use [CompareServiceActionPolicies](reference/assurance.md#compareserviceactionpolicies) as the provider owner on one synthetic company. It is a local calculation, not a worker run. It does not create a case, timer, dispatch, charge, approval or other operational record. It never calls an inference service.

## Run the control first

On a disposable installation, choose a past incident and replace the example site and delivery IDs. Use Unix seconds. This example checks two successive seconds, ending just as the clinic's reading expires.

```json
{
  "tenant_id": "acme",
  "started_at": 1800000020,
  "ends_at": 1800000022,
  "interval_secs": 1,
  "deliveries": [
    {"site_id": "depot", "service_id": "warehouse-access"},
    {"site_id": "clinic", "service_id": "clinic-access"}
  ],
  "proposal": {},
  "rates": {"currency": "GBP", "case_minor": 1200, "notice_minor": 50, "approval_minor": 175}
}
```

1. Keep the request and `report`. Check that each pair in `policies` has the same `revision` and `differences` is empty. Both runs use **today's** settings on the same **historical** observations. This is not a reconstruction of which policy ran at the time.
2. Change only `proposal` to `{"unknown_site":"REQUEST_CASE_AND_NOTICE"}`. Check that the control's `position`, original policy revisions and `assessments[].known` still match. If not, rerun the control.
3. Inspect `changed_deliveries`. Each entry in `differences` gives the rule, time, site and both outcomes. In the [controlled scenario](../tests/assurance/comparison.blood), the clinic changes at the second assessment. The current rule calls for impact review only. The proposal requests one case, a notice to that site's viewers and two approvals. The depot remains `REDUNDANCY_LOST`: the `guaranteed.supporting` witness on its delivery requirement names the working radio. The unknown-site rule does not match.
4. To review or export, repeat the same request with `expected_comparison` set to that run's `comparison_id`. Save the returned `report` as private JSON only after success. Current company, site and shared-supply access still apply. The report contains staff evidence, not a customer notice. Never send a cached copy in place of a fresh authorized read.
5. Add a late clinic observation from the incident. Repeating the old check must fail. Run a new comparison and examine `late` and `revised`; both decisions still use `known`. A late failure may change the diagnosis without changing what the operator could have known.

## Interpret the decisions

- The command uses the [historical map](service-map.md) at the **last second of each interval** in `[started_at, ends_at)`. Each assessment asks what a new interruption would call for at that point. It does not replay prior cases, duplicate suppression, operator interventions, recovery or elapsed clocks. Do not sum repeated assessments as separate incidents. At a wider interval, events between checks may not be visible. Use one-second intervals for a close view.
- `known` includes the service revision, dependency witnesses, source times and gaps. `incomplete` warns about missing evidence; a failed component need not imply a failed service. `revised` appears only if later receipts change the historical view. Neither a late sample nor a live replacement fills an earlier gap for either run.
- `policies` records each saved version (zero if absent), monitoring version and effective rule set. `revision` identifies the content, including the unknown rule. The proposed side inherits the saved version; it has no new saved record. For an enabled policy, propose one field accepted by [response settings](assurance.md#choose-what-can-happen), such as `{"publish_notices":false}`. A proposed policy must still be valid. `gate` shows the automatic action decision under current permissions, signed inputs and subscription requirements. A changed binding can hold automatic action.
- The comparison-only `unknown_site` choices are `REVIEW_ONLY` (current), `REQUEST_CASE` (provider owner approval) and `REQUEST_CASE_AND_NOTICE` (also site approval for the site inbox). These model **requests for manual approval** even if automatic action is disabled. `REQUEST` is not an automatic `OPEN` or `PUBLISH`. `affected` means a case or notice would be requested or initiated, not a confirmed outage. `notification_audiences` identifies a role at the named site, never recipient addresses or external routing.
- Rates are estimates supplied for this exercise, in currency minor units per case, notice and required approval. For the clinic the change is 1,200 + 50 + 2 × 175 = 1,600 minor units (£16). `priced_minor` is the known subtotal. If an applicable rate is missing, see `missing_rates`; the complete `estimated_minor` and `cost_change_minor` are withheld rather than assuming zero. There is no currency conversion or billing.

Select one to eight distinct deliveries, whole positive intervals, at most seven days and 64 assessments across all deliveries. The combined assessment budget is 1 MiB. Narrow the selection on a limit error. One read uses the complete company journal and the [map's retention limits](reference/service-map.md#reconstructservicemap).

The comparison ID binds the reviewer, company, store position, rules, window, rates and evidence. Any company journal advance conservatively invalidates it, even if the displayed decisions would be unchanged. No historical snapshot is stored. If access is lost, history has expired or the check conflicts, stop using the export for review. **No comparison ID can authorize activation**, even before it goes stale. The manual unknown-site proposal cannot be installed as an automatic policy.
