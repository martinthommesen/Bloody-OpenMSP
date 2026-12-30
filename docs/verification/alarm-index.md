# Check which alarms a list may return

Run these checks from the checkout root with the [pinned toolchain](../toolchain.md). Let Blood choose the engine for the generated text cases.

```sh
blood test tests/state/alarm_index.blood --engine native
blood test tests/alarms/index.blood --engine native
blood test tests/alarms/index_text.blood
```

The [model](../../tests/state/alarm_index.blood) requires `Proved` across 132 states and 2,112 edges. Each state combines one of three stored conditions, presence or absence of a linked work item and a resource, and one of eleven state selections. Actions change the condition or selection, or toggle either link.

For each state the model checks twelve [ListAlarms](../reference/incidents.md#listalarms) queries. Work can be omitted, match or differ. The resource can be omitted, match directly, match through a padded alias or differ. The expected result comes from literal string comparisons and membership in the requested state list.

The [selector](../../domains/alarms/filter.blood), the alarm's index addresses and the command must agree on whether that row belongs in the result. The model checks the complete row, total count and unchanged tenant and directory data.

## Why an alarm has at most sixteen addresses

Four sets contain any one condition among `RAISED`, `UPDATED` and `CLEARED`. A missing or empty state list selects all three. Repeated and unknown names add no matches. A nonempty list of unknown names selects none.

Each present link doubles the address count because the query can omit the link or name it exactly. An alarm therefore has four, eight or sixteen distinct addresses. Each address groups work, canonical resource and the selected state set. A storage adapter must also bind the address to the tenant and index purpose.

The [alarm tests](../../tests/alarms/index.blood) check validation order and paging through `ListAlarms`. A separate check calls `alarm_memberships` directly and requires it to reject an unreadable stored condition before indexing the row. [Generated cases](../../tests/alarms/index_text.blood) check separation of text containing delimiters and canonical ordering of state sets.

The model excludes database index maintenance, concurrent writes, cross-tenant access and query cost. See the [collection checks](collection.md) for alarm visibility and lifecycle coverage.
