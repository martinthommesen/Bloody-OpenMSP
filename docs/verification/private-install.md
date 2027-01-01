# Single-server rehearsal, 1 January 2027

The [operator guide](../deployment/single-server.md) and [driver](../../evidence/private-install/rehearse.py) exercised the **installed** Linux executables, not the demo, a development wrapper or a simulated listener. One synthetic company, one requester, one administrator, one incident, no workers or remote traffic. The proposed times were met for this tiny local drill. They are not staffing, durability or service commitments.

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

## Stops and retry

All injections were on separate disposable labs. See [corrective actions](../deployment/single-server.md#if-a-check-fails). Do not induce failures on an installation you need.

| Change | Observed result |
| --- | --- |
| Incorrect manifest selection, wrong executable selection or same build twice | Refused before `live` existed. The original selections passed on a new lab. |
| Inherited synthetic setting, mode 0750, linked or nonempty lab parent, 8 MiB volume, occupied port | Refused before initialization. The existing marker survived, the small volume remained empty and the diagnostic did not echo the setting. |
| Unexpected entry next to the closed original, key file moved aside before backup, or extra bytes appended to the backup before rollback | Stopped without creating `restored`. Original bytes matched the pre-fault copy. The extra entry and altered backup were preserved. |
| Omit the database key from `status`; use a different 64-digit checkpoint with `verify-store --expect` | After each timed return, exit 1, no stdout and respectively 400 and 409. All four copies stayed byte-identical; the matching selection verified again. |
| Earlier v25 layout | In a separate run, optimized `21f839d1` created Acme, `INC-1` and revision 2. On a closed copy the selected `262be780` build refused **both** `status` and `verify-store --expect` with 409 `invalid sealed data schema`. Source and copy retained SHA-256 `f546e4923fb9d6f3dcefcdac583e2c1cb3ca39cd63086d9b1df7c7b3f2f15ad7`. The original build and key verified the recorded checkpoint and reread the same revision. No format edit, translation or reset. |

To repeat the last case, build the [historical revision](https://github.com/martinthommesen/Bloody-OpenMSP/commit/21f839d1887d3c1d2049cb6d7461ca1b609e9511) separately with its own lockfile. Use only that build to create and edit the synthetic source through `CreateTenant`, `CreateWorkItem` and `UpdateWorkItem` with `expected_version: 1`. Record the first ID, revision and `verify-store` checkpoint. Close all connections and copy the standalone database into a fresh directory. Run just the two read-only checks above on the copy with the selected newer executable and the original key. Compare the bytes and repeat the checkpoint and incident reads with the historical executable. The historical build predates installed selection and is **not** a supported upgrade input.

## Native evidence

```sh
BLOOD_NO_VERDICT_CACHE=1 blood test tests/state/private_install.blood tests/state/readiness.blood tests/store_audit/recovery.blood --engine native
```

Require exhaustive `Proved` and the exact nonempty bounds. [PrivateInstallModel](../../tests/state/private_install.blood) checks 10 states and 50 transitions: before and after the edit, each with the current or earlier image, absent or wrong key, or another checkpoint. It uses real store commands and snapshot checks on a simulated disk. An earlier copy can be ready and readable but stale. A corrected selection must recover the recorded incident without changing original or tested bytes. [StoreHealth](../../tests/state/readiness.blood) covers 44 states and 572 transitions, including a lost mount path, blocked creation and retry. See [installed verification](https://github.com/martinthommesen/Bloody-OpenMSP/blob/d5a8619c96089906b048b831e0f37b40a8d8c4ef/docs/deployment/verify-release.md#reproduce-the-linux-checks) for the separate release model. These models do not prove Linux permissions, process behavior, cross-build compatibility, racing filesystem changes, real timing or operator judgement.
