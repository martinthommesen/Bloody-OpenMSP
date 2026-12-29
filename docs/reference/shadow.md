# Parallel monitoring

[Command reference](../reference.md) · [Access and retries](../commands.md)

Use the [comparison guide](../shadow.md) to enroll independent streams. Internal staff can inspect both lanes. A customer role cannot read the evidence. None of these methods changes the production monitor or promotes a source.

## StartShadowComparison

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Provide `plan` with the active `site_id`, `starts_at`, `ends_at`, timing `policy` and `entities`. Select a current threshold-bearing monitor per entity and a separate reference actor and feed. Per entity, use `reference_mode` `REPORTED` (default) for a separately reported stream or `ENROLLED` for a second current monitor with compatible thresholds. [Reference matching](../shadow.md#choose-a-reference-for-each-entity) describes the required fields and limitations. Every enrolled lane reserves its exact series. The authenticated author cannot supply either stream.

The returned `comparison` includes the frozen plan, ID, version and `close_at` deadline. The server records the last resumption second in `collection_epoch` and the site version at that resumption in `resume_revision`. A site that has never resumed has `collection_epoch` zero and no `resume_revision`. After resumption, `starts_at` must be strictly later than the resumption second.

Suspension or resumption denies replay of the old start (403), even if the resumption second is unchanged. Once the site is active, use a new key and a valid window. A prior epoch's reservation does not block the new run. If the site records a resumption time without its revision, scheduling fails (409).

## CancelShadowComparison

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Before `ends_at`, supply `comparison_id`, `expected_version` and a one-line `reason`. Neither source can cancel the run. Returns a `CANCELLED` comparison with retained evidence counts (`reference`, `candidate`, `duplicate_slots`, `conflicting_slots`) and the actor, time and reason. The monitor continues collecting independently. A cancelled run cannot be sealed or reviewed.

## RecordShadowEvidence

Write · Access `worker` · Scope `tenant` · Retry `require_key`

Only a `REPORTED` entity accepts this command. An `ENROLLED` reference is captured from the second monitor snapshot. Use the exact reference worker. Echo `comparison_id`, `site_id`, `entity_key`, `resource_uri`, `feed_id`, `revision` and `metric_key`. Submit a `reading` with `observed_at`, `signal` and optional `notice`. The server supplies receipt time. Reuse the idempotency key on retry. A new submission to an occupied interval records a `duplicate` or `conflict` flag once per kind. Further repeated submissions fail. The candidate lane is filled by the native [monitor](performance.md#recordmonitorsnapshot).

Both this command and [RecordShadowFrame](#recordshadowframe) recheck the active site epoch on every submission and receipt retry. A suspension or resumption denies the old reference worker's submission (403). After resumption, valid monitor updates continue without filling the old run.

## SealShadowComparison

Write · Access `operations` · Scope `tenant` · Retry `require_key`

At or after `close_at`, provide `comparison_id` and `expected_version`. A source contributor cannot seal the run. Returns the updated `comparison` and immutable `report`. Every entry in `report.assessment.assessments` records the entity’s `reference_mode`. A failed or incomplete run can always be reported. A second seal cannot replace the first.

For an active site that resumed since scheduling, sealing records `SITE_RESUMED` and an `INSUFFICIENT` verdict. A later resumption preserves an already sealed report but prevents a new `CONFIRM`. Use [ReviewShadowReport](#reviewshadowreport) to record an investigation.

## ReviewShadowReport

Write · Access `operations` · Scope `tenant` · Retry `require_key`

Supply `comparison_id`, `expected_version`, `report_id`, `disposition`, a one-line `reason` and an opaque `evidence_reference`. Choose `CONFIRM` only for a passing report with current bindings, or `INVESTIGATE` for any result. The reviewer must differ from the opener, sealer and all sources. Returns the updated `comparison` and a separate `review`. A review never changes the report.

## GetShadowComparison

Read · Access `operations` · Scope `tenant` · Retry `read_only`

Provide `comparison_id` to read the plan, sealed report and review when present. Include `entity_key` to read a page of `intervals` with optional `reference` and `candidate` evidence. A missing side remains empty and retains its interval position. Supply `page` only with an entity.

`progress` includes the site name, current server time, collection phase, intervals per entity and `live_scope` in plan order. Without an entity selector, `progress.received` counts both streams, duplicates and conflicts. This overview reads up to 4,096 interval pairs. An interval page reads only the selected positions. Neither response equates arrival with usable coverage.

`permissions` returns `can_cancel`, `can_seal`, `can_review` and `can_confirm` for the authenticated actor at read time. The command repeats the authority and freshness checks. The [workspace guide](../shadow-workspace.md) explains when each control appears.

## ListShadowComparisons

Read · Access `operations` · Scope `tenant` · Retry `read_only`

Returns the newest `comparisons` first, including `ready_to_seal`, `phase`, site name, timing, `entity_count` and `enrolled_references`. The optional `monitor_id` selects either enrolled lane. You can also filter by `site_id` and `status` (`COLLECTING`, `CANCELLED`, `SEALED` or `REVIEWED`). Use `page` for pagination.

## GetShadowCoverage

Read · Access `operations` · Scope `tenant` · Retry `read_only`

Owners, company administrators and operators can inspect all alarm conditions in one company. The optional `criteria` object accepts `minimum_duration_secs` (default 3,600), `maximum_age_secs` (default 604,800) and `reference` (`REPORTED_ONLY` by default, or `EITHER`). Both durations must be positive integers up to 31,536,000 seconds. Age starts at the end of observation. The limit itself is expired.

The response includes `as_of` in epoch seconds, applied `criteria`, company-wide `totals`, paged `conditions` and `page`. The optional `site_id`, `monitor_id` and [`state`](../../domains/shadow/workflow/coverage/policy.blood) selectors only narrow `conditions`. A row includes a `comparison_id` and `entity_key` when the current reservation used that condition as a candidate. Use them with [GetShadowComparison](#getshadowcomparison) for evidence.

`totals.all_confirmed` requires at least one condition and no gaps under the supplied criteria. An empty company cannot qualify. See [how sites and measurements are counted](../shadow-workspace.md#check-company-coverage). This read cannot promote a monitor or authorize a cutover.

## GetServiceMonitoringEvidence

Read · Access `operations` · Scope `tenant` · Retry `read_only`

Pass `site_id` and `service_id` for a delivery at an active company site. Use the same optional `criteria` as [GetShadowCoverage](#getshadowcoverage). A `page` selects rows from `inputs`. Every row represents one active node on the delivery's path. The response includes the root, standby members and upstream sites. It counts a reused node once. Suspended inputs contribute to `totals.suspended` without disclosing their identities.

Inspect `response` (`MISSING`, `DISABLED`, `CHANGED` or `CURRENT`), any open `impact_id` and `impact_status`, and each input's `sign_off`, `status` and `basis`. A current local monitor includes `conditions` with an assessment state, comparison and entity when available. For a confirmed condition, `before_change` means the run started at or before `path_updated_at`. All timestamps on this report are epoch seconds.

The [service evidence rules](../shadow-workspace.md#check-a-delivery) define `totals` and `evidence_complete`. Both cover the full path on every page. This read never seals a report, approves a change or switches collectors.

## RecordShadowFrame

Write · Access `worker` · Scope `tenant` · Retry `require_key`

Send `comparison_id`, `site_id` and every `REPORTED` condition assigned to the authenticated worker in this interval. Each member of `samples` carries `entity_key`, `resource_uri`, `feed_id`, `revision`, `metric_key` and a `reading`. Returns `comparison_id`, zero-based `interval_index` and ordered `results` with `entity_key`, `duplicate` and `conflict`. All samples commit together. See [complete intervals](../shadow.md#submit-a-complete-interval) for limits and replay rules.
