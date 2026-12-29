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

The command takes no arguments. It ignores `OPENMSP_DB`, `OPENMSP_SECRET` and `OPENMSP_KEYS`. Treat a nonzero exit as a failed check. The command omits the generated key, path, store contents and location fingerprint from its report.

## What gets checked

1. Load `Europe/Oslo` from the operating system on Linux and macOS, or the bundled archive on Windows. Check the change from UTC+1 to UTC+2 at 01:00 UTC on March 29, 2026.
2. Create a temporary directory and a fresh 32-byte random key. Initialize an encrypted store, update the synthetic provider once, check store status, then reopen the store and compare the full provider record and command position.
3. Check the directory identity and contents before removing it. Report success only after cleanup succeeds.

On Linux and macOS, the command always uses `/tmp`. Provide writable space there that supports private directories with mode `0700`, file locking and stable file identities. For a container with a read-only root, use a writable temporary mount at `/tmp`. The deployment exercise targets a 64 MiB scratch volume. The command sets no filesystem quota.

If verification fails, check time zone data, operating system randomness, scratch space and permissions, then retry. A changed directory identity, unexpected entry or failed cleanup can leave a temporary directory behind. Review ownership before cleaning up. Never clear a shared temporary directory or reset the configured database to fix this check.

Use [`status` or `/readyz`](../runtime.md#check-readiness) separately to check the configured store. The disposable check says nothing about a mounted application volume, service credentials, network reachability or a running worker.

## Developer checks

From a source checkout with the [pinned toolchain](../toolchain.md), run the [native scenarios](../../tests/runtime_check.blood) and [state checks](../../tests/state/runtime_check.blood).

```sh
blood test tests/runtime_check.blood tests/state/runtime_check.blood --engine native
```

Require `Proved` for each model. Each step can repeat a selection or recover by choosing a valid input.

- The temporary directory model covers 10 states and 100 edges. For each Windows variable in isolation, the production selector must preserve the two ordinary drive paths and refuse missing input, relative, drive-relative, rooted, UNC, device, verbatim drive and verbatim UNC paths. POSIX must always return `/tmp`.
- The readback model covers 11 states and 121 edges. It starts with replies from `UpdateProvider` and `GetProvider`. Each step selects the intact evidence or one change to initialization, readiness, format, location fingerprint, owner, name, version, record contents, command position or record presence. Only the intact evidence passes the [production comparison](../../adapters/runtime_check.blood), which must leave its inputs unchanged.

The models exclude filesystem operations, drive mappings, permissions, clock data, entropy, multiple simultaneous changes and process interruption. Native tests exercise temporary directory precedence, the CLI, an existing neighboring store, missing runtime data, both sides of the clock transition, and cleanup with changed identity or unexpected contents.
