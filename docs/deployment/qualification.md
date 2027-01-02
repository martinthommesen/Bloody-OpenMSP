# Installed release lab, 1 January 2027

**Local evidence, not release approval.** The Linux amd64 [candidate](https://github.com/martinthommesen/Bloody-OpenMSP/commit/21c3c13f5bdbdba427e2b0f305ba3b4bd7aab4f1) passed the checks below. These are observations on that revision, not results for a future merge, compiler upgrade or signed release. All stores and data were disposable.

See the [separate Linux repeat](installed-trial.md) for the later executable, changed dependency versions and current limits.

## What ran

The build host was Ubuntu 24.04.5 LTS x86-64 with x86-64-v3 support. Blood 0.0.23 built `openmsp.main` and `openmsp.postgres.main` with `--release`. The build used the pinned compiler directly, `/usr/bin/clang` and private OpenSSL 3.5.10 and libpq 18.7 link directories. The development wrapper adds a forbidden `RUNPATH`; no stripping or staging exception was used. The staged executable also passed the two checks directly on 24.04 with these private runtime library paths. That was **not** an empty-environment system install.

For the [native exercise](verify-release.md#reproduce-the-linux-checks), the real stager and ELF ran unprivileged in a disconnected Ubuntu 26.04.1 LTS sandbox with system libraries and tzdata, a clean read-only checkout and private local output. This tests the userland, not a second kernel or a bare-metal installation. `RELEASE.json` matched the commit, target and `readelf` list: `libm.so.6`, `libssl.so.3`, `libcrypto.so.3`, `libpq.so.5`, `libc.so.6`. The empty-environment loader resolved the three client/crypto libraries to their system files. Their hashes also matched inside the separately built [application image](oci.md).

| Object | SHA-256 |
| --- | --- |
| Executable (26,044,760 bytes) | `07aeae1718ea8b09dba3582d384af2168cad74fc4c6a67743112810b45b4b1bd` |
| Development executable (comparison only) | `a7b4981c3aeb5e72598459ca1149c4d687f064fdffb12094024ca2b5ab522cb1` |
| Package lock | `7066401bca3babeef471f956a222b2c72b20874aaac3a1ce7e2916a280fa30eb` |
| `RELEASE.json` | `d5a428adfbf41cc1a5f7baca17f0907de0804f69958528013f748ebd0a58c99c` |
| Staging receipt (`SHA256SUMS`) | `e7b7e6c048e22aacd2c44eda249477df67a45beb5d131a62644ff29cebb5a527` |
| System `libssl.so.3` | `63b47f444efa588e291e9b650a5ba2ab02f856356f2d50f13a2e477db9119e09` |
| System `libcrypto.so.3` | `5385f0436ac2e284ba8c5fb1488874057c29c04be72dea32add832694f381e28` |
| System `libpq.so.5` | `f990db40c3e46c885b90998af38ada542a8013586b3c268ef9dfdeb9c2770740` |
| PostgreSQL preflight | `7de3a0d2db5ddd0d32fd823384cb874c6284d5027843db1cfec1f17fa0d2aa82` |
| Docker local ID (image index here) | `7b46feb685618184c30996d65009a7f94df5ab38e984be8844db0d33b7afda2f` |
| Linux amd64 platform manifest | `57274b3e7317b045beb4e3e3167a4a9f922b31d715b08f8d68446875cc2b3cae` |
| Image configuration | `9cbc5ab7e3081e7077cf1173f3e3238f263ca79d197ba0c2bd0d1b10d60e9b24` |

A second clean checkout with a fresh compiler cache produced byte-identical optimized application and preflight binaries. The separately staged development executable passed its own checks, but the optimized image refused that stage's receipt.

The [historical branch](https://github.com/martinthommesen/Bloody-OpenMSP/commit/1bcfe8267e37e5a214cc42b6a8334b25708e8055) and [installed-release snapshot](https://github.com/martinthommesen/Bloody-OpenMSP/blob/00f429d62b1fdeff2c5505416893321729586a62/handoff/patches/installed-release.patch) used a six-payload, 463-byte manifest. The current stage includes the Blood Web notice: seven payloads, 550 manifest bytes. The checker derives the length from the fixed names. The old 18/18 result, archived workflow pins and simulated client results were not used as passes. Current contributor jobs remain in place; the Linux full path also exercises the optimized preflight and stage. The OCI check binds both identities before the separate runtime-only Job.

## Reconstructed matrix

Rows 1 to 21 and 24 use [the installed test](../../tests/installed_linux.sh). For CLI rejections it requires exit 1, no success output, the expected fault status and a byte-identical closed v25 database without sidecars. Stage rejections run before initialization. Rows 22 to 23 used additional isolated mounts, 25 to 26 real Docker, 27 offline rendering. A successful retry always used intact files or a new stage, never a reset.

| # | Input | Observed result and recovery |
| --- | --- | --- |
| 1 | Approved binary, fresh destination | Issued the pinned manifest; seven files verified. |
| 2 | Existing destination | Refused to replace the stage. Use an unused path. |
| 3 | Other binary pin | Refused before creating the destination. Recheck build selection. |
| 4 | `verify-runtime` in the installed directory | Exit 0, exactly `{"ready":true}` and LF, empty stderr. |
| 5 | `verify-release --expect` with staging pin | Exit 0, exact matching release receipt. |
| 6 | Extra runtime argument | 400; pass no arguments. |
| 7 | Missing or extra release arguments | Each returned 400; supply just `--expect` and the independent digest. |
| 8 | `sha256:` prefix or all-zero placeholder | Each returned 400; select the 64 lowercase hex digits from the build record. |
| 9 | Different well-formed digest | 409; compare the original staging receipt. |
| 10 | Missing manifest | 409; obtain a complete stage. |
| 11 | Damaged manifest digit | 409; preserve the copy for comparison. |
| 12 | Manifest one byte too long | 409; do not edit it in place. |
| 13 | Reordered lines with a matching new pin | 409; fixed staging order required. |
| 14 | Missing upstream notice | 409; restage with the required notice. |
| 15 | Changed installation guide | 409; use the guide from this build. |
| 16 | Replaced release metadata | 409; verify the source and dependencies again. |
| 17 | Changed lockfile and reissued local manifest | 409 against the original pin; never trust the replacement's own digest. |
| 18 | Symlink to a matching license or extra lockfile hard link | Each returned 409; use separate regular files. |
| 19 | 1,048,577-byte guide | 409; check the release input size before restaging. |
| 20 | Extra entry | 409; keep all settings outside the release. |
| 21 | Another copy's byte-identical executable | 409; run the executable in this directory. |
| 22 | Empty zoneinfo mount on a disposable copy | Both commands exited 1 with 409, `Restore the Europe/Oslo time zone data and retry.` Restoring the mount recovered both. |
| 23 | Unexpected file inserted after scratch `check.db` appeared | Both commands exited 1 with `Scratch cleanup unconfirmed.` The extra file survived a successful fresh check. Inspect ownership before cleanup. |
| 24 | Wrong store key, then restored backup | `status` returned 409; with the original key, the copy matched the pre-copy snapshot and `ORD-1` revision 2. |
| 25 | Wrong staging pin at image build and at launch | Build failed at `SHA256SUMS` without an image ID. A healthy image failed the runner's release step with no receipt. The matching pin passed. |
| 26 | Offline image, resource readback, default and extra argument | Exact limit readback, readiness and usage fault passed. Masking tzdata separately refused startup validation; a new intact container passed. |
| 27 | Platform digest versus digest plus extra input | [Job renderer](kubernetes.md) produced the single restricted, no-token `verify-runtime` container with pull policy `Never`; extra input exited 2 with no Job. No cluster call. |

For rows 22 to 23 the existing database SHA-256 remained `525513304bd39cd0fd9a35ab31541ce90212ddeae69c2dc6c5c5ff8035e1a271`. The unexpected entry was added only in a private per-test `/tmp`, after observing creation there. Never inject failures into shared scratch space.

## Recovery and remaining gates

- **Installation and replacement.** The native script took 2.51 s including container startup, not compilation or provisioning. A separate run with optimized [prior main](https://github.com/martinthommesen/Bloody-OpenMSP/commit/8c1d93df4c93673f4e7b21474123fcb1be376248) left just an executable in an incomplete destination. Staging refused it, preserved the bytes and the old build reread `INC-1` revision 1 after 0.409 s. A fresh stage read the same ticket; restoring the verified copy with the prior build and key took 0.027 s. Total from the pre-upgrade read through return: 0.910 s. This was a stopped-writer rehearsal, not a power cut or measured service downtime.
- **PostgreSQL.** The optimized [standalone preflight](../verification/postgres-preflight.md) used a private Unix socket, peer login, TCP disabled, source-built 18.7 and the selected 18.7 client on Ubuntu 24.04. It committed, refused while stopped, then committed after restart (two logged commits). A separate run of the peer tests and both preflights recorded four commits, one rollback and no remaining qualification session. It did not move v25 into PostgreSQL.
- **Image.** Docker 29.10.2, Buildx 0.39.1. The eleven package pins matched signed Ubuntu `resolute` and `resolute-updates` indexes. With inputs preloaded and build steps offline, the build took 3.40 s; the four-container check took 1.17 s. The saved image's index, single Linux amd64 manifest, configuration and five referenced layer blobs matched their hashes. UID:GID `10001:10001`, read-only root, no network or capabilities, one CPU, 512 MiB, 128 tasks and 64 MiB scratch. A separate release check observed `memory.peak` of 5,001,216 bytes; no load or enforcement claim.
- **Independent progress.** On a private local bind mount, one worker with `max_per_cycle: 1` processed one of three local orders. Two concurrent, distinct worker containers each processed one more. After all `--once` processes exited, a fresh cycle reported zero changes and all three orders were at revision 2. The same image served private loopback: moving the closed database aside left `/livez` at 200 while `/readyz` went 200, then 503, then 200 after return. A restart and restored copy matched the snapshot. This separate scripted trial took 2.71 s. Keys were generated inside the sandbox, outside the data volume, and mounted read-only after bootstrap. No remote peer or shared network filesystem.
- **Not qualified.** Automated timings exclude dependency acquisition and attended setup; no human hands-on duration was measured. Finishing one-cycle workers is not proof of graceful interruption of an in-flight external effect. Blood [publishes a Linux Arm64 compiler](https://github.com/anomalyco/blood/releases/tag/v0.0.23), but this builder exposed only amd64, and the stager, PostgreSQL check and pinned image inputs are x86-64 only. No Arm64 run, native macOS/Windows installation, Kubernetes execution, high availability, publisher verification, independent delivery or operator sign-off was established. Keep those gates open. For removal, drain and account for work, stop processes, retain the matching store, key, backup and build separately, then retire only verified unused program copies and exact image IDs.
