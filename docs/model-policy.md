# Limit a company's offline knowledge questions

Every company starts disabled. A company administrator or owner can choose
an exact local model, its allowed evidence types and a lifetime limit
shared across tasks. [Knowledge search](knowledge.md) works with assistance off.

| Model and version | What runs | What can come back |
| --- | --- | --- |
| `local-passage` version `1` | A trained linear classifier in the local process | One exact excerpt and its citation, or a refusal |
| `local-quote` versions `1` and `2` | A deterministic simulation using the ordinary search order | One or up to three cited excerpts, respectively |

Neither path loads user-supplied code, invokes another process, contacts a
provider or falls back to a different model. There is no remote route. Any
future remote integration requires separate approval and verified
post-quantum transport with peer identity checks and refusal of downgrade.

For workflow proposals, choose `workflow_request` on `local-quote` version `1` or `2`.
This separate permission selects no articles.
One complete [workflow proposal](service-workflows.md#describe-a-company-workflow)
uses one unit. Review, save, discard and manual entry spend no additional
units. Discarding a proposal leaves the charge in place.

For report questions, choose `service_report` on `local-quote` version `1` or `2`.
This separate permission selects no articles.
One answered [service or margin question](service-reports.md) uses one unit.
The selection grants no access to a case or financial record. Direct reports
work with assistance off.

For service recurrence, choose `service_recurrence` on `local-quote` version `2`.
This separate permission selects no articles.
One [service forecast](preventive-analysis.md) uses one unit.
Its prediction and human reviews stay in a staff record. Reading and reviewing
the forecast spend no additional units.

## Check every reader before opting in

**Use one matching build for every reader, writer, worker and recovery tool
before choosing a new model or evidence type.** Keep that build with its backups.
The database label is still v25. Each build has its own list of models and
evidence names. A reader that recognises every evidence name but lacks
`local-passage` may report `model_unavailable` for an active passage policy.
A reader that cannot decode an evidence name may reject even ordinary
knowledge questions. Previewing is safe. Saving changes the company's
persisted settings.

On disposable copies, the earlier `b1a30c3f` binary could read an article-only
policy and answer a question. With `["runbook","incident_recovery"]` enabled,
both `GetLocalModelPolicy` and `AskLocalKnowledgeQuestion` returned 400
`invalid settings` without changing the copy. Disabling stops questions but
**retains** the selected types. It is not a downgrade or a migration.

If a reader fails, stop mismatched processes and use the matching build to
inspect the policy. With that build, an administrator can preview and approve a
new article-only `local-quote` selection if appropriate. The earlier binary
could then read the policy and answer on a **copy**. Old receipts, history and
other records remain. Treat the entire store as tied to the matching build. Follow the [store recovery checks](store-recovery.md) on an
isolated copy with the matching key and executable. Never reset the original.

## Review, activate and stop

Company administrators can use **Directory → Local model** in the
[workspace](administration.md#local-model-policy). The page shows the current
policy revision, engine, evidence scope and remaining units. **Preview
settings** shows the effect before a separate confirmation enables the
policy; **Ask a knowledge question** shows the cited answer or the unavailable
code and message without charging; **Disable local model policy** stops new
questions and keeps usage. The workspace binds a preview to the signed-in
administrator and current policy revision.

Use the [command interface](commands.md) with synthetic data on a fresh
[private store](../README.md#try-a-private-local-database). The local CLI runs
as owner. For company administrators use authenticated RPC with the same
operation names and JSON objects. Do not put private questions in shell
history or command-line arguments.

1. `GetLocalModelPolicy` returns the current policy version (initially `0`),
   enabled state, approved models, selected settings if any, used and
   remaining units. This and `PreviewLocalModelPolicy` are administrator reads.
2. Preview a complete selection. Choose one or more distinct evidence types.
   The article types are `runbook`, `faq`, `known_error`, `postmortem` or explicitly
   `provider_shared_runbook`. Choose **only article types** for
   `local-passage`. Separately, `incident_recovery` allows a
   [cited incident draft](incident-drafts.md) on `local-quote` version `2` only.
   It selects no articles. Article kinds alone never permit incident drafts.
   For workflow proposals alone, choose only `workflow_request`
   on `local-quote` version `1` or `2`.
   For report questions alone, choose only `service_report`
   on `local-quote` version `1` or `2`.
   For service recurrence alone, choose only `service_recurrence`
   on `local-quote` version `2`.
   The ceiling is a positive whole number of units shared by all eligible
   users in the company. One user can
   spend the entire allowance. The preview shows what would be available **after** the change.
   It neither turns the policy on nor reserves capacity.

```sh
./openmsp call GetLocalModelPolicy '{"tenant_id":"acme"}'
./openmsp call PreviewLocalModelPolicy '{"tenant_id":"acme","expected_version":0,"settings":{"model_id":"local-passage","model_version":"1","evidence_types":["runbook"],"usage_ceiling":1}}'
```

3. Check that the preview names the selected model and version, shows
   `engine: passage_ranker`, `simulated: false`, eight maximum candidates,
   one citation and one remaining unit. A changed preview requires review
   again, including after a build change that alters the displayed fields. `SetLocalModelPolicy` requires administrator access, a
   fresh key and the current `expected_version`. To enable or replace settings,
   repeat the selection and copy the returned `preview_token` into the request.
   Changing the reviewer, company, policy revision, settings or consumed
   capacity requires another preview. To stop, send `enabled:false` without
   settings or a token. Disabling and re-enabling never reset usage.

```sh
./openmsp call SetLocalModelPolicy '{"tenant_id":"acme","expected_version":0,"enabled":true,"settings":{"model_id":"local-passage","model_version":"1","evidence_types":["runbook"],"usage_ceiling":1},"preview_token":"<reviewed-token>","idempotency_key":"enable-1"}'
./openmsp call UpsertKnowledgeEntry '{"tenant_id":"acme","entry_kind":"runbook","visibility":"PUBLIC_REQUESTER","title":"Router indicators","body_markdown":"Check the router indicators before calling."}'
./openmsp call AskLocalKnowledgeQuestion '{"tenant_id":"acme","question":"Router indicators","idempotency_key":"question-1"}'
./openmsp call SetLocalModelPolicy '{"tenant_id":"acme","expected_version":1,"enabled":false,"idempotency_key":"stop-1"}'
```

## What one question can do

`AskLocalKnowledgeQuestion` is a tenant command for any current knowledge
reader. It is a **write only for accounting**: a successful answer costs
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
An exact retry with current access and an active, available model returns
`already_charged` without regenerating text. Changing the input under the
same key causes a conflict. A disabled policy, unavailable model, exhausted
budget or lack of eligible evidence refuses a new question without saving any
charge or receipt. These units are **not** tokens or charges on a
[monthly usage statement](usage.md).

## How an excerpt is selected

The [local model](../domains/model_policy/passage.blood) sees only authorized
search results. If more than eight have readable excerpts, narrow the question.
The ranker considers each title and its cited window of up to 320 Unicode
scalars. Only whole words from the source count. If the window cuts
`portal` down to `port`, that fragment cannot support an answer about `port`.
The citation still shows the exact window and UTF-8 byte offsets. The ranker counts
distinct question terms in the title and excerpt, capped at three each, then
counts terms missing from both, capped at four. It uses the knowledge
tokenizer and ignores a short list of common English question words.

The [training test](../tests/model_policy/training.blood) starts at zero and
recreates the shipped perceptron weights from 32 synthetic labeled pairs in
four passes. The learned weights for title matches, passage matches, missing
terms and bias are `0, 4, -4, -3`. The title can cover a missing term, but it
earns no points on its own. The cited excerpt must contain at least one
distinct question term after filtering. Inference selects the unique highest
positive score. For this ranker, a title-only match, spelling-only match
or weak evidence returns
`no_permitted_evidence`. Tied positive leaders return `ambiguous_evidence`.
Both outcomes leave usage unchanged. Select a narrower question or inspect
the [source articles](knowledge.md) directly.

For example, ask **Which router indicators should I check?** Given an
article named *Router indicators* about annual maintenance and another named
*Hardware* saying “Check the router indicators before calling.”, the second
excerpt supplies all three relevant terms. The [scenario](../tests/model_policy/local_passage.blood)
checks the exact excerpt, article ID, revision, offsets and refusal to include
staff-only or excluded articles. The score is a ranking signal. It cannot
verify facts, understand negation or establish that an instruction is safe.
Read the original article in context. No generative model, conversational
memory, external model service or production accuracy claim is involved.

## Verify the local options

Run the [workspace exercise](../tests/administration/model_policy.blood), [native scenarios](../tests/model_policy/) and [finite model](../tests/state/model_policy.blood) from the checkout root.

```sh
blood test tests/administration/model_policy.blood tests/model_policy tests/state/model_policy.blood --engine native
```

The `local-quote` scenarios and the workspace simulation selection exercise a
**deterministic offline simulation**. They check scope, accounting, refusals,
retries, disablement and concurrent writers; they make no inference-quality
claim. The `local-passage` scenarios and workspace passage selection exercise
the **local extractive ranker**: a frozen linear classifier whose weights the
training test rebuilds from a synthetic corpus. It returns one exact cited
excerpt or refuses. No generative model, remote provider or network call ran,
and no production accuracy is claimed.

For each engine two independent writers start together on a one-unit ceiling
in an encrypted v25 store. Require one answer and one
`usage_ceiling_reached`. Before disabling, retry with the same permissions.
Require the original usage ID and no second answer. After disabling, both old and fresh keys must report
`policy_disabled` and the snapshot must stay unchanged. After a reviewed
increase, two simultaneous copies of one request must share a single charge.
The workspace exercise additionally requires administrator-only access,
preview before activation, unchanged state on invalid or tampered confirmation,
the cited answer, an unavailable over-budget result and disablement in the
browser flow. The finite model checks 160 states and 1,920 generated edges. It
excludes the scheduler and database locks. These synthetic checks exercise
isolation and accounting. They cannot estimate correctness on customer
questions.
