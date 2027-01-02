# Size and budget one private server

**For a four-vCPU Linux trial, start with a ten-second burst of 30 foreground requests/s and 20 neighboring replies/s.** The reference build met the 200 ms p95 target in all three five-second bursts at 100 combined requests/s. It missed at 125/s. A [second set of runs](#why-start-lower) on an earlier build shows why the trial starts lower. These are short synthetic runs, not sustained capacity.

The [monthly example](#monthly-budget) is **USD 257.40 including two staff hours**, plus **USD 240 once**. No service was purchased. Neither the budget nor the timings are support commitments. [Independent operator records](#reproduction-sheet) are still missing; the timings here are local lab observations, not production-host results or human hands-on effort.

## Tested reference

Recorded on 1 January 2027 from local Linux runs on one isolated host. This is a repeatable reference observation, not a production sizing, release approval or support commitment.

| Reference item | Recorded value |
| --- | --- |
| Tested revisions | Original and return [f98408d5f88e3bffc2572bb508a5bf55a5e15fde](https://github.com/martinthommesen/Bloody-OpenMSP/commit/f98408d5f88e3bffc2572bb508a5bf55a5e15fde); candidate and workload source [c5280924026fe4f3523d3c95dda4761cf63a244a](https://github.com/martinthommesen/Bloody-OpenMSP/commit/c5280924026fe4f3523d3c95dda4761cf63a244a). Both optimized Linux x86-64-v3 builds. Record each full 40- or 64-digit Git commit ID; never shorten it for selection. |
| Host size and environment | Ubuntu 24.04.5 LTS, kernel `6.1.158+`, AMD EPYC under KVM (2 cores × 2 threads), 4 vCPUs, 16,401,964 KiB RAM, no swap, 64 GiB ext4 root disk shared by the lab and `/tmp`. Loopback only. |
| Software prerequisites | Blood 0.0.23 (`304e45c1`), Clang 18.1.3, threaded OpenSSL 3.5.10, libpq 18.7, system linker with pinned library directories and no embedded search path. Python 3.12.3 (3.11+), Bash, coreutils, jq, procfs, system tzdata including Europe/Oslo, local SQLite locking and a separate memory-backed key directory. |
| Service topology | One unprivileged account; one `openmsp serve 3000` listener on `127.0.0.1:3000`; one encrypted local SQLite `openmsp/v25/aes-256-gcm` database in a private lab directory; separate owner-only key directory holding the database, Ada and River keys plus the build checksum; two staged releases kept read-only or under exclusive control. No workers, gateway, forwarding, browser, TLS, WAN, other clients or integrations. One listener, host and disk; keys are lost on reboot unless secured separately. |
| Synthetic workload | Queue workload uses seed 554: Acme (A) and West (B), with one operator, requester and incident per company. Each run uses 100 scheduled rounds at a fixed period; A offers queue, detail and public reply each round, and busy adds two simultaneous B replies per round. Five serial A rounds warm each fresh encrypted v25 store. At most 48 A and 32 B clients, `BLOOD_THREADS=84`, one synchronous HTTP listener, no retries. The separate installed rehearsal uses one company: River submits `INC-1` "Lost access", Ada edits it to "Lost access at reception" revision 2, and no other writes are allowed. |
| Cost basis | USD list prices checked 1 January 2027 for one month, no discounts or tax; staff planning allowance USD 60/hour. No service was purchased. Provider CPU features, network-attached storage and off-host recovery were not tested. |

## What is measured, assumed and still open

| Kind | Items | Status |
| --- | --- | --- |
| Observed on the tested host and revisions | Queue latency, throughput, errors, resource use and sizing limits; installed upgrade and restore elapsed times, downtimes, checkpoint and byte checks; refusal behavior | Short local synthetic runs; not the installed CLI under load, sustained capacity or a recovery guarantee |
| Planning projections | Compute, volume and backup list prices; 2 staff hours/month and 4 setup hours at USD 60/hour; seven rolling daily verified backups of at most 1 GiB each; automated off-host copy and daily check | Rates dated 1 January 2027; no purchase, wages or labor measured; automation and off-host retrieval not exercised |
| Support commitments | Availability, durability, recovery-time and capacity targets | None; the proposed 900 s install and 1,800 s upgrade targets are rehearsal checks only |
| External human evidence | Two independent operators' hands-on minutes, repeated workload, upgrade and restore records, and differences between runs | Missing; see [Reproduction sheet](#reproduction-sheet) |

## Repeat on a clean host

1. Start with a disposable Linux x86-64-v3 host and a private, unprivileged account. On 1 January 2027 the host ran Ubuntu 24.04.5 LTS, kernel `6.1.158+`, AMD EPYC under KVM (2 cores × 2 threads), 16,401,964 KiB RAM, no swap and a 64 GiB ext4 root disk shared by the lab and `/tmp`. Only loopback was available during the drills. Keep the demo, workers, other jobs, gateway, forwarding and integrations off. Never select an existing store.
2. Prepare the [build tools and locked packages](../development.md) at each selected revision. Record each full 40- or 64-digit Git commit ID from its trusted build record; never shorten it. This host used Blood 0.0.23 (`304e45c1`), Clang 18.1.3, threaded OpenSSL 3.5.10 and libpq 18.7. Use the system linker with the pinned library directories and no embedded search path. Here the development wrapper's `RUNPATH` failed staging. Rebuild cleanly; do not strip or repin a refused binary. Check the loader even with an empty environment. This lab exposed the pinned libraries at system paths in a private Linux mount namespace, without changing the host installation.
3. Run the [installed Linux checks](verify-release.md#reproduce-the-linux-checks) in each clean checkout. Keep the source revision, executable SHA-256 and **stager's** SHA-256 of `SHA256SUMS` separately. Perform [receiving checks](native.md#verify-without-blood) before executing a received copy. Require `verify-release --expect` to match the running binary and **all seven** files, including the Blood Web notice. `verify-runtime` alone cannot identify a build. These lab digests are not publisher approval.
4. Follow the [single-server guide](single-server.md) with those two stages, procfs, system tzdata including Oslo, local SQLite locking, a separate memory-backed key directory, Bash, coreutils, jq and Python 3.11+ (here 3.12.3). Reserve `127.0.0.1:3000`, check the volume and allow at least 64 MiB free for this tiny drill in addition to preparation space. Use the candidate checkout's driver. Time preparation and hands-on work separately.
5. Stop the installed service. On that same host, run the [matched queue comparison](../incident-latency.md#reproduce-the-comparison) **on the candidate checkout below**, not the earlier report's commit. Use all three sweeps in order. The optimized native test runs the real Web application and loopback clients in one instrumented process on fresh encrypted v25 SQLite files. It is not a load test of the installed executable or of the recovery copy.

### Build records

Use the [original f98408d5](https://github.com/martinthommesen/Bloody-OpenMSP/commit/f98408d5f88e3bffc2572bb508a5bf55a5e15fde) and [candidate c5280924](https://github.com/martinthommesen/Bloody-OpenMSP/commit/c5280924026fe4f3523d3c95dda4761cf63a244a) in separate clean checkouts.

| SHA-256 | Original and return | Candidate and workload source |
| --- | --- | --- |
| Executable | `373915c214d6924dd06dee465741451e0ff248a8596cb33be19ea332c7510e90` | `c7ebc889bd7451276f24ad1630acd79a8b0a08ec7b3747da75da6b5d1f77b79a` |
| Staging receipt | `e029a7cbf5fc57bd63cdced0d9278d267f7a08ff9dfe50015999b924d943a631` | `3f95134d07f041a6d992aa77cb672eb5b5876e5c0743ea05c2f5955f88c9029c` |

Both stages passed the installed release and runtime checks. The original exposed 494 commands and the candidate 496. Each refused the other's receipt. Each also refused 13 damaged stages without changing its test store. Use your own build records, not the hashes from this lab or the [earlier rehearsal](../verification/private-install.md#compatible-indexed-pair).

A common `v25` label does **not** make the older, pre-index layout interchangeable. In a separate two-way test against pre-index `d5a8619c`, each mismatched build refused both `status` and `verify-store --expect` with 409 on an isolated copy. Original, backup and tested copy remained byte-identical on each side. Each matching build reverified its checkpoint and served its own edited ticket. The two disposable source stores even had the same incident UUID but different snapshots. Always compare the checkpoint too.

Stop on any mismatch. Preserve every copy and sidecar; return only with the matching build, original key and an independently recorded [checkpoint](../store-recovery.md#record-a-checkpoint). Never initialize over a failure.

## What survived the upgrade

River submitted Acme's `INC-1` and Ada edited it to **Lost access at reception**. In the agent run River read UUID `f74208ce-6c2f-8f90-a0dc-0bfa8233f006`, revision **2**, after restart, on the candidate and after return. No subsequent writes were allowed.

With all connections closed, the driver saved snapshot `d0086acdb1559092ef2653dd0fd8524d62d2a80c258337826b0537205b3af1c3` **before** copying. It verified the backup, ran the candidate on a copy, then reverified the backup and restored to a fresh path using the original build and key. All four files: 32,768 bytes each, SHA-256 `fd556f82d029083d523679e863c320524e9985bfea609cf9ba98701f7ddcbab1`. Missing key and wrong checkpoint stopped with 400 and 409; the bytes stayed unchanged. No accepted edit was lost in this drill.

| Monotonic seconds | Agent at three prompts | Unattended, fresh store |
| --- | ---: | ---: |
| Installation through restart read | 4.008 | 0.460 |
| Upgrade, including backup while stopped and read on candidate | 5.146 | 0.383 |
| Upgrade downtime | 0.219 | 0.293 |
| Recovery from first candidate read to verified return | 5.355 | 0.286 |
| Recovery downtime | 0.177 | 0.212 |
| Last original read to first recovered read | 5.575 | 0.579 |
| Total through shutdown and refusal checks | 14.641 | 1.281 |

Downtime means the gap between matching authenticated reads across a stop and restart, not a continuous outage probe. The original-to-return interval includes **service on the candidate**. Both runs met the proposed 900 s installation and 1,800 s upgrade targets. Neither establishes a recovery guarantee or the time to replace a lost host.

The agent spent 13.584 s at three decision prompts, including waiting, outside both downtime windows. The unattended invocation had no such pauses. That accounts for nearly all the elapsed difference. **Neither measured human effort.** Excluded: provisioning, build, transfer, initial receipt review, long-term key custody and follow-up.

### Other installed rehearsals

These local records used different revisions, builds and environments. They are additional evidence for the same recovery steps, not measurements of the reference build or human effort.

| Record | Builds and host | Observed | Limits |
| --- | --- | --- | --- |
| [Compatible indexed pair](../verification/private-install.md#compatible-indexed-pair) | Local test merges of `255f8bcc` and `1ba771e2` on Ubuntu 24.04.5, four host CPUs and 16 GiB class memory; sandbox limited to 2 CPUs and 1 GiB | Install 6.240 s, upgrade 6.542 s, recovery 4.446 s; upgrade and recovery read gaps 0.178 and 0.161 s; total 17.338 s including 16.282 s at agent decisions | Local test merges, not published releases; no human effort estimate |
| [Historical recovery timings](../verification/private-install.md#historical-recovery-timings) | `d5a8619c` and test-merge candidate `262be780` on Ubuntu 24.04.5, four host CPUs and 16 GiB class memory; sandbox limited to 2 CPUs and 1 GiB | Agent-operated / unattended: install 5.669 / 0.375 s; upgrade 10.982 / 0.254 s; upgrade downtime 0.181 / 0.192 s; recovery 4.088 / 0.205 s; recovery downtime 0.164 / 0.148 s; last original to restored 4.268 / 0.396 s; total 20.870 / 0.947 s; 19.923 s at agent prompts | Neither run witnessed by an independent operator; no human hands-on duration, workload, power failure or sustained availability test |
| [Three installed runs with process loss](../verification/private-install.md#three-installed-runs-with-process-loss) | `506cb62f` and `0a0f04ec` on Debian 13 in a shared 4 CPU/16 GiB build host | Install 9.386 / 8.178 / 11.500 s; upgrade 7.593 / 8.270 / 5.715 s; upgrade read gap 6.527 / 5.598 / 3.624 s; recovery 6.714 / 6.536 / 2.544 s; recovery read gap 4.539 / 5.918 / 1.608 s; last original to restored read 13.241 / 12.134 / 6.168 s; timed rehearsal 28.148 / 28.054 / 21.714 s; separate process exercise 38.011 / 45.390 / 43.908 s | Other builds and environment with concurrent builds; no human timing; no host or disk failure |
| [Two local returns after interruption](../verification/interrupted-upgrade.md#two-local-returns) | Same pair on disconnected Debian 13 x86-64 | Short-copy read gap 5.277 / 4.612 s; accepted edit to read 5.505 / 3.919 s; whole driver 22.34 / 26.84 s | Controlled partial copy and accepted edit; not a power cut or concurrent writers |
| [Installed trial build cost](installed-trial.md#budget-and-scope) | `0a0f04ec` on a shared Debian 13 build host | Optimized compile 5,920.58 s (about 1.64 h) at 4,313,424 KiB peak RSS; `verify-runtime` 0.19 s at 26,656 KiB; release check 0.64 s at 27,344 KiB | Elapsed process measurements, not staff time; add build-host charges separately |

## Queue results on c5280924

Seed 554: one incident, requester and operator per company. Each quiet/busy pair used the same 100 rounds for A (queue, detail, public reply); busy added two simultaneous B replies each round. Five serial A rounds warmed each fresh store. At most 48 A and 32 B clients, `BLOOD_THREADS=84`, one synchronous listener, no retries. Operations run on a schedule, not in response to earlier completions.

The table shows the highest p95 across **all** operations in each run, in sweep order, not a pooled percentile. Busy throughput includes both companies and the final drain. The last column counts unfinished requests at the scheduled cutoff, not final failures.

| Period (ms) | Offered/s A + B | Quiet p95 (ms) | Busy p95 (ms) | Busy completed/s | Busy pending |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 100 | 30 + 20 | 15 / 13 / 15 | 49 / 58 / 53 | 50 / 50 / 50 | 0 / 1 / 0 |
| 60 | 50 + 33⅓ | 15 / 13 / 15 | 52 / 52 / 57 | 83 / 83 / 83 | 1 / 0 / 5 |
| 50 | 60 + 40 | 16 / 15 / 12 | 82 / 64 / 57 | 98 / 100 / 99 | 7 / 3 / 7 |
| 40 | 75 + 50 | 15 / 16 / 14 | 174 / 109 / 218 | 120 / 122 / 119 | 22 / 13 / 26 |
| 35 | 85.7 + 57.1 | 15 / 16 / 14 | 201 / 216 / 214 | 132 / 134 / 133 | 28 / 29 / 29 |
| 30 | 100 + 66.7 | 11 / 15 / 13 | 457 / 374 / 368 | 143 / 147 / 147 | 61 / 56 / 51 |
| 10 | 300 + 200 | 20 / 19 / 85 | 1,936 / 1,764 / 1,718 | 159 / 172 / 178 | 289 / 270 / 271 |

Filter the [per-operation measurements](../../evidence/single-server/queue.tsv) by revision, sweep, period and mode. Process and run fields repeat on each operation row; do not sum them. A blank percentile means too few completions for that rank. Compare each end-to-end p95 **from scheduled time** to 200 ms. Use rank `ceil(0.95 × offered)` among completions. Count responses over two seconds as timeouts even if committed later. Throughput is completions divided by the longer of the scheduled window and time to drain. The [accounting checks](../incident-latency.md#what-counts) counted **3 / 1 / 3** store windows for queue / detail / reply with the [ticket snapshot](../adr/0009-ticket-read-snapshot.md).

**At 50 ms per round**, all 1,500 busy offers finished within 200 ms. In sweep one A's queue / detail / reply p95 rose from 4.63 / 4.45 / 15.59 ms alone to 66.72 / 68.15 / 72.05 ms with B. B's reply p95 was 81.78 ms. Of A's 300 calls, 216 overlapped B. Listener CPU rose from 27.0% to 57.7% of one logical CPU. Process high-water RSS including clients was 36.8 then 39.8 MiB. From 40 KiB, the main files reached 328 and 900 KiB respectively. These lengths are not disk writes.

**At 40 ms**, 1,455 of 1,500 busy offers finished within 200 ms, but in sweep three A's queue p95 reached 206.43 ms. Dispatch took 0.15 ms at p95, the client call to handler entry 204.43 ms and store commands 2.26 ms. These percentiles are not additive. Work backed up before the single listener's handler. The [earlier latency study](../incident-latency.md#where-the-target-broke) also first missed at this rate.

At 167 offers/s, non-overlapping handlers occupied 88 to 89% of the busy intervals and 51 to 61 calls were still pending at cutoff. At 500/s all 80 clients were in flight together and queue dispatch p95 alone exceeded a second in all three busy runs. That also measures client overload.

**Across 42 runs:** 16,800 offered, 16,788 completed within two seconds, 12 timed out, zero failed or unresolved after drain. All 12 timeouts were at 500/s. The native test reconciled all 8,400 measured replies to distinct saved IDs within each run and the right requester's history, including **8 timed-out writes**. These counts exclude 210 warm-up writes. Do not resubmit after a timeout without checking the original receipt.

### Why start lower?

This host also ran the workload [before ticket snapshots, at b6c04e8d](https://github.com/martinthommesen/Bloody-OpenMSP/commit/b6c04e8d1dead161d92517438eb70b567b915d5d), with 3 / 7 / 3 store windows. To repeat, run one 50 ms pair separately (marked `spot`), then repeat step 5 with a fresh output directory. In the spot check all 800 calls completed, including 400 reconciled writes, but 38 busy responses took over 200 ms. A's queue p95 rose from 4.61 to 215.36 ms, B's reply reached 236.31 ms and nine calls were pending at cutoff.

In the three subsequent sweeps, busy p95 at 100/s passed (92 / 62 / 52 ms) but at 125/s varied from 74 to 678 ms. Of 16,800 offers, 16,725 completed within two seconds and 75 timed out. None failed or remained unresolved. All 8,400 measured writes reconciled, including 47 late writes. Keep the spot check separate: discarding it would hide a target miss. The run-to-run variation means these measurements do not isolate the effect of the snapshot change.

Across both revisions and all 86 runs, 34,400 offers produced 34,313 completions within two seconds and 87 timeouts, with zero failed or unresolved after drain; all 17,200 measured writes reconciled, including 55 late. These totals exclude 430 warm-up writes.

The highest rate that passed every time across both revisions was **50 A + 33⅓ B/s for six seconds**. Start at 30 + 20 for the longer ten-second window and repeat before increasing the load. A different host, storage device, build or mix needs new measurements.

### Check a pair

Keep `results` from step 5. Require one executed pass, 300 distinct quiet samples and 500 distinct busy samples per log (300 foreground plus 200 neighboring), with matching foreground plans as in the [trial](../../tests/incident_latency/trial.blood). A combined count alone can hide a duplicate row and a missing row. For example, to inspect the first 50 ms pair in Bash:

```bash
set -euo pipefail
log="${results:?use the comparison directory}/1-50.log"
grep -q 'executed=1 passed=1 failed=0 skipped=0 refused=0' "$log"
test "$(grep -c '^INCIDENT_SAMPLE=' "$log")" -eq 800
grep '^INCIDENT_SAMPLE=' "$log" | cut -d= -f2- | jq -es '
  (map(select(.kind != "Neighbor")) | map("\(.kind)/\(.index)")) as $a |
  (map(select(.kind == "Neighbor")) | map("\(.kind)/\(.index)")) as $b |
  if ($a | length) == 600 and ($a | unique | length) == 300 and
     (([$a | group_by(.)[] | length] | unique) == [2]) and
     ($b | length) == 200 and ($b | unique | length) == 200 and
     (((($a | unique) + ($b | unique)) | unique | length) == 500)
  then {quiet_distinct: ($a | unique | length),
        busy_distinct: ((($a | unique) + ($b | unique)) | unique | length),
        neighbor_distinct: ($b | unique | length)}
  else error("incomplete or duplicate samples") end'
grep '^INCIDENT_RUN=' "$log" | cut -d= -f2- | jq -es '
  if length == 2 and [.[].neighboring] == [false,true] and
     [.[] | [.operations[].totals.offered] | add] == [300,500] and
     .[0].foreground_plan == .[1].foreground_plan and
     all(.[]; .verified and .period_ns == 50000000) and .[1].overlap > 0
  then .[] | {neighboring, pending_at_end, operations:
    [.operations[] | {kind, totals, p95_ns: .scheduled_ns.p95, rate_milli_per_s}]}
  else error("incomplete or unmatched pair") end'
```

## Monthly budget

USD assumptions checked 1 January 2027, one full month, no discounts or tax. DigitalOcean list prices are a **cost comparison only**. That provider, its CPU features, network-attached storage and off-host recovery were not tested. The measured disk was local to the VM.

| Recurring item | Basis | USD/month |
| --- | --- | ---: |
| Compute and boot disk | One [General Purpose Droplet](https://www.digitalocean.com/pricing/droplets), 4 vCPU, 16 GiB RAM, 50 GiB SSD included | 126.00 |
| Separate data volume | 64 GiB [Standard volume](https://docs.digitalocean.com/products/volumes/details/pricing/) × 0.10/GiB-month | 6.40 |
| Off-host backups | One [Spaces Standard subscription](https://docs.digitalocean.com/products/spaces/details/pricing/), within 250 GiB stored and 1,024 GiB outbound | 5.00 |
| **Infrastructure** | 126 + 6.40 + 5 | **137.40** |
| Staff | 30 daily checks × 2 min + 30 min patch review + 30 min restore drill = 2 hours × 60/hour | 120.00 |
| **Recurring** | Infrastructure + staff | **257.40** |

**One-time setup:** assume 2 hours preparing the host, access and key custody plus 2 hours verifying builds and rehearsing return: 4 × USD 60 = **USD 240**. **Recurring total:** infrastructure 137.40 + (2 staff hours × USD 60) = **USD 257.40**. **First full month:** 240 + 257.40 = **USD 497.40**. These are planning allowances, not wages observed in either run. Substitute your dated rates and measured active minutes divided by 60. The optimized build took 5,920.58 s (about 1.64 h) elapsed and peaked at 4,313,424 KiB RSS on the shared build host; that is process time, not staff effort ([installed trial](installed-trial.md#budget-and-scope)). Add separate charges for any build host, key service, overages, on-call work, incidents or support.

The budget assumes seven rolling daily verified full backups, at most 1 GiB each plus retained release files within the subscription. It assumes automated copying and daily checks; neither automation nor off-host retrieval was exercised. Even with every daily copy successful, almost 24 hours of later work could be missing. A failed copy can widen that gap. [Reconcile later activity](../store-recovery.md#preserve-work-since-the-backup) before resuming writes.

## Unsupported configurations and single points of failure

| Area | Limit or single point of failure | What to preserve or check |
| --- | --- | --- |
| Service and host | One `serve` listener, one host and one local disk. A stopped process, lost host or lost disk removes the service and the local copy; there is no failover or high availability. Four local copies (original, backup, upgraded and restored) are **not** protection from host loss. | Stop traffic before maintenance. Follow the [listener shutdown steps](../runtime.md#stop-a-private-linux-listener) before copying. Keep the matching build, original key, verified backup and checkpoint separately off-host. |
| Keys and records | The memory-backed key directory is lost on reboot unless secured separately. Loss of the only database key makes every backup unreadable. | Protect the database, Ada and River keys in approved private storage separate from copies. Keep release records and checkpoints independently off-host. Never put keys in logs, screenshots or arguments. |
| Backups | Seven rolling daily verified full backups of at most 1 GiB each are an assumption. Automated copy, daily verification and off-host retrieval were not exercised. Even with every copy successful, almost 24 hours of later work could be missing; a failed copy widens the gap. | [Record a checkpoint](../store-recovery.md#record-a-checkpoint) and [reconcile later activity](../store-recovery.md#preserve-work-since-the-backup) before resuming writes. |
| Store format and compatibility | Only the indexed v25 layout was tested. There is no migration from v24 or earlier v25 layouts, and a shared `v25` label is not compatibility. A mismatched build refused `status` and `verify-store --expect` with 409 and left bytes unchanged. | Stop on any mismatch and preserve every copy and sidecar. Return only with the matching build, original key and independently recorded checkpoint. Never initialize over a failure. See [store formats](../store-formats.md#when-the-format-check-fails). |
| Workload and scale | Short warm synthetic loopback runs only; not an installed-CLI load test, sustained capacity, larger histories, background traffic, workers, gateway, browser, TLS, WAN, remote access or integrations. [Stored workload checks](../verification/stored-load.md) are not a large-store result, and the [9M/50M stored workload](https://github.com/martinthommesen/Bloody-OpenMSP/issues/654) remains unqualified. | Measure the intended host, storage, build and mix before increasing load. Keep unsupported profiles unqualified. |
| Platform and provider | Linux x86-64-v3 was tested; Arm64, macOS/Windows native installation, bare metal, Kubernetes, OCI production and PostgreSQL profiles are not qualified here. DigitalOcean list prices are a cost comparison only; provider CPU features, network-attached storage and off-host recovery were not tested. | Use the [installed Linux checks](verify-release.md#reproduce-the-linux-checks) and stage your own build. Keep the [qualification limits](qualification.md) in scope. |
| External evidence | No independent operator reproduction, human hands-on timings, operator acceptance or independent review was recorded. | Use the [Reproduction sheet](#reproduction-sheet); attach redacted records and report differences, unsupported configurations and single points of failure. |

## Reproduction sheet

Two people should independently repeat steps 1 to 5 on clean hosts, with new synthetic stores and keys. Use `--attended`. Record observations before comparing notes. Start an active-work clock for preparation, checks, decisions, typing, troubleshooting and follow-up; pause it for unattended waits. Keep the driver's elapsed times unchanged. Do not copy the agent run into either column.

For each operator, calculate `one-time setup = setup hours × hourly rate`, `recurring = compute + storage + backups + (monthly staff hours × hourly rate)` and `first full month = one-time setup + recurring`.

| Record per person | Operator 1 | Independent operator 2 |
| --- | --- | --- |
| Date, operator, host size (vCPU, RAM, disk), OS, kernel, CPU and runtime libraries | Pending | Pending |
| Original/return and candidate full commits, executable and stager `SHA256SUMS` SHA-256, compiler and installed checks | Pending | Pending |
| Synthetic workload: seed/fixture, periods, A+B offered/s, clients, threads, warm-up and fresh stores | Pending | Pending |
| Quiet and busy p95 by operation (and highest p95), completed/s, pending, timeouts, failures, unresolved and resource use (CPU, RSS, store growth) | Pending | Pending |
| Offers, completions, timeouts, failures, unresolved, late saved IDs and requester checks | Pending | Pending |
| Data recovery point: incident UUID, revision, pre-copy checkpoint; verified return, later writes or loss | Pending | Pending |
| Install, upgrade, restore and total seconds; upgrade and recovery downtimes; last original to first restored; target result against 900 s and 1,800 s | Pending | Pending |
| Active hands-on minutes: setup, workload, upgrade, restore, follow-up and total | Pending | Pending |
| Currency, dated rates, compute/storage/backups monthly and hourly rate | Pending | Pending |
| One-time setup cost = setup hours × hourly rate | Pending | Pending |
| Recurring cost = compute + storage + backups + (monthly staff hours × hourly rate) | Pending | Pending |
| First full month = one-time setup + recurring cost | Pending | Pending |
| Differences from the other operator (host, build, workload, p95, downtime, restore time, hands-on minutes, cost) and explanation or "unexplained" | Pending | Pending |
| Refusals, omitted steps, target misses, unsupported configurations, single points of failure and evidence location | Pending | Pending |

**Comparison pending.** Both columns are blank. No independent operator or human hands-on timing has been recorded; the agent and unattended runs above are not labor and must not be copied into either column. The timings above are local lab observations on the recorded host; independent operator reproductions, human hands-on timings and production-host results remain external.

When both records exist, compare like periods, revisions and storage first. Check client delays, handler and sync time before attributing a p95 change to hardware. Separate decision time from downtime and report hands-on minutes separately. Record differences or mark them unexplained; repeat changing one factor at a time. Report unsupported configurations and single points of failure observed by each operator. Attach redacted results, never keys.
