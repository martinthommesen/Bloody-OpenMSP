# Ask about missed deadlines and realized margin

Start with one company. Use an explicit `tenant_id` for a provider owner or
an assigned responder. A company-bound user can omit their own tenant ID.
A company name cannot select a tenant. If a name is ambiguous, check the
companies you can open and choose one ID.

The direct reads `GetServiceDeadlineReport`, `GetDeliveryMargin` and
`ExportDeliveryMargin` work without a model. The optional question command
uses the selected `local-quote` fixture and a fixed vocabulary on this
installation. Both versions simulate interpretation locally. No prompt,
report or credential goes to a model provider.

## Review the policy

Use a [fresh private database](../README.md#try-a-private-local-database)
and synthetic records. Local `call` has owner authority. Use [authenticated
RPC](commands.md) to check what a customer or delegated responder can see.
Confirm that readers, workers and recovery tools use the matching build.
Inspect the [current policy](model-policy.md#review-activate-and-stop) before enabling questions.
The following selection assumes a new company at version zero. On an
existing installation, preserve other approved evidence types as needed
and review the proposed **company-wide lifetime** limit.

```sh
./openmsp call GetLocalModelPolicy '{"tenant_id":"acme"}'
./openmsp call PreviewLocalModelPolicy '{"tenant_id":"acme","expected_version":0,"settings":{"model_id":"local-quote","model_version":"1","evidence_types":["service_report"],"usage_ceiling":4}}'
```

After review, replace the token below with the one from that preview.

```sh
./openmsp call SetLocalModelPolicy '{"tenant_id":"acme","expected_version":0,"enabled":true,"settings":{"model_id":"local-quote","model_version":"1","evidence_types":["service_report"],"usage_ceiling":4},"preview_token":"<reviewed-token>","idempotency_key":"enable-reports"}'
```

## Find late deliveries

```sh
./openmsp call AskServiceReport '{"tenant_id":"acme","question":"Which deliveries missed their deadline last month?","idempotency_key":"list-1"}'
```

For private input, use `./openmsp call AskServiceReport -` and supply the JSON
on standard input. Inspect `interpretation` before acting. It gives the
method, company, UTC period, measure and filters. Currency is
`not_applicable` for a count. Last month means the previous calendar
month in UTC. A question on 1 March 2026 selects February 2026.

* **Scope.** Only active sites where you have view and support rights
  contribute. Staff can see monitoring and private support cases within
  that scope. Customers can see monitoring cases and reports they filed
  in their current role. Site, assignment and case checks precede count
  and evidence collection. Narrow a request with `site_id`, `service_id`
  or an unambiguous `service_name` such as `Access`.
* **Missed.** Count each completed customer clock marked breached, including
  first response or resolution. Completion at the start of the month counts.
  Completion at the next month boundary belongs to the next month. A still
  running breach has no completion month. Supplier clocks are excluded.
  A resolved or closed service case cannot reopen. Report another
  interruption with `RequestServiceSupport` and `related_case_id`. The new
  case starts its own clocks. Two missed resolutions on the same delivery
  in one month count as two misses and one affected delivery.
* **Coverage.** `case_count` includes visible cases opened before the period
  ended that had not finished before it started. A later administrative
  closure does not extend coverage. A customer clock that completes during
  the period also brings its case into the count, even if a system clock
  correction dates resolution in the previous month. `completed_count`
  includes targets met and missed. `missed_count` counts clocks and `delivery_count`
  counts distinct affected deliveries. A case with no customer targets
  contributes to `untimed_case_count`. With any untimed case or no visible
  cases, `complete:false` warns that a zero cannot establish compliance.
  Narrow a report exceeding 256 eligible cases or 512 misses. The command
  refuses instead of returning a partial total.

Repeat the method and `params` from `citations[0]` to reconcile the answer.
For the February example without other filters, run the following read.

```sh
./openmsp call GetServiceDeadlineReport '{"tenant_id":"acme","billing_period":"2026-02"}'
```

The two `report` objects should match on the same evidence. Check each
`evidence` row against [GetServiceCase](reference/assurance.md#getservicecase)
with its `site_id` and `case_id`. Results reflect current access, case
revisions and delivery labels. Use `service_id` for identity across renames.

## Check one delivery's realized margin

Only the provider owner receives `follow_ups`. Match the chosen row's
`service_id` to one object in that array. Pass the **whole object** as
`follow_up` and provide the currency on the issued bill. Use the following
shape on standard input, replacing the example object with your selection.

```json
{
  "tenant_id": "acme",
  "question": "What was its margin?",
  "currency": "NOK",
  "follow_up": {
    "service_id": "<selected delivery>",
    "report_params": {"tenant_id": "acme", "billing_period": "2026-02"},
    "report_sha256": "<cited report digest>",
    "token": "<selection token>"
  },
  "idempotency_key": "margin-1"
}
```

The selection retains the month even after a calendar rollover. It is bound
to the company, store, caller, policy revision and cited report. Changed
evidence requires a new list. The server checks finance access on the
follow-up, the direct read and the export independently.

Compare `report.realized_margin_minor` with the cited
[GetDeliveryMargin](reference/finance.md#getdeliverymargin) result. The
amount is signed and expressed in the currency's minor units. Missing
costs or missing purchase coverage produce `complete:false`,
`missing_inputs` and no amount. A missing or unreconciled bill fails
the request. For the full evidence file, run `export.method` with its
`params`. Each link pins the imported costs by `import_id` when present.
The citation's `sha256` covers the canonical direct report at the time of
the answer. Later corrections can extend its revision history and change
the export digest while preserving the pinned amount.

## Supported questions and retries

Use a single line up to 256 UTF-8 bytes. Capitalization and a final question
mark are optional. Use “Which services missed a deadline” or substitute
“deliveries”, “their deadline” or “their deadlines”. An owner can ask
“What was the realized margin for Access” or “What was the realized margin”
with a separate service selector. For these questions append “last month”
or “in 2026-02”, or supply a closed `billing_period`. For a selected
delivery ask “What was its margin?” or “What was its realized margin?”.

A missing or conflicting month, ambiguous measure or non-unique delivery
asks for clarification. Unknown and duplicate delivery names give the same
prompt. The interpreter accepts no query syntax, arbitrary filters or
write requests. Unsupported and refused requests leave usage and receipts
unchanged. Every successful question, including an incomplete answer,
consumes one simulated unit. Exact permitted retries return
`already_charged` with accounting only. Use a fresh key for fresh evidence.
No question text, answer, follow-up or citation goes into the receipt.

For a named delivery, a retry must still resolve that name uniquely to
the original delivery at its original site. The usage record keeps an
opaque tag for this check. Losing access, an ambiguous name or a different
delivery with the same name denies the retry without another charge.
Follow-ups also recheck the selected delivery's site, even when the list
covered the whole company.

## Verify the answers

```sh
blood test tests/service_reports tests/state/service_reports.blood tests/state/reference.blood --engine native --all-errors
```

The [CLI example](../tests/service_reports/cli.blood) uses a simulated
clock, an encrypted disposable store and standard input. The
[RPC cases](../tests/service_reports/visibility.blood) put a service
called Access in two companies. The first has one missed response in
February 2026. The other has no case. The owner's first issued bill
has 100,000 minor units of revenue, a 5,000 credit, 30,000 in labor and
20,000 in supplier charges. The expected realized margin is 45,000 NOK
minor units. Check the [corrected import and stale
selections](../tests/service_reports/margin.blood) separately.

The [finite model](../tests/state/service_reports.blood) requires a
`Proved` verdict over 24 states and 144 generated edges. Each state
reconstructs a company and checks an owner, assigned responder or
customer with current or revoked access, the model policy enabled or
disabled and complete or absent cost inputs. It checks direct and
assisted access, reconciliation, accounting and retries. These are
synthetic scenarios. They cover neither concurrent changes within the
writer transaction nor real inference quality, performance or cost.
