# Check the installed Linux release

Use `verify-release` after staging or replacing a release to confirm which files passed the [disposable runtime check](verify-runtime.md). Two different releases can both run successfully. This check ties the result to the release you selected without opening your configured store.

## Check the release before running it

Follow the [receiving host checks](native.md#verify-without-blood) first. Confirm the source, permissions, dependencies and checksums through a trusted process before executing the copy. A program cannot establish its own trustworthiness.

Use an unprivileged account on a trusted Linux x86-64-v3 host. Keep the release directory private or read-only and under your control throughout the check. The host must expose the running executable through `/proc/self/exe` and support stable file identities. Keep writable space in `/tmp` for a private, temporary encrypted store.

In Bash, stay in the verified directory. Set `MANIFEST_SHA256` to the SHA-256 of `SHA256SUMS` recorded independently when [staging](native.md#stage-on-the-build-host) succeeded. Use exactly 64 lowercase hexadecimal digits. Reject an all-zero placeholder. Never derive the expected value from the copy under test. An executable checksum, an image ID, a platform manifest digest and a database checkpoint identify different things.

```bash
env -i ./openmsp verify-release --expect "${MANIFEST_SHA256:?select the approved staging digest}"
```

Require exit zero, empty standard error and a single line on standard output. The `release_sha256` value must equal your independent digest. This example uses a synthetic value.

```json
{"ready":true,"release_sha256":"0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"}
```

## What the result covers

The [release check](../../adapters/release_check.blood) reads the 463-byte `SHA256SUMS` and checks its digest. It reconstructs each line from the installed files in staging order. Each line contains the lowercase SHA-256, two spaces, the filename and a line feed.

| File | Maximum size |
| --- | --- |
| `openmsp` | 256 MiB |
| `LICENSE`, `package.blood`, `package.lock`, `INSTALL.md` and `RELEASE.json` | 1 MiB each |

All seven files must be nonempty regular files with one link. The check reads fixed names, refuses symbolic links and compares the identity of the running executable with `openmsp` in this directory. Other directory entries, permissions, library versions, provenance and CPU features still require independent verification.

Only a match starts the runtime check. It loads the Oslo time zone, writes and reopens a synthetic store, then removes its scratch directory. Success requires confirmed cleanup. The check ignores `OPENMSP_DB`, `OPENMSP_SECRET` and `OPENMSP_KEYS`. Use [store readiness](../runtime.md#check-readiness) and [snapshot verification](../store-recovery.md) separately.

## If there is no matching receipt

Stop on any nonzero exit, missing output or unexpected line. If the program reports a JSON fault on standard error, use its message to decide what to check.

- **Invalid arguments (400).** Supply only `--expect` and the independently recorded digest, without a `sha256:` prefix.
- **Unsupported host or failed file comparison (409).** Check the host, current directory, access to `/proc/self/exe` and the staging record. Preserve the failed copy. If the files differ, stage another copy at a new location and repeat the receiving checks.
- **Runtime failure (409).** Follow the [runtime recovery instructions](verify-runtime.md#diagnose-a-failed-check). An interruption or an unconfirmed cleanup can leave scratch files behind. Verify their identity and ownership before removing anything.

A bare `{"ready":true}` from `verify-runtime` supplies no release digest. Never initialize a replacement database to correct a release failure.

## Developer checks

From the checkout root with the [pinned toolchain](../toolchain.md), run the [native examples](../../tests/release_check.blood) and [finite check](../../tests/state/release_check.blood).

```sh
blood test tests/release_check.blood tests/state/release_check.blood --engine native
```

Require exhaustive `Proved` for `ReleaseAdmission` with 16 states and 256 transitions. Each fresh attempt can select either intact release, a changed byte in any one of seven files, a wrong or malformed digest, a missing or reordered manifest, a different host, or a mismatched or unavailable executable identity. Only the two matching releases may reach the probe. All attempts must preserve the package bytes.

The model uses a simulated filesystem. Linux examples read temporary files and exercise the CLI with a substituted working directory and executable identity. Check the staged process separately with the correct digest and a different well-formed digest. The model excludes actual procfs behavior, concurrent changes, interrupted processes, provenance and the [runtime check's own effects](verify-runtime.md#developer-checks).
