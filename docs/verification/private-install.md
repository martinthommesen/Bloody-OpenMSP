# Single-server rehearsal, 1 January 2027

The [operator guide](../deployment/single-server.md) and [driver](../../evidence/private-install/rehearse.py) exercise **installed** Linux executables. The timed upgrade covers one synthetic company, one requester, one administrator and one incident with no workers or remote traffic. The optional phase checks separate application and worker processes after the timed return. The proposed times were met in this small local drill. Staffing, durability and service commitments require separate evidence.

## Measure the optional process exercise

The [process exercise](../deployment/single-server.md#optional-process-exercise)
starts after the four closed copies agree and the refusal checks pass. Its
`process_exercise.seconds` is separate from `seconds.total`. Record the two
build selections and the original and post-edit checkpoints. Keep the raw
report private.

| Clock, in seconds | Start and end |
| --- | --- |
| `application.accepted_to_matching_replay_seconds` | From Ada’s accepted reply through process loss to the identical retry response on the surviving listener. The subsequent read and restore are checked separately. |
| `store_path.outage_exercise_seconds` | From the last ready observation through the unavailable-path checks and first successful readiness probe after return. |
| `store_path.restore_to_ready_seconds` | From the start of the directory restore through that successful probe. |
| `workers.first_progress_to_all_verified_seconds` | From the first worker’s progress report through process loss, independent restarts and reads of all three completed orders. |

Record the observed revisions, worker per order, restart changes and readiness
sequence alongside the times. The application edit adds one retry receipt.
The three local order steps have separate applied receipts in `GetOrderJournal`.
The worker claim has no command retry receipt. A duplicate local step or
changed idle checkpoint fails the exercise. An interrupted or refused run has
no passing report. None of these intervals measures staff time, continuous
traffic interruption, external delivery or recovery of a shared database.

## Three installed runs with process loss

On 1 January 2027, the [reviewed driver](https://github.com/martinthommesen/Bloody-OpenMSP/blob/16513c8d6a445b1340c2a18baf934b88894f434d/evidence/private-install/rehearse.py)
ran three times on fresh synthetic stores. Follow [step 2](../deployment/single-server.md#2-run-the-timed-exercise)
with `--processes` and omit `--attended` to repeat this measurement.
Both optimized Linux x86-64 builds passed `verify-release --expect`. The
builder used Blood 0.0.23 and Clang 19.1.7. See the [candidate installation
record](../deployment/installed-trial.md) for the libraries and release checks.

| Selection | Source | Executable SHA-256 | `SHA256SUMS` SHA-256 |
| --- | --- | --- | --- |
| Original and return | `506cb62f1d0ca6454a436d7684983f2f2dee9d06` | `000a2dcee36e63faab3ea0f065833d466dfd6ab7d6fe46773185794a52afe91a` | `7f8b3efe2399fcd18bcc38193d3da170c12a2e9bbe20e0439053065bb641a597` |
| Candidate | `0a0f04ec17e9c38dc6c845b3b16157765577e5d4` | `3204bd94e20e0c5befde458fc896a8ab14fa993cec0d4b26d0ecf6f6108af95d` | `9439d3574b7fcd36ef2ed8632bdc03dfef8277ed70e0b09e52a06535f4e63c80` |

One unprivileged Debian 13 container used a private local tmpfs, loopback
only and read-only staged releases. The shared build environment allowed
four CPUs and 16 GiB. Other builds ran concurrently. The monotonic times
below exclude host setup, builds, staging and operator effort. The
preparation cost matters. The candidate's optimized build alone took
5,920.58 seconds on this host.

| Interval in seconds | Run 1 | Run 2 | Run 3 |
| --- | ---: | ---: | ---: |
| Install through first restarted read (target 900) | 9.386 | 8.178 | 11.500 |
| Upgrade through matching candidate read (target 1,800) | 7.593 | 8.270 | 5.715 |
| Upgrade read gap | 6.527 | 5.598 | 3.624 |
| Recovery through matching restored read | 6.714 | 6.536 | 2.544 |
| Recovery read gap | 4.539 | 5.918 | 1.608 |
| Last original read through first restored read | 13.241 | 12.134 | 6.168 |
| Timed rehearsal including refusals | 28.148 | 28.054 | 21.714 |
| Accepted edit through matching replay on survivor | 0.138 | 0.084 | 0.039 |
| Store path outage exercise | 0.737 | 1.390 | 0.561 |
| Path return through ready | 0.003 | 0.039 | 0.033 |
| First worker progress through three verified orders | 11.357 | 10.803 | 14.400 |
| Separate process exercise | 38.011 | 45.390 | 43.908 |

In each run, River read the same `INC-1` UUID and revision 2 after
restart, upgrade and recovery. The four closed copies kept the same
bytes and checkpoint. For example, run 1 retained
`b9cd92d3-b44b-8d32-a5b1-136f81cc9fb7` at checkpoint
`551c1007c20023417b50a80253e1ed6f9b32ccec6a36cc55045238870e3c5357`.

* **Application.** The candidate accepted revision 3 on a separate copy.
  After loss of that process, replay on the survivor and a fresh restore
  returned the complete accepted reply. Each trial added one receipt and
  lost zero accepted edits. Run 1's post-edit checkpoint was
  `40d1294c39c96993e331fa14005c2753a77e3c4243df08be3deced98984614c3`.
* **Store.** Removing the idle copy's directory from its configured path
  changed readiness from 200 to 503. Liveness returned 200 during the outage. `status`
  reported `store_missing`. Returning the directory restored readiness
  to 200 with the original bytes and checkpoint.
* **Workers.** `worker-one` completed `ORD-2` before termination. Two new
  workers finished `ORD-3` and `ORD-4`, one each. All three reached
  revision 2 with distinct operations and three applied local receipts.
  Restarting the first worker made zero changes. Assignments may vary.

Separate scripted approval checks held before installation, upgrade and
return. An occupied standby port or a wrong manifest left the lab empty.
Withholding `LICENSE` from a disposable stage while each prompt was open
also stopped that phase before copying. The two later stops preserved
revision 2 and permitted a verified fresh copy with the original build
and key. No human timing was collected.

All copies shared one host. No region, host or durable disk failed. The
store test moved a closed path without concurrent writers. The worker
test stopped between committed local cycles. Keep database failover,
ambiguous external effects and each Kubernetes service profile unqualified.

## Which builds can exchange a closed copy?

The original measured pair predates [indexed traces](../store-formats.md#check-an-existing-installation). **Do not use either historical build to open a current installation.** The [separate logical transfer exercise](store-format.md) is not a compatible replacement or a migration command.

To check the boundary I staged both an earlier layout (main `323dd646` with installed verification and this drill) and the indexed layout (`255f8bcc` with the same verifier). Each build created its own disposable Acme database, original key, backup and isolated test copy. In both directions, the other executable refused `status` and `verify-store --expect` on the isolated copy with 409. No file changed. Original, backup and copy retained SHA-256 `11c65fa58666d0e0a37aa595885b5bc236b83519153f4aac92d0532e79fc2ffc` on the earlier side and `752396d6a43eaa673586829002059ec010d4eb3ec4f99c3b2a0fb064de9bf327` on the indexed side. Each matching executable verified its original checkpoint and served `INC-1` revision 2 to River.

## Compatible indexed pair

I repeated the exercise with two distinct optimized, indexed-layout builds in the same environment. These are **local test merges** of the indicated main revisions with `d5a8619c` from [the installed verifier](https://github.com/martinthommesen/Bloody-OpenMSP/pull/710), not published releases. Each clean checkout produced its own independent staging receipt.

| Main revision | Tree after integration | Executable SHA-256 | `SHA256SUMS` SHA-256 |
| --- | --- | --- | --- |
| `255f8bcc` | `82dc0e47372ea310a2e5572ed5759a990d275831` | `1afa3663fad226467cd21811d58188acc9c13cafe96dc2ff351b4f9d0001ab46` | `973dc3b7c83abdd4183f9feb06703874e7cdf261166800a6e95d1c264b2f22a3` |
| `1ba771e2` | `81d9a0bfb565e1ed8ce2db6676aeff8924ad0118` | `128ba9a37e29a8c158f9e19fa428eb6cc1429efbf2ed3b2063574e37f416b679` | `90e123f462f942c6ad1f4ed2832be2fef3491e328a6cfc61f3bc230a297beb80` |

Before backup, `INC-1` was `93426e20-3dcb-846f-ae81-156a44542591`, revision 2. River read that same incident and title on the candidate and the restored service. Snapshot `4c1bc15f789804e1ed32be4196e23bcb209a5b9dd6c58cfa2c0307680a63ce54` verified; all four closed files were 32,768 bytes with SHA-256 `4978fa2c3c29633027c96a5de41ef408f1f2d4262b8590cb854d4cba4f5334e2`.

With the same timing boundaries and exclusions as below: installation **6.240 s** (target 900), upgrade **6.542 s** (target 1,800), recovery **4.446 s**. The upgrade and recovery read gaps were **0.178 s** and **0.161 s**. Last original read through first restored read: **4.624 s**, including candidate service. Total **17.338 s**, including agent decisions of 5.752, 6.293 and 4.237 s (16.282 s total). No human effort estimate. The separate guide reopen and fault injections on the indexed pair also passed.

## Environment and historical pair

Ubuntu 24.04.5 LTS x86-64, kernel `6.1.158+`, four host CPUs and 16 GiB class memory. The receiving environment was a clean, disconnected Linux sandbox assembled from the host's Ubuntu tools, Python 3.12.3, tzdata and runtime libraries. Limits: two CPUs, 1 GiB memory, 128 processes, 64 MiB scratch. Unprivileged user, read-only root and release mounts, fresh private local data directory, keys on a separate tmpfs. The sandbox used the same kernel, not a separately provisioned machine or an application image. The empty-environment loader resolved OpenSSL 3.5.10 and libpq 18.7 from system library paths. No compiler or source tree needed at runtime.

Blood 0.0.23, `blood build openmsp.main --release`, system Clang and the pinned library link directories, no embedded search path. Each trusted checkout used the [native stager](../deployment/native.md); these records are local selections, not publisher approvals.

| Selection | Original and return | Compatible candidate |
| --- | --- | --- |
| Source | `d5a8619c96089906b048b831e0f37b40a8d8c4ef` | `262be7801f08cfe2e8035fc95cc24c7d53fc3412` |
| Executable SHA-256 | `07aeae1718ea8b09dba3582d384af2168cad74fc4c6a67743112810b45b4b1bd` | `805b37daef479214fa80cfb31f3b953c12bfe729919814efa3990930b0c5697b` |
| `SHA256SUMS` SHA-256 | `ce9416afc269566253ddd126faf1c201557cd488ace832d5ba4107027a21d483` | `c383ca6cd24612cfb2f4acb0bd9acf86023b5532b25de01a4f19faa2345eb815` |

The original reproduces the optimized head of [the installed check](https://github.com/martinthommesen/Bloody-OpenMSP/pull/710). The candidate was GitHub's **test merge**, not a published release. Its tree `059dc52e5d4e6f41170cccf59d7a5c841cc73b80` also matches `git merge-tree --write-tree 83909b7e d5a8619c`. A different source commit changes the staging receipt even if the executable matches. Restage and repeat on any change.

The [archived rehearsal](https://github.com/martinthommesen/Bloody-OpenMSP/issues/553#issuecomment-8259299478) used CLI reopens, explicitly no listener or measured service time. The [earlier replacement exercise](https://github.com/martinthommesen/Bloody-OpenMSP/blob/d5a8619c96089906b048b831e0f37b40a8d8c4ef/docs/deployment/qualification.md#recovery-and-remaining-gates) started from `8c1d93df`. Here **both** staged directories passed `verify-release --expect` with the independent staging digest, exact success line and empty stderr. The check covered the current seven files, including the Blood Web notice, and the disposable runtime probe. Neither result alone establishes store readiness, a matching recovery point or requester access.

## Historical recovery timings

River's submission returned `INC-1` revision 1. After Ada's edit the restart read was `6f3f762d-107e-82c9-acda-52ba86b742e7`, revision **2**, `Lost access at reception`. This was recorded before backup. The upgraded and recovered reads matched that UUID, tenant, display key, revision and title. Each service start checked the process's actual TCP listener, `/readyz` and authenticated RPC. The original, backup, upgraded and restored databases each had 28,672 bytes and SHA-256 `5897d761221a87da5ed263051de1ce6755657f3be3eefa146b5d114895ee5576`. The independently captured pre-copy snapshot was `45db9012801b513ba48006488b9a29e31cd95d5fec326df21e6b5ede359110be`. No later writes were allowed. A separate execution of both guide blocks reopened the restored workspace and read revision 2 as River.

Seconds by monotonic clock, rounded to milliseconds. The first run used three explicit **agent** decisions; the second was unattended on a new store. Neither was witnessed by an independent operator.

| Interval | Agent-operated | Unattended |
| --- | ---: | ---: |
| Install: start of preflight through matching read after original restart (target 900 s) | 5.669 | 0.375 |
| Upgrade: from that read through candidate verification, stop, backup, checked copy and matching service read (target 1,800 s) | 10.982 | 0.254 |
| Upgrade downtime: last original read → first matching candidate read | 0.181 | 0.192 |
| Recovery: first candidate read through reselecting the original, checking and serving a separate restored copy | 4.088 | 0.205 |
| Recovery downtime: last candidate read → first matching recovered read | 0.164 | 0.148 |
| **Last original read → first matching recovered read** (includes time in service on candidate) | **4.268** | **0.396** |
| Total: preflight through final shutdown, negative controls and byte checks | 20.870 | 0.947 |

**Effort:** one invocation, then 5.300 s checking isolation, 10.751 s recording the incident and checking for other processes, 3.872 s comparing copies and the selected return manifest. Total 19.923 s at prompts, included in elapsed times and outside the two downtime windows. This includes agent response latency and one corrected process-list command. Unattended: one invocation, no decisions after launch. No human hands-on duration was measured. Excluded from both clocks: OS and library provisioning, compilation, staging, transfer, independent receipt review, acquisition of private storage, long-term key custody, sandbox launch, and follow-up use. No workload, power failure, post-backup write reconciliation or sustained availability test. Downtime is the read-to-read gap, not a continuous outage probe.

## Check the source selection

Run `python3 -I -B evidence/private-install/test_selection.py` and `python3 -I -B evidence/private-install/test_checkpoint.py` from the checkout root with Python 3.11 or later. The [three selection tests](../../evidence/private-install/test_selection.py) substitute a successful release check to isolate the comparison with `RELEASE.json`. They exercise both Git ID lengths, a shared 40-digit prefix, a different full ID, malformed input and the all-zero placeholder. The [checkpoint tests](../../evidence/private-install/test_checkpoint.py) cover private checkpoint recording, refusal diagnosis, the synthetic incompatible-store fixture and local-filesystem detection. Neither file executes a release.

For an installed check, use the [two-build exercise](../deployment/single-server.md#2-run-the-timed-exercise) with one approved stage from a SHA-256 repository. In a disposable lab try its first 40 digits in place of the complete source ID. Expect exit 1 before initialization, an empty lab and no new key directory. Preserve the original stages and repeat on another empty lab using both full IDs. Require the original incident at revision 2 after restart, upgrade and recovery. The stager's separate manifest digest and executable digest are still required for each build.

## Stops and retry

All failure injections into a needed store were on separate disposable labs. The updated driver also builds a synthetic incompatible store in a separate directory inside its disposable lab after the return checks. See [corrective actions](../deployment/single-server.md#if-a-check-fails). Do not induce failures on an installation you need.

| Change | Observed result |
| --- | --- |
| Incorrect manifest selection, wrong executable selection or same build twice | Refused before `live` existed. The original selections passed on a new lab. |
| Inherited synthetic setting, mode 0750, linked or nonempty lab parent, 8 MiB volume, occupied port | Refused before initialization. The existing marker survived, the small volume remained empty and the diagnostic did not echo the setting. |
| Unexpected entry next to the closed original, key file moved aside before backup, or extra bytes appended to the backup before rollback | Stopped without creating `restored`. Original bytes matched the pre-fault copy. The extra entry and altered backup were preserved. |
| Omit the database key from `status`; use a different 64-digit checkpoint with `verify-store --expect` | After each timed return, exit 1, no stdout and respectively 400 and 409. All four copies stayed byte-identical; the matching selection verified again. |
| Synthetic incompatible store | The updated driver creates a private SQLite fixture with an incompatible provider row and requires 409 refusals from `status`, `verify-store` and `init-store`, with the recovery guidance and unchanged bytes. Python unit tests cover the refusal checks and fixture; the installed Linux run remains to be repeated on a clean host. |
| Earlier v25 layout | In a separate run, optimized `21f839d1` created Acme, `INC-1` and revision 2. On a closed copy the selected `262be780` build refused **both** `status` and `verify-store --expect` with 409 `invalid sealed data schema`. Source and copy retained SHA-256 `f546e4923fb9d6f3dcefcdac583e2c1cb3ca39cd63086d9b1df7c7b3f2f15ad7`. The original build and key verified the recorded checkpoint and reread the same revision. No format edit, translation or reset. |

To repeat the last case, build the [historical revision](https://github.com/martinthommesen/Bloody-OpenMSP/commit/21f839d1887d3c1d2049cb6d7461ca1b609e9511) separately with its own lockfile. Use only that build to create and edit the synthetic source through `CreateTenant`, `CreateWorkItem` and `UpdateWorkItem` with `expected_version: 1`. Record the first ID, revision and `verify-store` checkpoint. Close all connections and copy the standalone database into a fresh directory. Run just the two read-only checks above on the copy with the selected newer executable and the original key. Compare the bytes and repeat the checkpoint and incident reads with the historical executable. The historical build predates installed selection and is **not** a supported upgrade input.

## Remaining host and operator steps

The guide, driver, installed check and finite models are repository-side work. These steps still need a real clean Linux host, an independent operator or human authorization and were not performed by the synthetic runs above:

- Re-run the updated [single-server guide](../deployment/single-server.md) on a clean Linux x86-64 host with two independently staged builds to observe the local-storage, writable `/dev/shm` and incompatible-store checks. No Linux executable ran for those additions in this change.
- Record active operator effort on a separate clock during an attended run. The prompt intervals in the tables above are not staff effort; no human hands-on duration was measured.
- Repeat the [single-server reference](../deployment/single-server-reference.md#reproduction-sheet) with a second independent operator and record operator acceptance. Publication, publisher signatures, release approval and production qualification remain human responsibilities under [CONTRIBUTING](../../CONTRIBUTING.md#review-a-release-candidate).

## Native evidence

```sh
BLOOD_NO_VERDICT_CACHE=1 blood test tests/state/private_install.blood tests/state/readiness.blood tests/store_audit/recovery.blood --engine native
```

Require exhaustive `Proved` and the exact nonempty bounds. [PrivateInstallModel](../../tests/state/private_install.blood) checks 12 states and 72 transitions: before and after the edit, each with the current or earlier image, absent or wrong key, another checkpoint, or an incompatible store. It uses real store commands and snapshot checks on a simulated disk. An earlier copy can be ready and readable but stale. A corrected selection must recover the recorded incident without changing original or tested bytes, and an incompatible store must refuse status, verification, initialization and writes without changing its bytes. [StoreHealth](../../tests/state/readiness.blood) covers 48 states and 672 transitions, including an incompatible provider directory, a lost mount path, blocked creation and retry. See [installed verification](https://github.com/martinthommesen/Bloody-OpenMSP/blob/d5a8619c96089906b048b831e0f37b40a8d8c4ef/docs/deployment/verify-release.md#reproduce-the-linux-checks) for the separate release model. These models do not prove Linux permissions, process behavior, cross-build compatibility, racing filesystem changes, real timing or operator judgement.
