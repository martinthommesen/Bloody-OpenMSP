# Reading one approved order as other companies join

At 300 other companies the private PostgreSQL adapter returned **5,272 fewer bytes per order read**. The new lookup returned 599 bytes of source metadata at every company count. Both layouts made 18 queries, returned 18 rows and produced the same authorized order as v25.

This is a measurement of one `GetSiteOrder` call. Each unrelated company holds just one site. The application still uses v25. This check leaves the large stored workloads and concurrent tenant tests in [#654](https://github.com/martinthommesen/Bloody-OpenMSP/issues/654) open.

## What changed

The [first build](https://github.com/martinthommesen/Bloody-OpenMSP/commit/8b601c0477af7026bcbce2076da593216d68e96a) read and decoded a sealed list of every owner. To find the provider and Acme it visited progressively more entries as the directory grew.

The [second build](https://github.com/martinthommesen/Bloody-OpenMSP/commit/c757233cdbbd5ea66c38c8fbc4956b83f0d4a1a2) checks the complete list during transfer and full readback. When opening an order it reads a [535-byte sealed identity and a 64-byte digest](../../adapters/database/postgres/business_source.blood) from the same insert-only row. The identity binds the layout, source format, snapshot, owner count and header digest. The transaction still checks the caller, company settings and checkpoint. Discard a disposable trial and start a new one when changing builds.

## Work per order

Each paired cell reads **full list / fixed identity**. Counts and bytes matched across both server versions, every pair and both phases. Both builds issued one source query and one settings query among the 18. Visits count entries inspected in the source owner list in application memory. PostgreSQL bytes count returned text fields. The v25 sizes are encrypted source values. These counters exclude physical I/O, network framing, transfer, independent inventory checks and connection setup.

| Other companies | Provider visits | Acme visits | Source bytes | All returned bytes | Settings bytes | v25 directory bytes |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 1 / 0 | 2 / 0 | 663 / 599 | 16,263 / 16,199 | 1,168 | 3,111 |
| 16 | 17 / 0 | 18 / 0 | 939 / 599 | 16,539 / 16,199 | 1,168 | 18,119 |
| 64 | 65 / 0 | 66 / 0 | 1,775 / 599 | 17,375 / 16,199 | 1,168 | 63,175 |
| 300 | 301 / 0 | 302 / 0 | 5,871 / 599 | 21,479 / 16,207 | 1,172 | 139,619 |

The v25 Acme partition stayed at 35,513 bytes. At 300 peers, fields outside the source lookup contributed eight extra bytes versus zero peers, including four in settings. Both layouts returned the same number of non-header bytes at each count. The 599-byte bound applies to the source lookup only.

## Latency

Within each group the reader executed two warm-up pairs followed by twelve measured pairs. Six measured pairs started with v25 and six with PostgreSQL. The complete PostgreSQL call took longer in **191 of 192** measured pairs with the full list and **192 of 192** with the fixed identity. At 300 peers PostgreSQL took longer in all 48 measured pairs per layout.

Group medians for complete PostgreSQL calls ranged from 21.401 to 41.488 ms with the list and 21.405 to 36.760 ms with the identity. The corresponding v25 ranges were 0.582 to 1.977 ms and 0.673 to 1.620 ms. The builds ran in separate blocks on a shared host. These measurements do not isolate a speed improvement from scheduling and cache effects.

All times below are milliseconds. Each cell gives **full list / fixed identity**. The complete call includes opening and closing the store for v25 or the connection for PostgreSQL. The command time starts after beginning the read-only transaction and ends before committing. Open, command and total are separate medians. With just twelve samples, nearest-rank p95 and p99 both select the maximum.

| PostgreSQL | Others | Phase | v25 median | PG median | PG open median | PG command median |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| 17.12 | 0 | fresh | 0.763 / 0.685 | 25.253 / 22.833 | 3.687 / 3.479 | 20.880 / 19.049 |
| 17.12 | 0 | reopen | 0.767 / 0.673 | 24.092 / 24.348 | 3.402 / 3.353 | 20.292 / 19.327 |
| 17.12 | 16 | fresh | 0.812 / 0.902 | 21.401 / 28.413 | 3.437 / 3.704 | 17.885 / 24.566 |
| 17.12 | 16 | reopen | 1.209 / 0.736 | 31.784 / 21.405 | 5.168 / 2.807 | 26.959 / 17.726 |
| 17.12 | 64 | fresh | 1.208 / 0.979 | 23.740 / 24.033 | 3.962 / 3.256 | 19.761 / 20.430 |
| 17.12 | 64 | reopen | 0.953 / 1.051 | 21.471 / 23.573 | 2.903 / 3.034 | 18.308 / 20.127 |
| 17.12 | 300 | fresh | 1.977 / 1.602 | 41.488 / 22.829 | 5.877 / 3.203 | 36.407 / 19.351 |
| 17.12 | 300 | reopen | 1.762 / 1.620 | 24.541 / 26.197 | 4.476 / 3.586 | 20.755 / 22.402 |
| 18.7 | 0 | fresh | 0.582 / 0.709 | 30.550 / 26.763 | 3.546 / 3.462 | 26.794 / 22.605 |
| 18.7 | 0 | reopen | 0.715 / 0.713 | 30.330 / 25.686 | 4.325 / 3.128 | 25.983 / 22.413 |
| 18.7 | 16 | fresh | 0.675 / 0.810 | 22.242 / 26.383 | 2.837 / 3.323 | 19.038 / 22.591 |
| 18.7 | 16 | reopen | 0.760 / 0.779 | 23.416 / 22.906 | 2.966 / 2.927 | 20.170 / 19.033 |
| 18.7 | 64 | fresh | 1.144 / 1.392 | 24.052 / 29.867 | 3.093 / 4.023 | 19.848 / 25.691 |
| 18.7 | 64 | reopen | 1.050 / 1.303 | 25.119 / 36.760 | 3.259 / 4.234 | 21.331 / 31.752 |
| 18.7 | 300 | fresh | 1.737 / 1.408 | 33.675 / 23.327 | 3.982 / 3.239 | 28.955 / 19.797 |
| 18.7 | 300 | reopen | 1.357 / 1.614 | 26.301 / 29.125 | 3.339 / 3.758 | 22.471 / 25.021 |

The next table subtracts v25 from PostgreSQL **within each measured pair** before taking the median. Positive values mean PostgreSQL took longer. The last two columns use all twelve samples per store.

| PostgreSQL | Others | Phase | Median difference | v25 first | PG first | v25 p95 and p99 | PG p95 and p99 |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 17.12 | 0 | fresh | 24.637 / 22.297 | 24.407 / 22.732 | 25.237 / 20.489 | 1.113 / 2.445 | 32.822 / 28.116 |
| 17.12 | 0 | reopen | 23.343 / 23.291 | 24.508 / 25.336 | 22.290 / 22.886 | 1.093 / 1.660 | 27.690 / 26.671 |
| 17.12 | 16 | fresh | 20.752 / 27.803 | 21.509 / 28.550 | 20.154 / 25.975 | 1.187 / 1.829 | 29.853 / 56.653 |
| 17.12 | 16 | reopen | 30.987 / 20.862 | 28.999 / 21.823 | 43.923 / 19.140 | 12.466 / 1.636 | 185.425 / 28.778 |
| 17.12 | 64 | fresh | 22.787 / 22.691 | 22.787 / 22.592 | 23.240 / 22.691 | 1.547 / 1.743 | 30.197 / 29.156 |
| 17.12 | 64 | reopen | 20.212 / 22.483 | 20.414 / 22.010 | 20.206 / 22.483 | 1.337 / 1.328 | 31.354 / 28.472 |
| 17.12 | 300 | fresh | 39.511 / 21.204 | 37.158 / 22.029 | 52.413 / 20.104 | 31.817 / 2.027 | 343.013 / 35.473 |
| 17.12 | 300 | reopen | 22.839 / 23.905 | 22.798 / 25.045 | 31.791 / 22.959 | 33.129 / 7.798 | 312.771 / 31.269 |
| 18.7 | 0 | fresh | 29.882 / 26.219 | 25.837 / 28.528 | 33.135 / 24.944 | 0.814 / 16.883 | 78.636 / 253.513 |
| 18.7 | 0 | reopen | 27.587 / 25.084 | 31.272 / 26.132 | 26.693 / 24.731 | 174.641 / 0.922 | 250.865 / 42.195 |
| 18.7 | 16 | fresh | 21.661 / 25.563 | 21.661 / 25.120 | 21.397 / 25.713 | 1.183 / 1.739 | 25.615 / 31.049 |
| 18.7 | 16 | reopen | 22.806 / 22.035 | 23.174 / 22.137 | 21.280 / 22.035 | 1.090 / 1.574 | 31.579 / 42.398 |
| 18.7 | 64 | fresh | 22.785 / 28.606 | 22.473 / 27.699 | 22.785 / 29.863 | 1.455 / 1.734 | 28.111 / 56.320 |
| 18.7 | 64 | reopen | 24.009 / 34.912 | 24.009 / 35.958 | 24.375 / 34.713 | 1.356 / 22.754 | 49.489 / 157.899 |
| 18.7 | 300 | fresh | 31.286 / 21.853 | 28.804 / 21.615 | 31.683 / 22.642 | 4.638 / 3.975 | 64.986 / 31.577 |
| 18.7 | 300 | reopen | 24.830 / 27.660 | 24.157 / 26.363 | 26.289 / 29.376 | 2.342 / 3.776 | 55.921 / 59.357 |

## Reproduce and check the controls

Follow the [private comparison procedure](record-business.md#vary-the-number-of-stored-companies) at each linked revision. Use the `companies-` selectors alone. Both builds used Blood 0.0.23, frozen dependencies, a development build of the runner and optimized native reads with verdict caching disabled. The isolated network-disabled Linux x86-64 container on an AMD EPYC 9V74 host was limited to three CPUs and 10 GiB within a shared four-CPU, 16 GiB environment. PostgreSQL used local Unix sockets. No second database trial ran concurrently. The OS and database caches could stay warm.

The [fixture](../../tests/postgres/company_fixture.blood) finishes Acme's order, attachment and history before adding peers. It gives every peer a site, a journal entry and a keyed reply. Company slugs beginning with a digit place Acme last. There are no extra teams. The caller, query, directory epoch, company settings, catalog, Acme contents and ordered reply matched in every phase. Seals use fresh randomness. The [reader](../../tests/postgres/company_measure.blood) checks both complete replies on every pair and verifies the inventory before and after the reads.

Each of the 16 clusters passed a fresh phase and a second native process after restart. All 448 pairs matched, including 64 warm-up pairs. There were no measured errors or retries. The collector captured stdout and stderr together. Each build recorded exit 0. All 16 selectors supplied both direct optimized test receipts, completion markers and successful cleanup of both private directories. An earlier collector expected ordinary native receipts and rejected the optimized runs. It supplied no observations here.

The outer shell reported status 1 despite both individual successes. The same command environment returned 1 for the standalone shell sequence `set -e` followed by `exit 0` without invoking the test runner. Using a subshell for the exit preserved both 0 and 9 in separate checks. The report uses the individual results and complete receipts.

The full list ran on 18.7 and then 17.12 with ascending company counts. The fixed identity ran on 17.12 and then 18.7 with descending counts. The table shows wall seconds per cluster, **17.12 / 18.7**, including setup, transfer, verification, restart and cleanup. Build time before the first selector is excluded.

| Other companies | Full list | Fixed identity |
| ---: | ---: | ---: |
| 0 | 37 / 33 | 34 / 27 |
| 16 | 39 / 27 | 35 / 33 |
| 64 | 34 / 30 | 35 / 41 |
| 300 | 56 / 54 | 51 / 58 |

The [448 recorded pairs](../../evidence/record-business/order-companies.csv) use `lookup=full` or `lookup=fixed`. Group by lookup, version, extra companies and phase. Use `kind=sample` for the tables. The session number is the run order within a build. `acme` is the control digest and `reply` is the full reply digest. Elapsed times are in nanoseconds. Each row repeats the work checked on that pair.

The trial measures one sequential reader with small peer histories. It leaves mixed writes, shared connections, tenant fairness, sustained load, CPU and memory per operation, disk traffic and the economics of a deployed service unmeasured.
