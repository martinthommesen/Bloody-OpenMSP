# Check an issued bill after transfer

Run both checks from the checkout root with the [pinned compiler](../toolchain.md). They use a simulated disk and clock, with random tape seed `5801`. Neither requires a PostgreSQL server.

```sh
blood test tests/postgres/finance.blood tests/state/record_finance.blood --engine native
```

## Follow the money

The [fixture](../../tests/postgres/finance.blood) uses local v25 commands to register one site at Acme, review and publish a plan, sell one subscription and post metered usage. The owner who proposes a goodwill credit must receive a permission error on self-approval. The store snapshot must stay unchanged. A second owner approves the credit before the first owner issues the February 2026 bill.

| Line | Evidence | USD cents |
| --- | --- | ---: |
| Activation | First term of the subscription | 100 |
| Monthly service | February 1 through the exclusive March 1 boundary in UTC | 2,800 |
| Usage | 3 GB at 7 cents per GB | 21 |
| Goodwill credit | Approved adjustment at version 2 | −120 |
| **Total** | **Four lines** | **2,801** |

The comparison checks each amount and its source separately. The offline test changes two amounts in opposite directions. The signed sum still agrees, but the independent check must reject the copy.

The first owner prepares a JSON handoff. The second records the synthetic accounting reference `posting-35`. Check the bill digest, file hash and byte count, the pending and accepted events, and the saved confirmation with its audit seal. The acceptance records a handoff only. No accounting system receives a file or collects payment.

## Check the transferred records

Run the [private database exercise](postgres-runner.md#exercise-the-private-database) on a fresh target. Before the main seed, the [transfer](../../adapters/database/postgres/transfer.blood) reads the pinned source and stages both the provider directory and Acme. The [readback](../../adapters/database/postgres/readback.blood) must preserve row order, lookups, journal entries and all saved replies in the source’s receipt order. Acme has nine rows, eleven changes and nine receipts.

Run the same financial checks on each decrypted copy. In memory, `ReconcileSiteBill` must agree with the four lines and total. Replaying the exact confirmation must return its original reply. Changing the reference under the same key, retrying as the other owner or replaying the superseded preparation must return a conflict. Both partitions must stay unchanged.

The PostgreSQL session rolls back the staged import and header on close. This exercise covers logical transfer only. It adds no PostgreSQL finance command route.

## What the model proves

Require `Proved` for [nine states and 25 edges](../../tests/state/record_finance.blood). From the intact source, recheck it or change one of eight facts on a copy. Change the charge’s tenant, subscription, subscription version or unit price, substitute the proposer as reviewer, change the posting reference, duplicate a delivery revision or remove the confirmation’s saved audit seal. A damaged state allows another check or a reload from the original source.

Only the intact copy can match the financial checks, ordered partition comparison and production transfer digest. The production row audit must detect all seven row changes. A reply-only edit still passes that audit because receipts live outside the journal. The checks must preserve the compared content.

The model excludes simultaneous edits, other contracts and currencies, database execution, concurrent writers, process restarts and external settlement. See [ordered transfer](record-order.md) for interrupted imports and lost commit replies.
