# Search knowledge and prepare a catalog request

The workspace, local CLI and RPC gateway read the same articles. Search looks for exact words and overlapping spellings. Intent uses those results for citations and a separate, stricter test to suggest one catalog offering. Both commands are read-only. Neither requires an account at a model provider, an index build or an outbound connection.

## Try a search

[Build the CLI and start a private local database](../README.md#try-a-private-local-database) with the example tenant `acme`. Use synthetic inputs and a new store. The CLI runs as the owner. A signed-in user can search in **Knowledge**.

```sh
./openmsp call UpsertKnowledgeEntry '{"tenant_id":"acme","entry_kind":"runbook","visibility":"PUBLIC_REQUESTER","title":"Namespace setup","body_markdown":"Check the Kubernetes namespace before granting access.","idempotency_key":"publish-1"}'
./openmsp call SearchKnowledgeEntries '{"tenant_id":"acme","query_text":"kubernets","top_k":1}'
```

The misspelling should find **Namespace setup** with `trigram_rank` 1 and `lexical_rank` 0. Use the result's `id` as `knowledge_entry_id` in `GetKnowledgeEntry`. Check that `entry.version` still equals the cited version before highlighting text. The bytes from `snippet_start_byte` inclusive to `snippet_end_byte` exclusive in `entry.body_tokenized_markdown` equal `snippet_md`. Display it as untrusted text. An edit or deletion can invalidate a citation.

### Tune the ranking

`SearchKnowledgeEntries` accepts `query_text` and `RouteConversationalIntent` accepts `user_utterance`. Each accepts an optional `entry_kind` filter and a `retrieval` object. The settings apply only to that call. Unknown retrieval fields, wrong types and values outside the bounds fail validation.

| Retrieval setting | Default | Allowed integers |
| --- | ---: | --- |
| `lexical_weight` | 3 | 0–100 |
| `trigram_weight` | 2 | 0–100 |
| `rank_constant` | 60 | 1–1,000 |
| `snippet_chars` | 320 | 32–600 Unicode scalars |

Set one weight to zero to disable that channel. Keep at least one positive. For example, rerun the misspelled query with `"retrieval":{"trigram_weight":0}` to see exact matches only.

1. Check article ownership, reader audience and any kind filter before scoring. Split text at non-alphanumeric Unicode scalars, apply simple case folding and ignore a [small English stop list](../domains/knowledge/features.blood).
2. Count distinct matching words in the title and body. Separately count distinct three-scalar sequences within words. Each field needs at least 35% of the query's distinct triples and at least two matches, or one if the query has only one. Both channels multiply title evidence by four and add body evidence.
3. Rank each channel independently. Tied strengths share a rank. For each positive rank, add `floor(1,000,000,000 × weight / (rank_constant + rank))` to `similarity_score`. A zero rank contributes nothing. The score orders results for one query. It has no probability interpretation.
4. Sort by descending score, then ascending article ID before limiting. Quote near the longest exact body match in UTF-8 bytes when the lexical channel finds one. Otherwise, if the body meets the spelling threshold, choose the word with the most distinct matching triples. The first word wins a tie. Count each triple once per word for this choice and once per field for ranking. A title-only match can return the beginning of the body.

A query may contain up to 1,024 UTF-8 bytes. Search defaults to 20 results for omitted or zero `top_k` and caps it at 50. An empty search returns recent articles by update time, then ID, with zero scores. Intent requires a nonempty utterance and returns up to three citations.

Ranking scans up to 1,024 visible entries with up to 8 MiB of combined title and body text. A larger search returns a validation error. Narrow it with `entry_kind` or page through `ListKnowledgeEntries`. Opening the local store and checking row eligibility still depends on the entire collection. Combining marks, scripts without spaces and synonyms can lower recall. No Unicode normalization, generative answer or learned embedding is involved.

## Review an article before sharing

Staff can write `runbook`, `known_error`, `faq` and `postmortem` entries. The limits are 1,024 UTF-8 bytes for the title and 256 KiB for the Markdown body before and after tokenization. The workspace also limits form input. Use `knowledge_entry_id` and `expected_version` when editing or deleting. New entries default to `TENANT_INTERNAL`. An edit retains omitted visibility and article links. It checks current access to any source work item again.

| Visibility | Readers within the selected tenant |
| --- | --- |
| `PUBLIC_REQUESTER` | Requesters and staff |
| `TENANT_INTERNAL` | Client staff, operators, administrators and the owner |
| `MSP_INTERNAL` | Operators, administrators and the owner |

To detach a source ticket, include `"source_work_item_id": null` with the article ID, current `expected_version` and edited content. The editor must still be able to read the linked ticket. Omitting the field preserves the link. An empty string is invalid. Replace the link with another visible ticket ID or clear the service list separately with `"related_cfs_uris": []`. A stale edit leaves the article unchanged.

1. As the owner, use `GetKnowledgeEntry` on a local runbook or postmortem. Inspect `provider_draft` alongside the source. It replaces some lines containing private references with `[redacted]`.
2. Manually remove customer names, infrastructure details, identifiers and secrets. The guard recognizes some markers such as `@`, `[subject:`, `{{pii:` and bearer tokens. A passing guard cannot establish that the text is safe.
3. Send `PromoteKnowledgeEntry` with the source `tenant_id`, `knowledge_entry_id`, `expected_source_version`, reviewed `sanitized_title` and `sanitized_body_markdown`, and a fresh `idempotency_key`. A changed source version requires a new review.

The provider receives an independent `provider_shared_runbook` marked `approved_for_sharing` and visible only to the `MSP_INTERNAL` audience. The source tenant keeps the promotion record. The shared body has no automatic link to the local work item or services. Editing or deleting the source leaves this copy in place. The tenant commands cannot edit or withdraw it. Use only content approved for ongoing provider access. Existing copies without the approval marker stay hidden. Start with a fresh private store or re-review and promote the original local article.

## Confirm a recommendation

In the workspace, follow [Get help](workspace.md#ask-for-help-before-submitting) to choose a service and review the values. The steps below exercise the same commands from the CLI.

Use the same disposable `acme` store. This [local offering](catalog.md) uses the built-in workflow and needs one field.

```sh
./openmsp call ApplyBlueprint '{"key":"namespace.demo","title":"Kubernetes namespace","json_schema":"{\"type\":\"object\",\"properties\":{\"environment\":{\"type\":\"string\",\"enum\":[\"staging\",\"production\"]}},\"required\":[\"environment\"]}","fulfillment_workflow_name":"recordInventoryWorkflow"}'
./openmsp call RouteConversationalIntent '{"tenant_id":"acme","user_utterance":"I need a Kubernetes namespace in production."}'
```

The response recommends `SERVICE_ORDER` and includes `recommended_blueprint_id`, `expected_spec_digest`, `remaining_required_fields` and `cited_knowledge`. Even though the utterance mentions production, `prefilled_fields_json` starts at `{}`. Look up the offering with `ResolveEffectiveCatalog` and verify the user's choice of fields. For example, the user might confirm **staging** instead. Repeat the same utterance with the returned ID and digest in the following request.

```json
{
  "tenant_id": "acme",
  "user_utterance": "I need a Kubernetes namespace in production.",
  "confirmed_selection": {
    "blueprint_id": "<recommended_blueprint_id>",
    "expected_spec_digest": "<expected_spec_digest>",
    "values": {"environment": "staging"}
  }
}
```

Supply the full set of confirmed values as text at each step. Omit the key for an unselected optional field. For a choice between `""` and `"east"`, both strings are explicit values. A dash is invalid unless the schema lists it. Browser placeholders have no special meaning in `confirmed_selection`. Supplying `value_mode` there returns 400.

The [catalog parser](../domains/catalog/submission.blood) validates each one and returns the typed JSON object as `prefilled_fields_json`. Missing required fields remain in `remaining_required_fields`. Once complete, the response includes a `catalog_request` after read-only order checks. Review it with the requester. Submit that object separately to `CreateWorkItem` alongside `tenant_id` and a new `idempotency_key`. Normal authorization, revision checks, admission and [order processing](orders.md) still apply.

The router matches visible published offerings by exact key, title words, key words, a small alias list, then description overlap. A candidate must still be listed and have a supported fulfillment plan. The router examines up to 256 in-scope published catalog revisions with up to 2 MiB of titles and descriptions. If it reports that limit, browse the catalog directly.

A tie, recognized problem report, negation, removal request or absent match suggests `TROUBLE_TICKET`. A stale or ambiguous confirmation returns a conflict. Review the current offering again. Recommendations are heuristic. Confirmations express the caller's explicit input and do not prove that a person authenticated a specific draft.

## Verify or change the implementation

[Reference OpenMSP search](https://github.com/martinthommesen/openmsp/blob/6ae071742e450edbc4f7f8386f6f697ba4cee4edbad3143cc81dd0b9f74d57ba/internal/server/knowledge_search.go) can combine full-text retrieval with an embedding provider. This local implementation uses exact word and spelling evidence. The [command dispatcher](../domains/knowledge.blood) delegates article eligibility to [articles](../domains/knowledge/articles.blood), publication to [publication](../domains/knowledge/publication.blood), text and offsets to [features](../domains/knowledge/features.blood), scoring to [retrieval](../domains/knowledge/retrieval.blood) and selection to [intent](../domains/knowledge/intent.blood). Keep article visibility ahead of every scoring channel. Never pass a search score to order admission.

After [setting up Blood](../README.md#build), run the focused native tests and [state checks](verification.md).

```sh
blood check --all-errors
blood lint
BLOOD_NO_VERDICT_CACHE=1 blood test tests/knowledge tests/state/knowledge_*.blood tests/workspace/article.blood tests/state/workspace.blood tests/state/catalog_choices.blood --engine native
```

The models call the production commands, require exhaustive `Proved` verdicts and assert exact counts for their finite inputs.

| Model | Finite scope and invariant | States | Edges |
| --- | --- | ---: | ---: |
| [ArticleBoundary](../tests/state/knowledge_access.blood) | Four reader roles × ten origin, identity and audience cases. List, detail, search and intent agree. | 40 | 480 |
| [ArticlePublication](../tests/state/knowledge_publication.blood) | Seven review cases × two source audiences × retry. An edit preserves omitted visibility and only current, reviewed copies publish once. | 28 | 252 |
| [ArticleRanking](../tests/state/knowledge_ranking.blood) | Five passages × four weight choices × spelling × script × result limit. Search and intent quote the same UTF-8 span without double-counting repeated triples. | 160 | 1,760 |
| [RetrievalBoundary](../tests/state/knowledge_settings.blood) | Ten request shapes × two commands. Both validate settings without changing data. | 20 | 220 |
| [Recommendation](../tests/state/knowledge_intent.blood) | Ten offering states × four utterances × five confirmation cases. Only a current, supported, unambiguous choice accepts valid pinned input. | 200 | 3,600 |
| [ConfirmedChoices](../tests/state/knowledge_choices.blood) | Four choice lists × six supplied or omitted values × required or optional. Ready drafts retain each explicit value through ordering and retry. | 48 | 432 |
| [ArticleSource](../tests/state/knowledge_detach.blood) | Seven source edits × two roles × current or stale version. Only a current, authorized edit can unlink a ticket. Omitted service links survive. | 28 | 224 |

These proofs cover the declared data and actions. They do not measure retrieval accuracy on real customer text, guarantee removal of sensitive details or prove correctness for arbitrary languages and catalogs.
