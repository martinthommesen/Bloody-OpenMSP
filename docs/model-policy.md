# Limit a company's offline knowledge questions

Every company starts disabled. A company administrator or owner can review a
specific local fixture, the evidence types it may use and a lifetime ceiling in
units. This is **deterministic simulation**, not inference. The only
admitted models are compiled-in versions of `local-quote`: `1` quotes one
matching passage and `2` quotes up to three. Neither loads weights, invokes a
process, contacts a provider or falls back to another model. No real local
model or remote peer is qualified. Any future remote integration would need
separate approval and verified post-quantum transport, including peer identity
and refusal of downgrade. There is no such route or configuration switch here.

## Check every reader before opting in

**Use one matching build for every reader, writer, worker and recovery tool
before choosing a new evidence type.** Keep that build with its backups.
The database label is still v25; the allowed evidence names are a closed list
in the executable. An older build may open the store but fail even on ordinary
knowledge questions. Previewing is safe; saving the selection changes the
company's persisted settings.

On disposable copies, the earlier `b1a30c3f` binary could read an article-only
policy and answer a question. With `["runbook","incident_recovery"]` enabled,
both `GetLocalModelPolicy` and `AskLocalKnowledgeQuestion` returned 400
`invalid settings` without changing the copy. Disabling stops questions but
**retains** the selected types. It is not a downgrade or a migration.

If a reader fails, stop mismatched processes and use the matching build to
inspect the policy. With that build, an administrator can preview and approve a
new article-only selection if appropriate. The earlier binary could then read
the policy and answer on a **copy**. This does not establish that earlier
software can safely resume the entire store: old receipts, history and other
records remain. Follow the [store recovery checks](store-recovery.md) on an
isolated copy with the matching key and executable. Never reset the original.

## Review, activate and stop

Before saving `service_recurrence`, [check every reader and recovery build](#check-every-reader-before-opting-in).

Use the [command interface](commands.md) with synthetic data on a fresh
[private store](../README.md#try-a-private-local-database). The local CLI runs
as owner. For company administrators use authenticated RPC with the same
operation names and JSON objects. Do not put private questions in shell
history or command-line arguments.

1. `GetLocalModelPolicy` returns the current policy version (initially `0`),
   enabled state, approved fixtures, selected settings if any, used and
   remaining units. This and `PreviewLocalModelPolicy` are administrator reads.
2. Preview a complete selection. Choose one or more distinct evidence types.
   For recurrence forecasts alone, select only `service_recurrence` on
   `local-quote` version `2`. For knowledge questions, select
   `runbook`, `faq`, `known_error`, `postmortem` or explicitly
   `provider_shared_runbook`. Separately, `incident_recovery` allows a
   [cited incident draft](incident-drafts.md) on version `2` only. It selects
   no articles, and article kinds alone never permit incident drafts.
   The ceiling is a positive whole number of units shared by all eligible
   users at the company. One user can
   spend the entire allowance. The preview shows what would be available **after** the change.
   It neither turns the policy on nor reserves capacity.

```sh
./openmsp call GetLocalModelPolicy '{"tenant_id":"acme"}'
./openmsp call PreviewLocalModelPolicy '{"tenant_id":"acme","expected_version":0,"settings":{"model_id":"local-quote","model_version":"1","evidence_types":["runbook"],"usage_ceiling":1}}'
```

3. Review the result. `SetLocalModelPolicy` requires administrator access, a
   fresh key and the current `expected_version`. To enable or replace settings,
   repeat the selection and copy the returned `preview_token` into the request.
   Changing the reviewer, company, policy revision, settings or consumed
   capacity requires another preview. To stop, send `enabled:false` without
   settings or a token. Disabling and re-enabling never reset usage.

```sh
./openmsp call SetLocalModelPolicy '{"tenant_id":"acme","expected_version":0,"enabled":true,"settings":{"model_id":"local-quote","model_version":"1","evidence_types":["runbook"],"usage_ceiling":1},"preview_token":"<reviewed-token>","idempotency_key":"enable-1"}'
./openmsp call UpsertKnowledgeEntry '{"tenant_id":"acme","entry_kind":"runbook","visibility":"PUBLIC_REQUESTER","title":"Router indicators","body_markdown":"Check the power indicator first."}'
./openmsp call AskLocalKnowledgeQuestion '{"tenant_id":"acme","question":"Router indicators","idempotency_key":"question-1"}'
./openmsp call SetLocalModelPolicy '{"tenant_id":"acme","expected_version":1,"enabled":false,"idempotency_key":"stop-1"}'
```

An administrator can also select [service recurrence analysis](preventive-analysis.md)
with `service_recurrence` on `local-quote` version `2`. This separate scope
permits no article retrieval by itself. One forecast uses one unit from the
same allowance. Its prediction and human reviews remain in a staff record.

## What one question can do

`AskLocalKnowledgeQuestion` is a tenant command for any current knowledge
reader. It is a **write only for accounting**: a successful simulation costs
one unit and records a receipt. No article, ticket or outbound queue changes.
The question is a nonempty string of at most 1,024 UTF-8 bytes. The company,
current audience and allowed kinds constrain [retrieval](knowledge.md) before
ranking. Only approved, unwithdrawn shared copies are eligible and only for
readers with the required audience. The answer quotes untrusted text;
`citations` identify the article and revision. Quotes preserve the cited
Markdown, including indentation. Blank passages never consume a unit. If
the eligible collection exceeds 1,024 articles or 8 MiB of titles and bodies,
browse the library or ask an administrator to narrow the policy. Recheck the current article
before acting. No conversation, evidence cache or answer cache survives a call.

The local writer transaction checks the policy and counts prior units before
selecting evidence. A successful answer, its one usage entry and the keyed
receipt commit together. The receipt keeps the standard keyed input
fingerprint and accounting metadata, never the question, answer or citations.
An exact retry returns `already_charged` without regenerating text; changed
input under that key conflicts. A disabled policy, unavailable model, exhausted
budget or lack of eligible evidence refuses a new question without saving any
charge or receipt. These units are **not** tokens or charges on a
[monthly usage statement](usage.md).

## Check the simulation

Run the [native scenarios](../tests/model_policy/) and [finite model](../tests/state/model_policy.blood) from the checkout root:

```sh
blood test tests/model_policy tests/state/model_policy.blood --engine native
```

Tested on Linux x86-64 with Blood 0.0.23 and the encrypted v25 store. Two
independent writers start together on a one-unit ceiling. Exactly one answers;
the other reports `usage_ceiling_reached`. An exact retry has the same usage
ID, not another answer. After disabling, both old and fresh keys report
`policy_disabled` and the store snapshot is unchanged. A later reviewed
increase lets two simultaneous copies of one request share a single charge.
The finite model checks 64 cases and 640 generated edges; it does not model
the scheduler or database locks. The local fixtures exercised both quote
limits and the RPC handler. No real model ran, so these checks establish
neither model compatibility nor inference quality, latency or token costs.
