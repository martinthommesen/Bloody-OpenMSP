# Reconcile monthly usage

A tenant administrator can issue an authenticated statement for one UTC calendar month. An auditor can list statements and verify a saved revision by ID. The counters describe service activity. They do not set prices.

[Use the workspace](evidence.md#reconcile-a-month) or call the commands directly.

## Issue and check a statement

Start with a fresh tenant from the [private database example](../README.md#try-a-private-local-database). The local CLI runs with owner access. Omit `billing_period` to use the current UTC month.

```sh
./openmsp call GenerateTenantUsageStatement '{"tenant_id":"acme","billing_period":"2026-01"}'
./openmsp call GenerateTenantUsageStatement '{"tenant_id":"acme","billing_period":"2026-01","allow_new_revision":true}'
./openmsp call ListTenantUsageStatements '{"tenant_id":"acme"}'
```

Expect revisions 2 and 1, newest first. On a new tenant without January activity, both show zero work and 10,000 compliance basis points. Substitute the first revision's `id` below. Check `digest_valid`, `signature_valid` and the returned `statement`.

```sh
./openmsp call VerifyUsageStatementSignature '{"tenant_id":"acme","statement_id":"<saved-id>"}'
```

Filter `ListTenantUsageStatements` by `billing_period` to page through one month. Pass `expected_revision` alongside `allow_new_revision` to reject a stale revision before writing.

The first call creates the statement. Later calls for that month return the latest saved revision unless `allow_new_revision` is true. Use a fresh [idempotency key](commands.md#retry-a-command) for each intentional revision. A revision recomputes the measurements, so it also works for a month first measured after the next month began. Existing signed records stay available. Symmetric authentication requires the original secret and a trusted local database. See the [storage limits](architecture.md#storage-protection).

## Read the counters

The period includes its start and excludes the next month's midnight. Supply `billing_period` as `YYYY-MM`. If you specify `period_start` or `period_end`, supply both exact UTC month boundaries. Use positive whole Unix seconds or RFC 3339 timestamps. Equivalent offsets and all-zero fractions are valid. The service checks every fractional digit, including those beyond nanosecond precision. An invalid interval returns 400 before the service saves a statement, revision or receipt.

| Measure | Which evidence counts |
| --- | --- |
| Active seats | The last profile and directory states recorded before month-end. An unshredded profile counts when its directory identity is active or it never had one. Deletion withdraws a directory identity. Later reactivation leaves prior periods unchanged. |
| Work and P1/P2 incidents | The work item's creation time and kind. Incident priority is the effective priority after routing at creation. Staff edits change the live priority. |
| Agent executions | Each execution starts once. Disabled runs count only toward the total. Observe and supervised runs enter the lower bucket. Catalog and autonomous runs enter the higher bucket. |
| Model tokens | Each unique execution and trace frame contributes its prompt and completion counters in the month of the frame timestamp. If omitted, the recording time applies. A delayed frame can contribute to a new revision of the month it describes. |
| Discovered resources | Each canonical resource URI observed for a positive interval in the month counts once. The interval starts at the later of receipt and validity. Expiry or newer evidence from that source ends it. A stale observation is still present until superseded, retired or expired. |
| SLA results and excess minutes | Each metric counts at most once per month with a completion, breach crossing or active time beyond target. A breach takes precedence over a met result that month. Each metric's excess seconds round up once per month. |

Use unsigned integers or decimal digit strings for `prompt_tokens` and `completion_tokens` inside the frame's `tokenized_detail_json`. Missing counters contribute zero. Invalid counters reject the frame batch. A sum outside the unsigned 64-bit range stops issuance without saving a partial result.

## Explain a month-end breach

A ticket opens at 23:59:50 UTC on January 31 with a continuous 60-second target. At 00:02:00 on February 1, it has consumed 130 seconds. January has no breach. February has 70 excess seconds, which produce two minutes. A late worker poll preserves those results. Accessing the statement leaves the saved work revision and pending alerts untouched.

A [service clock](deadlines.md) splits business seconds at UTC month boundaries under the schedule in force for each interval. A target reached exactly at midnight belongs to the new month. Each evaluated month appears under the timer's `months` with `month_start` in Unix seconds. Reopening resumes the remaining resolution obligation. A closed month's earlier completion remains recorded. Compliance is the fraction of evaluated metrics met, in whole basis points, or 10,000 when none were evaluated.

## Change and verify

Start with [issue and verify](../domains/usage.blood), [seat evidence](../domains/usage/seats.blood), [work and timers](../domains/usage/work.blood), [business-time allocation](../domains/sla/monthly.blood), [execution and trace counts](../domains/usage/agents.blood) or [observation intervals](../domains/usage/resources.blood).

```sh
BLOOD_NO_VERDICT_CACHE=1 blood test tests/usage tests/worker/usage.blood tests/state/usage.blood tests/state/agent_trace.blood --engine native
```

The [finite models](verification.md) cover selected dates, calendars and evidence. Keep the host clock and time zone data accurate. Computing usage scans the tenant's recorded history.
