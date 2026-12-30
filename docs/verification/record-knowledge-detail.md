# Check a cited knowledge article

An operator and a client can read the same article but see different links to its source ticket. The [workspace](../../workspace/components/knowledge.blood) continues to open [GetKnowledgeEntry](../reference/knowledge.md#getknowledgeentry) on v25. The private [record comparison](record-commands.md) checks the current article, including its version and the company’s consistency position. Search, lists, edits, promotion and withdrawal remain outside this read path.

## Follow the selection

The [record command](../../adapters/database/postgres/transactions.blood) checks the company, transfer completion, current access, consistency and time zones before the [article lookup](../../adapters/database/postgres/knowledge_detail.blood). A provider operator needs a current assignment. An owner must select the company. The article ID uses the same trimming and nonblank check as v25.

1. Read the company’s `knowledge` document under that ID. A [visible local article](../../domains/knowledge/articles.blood) wins, even if a provider copy has the same ID.
2. For a visible local article with a source link, resolve the [ticket](../../adapters/database/postgres/work_detail.blood) by exact ID first. On a miss, check the display key’s authenticated count and at most one member. A missing or hidden ticket removes only the link. Keep the original spelling of a visible link. The owner also gets an editable, redacted draft for a local runbook or postmortem.
3. If the article is absent or hidden, only operators, administrators and the owner can read a provider runbook. For these readers, look up the same ID under `_provider`. The runbook must be approved, have `MSP_INTERNAL` visibility and have no withdrawal marker. Return only its published fields. Otherwise expect 404.

This needs at most four logical article and ticket lookups, or two article lookups on the provider path. The bound excludes common authority checks and physical reads for large sealed values. Storage failures propagate. A bad revision cannot trigger a provider fallback or silently erase a ticket link. The same [transfer](../../adapters/database/postgres/bootstrap.blood) stores both owners’ documents and the ticket display index.

## Run the offline checks

With live database settings unset, run these selections from the checkout root.

```sh
blood test tests/postgres/knowledge_detail.blood tests/state/record_knowledge_detail.blood tests/state/record_commands.blood --engine native
blood test tests/knowledge/access.blood tests/knowledge/withdrawal.blood --engine native
```

Require exhaustive `Proved` for [RecordKnowledge](../../tests/state/record_knowledge_detail.blood) with 450 states and 7,500 generated edges. The model crosses six readers, five local cases, five link cases and three provider stages.

| Choice | Cases |
| --- | --- |
| Reader | Owner, administrator, operator, assigned provider operator, client or requester |
| Local article | Absent, public runbook, company FAQ, internal runbook or a provider kind in the company partition |
| Source work | No link, original ID, display key, internal ticket or missing ticket |
| Provider publication | Absent, approved or withdrawn |

Each state can select any reader, local case or link again. The provider copy can advance from absent to approved and then to withdrawn. Retrying after withdrawal cannot revive it. These are frozen inputs to a read. The model compares complete replies or faults against both an independent expectation and the full handler. It checks lookup order including misses, the request, selected data, directory, journal position and receipts. Additional cases cover authorization before key validation, another reporter and each provider approval requirement. The model excludes SQL, encryption, login and concurrent edits.

## Compare the staged database

Use the [ordinary Linux read controls](postgres-runner.md#check-the-temporary-comparisons). The [fixture](../../tests/postgres/knowledge_detail.blood) saves real articles, approves a support shift, promotes two articles and withdraws one publication. Compare 18 captured requests with v25. Require ten complete replies and eight complete faults. Check both source key forms, masking, the owner’s draft, approved and withdrawn copies, foreign and unassigned readers, a missing ID, stale consistency and a repeated read carrying an idempotency key.

Before and after these reads, compare both owners’ sealed records and memberships and all three transfer progress rows. Then make eight more calls against insert-only controls inside the same transaction. A revision mismatch on an eligible provider copy, local article or linked ticket must produce 409. A visible local article must survive an unreadable provider copy. Skip the provider copy when the reader cannot see that audience. Skip the source ticket when the article is hidden. For a visible article, load the referenced ticket to decide whether to include its link. Check each fixture image for changes and recheck the three progress rows. Close without committing, confirm an empty target on a fresh connection and recheck the source snapshot.

The timing runs omit this comparison. The trial does not cover durable recovery, HTTP rendering or live user traffic.
