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

Use [`status` or `/readyz`](../runtime.md#check-readiness) separately to check the configured store. The disposable check says nothing about a mounted application volume, service credentials, network reachability or a running worker.

## Diagnose a failed check

When a runtime check fails, the command exits 1 and prints a JSON fault on standard error. Look for status `409`, code `aborted` and the first instruction in `message`. The check stops at the first failed operation and still attempts cleanup when it can safely identify its files.

| Message starts with | What to check before retrying |
| --- | --- |
| `Set TEMP` | On Windows select a private directory on a local drive as described above. |
| `Check Europe/Oslo` | Check system tzdata on Linux or macOS. On Windows restore the matching `resources\zoneinfo.zip` from the same build. |
| `Check temporary storage` | Check the scratch directory, permissions and available space. A directory can remain even if creation appeared to fail. |
| `Temporary key generation failed` | Check access to the system random source. The probe generates its own key. |
| `Temporary store initialization failed` | Check whether the deployment account can create files in the private directory. |
| `Temporary store write failed` | Check free space and support for local file locking. |
| `Temporary store readback failed` | Verify the installed build and the local filesystem. The probe could not confirm the stored provider and command position. |

**Cleanup unconfirmed** can appear alone or after the first instruction. A changed directory identity, unexpected entry or removal error can leave files behind. Verify the temporary directory's identity, ownership and contents before removing anything. Never clear a shared temporary directory or reset the configured database to fix this check.

The native staging and container check tools capture the command's output. Their own error messages can omit the details above. If a process stops unexpectedly or its output is missing, treat cleanup as uncertain.

## Developer checks

From a source checkout with the [pinned toolchain](../toolchain.md), run the [native scenarios](../../tests/runtime_check.blood) and [state checks](../../tests/state/runtime_check.blood).

```sh
blood test tests/runtime_check.blood tests/state/runtime_check.blood --engine native
```

Require `Proved` for each model. Each step can repeat a selection or recover by choosing a valid input.

- The temporary directory model covers 10 states and 100 edges. For each Windows variable in isolation, the production selector must preserve the two ordinary drive paths and refuse missing input, relative, drive-relative, rooted, UNC, device, verbatim drive and verbatim UNC paths. POSIX must always return `/tmp`.
- The readback model covers 11 states and 121 edges. It starts with replies from `UpdateProvider` and `GetProvider`. Each step selects the intact evidence or one change to initialization, readiness, format, location fingerprint, owner, name, version, record contents, command position or record presence. Only the intact evidence passes the [production comparison](../../adapters/runtime_check.blood), which must leave its inputs unchanged.
- `RuntimeDisposition` covers 13 states and 169 edges. Three early stops cover Windows directory selection, time zone data and uncertain scratch setup. Five probe outcomes cover key generation, initialization, writing, readback and success, each with both cleanup results. Only a successful probe with confirmed cleanup can report ready. The command must identify the failed operation and warn whenever cleanup is uncertain.

The models exclude real filesystem operations, drive mappings, permissions, clock data, entropy and process interruption. Native tests exercise temporary directory precedence, the CLI, an existing neighboring store, missing runtime data and both sides of the clock transition. They also inject failures during setup, key generation, initialization, a write and readback, and check that cleanup preserves unexpected files even after a failed probe.
