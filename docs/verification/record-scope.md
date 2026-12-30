# Check which rows the database role can read

Run the [private PostgreSQL exercise](postgres-runner.md#exercise-the-private-database) on Linux. After the first import, the [live fixture](../../tests/postgres/live.blood) checks the [row policies](../../adapters/database/postgres/schema.sql) as the restricted application role. Without the database profile this part is skipped.

The [scope check](../../tests/postgres/rows.blood) groups visible rows in `work.records` and `work.members` by opaque owner without a tenant filter. It compares each count with the verified source, including ordered values, journal entries and sealed list lengths.

| Selection | Visible records | Visible list members |
| --- | --- | --- |
| Unset | None | None |
| Provider | Provider | Provider only |
| Acme | Acme and provider | Acme only |
| West | West and provider | West only |
| North, when present only in the directory | North’s position, hub count and six empty company list counts, plus provider | None |

The other two tables describe the whole import. Even with no company selected, the role sees the same authenticated header in `work.source_snapshot` and all five rows in `work.transfer_progress`. The [progress check](../../tests/postgres/scope_progress.blood) verifies one binding for each of the four owners and the completion binding at position 0.

The live check requires `SELECT` and `INSERT` on both tables. It rejects any `UPDATE`, `REFERENCES`, `DELETE`, `TRUNCATE` or `TRIGGER` privilege on either table.

Each owner has six [company list counts](record-company-lists.md) even when all six are zero. Acme starts with 51 memberships. Three alarms belong to 16 selections each. An active subscription and two ticket display keys account for the rest. West has one ticket display key and the provider has no members. Each of the three tickets also has three [empty timeline counts](record-timeline.md) in `work.records`. The first note adds memberships only for readers who can see it. The test adds one synthetic subscription and one membership to each of West and the provider, repeats every selected read, then rolls back. A fresh connection must see the original counts.

The [scope model](../../tests/state/record_scope.blood) checks the comparison used by the live test over five selections and all 16 subsets of four owners independently for records and members. It requires an exhaustive `Proved` result with 1,280 states and 16,640 generated edges. Separate examples reject incorrect counts, repeated or unknown owners and malformed groups. The model excludes SQL execution. The live check covers read visibility under the adapter's settings. It does not establish application authorization or isolation from a caller allowed to choose arbitrary database settings.

## Compare the Alerts component

The fresh alarm run also renders the [Alerts list](../../workspace/components/operations.blood) with the same principal, clock, company, tab and page on each store. The [test reader](../../tests/postgres/alerts_page.blood) accepts only `ListAlarms`. It reuses the workspace's [read check and company selection](../../workspace/commands.blood). The surrounding screen needs `GetTenant` for its organization header, so this comparison ends at the component. It never submits a form or changes the active store.

Require identical markup on success and the same access denial on rejection. The [committed comparison](../../tests/postgres/access.blood) checks eight attempts.

- Acme’s assigned operator sees three active alarms, an empty cleared tab and a way back from an offset beyond the end. Selecting West fails.
- West’s own operator sees an empty active list at the last second of the ticket lease. At expiry the same request fails.
- Acme’s provider operator loses access at shift end. Restoring the initial test clock restores the original list.

The [read controls](../../tests/postgres/read_controls.blood) run the [staged comparison](../../tests/postgres/alert_states.blood) during the first of [three temporary checks](postgres-runner.md#check-the-temporary-comparisons). With `OPENMSP_TEST_RECOVERY=controls`, this comparison checks four more attempts before the main import. It uses one transaction with a raised, an updated and a cleared alarm. One second before the shift ends, the active tab shows the first two alarms and the cleared tab shows the third. Both requests fail at expiry. A second connection must see an empty target during this comparison and after rollback. The `timing-controls` run omits these four attempts.

Require unchanged v25 evidence and the same database records and memberships for every owner. Keep the rendered markup private. It includes form values.

Run the offline checks with the [pinned toolchain](../toolchain.md) from the checkout root.

```sh
blood test tests/postgres/alerts_page.blood tests/state/record_alerts.blood --engine native
```

The [model](../../tests/state/record_alerts.blood) requires an exhaustive `Proved` result for **16 states and 96 transitions**. It combines four access conditions, two tabs and two offsets. It checks the selected company, 25-row request, state filters, rendered items or refusal and unchanged company and directory. The local controls populate both tabs. The model excludes SQL, the page header, browser sessions and actions.
