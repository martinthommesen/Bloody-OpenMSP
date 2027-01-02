# Reconcile monthly usage

A tenant administrator can issue an authenticated statement for one UTC calendar month. An auditor can list statements and verify a saved revision by ID. The counters describe service activity. They do not set prices.

[Use the workspace](evidence.md#reconcile-a-month) or call the commands directly.

## Issue and check a statement

Start with a fresh tenant from the [private database example](../README.md#try-a-private-local-database). The local CLI runs with owner access. Omit `billing_period` to use the current UTC month.

```sh
./openmsp call GenerateTenantUsageStatement '{"tenant_id":"acme","billing_period":"2026-01"}'
./openmsp call GenerateTenantUsageStatement '{"tenant_id":"acme","billing_period":"2026-01","allow_new_revision":true,"expected_revision":1,"idempotency_key":"acme-2026-01-revision-2"}'
./openmsp call ListTenantUsageStatements '{"tenant_id":"acme"}'
```

In `statements`, expect `statement_revision` 2 followed by 1. A company without January activity shows `work_items_total` of 0 and `sla_compliance_basis_points` of 10,000 in both records. Substitute the first revision's `id` below. Check `digest_valid`, `signature_valid` and the returned `statement`.

```sh
./openmsp call VerifyUsageStatementSignature '{"tenant_id":"acme","statement_id":"<saved-id>"}'
```

Filter `ListTenantUsageStatements` by `billing_period` to page through one month. By default, generating a statement again returns the latest saved revision. Set `allow_new_revision` to `true` to recompute the measurements, even if you issued the first statement after the month ended. Use a fresh [idempotency key](commands.md#retry-a-command) for each intentional revision.

The example recalculates January only if revision 1 is still current. If the statement changed, review the latest revision before trying again. Send `expected_revision` as an unsigned integer and `allow_new_revision` as a boolean, both without quotes. A fresh month with `expected_revision` conflicts (409) instead of creating a revision. A wrong type for either control, including a quoted value or `null`, returns 400 without saving a statement or receipt. Correct rejected controls and retry with the same key. `billing_period` must be an exact `YYYY-MM` string and `statement_id` must be an exact saved identifier; padded or non-string selectors return 400.

Existing signed records stay available. Symmetric authentication requires the original secret and a trusted local database. See the [storage limits](architecture.md#storage-protection).

## Export verified usage

Open **Audit**, then **Monthly usage** as an auditor, administrator or owner. Filter by UTC month. Choose **Verify** and **Download revision CSV** for the exact statement you reviewed. Choose **Download month CSV** to compare all revisions, including ones on later pages. Each row is a full snapshot. **Never sum revisions.** A statement generated before `period_end` covers an open month.

For the January example above, [ExportTenantUsageStatements](reference/evidence.md#exporttenantusagestatements) returns two data rows. Compare the last two hashes below. The first covers the delivered CSV bytes and the second is computed locally. Use `jq -j` to preserve the file's final line ending.

```sh
report=$(./openmsp call ExportTenantUsageStatements '{"tenant_id":"acme","billing_period":"2026-01"}')
printf '%s\n' "$report" | jq -r '.row_count, .sha256'
printf '%s\n' "$report" | jq -j '.content' | sha256sum
```

The UTF-8 file uses a header and CRLF line endings. Rows contain `statement_id`, `tenant_id`, `provider_id`, the month and UTC boundaries, generation time, revision, statement digest, signature and every [usage counter](#read-the-counters). Integer cells preserve all digits. Import identifiers, dates, hashes and large token counts as **text** to prevent spreadsheets from changing them. The server verifies each selected record against the original secret before returning the file. Its `statement_sha256` authenticates the saved payload together with the signature. The CSV alone cannot establish that a trusted deployment issued a record.

A monthly export checks the company's statement records against the journal before selecting a month. A missing record can hide a revision, even the latest one. Selected revisions must form a complete sequence starting at 1 and each must pass verification. For a month exceeding 500 revisions, use `ListTenantUsageStatements` to page through IDs and download individual revisions. A single-revision download checks only that statement and its journal link.

Keep exports in an approved location. They contain company activity counts. [Commercial billing](finance.md) uses separate statements and transfer receipts.

### TMF635

With authenticated read access, request either path. Replace the ID with the saved statement's ID.

```text
GET /tmf-api/usageManagement/v5/usage?tenantId=acme&billingPeriod=2026-01&format=csv
GET /tmf-api/usageManagement/v5/usage/<statement-id>?tenantId=acme&format=csv
```

An exact `Accept: text/csv` header also selects CSV. An explicit `format` of `json` or `csv` takes precedence. The JSON list accepts `billingPeriod` and the usual page controls. Omit `offset`, `limit` and `fields` for CSV. Check `X-Result-Count` and `X-Content-SHA256`. Only a verified file with a matching entity tag can return 304.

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

Use unsigned integers or decimal digit strings for `prompt_tokens` and `completion_tokens` inside the frame's `tokenized_detail_json`. Missing counters contribute zero. Each counter can reach 18,446,744,073,709,551,615 per company and UTC month. The check includes all executions and each distinct new frame in the batch. A repeated observation adds nothing.

A bad counter or a monthly overflow rejects the whole append, including frames for other months. A conflict names the period and counter. Compare the frame IDs, timestamps and counters against your source. Correct the rejected input and retry with the same request key. Never split a genuine charge into another period or truncate a counter. After accepting late evidence, request `allow_new_revision: true` to include it in a new statement.

The [execution limits](reference/automation.md#appendagenttraceframes) are separate from monthly totals. Exceeding either the frame or byte allowance rejects the whole batch without spending the request key or changing an issued statement. For reconciliation, follow [every page](reference/automation.md#streamagenttrace) of each affected execution. Resume after the last processed step, not `page.total_count`, and count each execution and frame ID pair once.

If earlier evidence already exceeds the limit, retain the evidence and any signed revisions. Retrieve the last statement without requesting a revision. If none exists, issuance for that month remains blocked. Use `StreamAgentTrace` for each affected execution to reconcile the month against the source, record the adjustment separately with billing and preserve the original journal. OpenMSP cannot represent that larger total in a new revision. Other months remain usable. Do not reset the store.

## Explain a month-end breach

A ticket opens at 23:59:50 UTC on January 31 with a continuous 60-second target. At 00:02:00 on February 1, it has consumed 130 seconds. January has no breach. February has 70 excess seconds, which produce two minutes. A late worker poll preserves those results. Accessing the statement leaves the saved work revision and pending alerts untouched.

A [service clock](deadlines.md) splits business seconds at UTC month boundaries under the schedule in force for each interval. A target reached exactly at midnight belongs to the new month. Each evaluated month appears under the timer's `months` with `month_start` in Unix seconds. Reopening resumes the remaining resolution obligation. A closed month's earlier completion remains recorded. Monthly excess addition and accumulated active time are checked; an inconsistent stored month or active interval that would overflow rejects the transaction without changing the saved month. Compliance is the fraction of evaluated metrics met, in whole basis points, or 10,000 when none were evaluated.

Computing usage scans the tenant's recorded history and depends on an accurate host clock and time zone data. The [finite models](verification.md) cover selected dates, calendars and evidence.
