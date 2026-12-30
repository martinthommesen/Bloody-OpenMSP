# Compare reports from one connection observer

The [connection history page](../../workspace/components/services/connections/history.blood) checks the observer’s site, shows recent reports and opens a selected sequence. The page and public commands still use v25. This [private comparison](record-commands.md) checks the three reads separately. Opening a report requires current access even after a successful history request.

Use an owner who names one company or an administrator of that company. The [public operations role](../reference.md) also allows operators. The private reader excludes both operator roles because a site lookup alone cannot verify [onboarding appointments](../../domains/sites/onboarding.blood). A collector cannot browse reports. The other ten connection commands, including all-source lists, topology, collection and review, remain outside the comparison.

## Check the selection order

After authorization and consistency checks, the [reader](../../adapters/database/postgres/link_detail.blood) requires an exact `source_id`. A missing observer or a suspended site gives 403. Each command checks the company’s observer and current site before reading reports.

| Read | Order and expected result | Maximum document lookups |
| --- | --- | ---: |
| [GetLinkSource](../reference/observed-links.md#getlinksource) | Check allowed fields before selecting the observer. Read its site revision and current resource even when disabled. Check the binding and interval. A scheduled observer eligible to collect needs its current poll. Read the optional latest header last. | 5 |
| [ListLinkHistory](../reference/observed-links.md#listlinkhistory) | Check observer and site access before rejecting extra fields. Read the latest sequence and validate up to eight retained slots, newest first, before paging. No latest row means an empty history. | 11 |
| [GetLinkSnapshot](../reference/observed-links.md#getlinksnapshot) | Check observer and site access before validating fields and decoding the unsigned sequence. Read just that slot and return its header, device and readings. | 3 |

Each lookup uses one [point query](../../adapters/database/postgres/records.blood), including misses. There are no membership or count queries for these reports. The bounds exclude the shared [transaction checks](../../adapters/database/postgres/transactions.blood). Those use one completion query, one scope selection, both owner checkpoints and the company settings row. An owner subject to temporary elevation also needs the lease and linked ticket.

Check the [poll summary](../../domains/polling/state.blood) without exposing the lease or its hash. At the expiry second expect `EXPIRED`. After a site revision the old poll gives way to `PENDING`. A scheduled observer with a stale resource binding shows `PAUSED` without reading the poll. A [retained report](../../domains/link_evidence/observations.blood) keeps the revisions at capture. Its slot uses the sequence modulo eight. An empty slot gives 404 `link_snapshot not found`. A different sequence or source in the slot gives 404 `link snapshot not found`.

## Run the offline checks

From the checkout root with live settings unset, run both selections.

```sh
blood test tests/postgres/link_detail.blood tests/state/record_link_detail.blood tests/state/record_commands.blood --engine native
blood test tests/link_evidence tests/state/link_evidence --engine native
```

Require exhaustive `Proved` for [RecordLinkWindow](../../tests/state/record_link_detail.blood) with 33 states and 75 transitions. Use one administrator and one direct observer. Start with no reports and capture up to ten. Repeat each latest capture without changing the stored partition. At any prefix, suspend and resume the site once. Read in all three phases. Resumption ends capture in this model.

Compare ordered lookup attempts and complete replies or faults with the full handler. Check the newest header on a one-row page, the oldest retained report and the preceding sequence. Suspended reads must stop at the site. Require unchanged input, directory, stored rows, journal position and receipts. The model excludes SQL, encryption, login, poll scheduling, concurrent writes and recovery. Check [route coverage](record-commands.md#check-route-coverage) separately.

The [native scenarios](../../tests/postgres/link_detail.blood) also exercise expiry, stale and malformed poll state, a changed resource, a disabled observer and off-page damage. A missing older slot must stop even a one-row history. Opening the intact newest report still succeeds. The generated cases use seed 911 and 24 trials to vary the position and the incorrect source or sequence.

## Compare the staged reads

Use the [ordinary Linux read controls](postgres-runner.md#check-the-temporary-comparisons) on an empty target. The [read group](../../tests/postgres/read_controls.blood) stages one synthetic v25 source with a direct observer and a scheduled observer awaiting its first submission. Timing runs omit this comparison.

Require 31 matching results, including seven successes and 24 refusals. The ten direct submissions leave headers 10 through 3. Sequence 9 must identify `peer-8` and sequence 1 must return 404. Check the first and last pages, the empty history and the active poll. Check malformed input, stale consistency and refusals for a collector, a requester with a site grant and another company’s administrator.

Compare both owners’ records and memberships before and after the reads. In the same uncommitted transaction, insert a wrong-owner report at a previously unused address for the scheduled observer. An extra field must give 400 before lookup. Correcting the input must expose the 409 storage conflict. The summary and empty history must still agree with v25. Recheck both owners against the changed fixture and all three progress rows against the original. Close without committing, confirm an empty target from a new session and verify the original source pin.
