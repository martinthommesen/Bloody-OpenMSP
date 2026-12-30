# Check visible ticket history on PostgreSQL

Use a fresh, inactive [record target](../adr/0006-record-storage.md) and synthetic data. This comparison runs [ListTimelineEntries](../reference/workspace.md#listtimelineentries) through the [record transaction](record-commands.md). The application still serves the command from v25.

## Follow one page

The reader resolves the ticket ID or display key in the selected company. The current ticket and assignment checks apply to every request, including continuation requests. A hidden ticket returns 404 before the reader interprets the page token. A caller whose access to the company has expired receives 403.

After the ticket check, the [audience rule](../../domains/work.blood) selects the reader’s ordered list.

| List | Entries included |
| --- | --- |
| Requester | Public entries |
| Company | Public and tenant-internal entries |
| Provider | All three audiences, including provider-internal entries |

Each list has its own sealed `timeline_count`, even when empty. Its revision is its length. The reader checks that the highest stored rank agrees with the count and authenticates that membership. A missing count, unexpected tail or invalid binding fails the request. The [page reader](../../adapters/database/postgres/timeline_page.blood) applies the [ordinary page rules](../../kernel/state.blood) to the visible count. It fetches the corresponding posting ranks and reverses the result. Equal timestamps retain the same newest-first order as v25.

For example, with seven visible entries and an offset of two, a page of three reads ranks 2 through 4 and returns 4, 3, 2. The next token is `5`. The default is 100 entries and the maximum is 500 per page. Larger histories can continue across pages. A token is an offset. A new post between requests can shift the next page.

## Follow a write

[Transfer](../../adapters/database/postgres/bootstrap.blood) checks the ticket links and compares the sequence of entry IDs with the source journal. It creates three empty or populated selections for each ticket. Keep older databases and the source intact. The current schema changes the addresses and transfer evidence.

Under the company lock a [new note](record-note.md) appends one membership per eligible list. For each list the adapter checks the current count and tail, inserts the next bound member and updates the seal only at the expected revision. A successful retry with the same key returns the saved entry without advancing any count. Failure requires rollback of the whole transaction.

**Metadata exposure.** A database operator can infer the audience from the number of memberships per entry. Public entries have three, tenant-internal entries two and provider-internal entries one. Opaque addresses and encrypted bodies leave this pattern observable. Keep this comparison on the private synthetic target.

## Check recovery and refusals

Run the [note recovery exercise](record-note-recovery.md#follow-the-durable-write). Require both comparisons in the [live test](../../tests/postgres/timeline_comparison.blood).

- In the separate Acme transaction the parties share one public status change. The assigned operator posts a tenant-internal note and a provider-internal note. The requester adds a public note. Totals must be two for the requester, three for the client and four for the assigned operator. Check the client's two pages against v25. Replacing the requester count with the genuine older seal while keeping the new last member must produce 409.
- For West, a deliberately inconsistent provider count causes a refusal after the company membership, checkpoint, receipt and journal have advanced inside the transaction. A fresh session must see the original records and memberships. The real post then succeeds. Read back the same entry after restart and logical restore. At grant expiry require 403 and unchanged evidence.

The [full comparison](../../adapters/database/postgres/verify_members.blood) reconstructs expected members and checks totals. A live read authenticates the tail and requested window. It can miss damage to older ranks outside that window. A rollback of an entire valid database image needs an independent trusted checkpoint.

## Check the finite models

Run these commands at the checkout root after [setting up Blood and libpq](postgres.md). Let Blood select the engine for the generated cases.

```sh
blood test tests/postgres/timeline_count.blood tests/postgres/timeline_page.blood
blood test tests/postgres/timeline_selection.blood tests/postgres/timeline_transfer.blood tests/postgres/timeline_comparison.blood --engine native
blood test tests/state/record_timeline_selection.blood tests/state/record_timeline_count.blood tests/state/record_timeline_transfer.blood --engine native
blood test tests/state/record_timeline_page.blood tests/state/record_timeline_compare.blood --engine native
```

Require nonempty exhaustive `Proved` results and no skipped or refused tests.

| Model | States | Transitions | What must hold |
| --- | ---: | ---: | --- |
| [Selections](../../tests/state/record_timeline_selection.blood) | 75 | 975 | For two entries with five shapes and three parent placements, preserve visible ordinals or reject the malformed history. |
| [Counts](../../tests/state/record_timeline_count.blood) | 7 | 63 | Check eight candidate lengths and a fresh copy. Reject jumps, a missing seal, a mismatched tail and lengths above the signed 64-bit maximum. |
| [Transfer](../../tests/state/record_timeline_transfer.blood) | 7 | 49 | Start with a checked partition. Check each list length and the total numbers of seals and memberships across seven inventory variants. |
| [Pages](../../tests/state/record_timeline_page.blood) | 65 | 1,170 | For five readers and thirteen requests, match the v25 response or refusal, including a repeated read. |
| [Continuation](../../tests/state/record_timeline_compare.blood) | 7 | 49 | Recheck a grant just before expiry, after assignment revocation with time left, at expiry, on the next shift, after renewal and on resolved or reopened tickets. |

A separate native case follows 501 visible entries with tied times across the 500-entry boundary. These checks cover the modeled requests and typed transitions. Use the database exercises for SQL behavior, rollback and restart. The models give no latency or concurrent paging guarantee.
