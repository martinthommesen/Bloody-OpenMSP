# Repeat the Linux installation checks

On 1 January 2027 an unprivileged local trial ran the optimized [0a0f04ec build](https://github.com/martinthommesen/Bloody-OpenMSP/commit/0a0f04ec17e9c38dc6c845b3b16157765577e5d4) with synthetic data. Use this record to compare a repeat. Obtain your own approved build selection, signing material and staging receipt independently. The hashes below identify these observations only.

## Which files ran?

The build and native trial used a disconnected Debian 13 x86-64 container on kernel 6.18.64. The loader reported x86-64-v3 support. The compiler was Blood 0.0.23 with Clang 19.1.7 and the 16 verified dependencies from the package lock. Both application and PostgreSQL probe used `--release`. The native stager used the development profile.

| File | SHA-256 |
| --- | --- |
| Blood compiler | `94a976eface5c6d2aa6e47ecc67791e0efbd041c6cc01b56c430428855e3d654` |
| Package lock | `7066401bca3babeef471f956a222b2c72b20874aaac3a1ce7e2916a280fa30eb` |
| Stager | `be7cee195ea005a5767401e1a15ec14cedfef5ab5155d2c532d3493b97911a60` |
| Installed executable, 30,406,984 bytes | `3204bd94e20e0c5befde458fc896a8ab14fa993cec0d4b26d0ecf6f6108af95d` |
| RELEASE.json | `11bad6ed3b162d7d7483ac1da52af1769be57255520f3433a47a9386b335f97d` |
| SHA256SUMS, 550 bytes | `9439d3574b7fcd36ef2ed8632bdc03dfef8277ed70e0b09e52a06535f4e63c80` |
| Native libssl.so.3 | `3a1d053113aa86882196c6d649222261e2e12cb5bc279a434952124cc4fcff20` |
| Native libcrypto.so.3 | `95b6c56e628dbd98abd9b4a3c1b1e9784352d9209a05d29eb31e11aeb20178ab` |
| Native libpq.so.5 | `12d76c9f131d8857e4c465300a1a1bc08307a9d4b580d2c0c1cbc7cf21e66135` |
| PostgreSQL preflight | `71fb8aa57bf02ac889b0001c2e432beaa3ee7876c31bbf8049f42cdc6c3d705d` |

The [installed Linux test](https://github.com/martinthommesen/Bloody-OpenMSP/blob/0a0f04ec17e9c38dc6c845b3b16157765577e5d4/tests/installed_linux.sh) compared the exact source, target and dynamic library list in the staged metadata with the checkout and ELF. It found libm.so.6, libssl.so.3, libcrypto.so.3, libpq.so.5 and libc.so.6. The empty-environment loader selected the system OpenSSL 3.5.10 and libpq 17.12 files. All seven payloads matched their manifest.

## Which decisions did the checks support?

Follow the [native procedure](verify-release.md#reproduce-the-linux-checks) in a new private lab. The row numbers refer to the [release matrix](qualification.md#reconstructed-matrix). Preserve the original store and stop on any unexpected result.

- **Rows 1 to 21 and 24 passed.** The stager refused an occupied destination and an incorrect executable digest. In the installed directory, `verify-runtime` exited 0 with exactly `{"ready":true}` and a newline. `verify-release --expect` returned the selected digest. Bad command arguments and 13 damaged stages produced the expected refusals with no success output and an unchanged, closed database. A worker progressed one order and made zero changes on its next cycle. A wrong key failed. The restored copy verified against the previous checkpoint and reopened `ORD-1` revision 2.
- **Row 22 passed.** With an empty zoneinfo mount, both checks exited 1 with empty stdout and `409 Restore the Europe/Oslo time zone data and retry.` Restoring the Oslo file in the lab recovered both checks. On an installed system restore the approved time-zone package.
- **Row 23 passed.** In a separate private temporary filesystem a test inserted one unexpected file after each check created its scratch database. Both exited 1 with empty stdout and `409 Scratch cleanup unconfirmed. Check ownership and contents before removing anything.` Each file survived a successful fresh check. Inspect the directory before removal. Never run this interruption on shared scratch space.
- **Store selection.** On separate disposable files, an unreadable provider record and an incompatible directory marker both stopped `status`, `verify-store` and a proposed tenant write with 409. Initialization refused both occupied paths. Omitting the key returned 400. Each file and its directory entries remained identical. On a compatible store, the wrong checkpoint failed and the original checkpoint passed. For a real installation follow [store recovery](../store-formats.md) before proceeding.

For rows 22 and 23 the separately configured store contained `INC-1` revision 1. The closed file retained SHA-256 `824dfb2876e3f1318d844a0c8bb6f3af42c97d79fe5b92cf30a68dace1882220`, with no sidecars. The final `verify-store` returned the pre-test checkpoint. Earlier attempts that missed the scratch insertion window established ordinary success only.

## Check readiness on Ubuntu LTS

The same native stage ran from a read-only local volume under its unprivileged owner in the Ubuntu 26.04.1 LTS userland described below. The loader selected the system libraries. Both checks passed with an empty environment. A separate lab generated a fresh key, initialized a private store and opened a synthetic incident. Its only TCP listener was on `127.0.0.1:3000`.

With all writes stopped and the database closed, the test moved only this lab's private data directory aside. Readiness fell from 200 to 503 and `status` returned `store_missing`. Liveness stayed at 200. Returning the original directory restored readiness to 200. After terminating the idle process, the operator path restored the backup into a fresh directory, verified its checkpoint and restarted the service there. Readiness returned 200. A direct read matched the original ticket UUID and title. Both closed databases retained the original bytes. The two idle servers exited on SIGTERM (143). This leaves draining active requests unverified.

## Separate the database checks

The optimized [PostgreSQL preflight](../verification/postgres-preflight.md) ran against a disposable PostgreSQL 17.12 server with peer login over a private Unix socket and TCP disabled. A read committed. A wrong peer identity and an unavailable server each failed. On a fresh repetition with a restart, the next verified read completed 1.333 s after the restart command. The log contained exactly two commits and the server had no remaining qualification sessions. This checks the optional client path. The application store stayed on its local v25 volume.

## Identify the offline image

The [image procedure](oci.md) used the pinned Linux amd64 Ubuntu base, Docker 29.9.2, Buildx 0.31.0 and the VFS driver. All eleven package hashes matched the signed `resolute` and `resolute-updates` indexes. The network was disabled for build steps. The image contained glibc `2.43-2ubuntu2.7`, OpenSSL `3.5.5-1ubuntu3.7`, libpq `18.7-0ubuntu0.26.04.1` and tzdata `2026f-0ubuntu0.26.04.1`.

| Object | SHA-256 |
| --- | --- |
| Pinned Ubuntu base | `59ece4bf6b7ecc5850550e13c2703fd252715fa4b0108bddb402651f68274c4c` |
| Image configuration and local Docker ID | `fb02424d4fc84f1d4aaf90d9e96ca9babaf6fd1d164b803843bb5917a267c77c` |
| Linux amd64 manifest in the export | `0ba98504a8164b04c9a38cc886a98ce3c3b3c459d5a8a01fa2809485705ed9a6` |
| Image `libssl.so.3` | `63b47f444efa588e291e9b650a5ba2ab02f856356f2d50f13a2e477db9119e09` |
| Image `libcrypto.so.3` | `5385f0436ac2e284ba8c5fb1488874057c29c04be72dea32add832694f381e28` |
| Image `libpq.so.5.18` | `f990db40c3e46c885b90998af38ada542a8013586b3c268ef9dfdeb9c2770740` |

The five uncompressed layer digests matched the configuration. The first two matched the pinned base, which supplied the OpenSSL libraries. The PostgreSQL client and its `libpq.so.5` link matched the verified package. All eight files in `/opt/openmsp` matched the stage, with mode `0555` on the executable and `0444` on the other seven files.

| Matrix row | Result and next action |
| --- | --- |
| 25 | A different manifest pin failed the build at `SHA256SUMS` and produced no image ID. With the selected pin the build succeeded. A separate offline launch refused the wrong pin with 409. The selected pin returned the exact receipt. Preserve a rejected stage and verify the original selection independently. |
| 26 | **Resource check blocked.** The official runner stopped before launch. Docker reported cgroup v2, driver `none` and no CPU quota, period, memory or PID delegation. Repeat on a dedicated engine with those controllers and require the in-container limit readback. |
| 27 | The [Job renderer](kubernetes.md) produced the expected restricted, read-only, tokenless Job for the exported child manifest with pull policy `Never`. Extra input returned exit 2 and no Job. **Preload blocked.** The local Docker ID selects the configuration. The offline bundle checker requires a tested index and gzip layers. It refused the uncompressed export. Keep the Job offline and repeat the complete build and checks with a compatible image store. Never substitute an export hash for the tested ID. |

Separate application probes used the local ID, no pulls or network, a read-only root, UID and GID 10001, no effective capabilities, `NoNewPrivs: 1` and 64 MiB of temporary space. The default process returned the exact readiness line. An extra argument returned 400. Hiding zoneinfo returned 409 and a fresh intact container recovered. The engine's resource flags do not establish enforcement here.

## Replace local order workers

Use a disposable, single-host lab. The separate worker exercise used the same local image ID and four independent `--once` processes, with no network, host mounts or external effects. An initial container held one anonymous local volume open at `/tmp`. The launcher inspected the returned volume name and mounted that volume at `/tmp` with `volume-nocopy` in each fresh worker. The initial container created `/tmp/desk` and `/tmp/desk/database` with mode `0700` as UID 10001.

The stock entry point runs OpenMSP directly. The lab launcher instead started each worker with `--entrypoint /bin/sh` and used `docker exec -i` with the same shell for administration in the initial container. From `/opt/openmsp` the shell used `umask 077`, read one line from the launcher's private input pipe with `IFS= read -r OPENMSP_SECRET`, checked its length and exported `OPENMSP_SECRET` and `OPENMSP_DB=/tmp/desk/database/openmsp.db` to the child. The launcher generated one random 32-byte lab key and supplied the same 64 lowercase hex digits for every process. It kept the key out of the volume, Docker arguments, image configuration and logs.

1. Initialize the empty lab once. Follow the [installed test through creation of the first order](https://github.com/martinthommesen/Bloody-OpenMSP/blob/0a0f04ec17e9c38dc6c845b3b16157765577e5d4/tests/installed_linux.sh#L52-L56). Stop before the worker loop. Submit two additional orders with distinct item codes. Save the three returned IDs and revision 1. Check that all three order journals are empty.
2. Give each [worker](../worker.md#try-a-single-cycle) its own actor and profile. Select `acme`, enable orders, disable timers and actions, set `max_per_cycle` to 1 and `interval_ms` to 60000 and omit all remote peers. Each shell wrote its profile to `/tmp/desk/<actor>.json` and signalled readiness before reading the key. After exporting the settings it ran `exec ./openmsp worker "/tmp/desk/$1.json" --once` with the actor as its first argument. The first worker reported one change. One order reached revision 2.
3. Start two more containers. Wait for both launchers to be ready before supplying their keys. Each reported one change. All three orders were `COMPLETED` at revision 2. For each order `GetOrderJournal` returned exactly one published apply step under the expected worker identity with a matching applied receipt and target. The three operation IDs were distinct.
4. Save the verified checkpoint. A fourth worker reported zero changes. Each order retained the same revision, worker, operation ID and step version. The published step and applied receipt checks passed again and `verify-store --expect` accepted the checkpoint. The launcher closed the initial container last and confirmed that Docker had removed the volume.

The trial took 450.888 s including Docker startup, verification and removal of the anonymous lab volume. This single run on the shared VFS builder gives no throughput estimate. If the receipts disagree, hold the queue for reconciliation. These local cycles establish restart behavior on one filesystem. A worker lost during delivery to a remote system needs the recipient's own evidence.

## Compare with CI

The [historical matrix](qualification.md#what-ran) explains the move from six payloads to seven. This repeat used the seven-payload format. Compare [Linux CI](https://github.com/martinthommesen/Bloody-OpenMSP/actions/runs/53171415649/job/164654322783) on integration commit `1d656fe4fd738d120601d18838ec29f114016aa7` separately. Its installed test and PostgreSQL peer checks passed. It ran 2,937 workspace cases, including 817 required native cases. [Windows](https://github.com/martinthommesen/Bloody-OpenMSP/actions/runs/53171415649/job/164654322918) and [macOS](https://github.com/martinthommesen/Bloody-OpenMSP/actions/runs/53171415649/job/164654322928) each passed 2,920 cases with 805 required native and 17 skipped. Keep each build's own manifest and executable digests.

## Budget and scope

On this shared build host the optimized application took 5,920.58 s to compile and peaked at 4,313,424 KiB RSS. A single timed repeat of `verify-runtime` took 0.19 s at 26,656 KiB peak RSS. The corresponding release check took 0.64 s at 27,344 KiB. These are elapsed process measurements. Keep compilation separate from installation time and measure hands-on effort on the target host.

The two Linux userlands shared a kernel. This trial covers neither a bare-metal installation nor Arm64. The stager, image inputs and PostgreSQL checks here target x86-64. Human timings, publisher verification, independent assurance and operator acceptance remain open. No cluster ran. Keep [on-premises Kubernetes, EKS, AKS and GKE](../verification/kubernetes.md#target-register) unqualified and keep v25 off shared network filesystems.
