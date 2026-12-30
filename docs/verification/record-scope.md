# Check which rows the database role can read

Run the [private PostgreSQL exercise](postgres-runner.md#exercise-the-private-database) on Linux. After the first import, the [live fixture](../../tests/postgres/live.blood) checks the [row policies](../../adapters/database/postgres/schema.sql) as the restricted application role. Without the database profile this part is skipped.

The [scope check](../../tests/postgres/rows.blood) groups visible rows in `work.records` and `work.members` by opaque owner without a tenant filter. It compares each count with the verified source, including ordered values, journal entries and sealed list lengths.

| Selection | Visible records | Visible list members |
| --- | --- | --- |
| Unset | None | None |
| Provider | Provider | Provider only |
| Acme | Acme and provider | Acme only |
| West | West and provider | West only |
| North, when present only in the directory | North's empty position and hub count, plus provider | None |

The other two tables describe the whole import. Even with no company selected, the role sees the same authenticated header in `work.source_snapshot` and all five rows in `work.transfer_progress`. The [progress check](../../tests/postgres/scope_progress.blood) verifies one binding for each of the four owners and the completion binding at position 0.

The live check requires `SELECT` and `INSERT` on both tables. It rejects any `UPDATE`, `REFERENCES`, `DELETE`, `TRUNCATE` or `TRIGGER` privilege on either table.

Acme starts with 51 memberships. Three alarms belong to 16 selections each. An active subscription and two ticket display keys account for the rest. West has one ticket display key and the provider has no members. Each of the three tickets also has three [empty timeline counts](record-timeline.md) in `work.records`. The first note adds memberships only for readers who can see it. The test adds one synthetic subscription and one membership to each of West and the provider, repeats every selected read, then rolls back. A fresh connection must see the original counts.

The [scope model](../../tests/state/record_scope.blood) checks the comparison used by the live test over five selections and all 16 subsets of four owners independently for records and members. It requires an exhaustive `Proved` result with 1,280 states and 16,640 generated edges. Separate examples reject incorrect counts, repeated or unknown owners and malformed groups. The model excludes SQL execution. The live check covers read visibility under the adapter's settings. It does not establish application authorization or isolation from a caller allowed to choose arbitrary database settings.
