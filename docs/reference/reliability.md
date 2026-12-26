# Service reliability

[Command reference](../reference.md) · [Access and retries](../commands.md)

Each period measures one service delivery against one versioned objective. An administrative change requires a new period. [See the operating guide](../reliability.md).

## ListServiceObjectives

Read · Access `any` · Scope `tenant` · Retry `read_only`

Supply `site_id` and `service_id` for one active site and its delivery. Returns paged `objectives`, `expected_version` for starting the next period and, when present, `latest_objective_id`. An active site grant with `VIEW` is required for customer reads. Only staff see administrative reasons and authors.

## StartServiceObjective

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Supply `site_id`, `service_id`, the current `service_version`, the list's `expected_version` (initially zero), a single-line `reason` and a `policy`. Set `interval_secs` to a divisor of 86,400 between 5 and 3,600 inclusive. Use integer `target_ppm` and `minimum_coverage_ppm` between 1 and 1,000,000 and an explicit boolean `require_redundancy`. [Enable response tracking](../impacts.md#enroll-a-delivery) on that revision first. Returns `objective` and the new list version. The first full interval begins on the next UTC boundary, including the current second when aligned.

## GetServiceReliability

Read · Access `any` · Scope `tenant` · Retry `read_only`

Supply `site_id`, `service_id` and `objective_id`. Optional inclusive `from_day` and `through_day` use `YYYY-MM-DD` in UTC. Defaults to 28 calendar days through today. A request can span up to 366 days. The returned `report` includes the policy on `objective`, `as_of`, the date range, `days` with their scores and a weighted `total`. See [the verdict rules](../reliability.md#read-the-result).

## EndServiceObjective

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Supply `site_id`, `service_id`, `objective_id`, that objective's `expected_version` and a `reason`. The current interval closes at the exclusive `ends_at` time. Ending before the start cancels an upcoming period. Supply the returned list version to start another objective once the previous period has ended.

## CompareServiceExercise

Read · Access `operations` · Scope `tenant` · Retry `read_only`

Supply `site_id`, `service_id`, `objective_id` and a [reference timeline](../service-exercises.md) for a complete measurement period of up to seven days. Returns `report` with the observed counts, ordered effects, first differing event, evidence gaps and verdict. This read neither changes monitoring nor authorizes deployment.
