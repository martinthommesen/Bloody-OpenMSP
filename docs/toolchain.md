# Select one Blood toolchain

Use Blood **0.0.23** for both the [application](../package.blood) and [agent tools](../.agents/skills/package.blood). The compiler and the optional `blood-dev` utility have separate version numbers. Both executables must come from the same release directory.

For Apple Silicon or x64 Windows, follow [native contributor setup](development.md). The remaining steps use the Linux x86-64 archive and GNU tools.

## Install in a private directory

Use a fresh Bash shell as the unprivileged build account on Linux. The [pinned compiler archive](https://github.com/anomalyco/blood/blob/v0.0.23/tools/build-linux-compiler-release.sh#L118-L138) requires an x86-64-v3 CPU and glibc 2.27 or newer. The `uname -sm` check below identifies the architecture but cannot confirm the CPU features.

Install Git, the [native prerequisites](transport.md#dependencies), curl 8.4 or newer, GNU coreutils, findutils, gzip and tar. The installation uses `sha256sum` from GNU coreutils. Keep `shasum` on `PATH` too. The [native archive test](../tests/state/native_archives.blood) runs the macOS checksum step on Linux.

Linux builds link the PostgreSQL client library. Install the development files for libpq 17 or 18 (`libpq-dev` on Debian) and put the matching [pg_config](https://www.postgresql.org/docs/18/app-pgconfig.html) on `PATH`. For a private installation, select the library directory for the linker and use a runtime that the system loader can find in a clean process. Use only a directory controlled by your build account or a trusted administrator.

```bash
pg_config --version &&
  pq_lib=$(pg_config --libdir) &&
  test -n "$pq_lib" && test -f "$pq_lib/libpq.so" &&
  export LIBRARY_PATH="$pq_lib${LIBRARY_PATH:+:$LIBRARY_PATH}"
```

Stop if a check fails or `pg_config` reports a different major version from the selected development files. Repeat these checks in each new build shell. A system can have several client libraries with the same name. `pg_config --version` alone cannot identify the one the loader selects. Run `blood test adapters/database/postgres/client/startup_tests.blood --engine native` to check the loaded version. For a private test installation, set both `LIBRARY_PATH` and `LD_LIBRARY_PATH` to the trusted directory containing the matching development and runtime libraries.

After building, check startup from the checkout root with `env -i ./openmsp methods --json >/dev/null`. The [store exercise](../.agents/skills/guide-setup/try_store.blood) and [native staging](deployment/native.md) run children with an explicit environment. Setting `LD_LIBRARY_PATH` in the parent alone leaves those children without the override. If the loader reports a missing `libpq.so.5`, install the matching runtime in its search path and repeat the check.

The demo and ordinary test suite need no PostgreSQL server. Use a matching server for the [optional Linux preflight](verification/postgres-preflight.md).

## CI PostgreSQL source build

The separate Linux `postgres-source` job runs on the same standard public `ubuntu-26.04` runner as the 45-minute `verify` job, with a 30-minute (1,800s) job ceiling. It preserves the existing `verify` job, all #524 pinned PGDG client and disposable host-server peer checks, and the other existing gates unchanged. The job uses the existing `pull_request`/`push` triggers and read-only `contents` permission; it adds no event, secret or write permission. The shared pinned Blood installation is selected through the YAML anchor on the existing named `Install pinned Blood` step instead of repeating its shell code. The job uses no PGDG package download or install and does not duplicate the #524 libpq step: the source-built PostgreSQL 18.7 prefix supplies `pg_config`, the server, client tools and `libpq` for this job. After checkout and pinned Blood setup, it creates a private `0700` `BLOOD_PKG_CACHE` under `$RUNNER_TEMP` outside the checkout, exports it to later steps, fetches only the locked Blood packages with a bounded command and verifies `package.lock` is unchanged; the compiler, clean validator and peer-test environments receive that same explicit cache.

### Prerequisites, download and build

- Before any source download, the qualification step checks fail-fast, without root, package installation or fallback, that `bzip2` and a C compiler with zlib development headers and library are present (a bounded `cc -x c - -lz` compile/link probe); missing prerequisites stop before the download.
- It downloads the official PostgreSQL 18.7 source archive with SHA-256 `441dfae4280cae3e0425e5f876f80559fb0731c140f1aae22b3e5a54d0411bfd` over HTTPS using the bounded curl limits and no fallback URL, verifies the digest and builds a private prefix under `$RUNNER_TEMP` in a subshell with `--without-readline --without-icu --with-ssl=openssl`. Zlib remains enabled by default for later recovery work.
- The top-level `make` uses bounded jobs (`nproc`, capped at 4); the pinned `src/Makefile` `.NOTPARALLEL` rule remains authoritative and makes the `src` build serial, with no override, so the make cap is provisional at 420s pending measured Linux timings. The step records phase times and prints bounded failure diagnostics without secrets.

### Timezone tree guard and alias detachment

Before any recursive chmod, the step verifies the source `src/timezone/data/tzdata.zi` SHA-256 `76f36b09780cd03f8d0576d0208813395e01bbc9bd861e9bdeadb4db35721fda` and derives the expected zic hard-link groups from its `L` lines:

- Every hard-linked path must be an owned regular file under `$prefix/share/postgresql/timezone` with pre-chmod mode `0600` (zic's mode under `umask 077`; special files, executable hard-linked data, non-owned entries and wrong modes fail).
- All names for each inode must be present under `$root` with the full `st_nlink` count, and the sorted group topology must match the source-derived topology. Hard links outside that path, including build and source trees, or with unaccounted aliases fail visibly.
- Validated timezone aliases are detached before the recursive chmod through a private `0700` directory with one `mktemp` per alias, `cp --preserve=mode`, a byte `cmp` check and a no-follow `mv -fT` rename rather than same-inode `cp`.
- On success it reports the source and actual topology digests, expected/actual group and path counts, and each membership group; prints actual before/after `Asia/Chungking` type, owner, mode and nlink evidence (regular, owned, mode `0600` and nlink 5 before detach, then regular, owned, mode `0600` and nlink 1 after); and pins the topology digest `4941c42e3a570f36d3124ba21e15c2caa24ff4d04eaf2878cb293ab6a7de0881` over 111 groups and 364 paths and the exact five-name group `Asia/Chongqing Asia/Chungking Asia/Harbin Asia/Shanghai PRC`. Topology validation/detach is self-timed (`PostgreSQL timezone topology: <n>s`) inside the existing step and 1,800s job ceiling without adding a timeout or changing phase budgets.
- The final single-link gate remains for every regular file in the entire root; the step checks private root identity, ownership, modes and contained symlinks and fails visibly if tree or symlink discovery fails.

### Validation, peer checks and cleanup

- After the tree guard, the step runs the expected-version CLI contract `postgres_toolchain.blood -- "$prefix" "$account" 18.7` under a clean environment that also receives `BLOOD_PKG_CACHE` before invoking any direct prefix binary. Only after the validator succeeds does it revalidate `$prefix/bin/pg_config` through the canonical regular owned-private helper, run its `--version` and `--libdir` calls under bounded clean-environment capture with exact exit status, exact stdout and empty stderr, require the exact `PostgreSQL 18.7` version and a single-line contained `libdir`, and verify `libpq.so` and `libpq.so.5` are the same source file. The integrated validator implementation and model files are checked at the path check; this job executes the validator CLI and the repository Blood suite covers the model.
- The preflight build links against the validated source `libdir`, and `ldd` must resolve `libpq.so.5` from that directory. Against the running private source server, the job first runs the real #524 transaction peer suite (`peer_tests.blood` and `peer_selection.blood`) with an explicit clean loader environment containing only the private Blood `PATH`, `HOME`, `TMPDIR`, `LC_ALL`, `TZ`, `BLOOD_TOOLCHAIN_AUTO`, `BLOOD_NO_VERDICT_CACHE`, `BLOOD_PKG_CACHE`, source `LIBRARY_PATH`/`LD_LIBRARY_PATH`, peer socket and account. It requires the exact `PostgreSQL peer fixture passed with libpq 180007.` and `picked=2 executed=2 passed=2 failed=0 skipped=0 refused=0` labels, exactly two `: COMMIT$` and one `: ROLLBACK$` server-log entries, and a bounded 30s session-count query with a clean loader environment that must exit zero with empty stderr and exact `0` output for `qualification` sessions. It then runs the pinned preflight executable with that source `libdir`; the server and its tools use the same explicit `libdir`.
- The step verifies the private root identity, owner and mode with the same `verify_root_identity` helper before the normal `server-stop` and before cleanup stop/removal, stops the server with a bounded `pg_ctl stop`, checks PID, socket and dangling-symlink absence after stop (failing visibly if dangling-symlink discovery fails), removes only the same verified private root, and reports completion only after that removal succeeds; an unverified or uncertain root is preserved with an explicit path.
- The EXIT trap is registered before `mktemp`; if an early failure or signal occurs after `mktemp` creates a directory but before its path is captured, cleanup does not traverse an empty or unset path, reports an uncertain root and preserves it for inspection.
- Before `server-start`, before the normal `server-stop` and inside cleanup before the cleanup stop, the source shell revalidates `$prefix/bin/pg_ctl` as a canonical regular owned-private executable under `$root` with mode `0700`, requires the verified private `$root/logs` capture directory, and runs `--version` under a bounded clean-environment capture requiring exit status 0, exact stdout `pg_ctl (PostgreSQL) 18.7\n` and empty stderr with no uncontrolled tool output; canonical, owner and mode checks precede version execution.
- The pre-start guard and normal-stop guard set `preserve_root` to true while their pending checks run (the normal-stop flag precedes the root-identity check) and clear it to false only after verified success; cleanup defaults an unset flag to false and refuses removal whenever `preserve_root` remains true. A failed or uncertain pre-start check therefore exits nonzero without starting the server or removing the root even when no PID exists, and a failed or uncertain normal-stop check preserves the root even if cleanup can later revalidate `pg_ctl` and perform a guarded clean shutdown. Cleanup still attempts a guarded `pg_ctl stop` when a PID exists and its own `verify_pg_ctl` succeeds, while preserving the root; ordinary failures before either guard still remove the verified root, and verified cleanup stop and other rejection/removal semantics are unchanged.
- A candidate that passes the path checks is still executed once as the bounded `--version` probe and refused after execution unless status, stdout and stderr meet those exact requirements; this shell guard does not expand the validator's separate five-tool oracle.

### Configured limits, first-run evidence and model gates

Configured limits (not measured):

- Source-step bounds: prerequisites 20s + download 90s + extract 45s + configure 90s + make 420s + install 45s + validator 135s + pg_config version/libdir checks 10s + preflight build 120s + initdb 45s + start 40s + role setup 30s + peer-tests 150s + session-count 30s + preflight 45s + stop 40s + cleanup stop 30s + three pg_ctl version checks 15s = 1,400s (23m20s); with 115s of `--kill-after` margins (five bounded version/libdir checks add 25s) the ceiling is 1,515s (25m15s).
- The separate locked-package fetch is bounded at 120s with a 5s `--kill-after` margin (125s). The observed pinned Blood setup takes 4s; using that observation, the declared total is an estimate of 1,644s, leaving an estimated 156s of the 30-minute (1,800s) job ceiling for checkout and overhead. These 1,644s and 156s figures are estimates with the observed 4s setup, not worst-case caps: checkout, setup/download retries, topology validation/detach and I/O share the remaining job limit, and the current setup has no 120s pinned-Blood cap.

First-run evidence and unverified limits:

- The failed #616 Linux run observed prerequisites 0s, download 1s, extract 3s, configure 13s, make 112s and install 3s before rejecting the hard-linked `Asia/Chungking` alias. This is partial failure evidence, not a successful timing baseline.
- Full successful-run Linux serial timings, fixed-revision prerequisite evidence, source-built `libpq` linkage and the integrated validator remain unverified until the authorized Linux CI run. Expansion to PostgreSQL 17.12 waits for measured Linux build timings.

Workflow model coverage:

- There are two 47-state, 2,209-edge models: the portable policy model (every host) and the Linux observed integration model (Linux only). Every host runs the portable policy model over digest-pinned extracted workflow predicates and evidence clauses (without proving shell execution semantics); all hosts check the reviewed fragment digests. On Linux, the `@target(os: "linux")` observed integration model runs guarded reviewed workflow fragments against isolated synthetic fixtures with fake `pg_ctl`/`psql`/preflight executables and no real server or network.
- Separate Linux-only models:
  - The 13-state, 169-edge Linux-only timezone hard-link tree-integrity model binds source-derived timezone link topology, full nlink counts, ownership/path and pre-chmod mode checks, safe private-temp copy/compare/rename alias detachment, success reporting and final single-link/type/mode/symlink gates across plain, exact five-name Chungking hard-linked, contained-symlink, external-hardlink checking the external alias remains unchanged on refusal, non-timezone-hardlink, partial/unexpected-alias, executable-hardlink, wrong-mode, escaping/dangling-symlink and special-file cases.
  - The 5-state, 25-edge Linux-only early-root lifecycle model has five variants: MktempFail, MktempSignal, IdentityFail, AfterIdentity and IdentityMismatch. It binds trap-before-root ordering, identity capture, signals, uncertain-root diagnostics and no empty/unset traversal.
  - The 10-state, 100-edge Linux-only `pg_ctl` shell-guard model binds canonical regular owned-private path refusal before execution and bounded exact status/stdout/empty-stderr refusal for wrong version, nonzero exit, stderr output and self-terminating hang; cleanup cases in the Linux observed integration model add symlink, canonical-mismatch, non-executable and wrong-version preservation cases.
  - The 4-state, 16-edge Linux-only pre-start/stop guard-evidence model binds extracted pre-start and normal-stop guard fragments to nonzero refusal, no start, preserved root and no completion for pre-start rejection; guarded cleanup stop while preserving the root after normal-stop guard rejection; removed root for ordinary prior failure; and successful clear followed by verified stop/removal/completion. Every host pins the reviewed pre-start, stop and cleanup preserve fragment digests and portable guards.
- The early-root model has no executed `GITHUB_ENV` failure case; the package-fetch `GITHUB_ENV` write is covered only by the structural assertion, not by that model.
- Non-Linux hosts do not run the observed integration model or the Linux-only tree-integrity, early-root, `pg_ctl` and guard-evidence models; non-Windows non-Linux hosts also exercise the portable precondition predicates on isolated fixtures; Windows compares the reviewed fragment digests. The unavoidable interval in which `mktemp` creates a directory but is interrupted before the shell captures its path is diagnosed and preserved, not deleted. Expansion to PostgreSQL 17.12 waits for measured Linux build timings.

## Validate a sealed PostgreSQL toolchain

A sealed source prefix for PostgreSQL `17.12` or `18.7` is checked by the expected-version CLI:

```bash
env -i PATH="$OPENMSP_TOOLS:/usr/bin:/bin" LC_ALL=C TZ=UTC BLOOD_TOOLCHAIN_AUTO=0 \
  "$OPENMSP_TOOLS/blood" run .agents/skills/guide-setup/postgres_toolchain.blood -- \
  /absolute/private/prefix build-account 18.7
```

The validator reads only the supplied prefix and runs no installer or service. It requires a Linux x86-64 unprivileged account, rejects ambient `PG*`, `OPENMSP_*`, `LD_*` and `DYLD_*`, and requires a normalized absolute prefix whose resolved path equals the supplied prefix. Before any prefix filesystem access or prefix child, it binds the running process identity and account under the clean environment: it runs `/usr/bin/id -u`, `/usr/bin/id -ru` and `/usr/bin/id -un` once; `decimal_uid` requires nonempty ASCII decimal-digit output that fits `u32` (leading zeros are accepted; normal `/usr/bin/id` output is canonical decimal), real UID must equal effective UID, and account text must match exactly. The public library entry `verify_toolchain_on` has no opt-out and requires a supplied nonzero UID equal to the probed effective UID; only the CLI uses a private process-derived claim for that same single probe. Malformed decimal output maps to `Process` and an identity mismatch maps to `Account`, so a rejected identity runs no `pg_config` or prefix tool. A synthetic `Process` layer must answer all three `/usr/bin/id` argument forms. The supplied canonical prefix is the trust anchor: it and every traversed path, canonical tool, runtime directory and loaded library target under it must be owned by the effective UID and must not be writable by group or other (`mode & 0o022 == 0`). Linux symlink entries must be owned by the effective UID; their mode write bits are ignored because Linux ignores symlink permissions, while the resolved target and every traversed directory are checked separately. Missing, unknown or malformed ownership/mode evidence and unsafe or escaping link traversal are refused. These checks use GNU coreutils `/usr/bin/stat` under the validator's clean environment. The staged order is: prefix, `$prefix/bin` and `pg_config` ownership/mode checks precede the first `pg_config` execution; `libdir`, `sharedir`, `libpq.so`/`libpq.so.5` and five tool ownership/mode checks follow `pg_config` and precede tool probes; loaded-target checks follow `ldd`. The shared validator is the ownership/mode gate for callers: the existing source job invokes it before any direct prefix binary, preflight, tool or server use, and any other caller must invoke it before using the prefix, since bypassing it leaves this precondition unchecked. The contract is Linux-only and assumes a trusted build, an immutable run without concurrent replacement of the prefix, and trusted host tools and ancestors above the supplied prefix; it does not establish those assumptions.

After the identity checks above pass, before executing `pg_config`, it requires `$prefix/bin` to resolve to a contained directory and `pg_config` to resolve to a contained nonempty regular file. It reads `pg_config --version`, `--bindir`, `--libdir` and `--sharedir`, requires the exact `17.12` or `18.7` version requested, requires `bindir` at `$prefix/bin` and resolved `libdir`/`sharedir` directories under the resolved prefix, and requires both `libpq.so` and `libpq.so.5` to resolve to the same contained nonempty regular target before any tool probe. All five tools must resolve to contained nonempty regular files under `$prefix/bin` before their version outputs are checked. Relative links are resolved canonically and safe contained symlinks remain supported. The `ldd $prefix/bin/psql` check accepts harmless system library lines and requires the single `libpq.so.5 => ...` line to resolve canonically to that shared contained target; duplicate or malformed lines and failed probes are refused; the `libpq.so.5` address suffix must be `(0x` followed by nonempty hexadecimal digits and `)`.

On the native `SystemProcess` branch every child uses an explicit clean environment (`PATH=/usr/bin:/bin`, `LC_ALL=C`, `TZ=UTC`; tool version checks and `ldd` add only `LD_LIBRARY_PATH=$libdir`), `std.sys.spawn_io` with `probe_spawn_options()` (`StdinMode.Null` so every child receives EOF instead of a live parent pipe, separately captured stdout and stderr, its own process group, `reset_sigpipe` and `detached=false`), and `cmd.timeout_ns` set to the 120-second budget. The adapter waits with public `std.sys.IoChild.wait_within(mut child, remaining)` using public `std.perf.now_ns` monotonic time: a `None` result (deadline or cancelled task scope) or an `IoError` maps to `Process`. A completed exit drains both captured streams through public `std.sys.IoChild.read_stdout_within` and `std.sys.IoChild.read_stderr_within` under the remaining monotonic deadline and task cancellation, updating stream-open state through production `probe_drain_step` and `ProbeLoopState`, enforcing a **64 KiB per-stream target cap** on both stdout and stderr, aborting and mapping to `Process` on excess, read failure, expiry or cancellation before any UTF-8 decoding, using `Bytes.into_str_lossy` for accepted output, and rechecking cancellation and the monotonic deadline after draining (`std.tasks.scope_cancelled` and `probe_finish_ok`) before success. Before spawning, the native capture helper observes `BeforeSpawn` and applies production `probe_launch_ok`: a cancelled task scope, zero or expired monotonic budget, or typed observer fault returns `Process` without creating a child. After spawn it observes `BeforeWait` and applies the same gate to cancellation, remaining budget and typed faults before `wait_within`; it places one deferred `std.sys.IoChild.abort(move child)` owner immediately after spawn, so every structured exit after spawn (wait error/None, pre-wait gate, pre-read expiry or cancellation, drain abort, finish gate and success) aborts exactly once; captured bytes are returned before the caller decodes accepted output. A private deterministic `ProbeObserver` seam (`gate_at`, `fault_at` and typed `fault` at phases `BeforeSpawn`, `BeforeWait`, `AfterWait`, `BeforeDrain`, `BeforeRead` and `BeforeFinish`) is the default no-op production observer; native controls call the same production `execute_command_budget_observed` core to notify an atomic gate or inject typed wait, cancellation or expiry faults at exact phases without relying on scheduler timing. Separately from that 64 KiB target cap, locked `std.sys.IoChild.wait_within` and sibling draining can internally buffer up to `std.sys.MAX_CAPTURE_BYTES` (128 MiB) per stream, and public `read_*_within` can copy a queued internal buffer into the caller's `Bytes` before the target observes and rejects excess; that locked-library ceiling and transient copy overhead are unavoidable through the public API and are not eliminated here. `abort` returns void and signals only a retained owned process group; it cannot report kill failure or reap escaped/orphaned descendants, so success does not prove the group empty when a held-pipe descendant is uncertain. Non-native `Process` layers, including the simulated `run_status` path, receive the same `cmd.timeout_ns`; their `timed_out` output maps to `Process`. Missing, denied, nonzero, timed-out or stderr-producing children map to the typed `Process` refusal; host, architecture, account, prefix, layout, version, library and environment refusals are distinct. The CLI accepts only `prefix`, `account` and `17.12` or `18.7`: success exits 0 with `PostgreSQL <version> toolchain verified: bindir=... libdir=... sharedir=...`, wrong arguments or unsupported expected version exit 2 with the usage message, and verification refusal exits 1 with `PostgreSQL toolchain verification failed: <refusal>`. The validator performs no writes; the offline model compares its fixed fixture snapshot before and after each modeled refusal, not an exhaustive filesystem snapshot.

The offline model is [`postgres_toolchain_model.blood`](../.agents/skills/guide-setup/postgres_toolchain_model.blood) and the separate native probe guide is [`postgres_toolchain_probe.blood`](../.agents/skills/guide-setup/postgres_toolchain_probe.blood). Run them from the contributor package:

```sh
cd .agents/skills
blood test guide-setup/postgres_toolchain_model.blood --engine native --all-errors
blood test guide-setup/postgres_toolchain_probe.blood --engine native --all-errors
```

Its synthetic `Process.run_status` fallback cases cover the typed decisions, canonical layout/library/tool identity checks, identity binding (ambient `DYLD_*`, reserved `pg_*` account, missing UID, claimed/effective/real UID mismatches and malformed decimal IDs), ownership and write-mode refusal at the prefix, traversed/runtime directories, tools, library target and loaded target, symlink-owner refusal, unknown evidence, relative links, later `pg_config`/tool/`ldd` failures, claimed-version mismatch and CLI usage/output checks across 77 Gate cases and 5,929 edges. The fixture covers both canonical sharedir layouts: `$prefix/share/postgresql` and `$prefix/share` (represented by `Good18Share` and its share-owner/share-write cases for a prefix containing lowercase `pgsql`). It also witnesses malformed `ldd` address suffixes `(0x)` and `(0xZZ)` (`LddEmptyAddress`, `LddBadHex`). The synthetic process layer also binds an exact ordered child-probe oracle for every Gate: zero probes for `WrongHost`, `WrongArch`, `RootUser`, `ReservedUser`, `ReservedPgUser`, `MissingUid`, `InvalidExpectedVersion`, `AmbientPG`, `AmbientOpenmsp`, `AmbientLd` and `AmbientDyld`; one `/usr/bin/id -u` for `DeniedStatus`, `FailedStatus`, `MissingTool`, `CommandFailure`, `Timeout` and `MalformedEffectiveId`; two (`-u`, `-ru`) for `MalformedRealId`; three identity probes for identity/prefix-path refusals; and exact staged `/usr/bin/stat -c %u:%f -- path`, `pg_config`, five tool-version and `ldd` sequences thereafter (4 probes at prefix owner/write refusal, 11 at first `pg_config`, 14 at libdir refusal, 18 at sharedir refusal for the `$prefix/share/postgresql` form or 17 for the `$prefix/share` form, 22 at libpq link owner, 26 at library owner/write, 34 at tool containment refusal, 36 at tool owner/unknown evidence, 40 at tool write, 47 at server-version refusal, 49 at client/tool-version refusal, 52 at `ldd` refusal, 54/55 at loaded-target write/owner, and 56 for `Good17`, `Good18` and `RelativeLinks`, plus 54 for `Good18Share`). Missing, extra or reordered probes, including extra `/usr/bin/stat` markers, violate `PostgresToolchain` over the same 77 states and 5,929 edges. The synthetic `/usr/bin/stat` responses make ownership tests host-independent without host `chown` or actual processes. The public `command_output_result` and `child_wait_result` decisions map timed-out outputs and empty waits to the typed `Process` refusal; the model checks those decisions and the simulated fallback's `cmd.timeout_ns`/`timed_out` contract. It does not prove the native `spawn_io`/`wait_within`/`read_*_within`/`abort` branch, real loader/`ldd`, host permissions, concurrent mutation or CLI execution on a real Linux toolchain. The synthetic model runs on every host; CLI controls are guarded to Linux x86-64. Short native adapter controls in that model exercise successful completion, a bounded deadline returning `Process`, and a cancelled task scope returning `Process` on native POSIX hosts (the cancellation control skips the VM/fiber engine); they assert only the typed return and elapsed bound, do not observe a child PID, completion marker, reaping or absence, use no PID signaling, and are not part of the fallback proof.

The native probe guide has 20 tests: 16 native POSIX controls (two cancellation controls also skip the VM/fiber engine; all native controls skip Windows/Wasm), two direct decision/observer tests and two finite model tests. Its finite `PostgresProbeDrain` model has 78 states and 150 edges, bound to production `child_wait_result`, `probe_drain_step`, `probe_drain_action`, `probe_streams_within_limit`, `probe_finish_ok` and `std.sys.Exit` decisions; its model transition maps boundary categories through production `probe_drain_step`, so the loop's stream-open flag updates are shared rather than duplicated. It covers both streams across exact 64 KiB boundary categories (`0`, `64 KiB`, `64 KiB + 1` via Empty/AtLimit/OverLimit), Data/Eof/Failed reads with an explicit failure flag, wait None/Error/Exit, pre-read cancellation/expiry, post-drain cancellation/expiry, and an abstract held-pipe state that cannot complete or succeed while held (it aborts on EOF/cancel/expiry/excess; `Finish` requires `!held_pipe`). The focused `PostgresProbeLaunch` model has 40 states and 40 edges binding production `probe_launch_ok` across both `BeforeSpawn` and `BeforeWait` gates, cancelled/active scope, zero/positive remaining budget and all five typed `ProbeFault` values. Direct assertions cover `0`, `64 KiB - 1`, `64 KiB`, one-byte excess on either stream, read failure, expired deadline, pre-cancellation, post-probe cancellation, successful EOF, `probe_drain_step` stream transitions, `probe_launch_ok`/`probe_fault_aborts`/`probe_observe` typed decisions and `probe_spawn_options` null stdin/captured streams/owned group. Native POSIX controls use short isolated `/bin/sh` children with `StdinMode.Null` and owned groups only. Every synthetic leader and descendant uses bounded yielding waits (2s self-termination) and a missing `ready` handshake fails the fixture explicitly within its bound; a failed-handshake control verifies that nonzero exit and elapsed bound. Controls cover a child reading stdin to EOF, exact 64 KiB accepted on both streams, stdout and stderr at `64 KiB + 1` refused with a short elapsed bound (`<2s` so a 5s deadline timeout cannot satisfy the cap control) and marker absence, held-pipe deadline abort, early leader exit abort, wait-timeout marker witness, zero-budget and pre-cancelled scope refused before spawn with direct calls observing `BeforeSpawn` set and `BeforeWait` unset plus direct child marker absence, observer cancellation/expiry faults at `BeforeSpawn` with the gate observed and child marker absent, observer cancellation/expiry faults at `BeforeWait` with the gate observed and a same-group marker absent, an observer-injected wait-error cleanup witness, pre-read expiry and cancellation observed through the production seam with the `BeforeRead` gate still unset (no read attempted), the post-drain finish gate rejecting cancellation and expiry after the `BeforeFinish` gate is observed with marker absence, and deterministic cancellation during draining: the real scope token is cancelled only after the production `BeforeRead` gate, distinct from pre-cancel where `BeforeSpawn` is observed and `BeforeWait` stays unset. Each same-group marker fixture releases a self-terminating descendant through a file only after the production call returns, waits finitely for the marker, uses no PID read or signal, and observes only the same-group descendant (not kill success, reaping, PID absence or escaped groups); the direct child marker has no descendant or release file. Exclusions: this is a finite protocol abstraction, not real OS pipe, memory, scheduling, group-signal or kill-failure evidence; the observer injects typed faults rather than forcing a real `wait_within` `IoError`; native controls skip Windows/Wasm, the cancellation controls skip the VM/fiber engine, and the locked 128 MiB internal buffering/transient queued-buffer copy and `abort` effects remain outside this finite proof and are documented above.

## Install a private compiler from the release archive

Choose an absolute path on private storage with at least 1 GiB free for staging, plus room for the build cache. Each run creates an independent root. No step changes the default compiler or a previous installation.

The following commands use the same [installation procedure as CI](../.github/workflows/blood.yml). Run them in a disposable shell so a failed check exits before you select a compiler.

```bash
export BLOOD_VERSION=0.0.23 BLOOD_TOOLCHAIN_AUTO=0
unset BLOOD_STD_STORE
RUNNER_TEMP="${TMPDIR:-/tmp}"
set -euo pipefail
umask 077
test "$EUID" -ne 0 && test "$UID" = "$EUID" || { echo 'Use the unprivileged build account.' >&2; exit 1; }
test "$(uname -sm)" = "Linux x86_64"
unset BLOOD_TOOLCHAIN
root=$(mktemp -d "$RUNNER_TEMP/openmsp-blood.XXXXXXXX")
trap 'echo "Blood setup failed. Check the pins, private modes and free space, then retry in a fresh directory." >&2; rm -rf -- "$root"' EXIT
trap 'exit 1' HUP INT TERM
tools="$root/toolchains/v$BLOOD_VERSION"
mkdir "$root/inputs"
(
  cd "$root/inputs"
  archive="blood-$BLOOD_VERSION-linux-x86_64.tar.gz"
  fetch=(curl --disable --fail --silent --show-error --location --proto '=https'
    --connect-timeout 20 --max-time 240 --retry-delay 2 --retry-max-time 300)
  (
    ulimit -f 64
    revision=f3fc22cb0beab5bef698feaf274a7d472deb61af
    installer=("${fetch[@]}" --max-filesize 65536 --output install.sh)
    if status=$("${installer[@]}" --retry 1 --write-out '%{response_code}' \
      "https://raw.githubusercontent.com/anomalyco/blood/$revision/tools/install/install.sh"); then
      test "$status" = 200
    else
      failure=$?
      case "$failure:$status" in
        22:502|22:503|22:504) ;;
        *) exit 1 ;;
      esac
      "${installer[@]}" --header 'Accept: application/vnd.github.raw+json' \
        "https://api.github.com/repos/anomalyco/blood/contents/tools/install/install.sh?ref=$revision"
    fi
  )
  echo 'efcfc001edd1fe2ca77705a0efbed7b780ce7efc7516ed6d64ec13699e1c6fc3  install.sh' | sha256sum --check
  (ulimit -f 163840; "${fetch[@]}" --retry 2 --max-filesize 167772160 --output "$archive" \
    "https://github.com/anomalyco/blood/releases/download/v$BLOOD_VERSION/$archive")
  echo "22bc7b4896607dfc0d69dab91db54416b94367b81646e77d12054f682866ec9a  $archive" > SHA256SUMS.txt
  test "$(wc -c < SHA256SUMS.txt)" -le 256
  sha256sum --check SHA256SUMS.txt
  expanded=$(gzip -dc -- "$archive" | head -c 301989889 | wc -c)
  test "$expanded" -le 301989888
  ulimit -f 294912
  TMPDIR="$PWD" sh install.sh --root "$root" --version "$BLOOD_VERSION" --no-default \
    --archive "$PWD/$archive" --checksums "$PWD/SHA256SUMS.txt"
)
rm -rf -- "$root/inputs"
test -d "$tools" && test ! -L "$tools" || exit 1
test "$(stat -c '%u:%a' -- "$tools")" = "$EUID:755"
chmod 0700 -- "$tools"
test -f "$tools/blood" && test -x "$tools/blood" || exit 1
test -f "$tools/blood-dev" && test -x "$tools/blood-dev" || exit 1
test -f "$tools/std-store/sysroot.k2"
bad=$(find -P "$root" \
  \( ! -uid "$EUID" -o ! \( -type d -o -type f \) \
     -o \( -type d ! -perm 0700 \) -o \( -type f ! -links 1 \) \
     -o \( -type f \( -path "$tools/blood" -o -path "$tools/blood-dev" -o -name 'libblood_rt_dev-*.so' \) ! -perm 0700 \) \
     -o \( -type f ! -path "$tools/blood" ! -path "$tools/blood-dev" ! -name 'libblood_rt_dev-*.so' ! -perm 0600 \) \
  \) -print -quit)
test -z "$bad" || { echo "Unexpected ownership, file type or mode at $bad" >&2; exit 1; }
installed=$(du -sb -- "$root" | cut -f1)
test "$installed" -le 301989888
selected=$("$tools/blood" --version)
test "${selected%% (*}" = "blood $BLOOD_VERSION"
"$tools/blood-dev" --version
trap - EXIT HUP INT TERM
export PATH="$tools:$PATH"
test "$(command -v blood)" = "$tools/blood"
test "$(command -v blood-dev)" = "$tools/blood-dev"
blood --version
```

Expect `blood 0.0.23` and `blood-dev 0.4.0`. Ignore the installer's generic `bin` suggestion. Keep the version directory first on `PATH` in this shell. Preserve the chosen root for the entire build. For a lasting installation, use a private parent on persistent storage instead of the temporary directory.

When [reusing the installation](development.md#use-an-existing-installation) in another Bash shell, run `unset BLOOD_STD_STORE` to use the compiler's bundled standard library. An empty value disables it. `blood --version` can succeed even when the configured store is missing.

### What the installer can consume

The application and agent tool locks pin [the installer revision](https://github.com/anomalyco/blood/blob/f3fc22cb0beab5bef698feaf274a7d472deb61af/tools/install/install.sh). Only the installer and the exact Linux release archive cross the network. Both SHA-256 values are reviewed with the workflow. The local checksum file binds that single archive name to its pinned digest. There is no discovery, remote checksum list or fallback to another version. Run optional version discovery separately. It is outside these limits and cannot select a release here.

| Input or stage | Maximum | Enforcement |
| --- | ---: | --- |
| Release metadata | 0 bytes downloaded | Exact version and platform |
| Installer | 64 KiB per transfer | curl file limit and Bash file size limit |
| Checksum file | 256 bytes | Local length check before use |
| Archive | 160 MiB per transfer | curl file limit and Bash file size limit |
| Expanded tar | 288 MiB | Count up to one byte past the limit before extraction |
| Installed tree | 288 MiB | Apparent size including directories, checked before selection |

The installer and release archive each allow up to three transfer attempts. The raw file request gets one retry. If curl then reports an HTTP failure with status 502, 503 or 504, the last attempt uses GitHub’s Contents API at the same commit. Both paths use the same size limit and digest. A different final HTTP error, an incomplete transfer or a checksum mismatch stops setup. Start again in a fresh directory after the service recovers. Keep the pins unchanged.

The pinned archive is 134,322,005 bytes. Its tar stream is 256,972,800 bytes. Staging includes the archive, a private installer copy, the tar and the extracted tree. The per-file limit supplements the preflight. The final tree check is not a filesystem quota. Use a quota when a hard total disk ceiling is required.

### Ownership and recovery

Every path must belong to the effective build user. Require `0700` for directories, `blood`, `blood-dev` and the development runtime library. Ordinary data, licenses and provenance files require `0600`. Reject symbolic links, hard-linked files and special files. The [installer publishes the version directory with mode 0755](https://github.com/anomalyco/blood/blob/f3fc22cb0beab5bef698feaf274a7d472deb61af/tools/install/install.sh#L673) inside two private parents. Check its owner and expected initial mode before tightening it to `0700`. The installer itself runs its smoke test inside the private staging area. Both launcher checks and the tree check must succeed before selection.

On refusal, check the first failed command and the reported path. Check free space, filesystem permissions, the approved checksums and the build account. Retry the entire procedure in a new shell. Normal failure and handled interruptions remove only the new root. After a host crash or forced kill, confirm the incomplete root belongs to your stopped job before removing it. Keep the working installation and its launchers.

## When a root has to be shared

The [pinned installer](https://github.com/anomalyco/blood/blob/f3fc22cb0beab5bef698feaf274a7d472deb61af/tools/install/install.sh#L729-L750) locks publication of each version. It releases the lock before changing `default`, `bin/blood` and `bin/blood-dev`. Installations of different versions can overlap. The [upstream revision checked](https://github.com/anomalyco/blood/blob/c18fc8d686282bed8be138bb416b573dbf933a41/tools/install/install.sh#L729-L750) still has this sequence.

If a shared default is unavoidable, serialize **all** installers and updates for that root, across versions. Use one provisioning job or one common lock held through installation and verification. Do not change the default while another build uses it. A version-specific lock does not cover the shared selection. Check that `default` points to `toolchains/v0.0.23`, that `bin/blood` resolves to its compiler and that `bin/blood-dev` resolves to its utility. If the release omits the utility, the optional launcher must be absent, including any dangling link. Stop on a mismatch and use a fresh private installation.

## Verify an installer change

Test only in disposable roots with an isolated home. Use two local archives and their verified checksums, one with an executable `blood-dev` and one without. Run the installer with `--archive` and `--checksums`.

1. Install into separate roots with `--no-default`. Complete the two jobs in both orders. Repeat each installation. Check each selected binary's absolute path and version after each run. Neither root should have a default launcher.
2. Repeat with one serialized shared root and default selection enabled. Verify both installation orders and repeat the last selection. Switching to the smaller archive must leave no old optional launcher.
3. Check the exact archive and expanded sizes against the proposed limits. In an isolated copy, lower each limit below a known input, vary one checksum or mode, and interrupt setup before selection. Check cleanup and retry. Confirm the previous launchers still run. The [source model](../tests/state/installer_source.blood) checks the decision to try a second endpoint. The [layout model](../tests/state/toolchain.blood) checks the installed tree. Both run only reviewed local rules. After changing a rule, review both copies, update the corresponding digest and rerun its model.
4. If changing the installer, pin its full revision and checksum together here and in CI. Keep the release aligned with both package manifests and lockfiles. Run [all verification gates](verification.md) and the [skill package gates](../AGENTS.md#change-and-verify) before switching.
