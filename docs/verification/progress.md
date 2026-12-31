# Check progress while a company has a writer

Run the [private PostgreSQL exercise](record-linux.md#exercise-the-private-database) on Linux. The [live test](../../tests/postgres/live.blood) runs the [two-session check](../../tests/postgres/progress.blood) after checking the imported records, running any selected measurements and reconciling a repeated transfer. It runs before the first committed change to the fixture. A run without the database profile skips this part.

The first session locks one company's journal head for update. The second sets and reads back a transaction-local lock timeout of 200 ms. In both cases the Acme responder must read the same unacknowledged alarm as in the original store.

| Locked head | Expected result for the same Acme acknowledgement |
| --- | --- |
| Acme | A locking read with `SKIP LOCKED` cannot take the visible head. After the 200 ms lock timeout the command must return the typed `Error.Conflict(.LockUnavailable)` for the aborted query, and the session must refuse commit. The test rejects a deadlock, serialization failure, uncertain outcome or other error rather than accepting any conflict. The public wrapper still maps every confirmed conflict to 503 `store_busy`; the protocol model classifies synthetic `55P03` replies, and only the live Linux exercise establishes the server's actual lock-timeout response and rollback behavior. |
| West | After releasing Acme, retry with the same actor, revision and key in a fresh session. Check the new alarm revision, both journal entries, a pending delivery and an identical replay. |

The successful write stays provisional. Closing the second session rolls it back. After each attempt, fresh connections compare the stored record digests for Acme, West and North with the original values. Each selection also includes the provider. The fixture can then exercise committed writes and restart from its original counts.

The [command model](../../tests/state/record_alarm.blood) checks receipt, rollback and retry behavior over seven states and 30 edges. The [client model](postgres.md#what-the-models-prove) checks error classification from synthetic replies and excludes server execution. Only the live exercise tests database locks and the real `55P03` response; no live conflict result is assumed by the offline checks. This one schedule leaves throughput, fairness under sustained load and end-to-end deadlines unmeasured.
