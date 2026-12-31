# Check which rows the database role can read

Run the [private PostgreSQL exercise](record-linux.md#exercise-the-private-database) on Linux. After the first import, the [live fixture](../../tests/postgres/live.blood) checks the [row policies](../../adapters/database/postgres/schema.sql) as the restricted application role. The [test profile](record-linux.md#check-the-test-profile) skips database checks when all five settings are absent. Partial or malformed settings fail selection; an explicit qualification selector is accepted only by the fresh qualification control.

The [scope check](../../tests/postgres/rows.blood) groups all visible rows by opaque owner without a tenant filter. It compares each count with the verified source, including ordered values, journal entries and sealed list lengths.

| Selection | Visible records | Visible list members |
| --- | --- | --- |
| Unset | None | None |
| Provider | Provider | Provider only |
| Acme | Acme and provider | Acme only |
| West | West and provider | West only |
| North, when present only in the directory | North's empty position and hub count, plus provider | None |

The sealed source snapshot identifies the whole import. The role can insert it and read the same authenticated header in every selection, including before selecting a company. The check also verifies absence of update, delete and truncate privileges on that table.

Acme starts with list members. West and the provider start with none. The test adds one synthetic subscription and one membership for each of the latter two owners, repeats every selected read, then rolls back. A fresh connection must see the original counts.

The [scope model](../../tests/state/record_scope.blood) checks the comparison used by the live test over five selections and all 16 subsets of four owners independently for records and members. It requires an exhaustive `Proved` result with 1,280 states and 16,640 generated edges. Separate examples reject incorrect counts, repeated or unknown owners and malformed groups. The model excludes SQL execution. The live check covers read visibility under the adapter's settings. It does not establish application authorization or isolation from a caller allowed to choose arbitrary database settings.
