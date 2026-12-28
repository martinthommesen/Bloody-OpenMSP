# Service impacts

[Command reference](../reference.md) · [Access and retries](../commands.md)

Use the [impact guide](../impacts.md) for status meanings and the evidence needed to restore service. These commands are for operators and administrators. Customer principals, including clients, cannot read private causes or review history.

## ConfigureServiceResponse

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Send the `review_token` from [PreviewServiceResponse](#previewserviceresponse) with the unchanged proposal. Bind `site_id` and `service_id` at the current `service_version`. Set `expected_version` to zero for the first profile and the current response version thereafter. Supply a boolean `enabled`, integer `recovery_hold_secs` from 0 through 86400 and a single-line `reason`. Returns `response`. An open impact prevents disabling the response. Its recovery interval stays fixed. The server sets `tracking_since` to the enrollment time in Unix seconds and preserves it across edits until tracking stops.

## ListServiceResponses

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Filter `responses` by optional `site_id` and `service_id`. Use `page` to walk the results. A changed delivery needs an explicit new binding even if the response is still enabled.

## AssessServiceImpacts

Write · Access `staff` · Scope `tenant` · Retry `require_key`

Reassess all enabled deliveries in this company using current evidence. `evaluated` counts deliveries checked. Each impact revision contributes once to `opened`, `changed` or `recovered`. `investigations` counts investigations opened on this pass. `review` counts active findings awaiting operator review, including unchanged ones. Use a fresh key for each new evaluation.

## ListServiceImpacts

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Read the most recent `impacts` first. Filter by `site_id`, `service_id` and `status` and use `page` for older entries. A row is evidence as of the last recorded change. Evaluate the service map for live health.

## GetServiceImpact

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Provide `impact_id` for an `impact` and a page of its `events` in reverse recording order. Each event names the operation and actor, and snapshots the resulting impact. Supply `page` for earlier evidence. `current` supplies the delivery and site labels, `health` from the service map and the evaluation time `as_of` in Unix seconds. `impact.status` remains the recorded finding. `links` maps recorded inputs to current authorized labels. `action` summarizes the last customer response decision if one exists. Compare `action.impact_version` with `impact.version` before relying on it.

## ReviewServiceImpact

Write · Access `staff` · Scope `tenant` · Retry `require_key`

Supply `impact_id`, `expected_version`, `decision`, `reason` and `evidence_reference`. Choose `INVESTIGATING`, `PLANNED_INTERRUPTION`, `REPORTED_TO_SUPPLIER` or `DISPUTED`. If the evidence no longer agrees with the recorded finding, the command returns 409 without saving a decision. Reassess the delivery and check the latest finding before submitting again. A review records an operator decision and leaves the measured status intact. Returns `impact`.

## ListImpactInvestigations

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Page through `investigations` in arrival order. Filter by `state` (`OPEN`, `IN_REVIEW` or `CLOSED`), `assigned_to`, `site_id`, `service_id` or `impact_id`. A single impact can have several independent findings as evidence changes.

## GetImpactInvestigation

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Supply `investigation_id`. Returns `investigation`, the original `finding` and `events` in reverse order. Use `page` for history. `current` and `links` describe the directory today. Compare `current.health` at `current.as_of` with the opening `finding.status`, even after recovery. Opening and assignment do not grant customer access to this evidence.

## ClaimImpactInvestigation

Write · Access `staff` · Scope `tenant` · Retry `require_key`

Claim an open `investigation_id` for the current actor and role. Supply `expected_version` and `reason`. A provider owner or company administrator can take over another responder's open assignment. Returns `investigation`.

## ConcludeImpactInvestigation

Write · Access `staff` · Scope `tenant` · Retry `require_key`

As the assigned actor and role, supply `investigation_id`, `expected_version`, `outcome` (`CONFIRMED`, `NO_IMPACT` or `INCONCLUSIVE`), `reason` and `evidence_reference`. Returns the closed `investigation`. The finding and service health remain unchanged.

## ListImpactQueue

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Select `bucket` from `ACTIVE`, `ATTENTION`, `UNASSIGNED`, `ASSIGNED`, `MINE`, `CONCLUDED` and `RECOVERED`. Narrow by `site_id`, `service_id`, `impact_id`, `search` or the exact pair `cause_id` and `cause_version`. Use `page` to continue. Returns `items` and pre-pagination `counts` for every bucket. A held action also belongs to its active or recovered group. The assigned queue includes your work. Cause filters match any recorded revision of an impact. The optional `matched_revision` gives the latest matching impact version. Compare it with `version` to distinguish an earlier match. Investigation filters use the original finding. Names and links describe the current directory.

Each item includes `health` from the [service map](service-map.md#evaluateservicemap) and `as_of` in Unix seconds. The page's `as_of` applies to all items in that snapshot. The recorded `status` describes the latest impact revision or an investigation's opening finding. Reading the queue leaves the finding, bucket membership and review history unchanged.

## PreviewServiceResponse

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Send the proposed [monitoring settings](#configureserviceresponse) without a review token. Check `review.response`, `health` and any projected `status`. An active impact retains its `current_hold_secs`. A true `policy_needs_review` warns that an owner must review the policy before automatic responses can resume. Use the returned `review_token` with the same principal and input. No settings or customer actions change.
