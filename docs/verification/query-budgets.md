# Query and form input budgets

Follow decoded query and form names before a route, protocol adapter or screen maps them into fields.

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

Check the shared query/form name budget and SCIM query normalization. Run this command from the checkout root.

```sh
blood test tests/query_budgets.blood tests/state/query_budgets.blood --engine native
```

## Shared decoding order

The [query helper](../../kernel/query.blood) pre-counts non-empty `&` spans exactly as Blood's `http.parse_query_pairs` does (skipping empty spans and treating `=` as optional) before the parser allocates decoded entries. The query decoding order is precise: count spans first (more than 4,096 non-empty pairs, including ignored names, fails with `query exceeds 4096 parameters` before decoding), then parse and decode (at or below the count cap, malformed percent escapes or UTF-8 fail with the existing `invalid query string` diagnostic), then reject decoded names over 256 UTF-8 bytes, then reject exact decoded duplicates. An earlier refusal therefore preempts a later one where both apply: an over-limit query with a malformed final pair reports the count, and a duplicate query containing an overlong decoded name reports the name limit. Duplicate diagnostics use one bounded sort by name and ordinal (`O(n log n)`), reporting the name whose second occurrence appears earliest in the input without a set retry. It reuses `DocumentLimits` from [document limits](../../kernel/document_limits.blood).

[Form decoding](../../workspace/http/forms.blood) keeps the existing pre-count, endpoint field caps, body caps, splitting, escapes and empty-value behavior. Its order is the existing body/endpoint field pre-count first, then decoded-name length and duplicate validation before building the form map; an overlong decoded name in an otherwise duplicate form reports `Form field name exceeds 256 UTF-8 bytes.` before the duplicate diagnostic, while unnamed fields, incomplete fields and malformed encoding retain their existing diagnostics when no new cap fires. The generated multi-row caps above 4,096 remain: Agreements keeps 16,384 fields (up to 256 clauses with exclusions) and Service Orders keeps 16,522 fields (128 items with 129 controls plus 10 envelope fields), while the 256 KiB body cap still applies. Smaller caps remain 128 default, 135 catalog/help, 240 monitoring, 267 sites, 267 handover, 288 services and 1,024 on-call. #586 preserves those supported multi-row forms and tighter endpoint caps; it does not clamp generated forms to the query pair cap, but names and duplicates still fail at every size.

[SCIM query handling](../../adapters/scim_http.blood) normalizes every decoded query name with the existing ASCII `scim_name` semantics and rejects normalized collisions, including ignored and unknown names, before filtering or interpreting values. For example, `count=bad&COUNT=1` reports `duplicate SCIM parameter` before parsing the numeric value. Exact duplicate diagnostics (`duplicate parameter $name`) and canonical recognized parameter names remain unchanged.

The [native query-budget tests](../../tests/query_budgets.blood) exercise the TMF HTTP query string and the embedded hub filter separately. TMF decodes the URL query once through `query_params` and carries the selected tenant as a typed context. Role and route checks precede decoding. A malformed query on an allowed route returns 400 before tenant-status or assignment checks. The [TM Forum entry tests](../../tests/tmf_entry.blood) check unchanged state. The default HTTP request-head limit (`http.MAX_HEAD = 8192`) prevents a 4,097-pair URL query from reaching this adapter.

## Embedded hub filters

Run `blood test tests/tmf/filter_limits.blood tests/state/registration.blood --engine native`. Require `Proved` for `HubFilters` with 44 states and 1,012 transitions. The model crosses 22 inputs with the RPC and TM Forum routes, then checks the persisted subscription and the deliveries for two ticket titles. It excludes arbitrary Unicode sequences, delivery over a network and timing.

The [filter decoder](../../domains/deliveries/filters.blood) enforces the [event contract](../worker.md#event-contract) in this order: 1,024 encoded bytes, two nonempty pairs, at most nine bytes per decoded name, the individual value limit and 384 decoded bytes across names and values. It counts each percent triplet as one byte before calling the form decoder. The decoder rejects invalid escapes or UTF-8. Tests check the exact limits, one extra byte, aliases, unchanged database bytes, corrected retries and reopen.

Matching checks the exact event type before folding text. The first eligible text search lowercases the serialized envelope once. Later searches reuse it. Each search lowercases at most 256 input bytes and performs one substring search. The repeated-event test exercises eight 16,385-byte payloads with eight matching and eight nonmatching maximum searches each. The bound applies per event and subscription; it does not bound the number of subscriptions, queue writes or elapsed time.

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Query budgets](../../tests/state/query_budgets.blood) | 43 states and 1,849 edges cover 256/257 decoded query and form names (ASCII, UTF-8 and percent-encoded), 4,096/4,097 query pairs including ignored names, count-first over-limit precedence even with a malformed last pair, at-limit malformed and empty-span handling, mixed and late duplicate ordering, exact and percent-alias duplicates, empty and malformed fields, tighter form limits, 16,384 Agreements and 16,522 Service Orders exact/over caps with late name and duplicate checks, SCIM unknown/recognized/ignored normalized duplicates, canonical aliases and distinct non-ASCII names through the production helpers and SCIM query adapter. [Native tests](../../tests/query_budgets.blood) exercise the same boundaries, HTTP entry points, TMF query and hub `query_filter` callers with unchanged state/receipts and corrected retries. | Arbitrary encodings and form bodies, HTTP/TLS framing, peak memory and elapsed time, multipart uploads, embedded JSON, TMF document bodies and other command-body decoding. |
