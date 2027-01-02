# What a 25-ticket page costs

The [open incident queue](../work.md#page-through-open-incidents) bounds **selection after opening the company**, not the whole request. SQLite still reads the encrypted provider directory and the complete active company, including attachment bodies. A large file can dominate even when the answer contains no files. The selected ticket opens in a second snapshot and pays the same company load; its query and clock projection are measured separately below.

## Which reads qualify?

Use `ListWorkItems` on one company with `queue: "open"`, `sort: "priority"` (or omit sort), `kinds: ["TROUBLE_TICKET"]` and an explicit page size from 1 to 25. Omit other filters or use their empty defaults. Omitted or empty `kinds` also qualifies when all visible work is tickets. The [workspace](../../workspace/components/queue/page.blood) uses 25. The measured timer boundary and fallback cases appear under [clock limits and company growth](#clock-limits-and-company-growth).

The [index](../../kernel/incident_index.blood) groups internal readers together and public tickets by exact requester. It stores no grant. The command checks the principal, active company, shift and required elevation on every read; [selection](../../domains/work_indexed_incidents.blood) checks the actual row and visibility again. Mine uses the reader's actor ID, Unassigned the empty assignee. Open and Closed count only visible tickets. The client role, mixed-kind default views, other tabs, active filters, service-case links, more than 64 visible open tickets with timers, missing index or audience, and other page sizes or sorts use the full [borrowed scan](../../domains/work_commands.blood). No result is truncated to qualify. This is not a PostgreSQL or cross-company read.

The index orders untimed IDs by priority then ID. Every selected audience's open timed ticket is projected at the transaction clock, including those outside the requested page. This avoids saving a breach flag or assuming a calendar forecast is constant. Sort only those projections by priority, next running deadline (missing last) and ID. A dated projection precedes every undated ticket of its priority; an undated one competes on ID. Binary search gives the count of earlier untimed IDs. Add the number of earlier timed IDs to locate it in the merged order. Fetch just the intervening untimed rows that overlap the page. For `D` timed tickets this visits at most `D + 25` work records, performs `D` clock projections and sorts `D` entries; at most `D` searches probe the untimed key vector. Timer history and calendars still affect each projection.

[Work writes](../../kernel/lookups.blood) remove the old contribution and add the new one in the same v25 partition as the work and journal. Moving keys within sorted vectors can cost linear time. Without an index the read uses the scan and the next work save tries to build the index from authoritative rows. This optional index does not change the [indexed trace layout requirements](../store-formats.md#check-an-existing-installation). There is no read repair, second database or migration command. [Store inspection](../../application/store_audit.blood) independently rebuilds a present index. Keep the original executable and a verified closed backup together; do not mix writers.

[Sealing](../../adapters/database/partitions.blood) checks the complete envelope against the 60 MiB limit, including space for [pending uploads](../../adapters/database/partition_space.blood). If only the derived incident keys exceed the budget, the writer seals the authoritative state again with fresh randomness and no incident keys. That write pays for two encryptions. The next queue read uses the scan. A later work edit can retain the keys once space permits. A missing required file record, invalid file size or failed encryption still stops the write.

## Check the boundary and recovery

The [native comparison](../../tests/incident_index.blood) uses the pre-index copy, project, rank and slice algorithm for the fixed filter. It compares complete visible documents, including clock state, IDs, totals and continuation, for an owner, assigned provider responder and requester. At 1,800,000,059 and 1,800,000,061 Unix seconds, `t124` and `t125` are positions 25 and 26. Both have priority 2 and the same deadline at 1,800,000,060; both change from running to breached with no write. The selected `GetWorkItem` agrees at the same instant. Later requests get a new observation, not a cross-request snapshot. The [store cost check](../../tests/database/incident_cost.blood) also opens the selected ticket in a fresh snapshot after the queue page for both an owner and a requester at both instants, compares it with the page rows and checks that the file and store inspection are unchanged. The [growth queue check](../../tests/incident_growth/queue.blood) repeats the page and fresh detail comparison on the #627 growth fixture without writing. [Detail rendering](https://github.com/martinthommesen/Bloody-OpenMSP/issues/628), [company ranking](https://github.com/martinthommesen/Bloody-OpenMSP/issues/562) and [decision priority](https://github.com/martinthommesen/Bloody-OpenMSP/issues/630) are separate.

The [store exercise](../../tests/database/incident_index.blood) aborts a real SQLite partition write, compares the sealed bytes and store inspection, retries the key, finishes an already authorized read after a second writer commits, and checks the next read and a stale competing edit. It reopens after reassignment, resolution, closure, reopening and revoked access. This is controlled interleaving, not a load or crash test.

[IncidentPages](../../tests/state/incident_index.blood) requires exhaustive `Proved`, 24 states and 192 generated edges. Each of three readers visits eight fixed cases: initial, clock advance, reassignment, restriction, resolution, reopening, rejected stale edit and deletion. It checks a JSON round trip, rebuilt index, three page positions and unchanged company and directory. These bounds match the [historical work projection](https://github.com/martinthommesen/Bloody-OpenMSP/commit/bf0c3b4410eb8018b5c3848036a12bbf11fc742b) in size, not semantics: they cover incident mutations instead of list and sync modes. No proof of arbitrary sequences, timer arithmetic, SQL, concurrency or performance. Keep the [filter checks](collection.md#recognize-and-resolve-alarms) and [priority validation](../../tests/queue_priority.blood) separate.

The [capacity exercise](../../tests/database/queue_space.blood) starts with a v25 company without incident keys, 51 incidents and 24 outstanding one-MiB uploads. It leaves about 4 KiB for an edit. Require an exact reply on retry, a matching page after reopen and identical stored bytes after an oversized write. [QueueSpace](../../tests/state/queue_space.blood) checks two index states, zero or one upload reservation and three seal budgets. It requires `Proved` over 12 states and 60 edges. These cases exclude concurrent writers, disk exhaustion and power loss.

## Repeat the comparison

Run on a private disk with the [pinned compiler](../development.md#build-and-test). Seed once in a new directory. Run each reader in a fresh process so the fixture build is not part of its peak. Retain only the result lines and remove the generated directory after use.

```sh
blood test tests/incident_index.blood tests/database/incident_index.blood tests/state/incident_index.blood tests/database/incident_cost.blood tests/incident_growth/queue.blood tests/queue_priority.blood tests/work_filters.blood tests/state/work_filters.blood tests/desk_filters.blood --engine native
(
  set -eu
  export BLOOD_NO_VERDICT_CACHE=1
  OPENMSP_QUEUE_ROOT=$(mktemp -d)
  export OPENMSP_QUEUE_ROOT
  echo "$OPENMSP_QUEUE_ROOT"
  measure() { blood test tests/database/incident_cost.blood --engine native --tag measure --show-output; }
  OPENMSP_QUEUE_METHOD=seed measure
  for shape in base closed services file open timed64 timed65; do
    for method in original borrowed indexed; do
      OPENMSP_QUEUE_CASE=$shape OPENMSP_QUEUE_METHOD=$method measure
    done
  done
  growth() { blood test tests/incident_growth/queue.blood --engine native --tag measure --show-output; }
  OPENMSP_GROWTH_QUEUE_METHOD=seed growth
  for case in baseline selected95 history attachments; do
    for method in scan indexed; do
      OPENMSP_GROWTH_QUEUE_CASE=$case OPENMSP_GROWTH_QUEUE_METHOD=$method growth
    done
  done
)
```

The [fixture](../../tests/database/incident_cost.blood) starts with 52 open tickets (two timed), one closed ticket, one policy and a three-byte file. Grow one axis at a time: add 512 closed tickets, add 95 unrelated service delivery rows, replace the file with 1 MiB, add 512 open untimed tickets after the page, or add timed tickets to reach 64 or 65 visible open timers. The service rows isolate the service dimension of the [company growth study](https://github.com/martinthommesen/Bloody-OpenMSP/issues/627); they do not add its monitors, resources, readings, second tenant or HTTP rendering. Only the selected company changes. The local operation is one authorized owner page at 1,800,000,059 and 1,800,000,061; the seed check compares pages one, two and three before and after the deadline. The [growth queue probe](../../tests/incident_growth/queue.blood) uses the actual #627 `growth_store` fixture with `bounded-95x24` increments for Baseline, Selected95 (95 monitors, resources and service deliveries with 2,280 readings), History (95 internal notes) and Attachments (95 files), comparing scan and indexed copies of the same store. It measures the local page, the fresh detail open and query, and the workspace HTTP queue and detail paths with the same `GrowthMeter` boundaries as #627.

The [handoff](https://github.com/martinthommesen/Bloody-OpenMSP/issues/629#issuecomment-8259362662) contains two distinct work-list algorithms, not four. Against `list-filters`, `matching-projections` has the same work blob `f0084a59` and no queue change. `work-projections` and `combined-projections` both use `57e9f384` and queue `948bb800`. The former pair corresponds to **original**, the latter to **borrowed**: visit borrowed rows and move projected documents through ranking. These are current-tree comparisons, not executions of archived code. The fixed-query original oracle omits parsing unrelated filters. The borrowed path retains the current typed filters and numeric priority check from [#601](https://github.com/martinthommesen/Bloody-OpenMSP/issues/601). Neither historical approach avoids a full scan or ranking all matches.

## Local observations

Linux arm64 container on Apple Silicon, Blood 0.0.23 native development build (`#2104e071`, store vintage `#ce5d0f30`), current tree. The earlier x86-64 EPYC observation in #735 used `#304e45c1`; the allocation, byte and counter values below are from this revision, while absolute times differ with host and build. Three sequential opens, selections and fresh detail reads per method, shape and instant at 1,800,000,059 and 1,800,000,061. No cache flush. Times are medians in milliseconds; not capacity estimates.

The seed records actual sealed company `state` text bytes. Add 1,311 bytes of provider state to each read. These are logical bytes loaded, not physical I/O. Rebuilding visits every company key, then processes the work rows. Update removes and reinserts one timed ticket (`t124`) in the rebuilt index. Both probes exclude SQLite, sealing and journal writes.

| Growth | Company bytes, scan / indexed | Rebuild, µs / allocations / bytes | Update, µs / allocations / bytes |
| --- | ---: | ---: | ---: |
| Base | 64,565 / 68,709 | 129 / 86 / 19,632 | 5 / 2 / 208 |
| Closed | 344,993 / 349,141 | 747 / 598 / 72,880 | 6 / 2 / 208 |
| Services | 86,497 / 90,637 | 183 / 86 / 19,632 | 6 / 2 / 208 |
| File | 1,928,709 / 1,932,849 | 169 / 86 / 19,632 | 7 / 2 / 208 |
| Open | 343,629 / 384,341 | 2,008 / 606 / 195,824 | 8 / 2 / 208 |
| Timed64 | 164,125 / 172,537 | 262 / 156 / 33,824 | 7 / 2 / 208 |
| Timed65 | 165,733 / 174,217 | 255 / 159 / 42,136 | 6 / 2 / 208 |

Open uses [the local reader](../../tests/database/incident_index.blood) to acquire one read transaction, load and validate both current partitions and close the connection. Open allocations include six buffer copies in every sample. The probe then sets the fixed time, authorizes the owner against the loaded snapshot and runs [zone discovery](../../adapters/clock/inputs.blood) outside both timers. The [command adapter](../../adapters/database/transactions.blood) authorizes before closing its read transaction. Zone discovery still visits all company keys three times (agreement revisions, calendars, schedules). No named zones, elevation or live peers in this fixture. The 1 MiB file increased indexed open allocations from 1.49 MB to 18.07 MB even though selection touched no blob.

Selection includes sorting and building the page. Keys are sequential partition keys visited in selection, not binary probes or hash lookups. Work is the number of work rows examined. All base, closed, services, file and open variants evaluated two live ticket clocks and read the policy twice; timed64 and timed65 evaluated 64 and 65 clocks. The scan variants sorted 52 open rows (564 in the Open growth case); indexed sorted two. The tables below use the 1,800,000,059 medians. At 1,800,000,061 both timed tickets are breached with no write; rows, totals, keys, work and clock counts are unchanged, while the breached projection adds allocations and bytes (base indexed 401 to 417 allocations and 152,428 to 158,175 bytes; timed64 indexed 3,815 to 4,203 allocations and 973,916 to 1,104,035 bytes). `std.perf` heap counts are cumulative allocations and bytes, not retained memory. Peak is maximum process RSS in MiB at that boundary (after selection in the queue table, after the detail query in the detail table), including the native test runtime and earlier reads in that fresh process, not a difference between high-water marks.

| Growth | Method | Open ms | Open allocations / bytes | Keys / work / clocks | Select ms | Select allocations / bytes / copies | Peak MiB |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Base | Original | 1.358 | 1,409 / 1,394,474 | 56 / 53 / 2 | 0.251 | 1,482 / 578,268 / 1,220 | 28.20 |
| Base | Borrowed | 1.239 | 1,409 / 1,394,474 | 56 / 53 / 2 | 0.181 | 669 / 288,220 / 417 | 27.23 |
| Base | Indexed | 1.459 | 1,443 / 1,487,726 | 0 / 26 / 2 | 0.136 | 401 / 152,428 / 154 | 27.13 |
| Closed | Original | 5.234 | 7,131 / 6,535,294 | 568 / 565 / 2 | 0.945 | 6,610 / 2,806,556 / 6,340 | 31.45 |
| Closed | Borrowed | 5.345 | 7,131 / 6,535,294 | 568 / 565 / 2 | 0.694 | 3,233 / 1,402,364 / 2,977 | 31.68 |
| Closed | Indexed | 5.656 | 7,166 / 6,616,918 | 0 / 26 / 2 | 0.144 | 401 / 152,428 / 154 | 30.46 |
| Services | Original | 1.474 | 2,294 / 2,029,226 | 151 / 53 / 2 | 0.242 | 1,482 / 578,268 / 1,220 | 28.81 |
| Services | Borrowed | 1.506 | 2,294 / 2,029,226 | 151 / 53 / 2 | 0.178 | 669 / 288,220 / 417 | 27.43 |
| Services | Indexed | 1.628 | 2,330 / 2,082,730 | 0 / 26 / 2 | 0.139 | 401 / 152,428 / 154 | 27.36 |
| File | Original | 14.601 | 1,872 / 17,847,754 | 56 / 53 / 2 | 0.253 | 1,482 / 578,268 / 1,220 | 41.09 |
| File | Borrowed | 14.107 | 1,872 / 17,847,754 | 56 / 53 / 2 | 0.212 | 669 / 288,220 / 417 | 41.86 |
| File | Indexed | 14.668 | 1,906 / 18,068,762 | 0 / 26 / 2 | 0.151 | 401 / 152,428 / 154 | 40.11 |
| Open | Original | 5.550 | 7,130 / 6,248,466 | 568 / 565 / 2 | 2.082 | 11,739 / 5,070,084 / 11,460 | 31.91 |
| Open | Borrowed | 5.422 | 7,130 / 6,248,466 | 568 / 565 / 2 | 1.181 | 3,242 / 1,929,188 / 2,977 | 31.10 |
| Open | Indexed | 6.136 | 7,172 / 6,435,018 | 0 / 26 / 2 | 0.156 | 401 / 152,428 / 154 | 31.12 |
| Timed64 | Original | 2.517 | 3,282 / 2,916,065 | 118 / 115 / 64 | 1.328 | 6,570 / 2,058,988 / 3,762 | 29.52 |
| Timed64 | Borrowed | 2.697 | 3,282 / 2,916,065 | 118 / 115 / 64 | 1.090 | 4,082 / 1,142,468 / 1,471 | 29.56 |
| Timed64 | Indexed | 2.830 | 3,325 / 2,810,273 | 0 / 88 / 64 | 1.290 | 3,815 / 973,916 / 1,208 | 28.77 |
| Timed65 | Original | 2.639 | 3,312 / 2,960,040 | 119 / 116 / 65 | 1.406 | 6,652 / 2,081,780 / 3,803 | 28.80 |
| Timed65 | Borrowed | 2.824 | 3,312 / 2,960,040 | 119 / 116 / 65 | 1.179 | 4,137 / 1,155,420 / 1,488 | 28.52 |
| Timed65 | Indexed | 2.885 | 3,357 / 3,087,160 | 119 / 116 / 65 | 1.110 | 4,137 / 1,155,420 / 1,488 | 29.25 |

The second open below uses `open_ticket_snapshot` for `t124` at 1,800,000,059 after the queue page. It includes open, decryption, authorization and zone discovery; the detail query is separate. Scan rows combine the original and borrowed methods (median time, maximum peak). The query costs 0.03 to 0.12 ms, 122 allocations, 30,578 bytes and 30 buffer copies before the deadline, and 131 allocations, 34,148 bytes and 30 copies after it. Detail open dominates and matches the company bytes loaded by the queue. Detail peak is the process high-water through both probes.

| Growth | Store | Detail open ms | Open allocations / bytes / copies | Peak MiB |
| --- | --- | ---: | ---: | ---: |
| Base | Scan | 1.242 | 1,443 / 1,400,722 / 16 | 28.20 |
| Base | Indexed | 1.475 | 1,477 / 1,493,974 / 16 | 29.16 |
| Closed | Scan | 5.356 | 7,165 / 6,541,542 / 16 | 31.68 |
| Closed | Indexed | 5.570 | 7,200 / 6,623,166 / 16 | 32.46 |
| Services | Scan | 1.577 | 2,328 / 2,035,474 / 16 | 28.81 |
| Services | Indexed | 1.697 | 2,364 / 2,088,978 / 16 | 27.46 |
| File | Scan | 14.140 | 1,906 / 17,854,002 / 16 | 41.86 |
| File | Indexed | 15.128 | 1,940 / 18,075,010 / 16 | 40.11 |
| Open | Scan | 5.439 | 7,164 / 6,254,714 / 16 | 31.91 |
| Open | Indexed | 6.081 | 7,206 / 6,441,266 / 16 | 31.12 |
| Timed64 | Scan | 2.730 | 3,316 / 2,922,313 / 16 | 29.56 |
| Timed64 | Indexed | 2.955 | 3,359 / 2,816,521 / 16 | 28.77 |
| Timed65 | Scan | 2.885 | 3,346 / 2,966,288 / 16 | 28.80 |
| Timed65 | Indexed | 2.874 | 3,391 / 3,093,408 / 16 | 29.25 |

## Clock limits and company growth

At 64 visible open timed tickets (`timed64`) the indexed path still qualifies: it projects 64 clocks and visits 88 work rows (64 timed plus 24 untimed before the first timed position) without scanning the 118 partition keys. At 65 (`timed65`) it falls back to the full borrowed scan: 119 keys, 116 work rows and 65 clocks, with the same allocations as the borrowed row. Pages one and two, tab totals and the tie boundary `t124`/`t125` match the reference at both instants in both cases. Other non-qualifying paths (page size above 25, other tabs, sorts or filters, mixed kinds, service-case links, missing index or audience and PostgreSQL or cross-company reads) still use the full scan or are unsupported.

The [growth queue probe](../../tests/incident_growth/queue.blood) repeats the comparison on the actual #627 fixtures. Selected95 adds 95 monitors, resources and service deliveries with 2,280 readings; History adds 95 internal notes and Attachments 95 files. The indexed copy avoids scanning 408 keys at Selected95, but all four cases have only 25 visible tickets, so both paths examine 25 work rows and no clocks (the #627 fixture has no SLA policy). The indexed path reduces selection allocations from 587 / 185,532 / 250 to 322 / 113,228 / 125 bytes/copies, while company open, bytes loaded, heap and peak memory grow with the stored data. Company bytes are scan / indexed; directory bytes are 2,203 for every case.

| Case | Store | Company bytes | Queue open ms | Open allocations / bytes | Keys / work / clocks | Select allocations / bytes / copies | Detail open ms | Detail open allocations / bytes | Peak MiB |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Baseline | Scan | 37,569 | 0.940 | 963 / 771,157 | 28 / 25 / 0 | 587 / 185,532 / 250 | 0.919 | 997 / 777,405 | 37.20 |
| Baseline | Indexed | 41,745 | 0.811 | 1,038 / 804,289 | 0 / 25 / 0 | 322 / 113,228 / 125 | 0.828 | 1,072 / 810,537 | 37.22 |
| Selected95 | Scan | 522,945 | 7.071 | 11,676 / 7,481,735 | 408 / 25 / 0 | 587 / 185,532 / 250 | 7.106 | 11,710 / 7,487,983 | 41.71 |
| Selected95 | Indexed | 527,125 | 7.188 | 11,751 / 8,073,527 | 0 / 25 / 0 | 322 / 113,228 / 125 | 7.304 | 11,785 / 8,079,775 | 42.46 |
| History | Scan | 148,545 | 2.351 | 2,944 / 2,337,574 | 123 / 25 / 0 | 587 / 185,532 / 250 | 2.493 | 2,978 / 2,343,822 | 39.10 |
| History | Indexed | 152,725 | 2.357 | 3,017 / 2,381,958 | 0 / 25 / 0 | 322 / 113,228 / 125 | 2.473 | 3,051 / 2,388,206 | 38.22 |
| Attachments | Scan | 184,721 | 2.764 | 4,863 / 3,031,139 | 218 / 25 / 0 | 587 / 185,532 / 250 | 2.805 | 4,897 / 3,037,387 | 39.86 |
| Attachments | Indexed | 188,901 | 2.856 | 4,936 / 3,143,107 | 0 / 25 / 0 | 322 / 113,228 / 125 | 2.829 | 4,970 / 3,149,355 | 40.27 |

The workspace HTTP path uses the same #627 fixture and `GrowthMeter` boundaries: two read transactions for the queue and one for the detail snapshot, with the workspace rendering and session included. Values are medians of three samples in one fresh process; heap is cumulative foreground allocation and load bytes are positioned file reads, not unique data. Compared with the [stored #627 runs](incident-growth-results.md) on `5015c60f`, the selected-company +95 axis shows the same shape: queue load grew from 84 to 548 KiB there and from 96 to 576 KiB here (indexed; 600 KiB scanned), with command time 0.31 ms there and 0.34 ms here. Detail load grew from 72 to 536 KiB there and from 84 to 564 KiB here. The queue selection improvement is a small part of total page cost on this 25-ticket fixture; full company load dominates.

| Case | Store | Queue elapsed ms | Queue heap MiB | Queue load KiB | Queue command ms | Detail elapsed ms | Detail heap MiB | Detail load KiB | Detail command ms | Peak MiB |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Baseline | Scan | 2.370 | 1.71 | 108 | 0.236 | 1.508 | 1.02 | 96 | 0.556 | 37.20 |
| Baseline | Indexed | 2.096 | 1.67 | 96 | 0.169 | 1.351 | 1.06 | 84 | 0.463 | 37.22 |
| Selected95 | Scan | 9.195 | 8.11 | 600 | 0.351 | 8.094 | 7.42 | 588 | 0.853 | 41.71 |
| Selected95 | Indexed | 9.747 | 8.60 | 576 | 0.335 | 8.329 | 7.99 | 564 | 0.932 | 42.46 |
| History | Scan | 3.860 | 3.20 | 180 | 0.243 | 2.999 | 2.70 | 168 | 0.648 | 39.10 |
| History | Indexed | 4.128 | 3.18 | 204 | 0.210 | 3.150 | 2.74 | 192 | 0.697 | 38.24 |
| Attachments | Scan | 4.310 | 3.86 | 280 | 0.249 | 3.446 | 3.19 | 268 | 0.647 | 39.86 |
| Attachments | Indexed | 4.195 | 3.90 | 240 | 0.202 | 3.542 | 3.29 | 228 | 0.674 | 40.27 |

**Remaining full reads.** Every qualifying queue page and fresh detail open still reads the encrypted provider directory and the complete active company partition, including attachment bodies and monitor history/readings, and zone discovery still visits all company keys three times. The index bounds only the qualifying selection: at most `D + 25` work rows and `D` clock projections for `D ≤ 64` timed tickets. The detail query projects the selected ticket (one clock for `t124`) from the second snapshot. Non-qualifying filters and stores use the full scan as documented above; no result is truncated to qualify.
