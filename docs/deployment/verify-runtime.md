# Verify a packaged runtime

Run this once as the deployment user in the installed application directory. The check needs the OpenMSP executable and its runtime dependencies. It needs no compiler, credentials, configured store, listener or network access.

```sh
./openmsp verify-runtime
```

In PowerShell, run `.\openmsp.exe verify-runtime` from the directory containing the executable and `resources\zoneinfo.zip`.

On Windows, set `TEMP` to a private directory for the deployment user on a local volume, such as `C:\Users\Operator\AppData\Local\Temp`. Check its permissions and make sure no path component is a reparse point. Do not use mapped drives. The command checks the path syntax but cannot detect drive mappings, junctions, other redirections or permissive access controls.

The Windows check uses the first nonempty value of `TEMP`, `TMP` and `TMPDIR`, in that order. It requires an ordinary drive-absolute path such as `C:\Temp` or `D:/Private Temp`. If all three settings are absent or empty, the check fails. It rejects relative or drive-relative paths, roots without a drive, UNC shares, device paths and verbatim paths before looking up the scratch directory. An invalid selection stops the check even if a later setting is valid.

Require exit code zero and exactly one line on standard output.

```json
{"ready":true}
```

The command takes no arguments. It ignores `OPENMSP_DB`, `OPENMSP_SECRET`, `OPENMSP_SECRET_FILE` and `OPENMSP_KEYS`. Treat a nonzero exit as a failed check. The command omits the generated key, path, store contents and location fingerprint from its report. This does not identify a particular release. For a staged Linux build, also [compare the release receipt](verify-release.md).

## What gets checked

1. Load `Europe/Oslo` from the operating system on Linux and macOS, or the bundled archive on Windows. Check the change from UTC+1 to UTC+2 at 01:00 UTC on March 29, 2026.
2. Create a temporary directory and a fresh 32-byte random key. Initialize an encrypted store, update the synthetic provider once, check store status, then reopen the store and compare the full provider record and command position.
3. Check the directory identity and contents before removing it. Report success only after cleanup succeeds.

On Linux and macOS, the command always uses `/tmp`. Provide writable space there that supports private directories with mode `0700`, file locking and stable file identities. For a container with a read-only root, use a writable temporary mount at `/tmp`. The deployment exercise targets a 64 MiB scratch volume. The command sets no filesystem quota.

## Diagnose a refusal

| Failure | Next safe step |
| --- | --- |
| Loader error before any JSON | Compare the CPU, loader and system libraries with the build record. Install the matching libraries on a disposable host and repeat the receiving checks. |
| Missing or wrong Oslo transition | Restore system tzdata on Linux or macOS, or the approved `resources\zoneinfo.zip` on Windows. Repeat the same command. |
| Scratch directory unavailable | Check the selected root, local permissions and free space. On Windows check the first nonempty variable above. |
| Temporary store failed | Check operating system randomness, local locking and available space. This is not a request for your installation key. |
| Unconfirmed cleanup, occupied directory or interrupted check | Stop. Inspect just this run's scratch directory, identity, owner and contents. Preserve unexpected files. Never clear a shared temporary directory. Start a fresh check after resolving the cause. |

Do not reset a configured database to repair a runtime check.

Use [`status` or `/readyz`](../runtime.md#check-readiness) separately to check the configured store. The disposable check says nothing about a mounted application volume, service credentials, network reachability or a running worker.

## Developer checks

From a source checkout with the [pinned toolchain](../toolchain.md), run the [native scenarios](../../tests/runtime_check.blood) and [state checks](../../tests/state/runtime_check.blood).

```sh
blood test tests/runtime_check.blood tests/state/runtime_check.blood --engine native
```

Require `Proved` for each model. Each step can repeat a selection or recover by choosing a valid input.

- The temporary directory model checks each Windows variable in isolation: the production selector must preserve the two ordinary drive paths and refuse missing input, relative, drive-relative, rooted, UNC, device, verbatim drive and verbatim UNC paths. POSIX must always return `/tmp`.
- The readback model starts with replies from `UpdateProvider` and `GetProvider`. Each step selects the intact evidence or one change to initialization, readiness, format, location fingerprint, owner, name, version, record contents, command position or record presence. Only the intact evidence passes the [production comparison](../../adapters/runtime_check.blood), which must leave its inputs unchanged.

The models exclude filesystem operations, drive mappings, permissions, clock data, entropy, multiple simultaneous changes and process interruption. Native tests exercise temporary directory precedence, the CLI, an existing neighboring store, missing runtime data, both sides of the clock transition, and cleanup with changed identity or unexpected contents.

## Rehearse a missing time zone

Use **only a disposable Linux installation**. Start with a [verified copy](native.md#verify-without-blood) and no credentials. Do not move system files on the host.

1. In the installed directory run `./openmsp verify-runtime` and check the exact result above. Keep a separate, closed synthetic store outside the installation. Record its file hash before and after the exercise.
2. In a second disposable runtime with the same files and libraries, omit the system `Europe/Oslo` zone. For example, start an offline test container with an empty read-only directory mounted over `/usr/share/zoneinfo` **inside that container only**. Keep `/tmp` writable. Removing a Windows archive on Linux would not test this failure.
3. Repeat the command. Expect exit 1, empty standard output and a fault with `status` 409 on standard error: `Restore the Europe/Oslo time zone data and retry.` A 409 alone does not identify the cause. Start the intact runtime again with the known-good system tzdata and repeat both `verify-runtime` and the [release check](verify-release.md) with the original staging digest. Stop if either check still fails or the closed store changed.
4. Separately select the intended [absolute database path and original key](../runtime.md#select-a-database). Check `./openmsp status` or the service’s `/readyz`. A missing database can fail this check **even when runtime verification passes**. Check the mount, not `init-store`. Compare [backup contents](../store-recovery.md#record-a-checkpoint) and [worker progress](../worker.md#read-cycle-counters) separately; `/livez` tests neither.
