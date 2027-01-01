# What a 25-ticket page costs

The [open incident queue](../work.md#page-through-open-incidents) bounds **selection after opening the company**, not the whole request. SQLite still reads the encrypted provider directory and the complete active company, including attachment bodies. A large file can dominate even when the answer contains no files.

## Which reads qualify?

Use `ListWorkItems` on one company with `queue: "open"`, `sort: "priority"` (or omit sort), `kinds: ["TROUBLE_TICKET"]` and an explicit page size from 1 to 25. Omit other filters or use their empty defaults. Omitted or empty `kinds` also qualifies when all visible work is tickets. The [workspace](../../workspace/components/queue.blood) uses 25.

The [index](../../kernel/incident_index.blood) groups internal readers together and public tickets by exact requester. It stores no grant. The command checks the principal, active company, shift and required elevation on every read; [selection](../../domains/indexed_incidents.blood) checks the actual row and visibility again. Mine uses the reader's actor ID, Unassigned the empty assignee. Open and Closed count only visible tickets. The client role, mixed-kind default views, other tabs, active filters, service-case links, more than 64 visible open tickets with timers, missing index or audience, and other page sizes or sorts use the full [borrowed scan](../../domains/work.blood). No result is truncated to qualify. This is not a PostgreSQL or cross-company read.

The index orders untimed IDs by priority then ID. Every selected audience's open timed ticket is projected at the transaction clock, including those outside the requested page. This avoids saving a breach flag or assuming a calendar forecast is constant. Sort only those projections by priority, next running deadline (missing last) and ID. A dated projection precedes every undated ticket of its priority; an undated one competes on ID. Binary search gives the count of earlier untimed IDs. Add the number of earlier timed IDs to locate it in the merged order. Fetch just the intervening untimed rows that overlap the page. For `D` timed tickets this visits at most `D + 25` work records, performs `D` clock projections and sorts `D` entries; at most `D` searches probe the untimed key vector. Timer history and calendars still affect each projection.

[Work writes](../../kernel/lookups.blood) remove the old contribution and add the new one in the same v25 partition as the work and journal. Moving keys within sorted vectors can cost linear time. Without a materialized index the read uses the scan and the next work save builds the index from authoritative rows. There is no read repair, second database, format change or automatic migration command. [Store inspection](../../application/store_audit.blood) independently rebuilds a present index. Keep the original executable and a verified closed backup together; do not mix writers.

## Check the boundary and recovery

The [native comparison](../../tests/incident_index.blood) uses the pre-index copy, project, rank and slice algorithm for the fixed filter. It compares complete visible documents, including clock state, IDs, totals and continuation, for an owner, assigned provider responder and requester. At 1,800,000,059 and 1,800,000,061 Unix seconds, `t124` and `t125` are positions 25 and 26. Both have priority 2 and the same deadline at 1,800,000,060; both change from running to breached with no write. The selected `GetWorkItem` agrees at the same instant. Later requests get a new observation, not a cross-request snapshot. [Detail rendering](https://github.com/martinthommesen/Bloody-OpenMSP/issues/628), [company ranking](https://github.com/martinthommesen/Bloody-OpenMSP/issues/562) and [decision priority](https://github.com/martinthommesen/Bloody-OpenMSP/issues/630) are separate.

The [store exercise](../../tests/database/incident_index.blood) aborts a real SQLite partition write, compares the sealed bytes and store inspection, retries the key, finishes an already authorized read after a second writer commits, and checks the next read and a stale competing edit. It reopens after reassignment, resolution, closure, reopening and revoked access. This is controlled interleaving, not a load or crash test.

[IncidentPages](../../tests/state/incident_index.blood) requires exhaustive `Proved`, 24 states and 192 generated edges. Each of three readers visits eight fixed cases: initial, clock advance, reassignment, restriction, resolution, reopening, rejected stale edit and deletion. It checks a JSON round trip, rebuilt index, three page positions and unchanged company and directory. These bounds match the [historical work projection](https://github.com/martinthommesen/Bloody-OpenMSP/commit/bf0c3b4410eb8018b5c3848036a12bbf11fc742b) in size, not semantics: they cover incident mutations instead of list and sync modes. No proof of arbitrary sequences, timer arithmetic, SQL, concurrency or performance. Keep the [filter checks](collection.md#recognize-and-resolve-alarms) and [priority validation](../../tests/queue_priority.blood) separate.

## Repeat the comparison

Run on a private disk with the [pinned compiler](../development.md#build-and-test). Seed once in a new directory. Run each reader in a fresh process so the fixture build is not part of its peak. Retain only the result lines and remove the generated directory after use.

```sh
blood test tests/incident_index.blood tests/database/incident_index.blood tests/state/incident_index.blood tests/database/incident_cost.blood tests/queue_priority.blood tests/work_filters.blood tests/state/work_filters.blood tests/desk_filters.blood --engine native
(
  set -eu
  export BLOOD_NO_VERDICT_CACHE=1
  OPENMSP_QUEUE_ROOT=$(mktemp -d)
  export OPENMSP_QUEUE_ROOT
  echo "$OPENMSP_QUEUE_ROOT"
  measure() { blood test tests/database/incident_cost.blood --engine native --tag measure --show-output; }
  OPENMSP_QUEUE_METHOD=seed measure
  for shape in base closed services file open; do
    for method in original borrowed indexed; do
      OPENMSP_QUEUE_CASE=$shape OPENMSP_QUEUE_METHOD=$method measure
    done
  done
)
```

The [fixture](../../tests/database/incident_cost.blood) starts with 52 open tickets (two timed), one closed ticket, one policy and a three-byte file. Grow one axis at a time: add 512 closed tickets, add 95 unrelated service delivery rows, replace the file with 1 MiB, or add 512 open untimed tickets after the page. The service rows isolate the service dimension of the [company growth study](https://github.com/martinthommesen/Bloody-OpenMSP/issues/627); they do not add its monitors, resources, readings, second tenant or HTTP rendering. Only the selected company changes. The local operation is one authorized owner page at 1,800,000,059. The seed check also compares pages one and two before and after the deadline.

The [handoff](https://github.com/martinthommesen/Bloody-OpenMSP/issues/629#issuecomment-8259362662) contains two distinct work-list algorithms, not four. Against `list-filters`, `matching-projections` has the same work blob `f0084a59` and no queue change. `work-projections` and `combined-projections` both use `57e9f384` and queue `948bb800`. The former pair corresponds to **original**, the latter to **borrowed**: visit borrowed rows and move projected documents through ranking. These are current-tree comparisons, not executions of archived code. The fixed-query original oracle omits parsing unrelated filters. The borrowed path retains the current typed filters and numeric priority check from [#601](https://github.com/martinthommesen/Bloody-OpenMSP/issues/601). Neither historical approach avoids a full scan or ranking all matches.

## Local observations

Linux x86-64, four virtual AMD EPYC CPUs, Blood 0.0.23 native development build, [queue implementation](https://github.com/martinthommesen/Bloody-OpenMSP/commit/184c0ee7a2071f9dc24ec7ece6d9c24fd3326f83) on `323dd646`. Three sequential opens per method and shape, 45 reads. No cache flush. Times are medians, not capacity estimates; even identical scan opens varied substantially. The indexed path did **not** consistently reduce overall latency or peak memory.

The seed records actual sealed company `state` text bytes. Add 1,265 bytes of provider state to each read. These are logical bytes loaded, not physical I/O. Rebuilding visits every company key, then processes the work rows. Update removes and reinserts one timed ticket (`t124`) in the rebuilt index. Both probes exclude SQLite, sealing and journal writes.

| Growth | Company bytes, scan / indexed | Rebuild, µs / allocations / bytes | Update, µs / allocations / bytes |
| --- | ---: | ---: | ---: |
| Base | 64,477 / 68,617 | 531 / 86 / 19,632 | 20 / 2 / 208 |
| Closed | 344,901 / 349,049 | 2,317 / 598 / 72,880 | 16 / 2 / 208 |
| Services | 86,405 / 90,545 | 200 / 86 / 19,632 | 8 / 2 / 208 |
| File | 1,928,617 / 1,932,757 | 286 / 86 / 19,632 | 13 / 2 / 208 |
| Open | 343,537 / 384,253 | 2,470 / 606 / 195,824 | 9 / 2 / 208 |

Open uses [the local reader](../../tests/database/incident_index.blood) to acquire one read transaction, load and validate both current partitions and close the connection. Open allocations include six buffer copies in every sample. After open, authorization and [zone discovery](../../adapters/clock/inputs.blood) run outside both timers. Zone discovery still visits all company keys three times (agreement revisions, calendars, schedules). No named zones, elevation or live peers in this fixture. The 1 MiB file increased indexed open allocations from 1.48 MB to 17.68 MB even though selection touched no blob.

Selection includes sorting and building the page. Keys are sequential partition keys visited in selection, not binary probes or hash lookups. Work is the number of work rows examined. All variants evaluated two live ticket clocks and read the policy twice. The scan variants sorted 52 open rows (564 in the Open growth case); indexed sorted two. `std.perf` heap counts are cumulative allocations and bytes, not retained memory. Peak is maximum process RSS in MiB through the three reads, including the native test runtime and open, not a difference between high-water marks.

| Growth | Method | Open ms | Open allocations / bytes | Keys / work | Select ms | Select allocations / bytes / copies | Peak MiB |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Base | Original | 1.696 | 1,396 / 1,386,952 | 56 / 53 | 0.438 | 1,482 / 577,756 / 1,220 | 31.34 |
| Base | Borrowed | 4.283 | 1,396 / 1,386,952 | 56 / 53 | 0.815 | 669 / 287,708 / 417 | 32.03 |
| Base | Indexed | 4.466 | 1,426 / 1,479,656 | 0 / 26 | 0.631 | 401 / 151,916 / 154 | 31.09 |
| Closed | Original | 11.860 | 7,117 / 6,439,456 | 568 / 565 | 3.222 | 6,610 / 2,806,044 / 6,340 | 34.00 |
| Closed | Borrowed | 12.030 | 7,117 / 6,439,456 | 568 / 565 | 2.425 | 3,233 / 1,401,852 / 2,977 | 33.92 |
| Closed | Indexed | 12.413 | 7,147 / 6,520,656 | 0 / 26 | 0.762 | 401 / 151,916 / 154 | 33.77 |
| Services | Original | 5.058 | 2,277 / 1,984,260 | 151 / 53 | 1.172 | 1,482 / 577,756 / 1,220 | 31.88 |
| Services | Borrowed | 4.989 | 2,277 / 1,984,260 | 151 / 53 | 1.085 | 669 / 287,708 / 417 | 32.07 |
| Services | Indexed | 3.302 | 2,310 / 2,029,324 | 0 / 26 | 0.458 | 401 / 151,916 / 154 | 31.81 |
| File | Original | 15.101 | 1,858 / 17,463,856 | 56 / 53 | 0.503 | 1,482 / 577,756 / 1,220 | 40.45 |
| File | Borrowed | 23.915 | 1,858 / 17,463,856 | 56 / 53 | 0.392 | 669 / 287,708 / 417 | 41.68 |
| File | Indexed | 15.425 | 1,888 / 17,684,368 | 0 / 26 | 0.316 | 401 / 151,916 / 154 | 42.52 |
| Open | Original | 6.037 | 7,117 / 6,223,036 | 568 / 565 | 3.467 | 11,739 / 5,069,572 / 11,460 | 33.80 |
| Open | Borrowed | 12.696 | 7,117 / 6,223,036 | 568 / 565 | 3.621 | 3,242 / 1,928,676 / 2,977 | 34.14 |
| Open | Indexed | 15.618 | 7,155 / 6,410,296 | 0 / 26 | 0.699 | 401 / 151,916 / 154 | 33.95 |
