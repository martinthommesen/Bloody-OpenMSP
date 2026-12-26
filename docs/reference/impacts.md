# Service impacts

[Command reference](../reference.md) · [Access and retries](../commands.md)

Use the [impact guide](../impacts.md) for status meanings and the evidence needed to restore service. These commands are for operators and administrators. Customer principals, including clients, cannot read private causes or review history.

## ConfigureServiceResponse

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Bind `site_id` and `service_id` at the current `service_version`. Set `expected_version` to zero for the first profile and the current response version thereafter. Supply a boolean `enabled`, integer `recovery_hold_secs` from 0 through 86400 and a single-line `reason`. Returns `response`. An open impact prevents disabling the response. Its recovery interval stays fixed. The server sets `tracking_since` to the enrollment time in Unix seconds and preserves it across edits until tracking stops.

## ListServiceResponses

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Filter `responses` by optional `site_id` and `service_id`. Use `page` to walk the results. A changed delivery needs an explicit new binding even if the response is still enabled.

## AssessServiceImpacts

Write · Access `staff` · Scope `tenant` · Retry `require_key`

Reassess all enabled deliveries in this company using current evidence. Returns `evaluated`, `opened`, `changed`, `recovered` and `review` counts. The last counts pending reviews, including unchanged ones. Use a fresh key for each new evaluation.

## ListServiceImpacts

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Read the most recent `impacts` first. Filter by `site_id`, `service_id` and `status` and use `page` for older entries. A row is evidence as of the last recorded change. Evaluate the service map for live health.

## GetServiceImpact

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Provide `impact_id` for an `impact` and a page of its `events` in reverse recording order. Each event names the operation and actor, and snapshots the resulting impact. Supply `page` for earlier evidence.

## ReviewServiceImpact

Write · Access `staff` · Scope `tenant` · Retry `require_key`

Supply `impact_id`, `expected_version`, `decision`, `reason` and `evidence_reference`. Choose `INVESTIGATING`, `PLANNED_INTERRUPTION`, `REPORTED_TO_SUPPLIER` or `DISPUTED`. The evidence must still agree with the recorded finding. A review records an operator decision and leaves the measured status intact. Returns `impact`.
