# Observed connections

[Command reference](../reference.md) · [Access and retries](../commands.md)

Compare [observed connections](../observed-links.md) within one company. Each observer belongs to an existing resource at an active site. A reported identifier cannot grant access or create inventory.

## RegisterLinkSource

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Send `site_id`, `resource_id`, `resource_version`, `source_actor`, `profile` and `stale_after_secs` in the range 1 to 2,592,000. Optional `poll_interval_secs` enables [scheduled collection](../observed-links.md#poll-a-known-source) when positive and shorter than freshness. Only the named actor with the worker role in this company can report. A resource and device identity can each have one enrollment. Returns `source`.

## UpdateLinkSource

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Send `source_id`, `expected_version`, `resource_version` and `reason`. Change `enabled`, `source_actor`, `profile`, `stale_after_secs` or `poll_interval_secs`, or confirm a new resource revision. Zero disables polling. Withdraw expected links before replacing the device identity. Returns `source`. A new revision requires a fresh report.

## GetLinkSource

Read · Access `operations` · Scope `tenant` · Retry `read_only`

Supply `source_id`. Returns `source` with its own `version`, the current `site_version`, the resource name and revision, and `collecting` for binding eligibility. If present, `latest` describes the last submission and can refer to an older site revision. Scheduled observers include `poll` for collection status. Check the latest evidence separately for freshness.

## ListLinkSources

Read · Access `operations` · Scope `tenant` · Retry `read_only`

Optionally supply `resource_id`, `site_id` and `page`. Both filters must agree. Returns `sources` at active sites with the same current `site_version` as `GetLinkSource`. Includes disabled observers and bindings that need revision.

## RecordLinkSnapshot

Write · Access `worker` · Scope `tenant` · Retry `no_receipt`

For a direct source only, send `source_id`, the observer revision as `expected_version`, the captured `site_version`, `observed_at` as Unix seconds and `snapshot_json` as the original text. Omit an idempotency key. Returns `snapshot` and `duplicate`. A repeat of the latest fresh document at the same time and the same source and site revisions makes no write.

Use a positive unsigned JSON integer for `site_version`. A missing, mistyped or zero value returns 400. A different site revision returns 409 even if the timestamp appears current. Collect a fresh sample after an edit.

The observation can share a second with initial site registration or observer enrollment. After a site edit or resumption of a site or source, take a sample in a later second. Earlier, ambiguous or conflicting observations return 409. History reads retain stored snapshots, but only evidence captured in the current active interval can refresh the current link or comparison. [Prepare an observation](../observed-links.md#choose-a-format).

## GetLinkSnapshot

Read · Access `operations` · Scope `tenant` · Retry `read_only`

Supply `source_id` and `sequence`. Returns `snapshot` including normalized `device` and `readings`. A sequence that has left the eight-snapshot history returns 404.

## ListLinkHistory

Read · Access `operations` · Scope `tenant` · Retry `read_only`

Supply `source_id` and optionally `page`. Returns the eight most recent `snapshots` in descending sequence. These headers identify the source and site revisions, observation time, receipt time, worker, document hash and report count. Stored history remains readable even when an older capture is ineligible for current comparisons.

## GetObservedTopology

Read · Access `operations` · Scope `tenant` · Retry `read_only`

Optionally supply `site_id`, `resource_id`, `condition`, `expected` and `page`. Returns `links`, `as_of` in Unix seconds and a `summary` for the filtered set before pagination. Conditions are [evidence states](../observed-links.md#interpret-a-comparison). Zero counts can be absent. A retrievable `review_token` allows submission for review, subject to fresh checks.

## AcceptObservedLink

Write · Access `operations` · Scope `tenant` · Retry `require_key`

Copy `connection` and `review_token` from a corroborated result. Send its `as_of` as `reviewed_at`, plus `reason` and `evidence_reference`. Requires the same actor and role within 15 minutes, both current observations and no other expected connection at either port. Returns `link`. It makes no service or network change.

## WithdrawExpectedLink

Write · Access `operations` · Scope `tenant` · Retry `require_key`

Supply `link_id`, `expected_version`, `reason` and `evidence_reference`. Returns `link` with `expected` false. Current readings still appear in the comparison. Withdrawals need access to both sites and do not depend on current readings.

## ClaimLinkPoll

Write · Access `worker` · Scope `tenant` · Retry `no_receipt`

Supply `sources` with 1 to 128 distinct `{id, version}` bindings. Returns `idle`, `unavailable` and, if due, a single source, its current `site_version` and a 45-second `lease`. The worker must match the enrolled actor and approved peer. [Configure polling](../observed-links.md#poll-a-known-source).

## ReportLinkPoll

Write · Access `worker` · Scope `tenant` · Retry `no_receipt`

Supply `source_id`, `expected_version`, `lease` and either `site_version`, `observed_at` and `snapshot_json` together, or just `failure` (`CREDENTIAL`, `TRANSPORT`, `REFUSED` or `UNREADABLE`). Returns `outcome`, `consecutive_failures` and `next_poll_at`. A valid failure ends only this claim. Reclaim after expiry if delivery was uncertain.

The [same site revision and observation time rules](#recordlinksnapshot) apply to polled reports. A site edit invalidates the old lease (403). With a current lease, a stale sample returns 409 and leaves the lease open. Send a fresh sample or report a failure before expiry.

## PreviewLinkSource

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Supply the fields for `RegisterLinkSource` or include `source_id` and the fields for `UpdateLinkSource`. Returns the proposed `source` settings with resolved `site` and `resource` revisions. The workspace signs the submitted fields for confirmation. A preview makes no reservation. Save rechecks the source and resource revisions, site access and uniqueness.
