# Check a selected Linux release

Two different builds can both pass `verify-runtime`. Before using one, confirm that the running executable belongs to the **selected** stage. Use a trusted Linux x86-64-v3 host with procfs, an unprivileged account and a private or read-only release directory under your control throughout.

1. Complete the [receiving checks](native.md#verify-without-blood) before executing anything. Check the source, executable digest, permissions, dependency versions and host library selection against the trusted build record. An executable cannot authenticate its own origin.
2. In the verified directory, set `MANIFEST_SHA256` to the SHA-256 of `SHA256SUMS` retained separately when staging succeeded. Never take the expected value from the copy being checked. Use 64 lowercase hexadecimal digits without a prefix; all zeros is not a selection.

```sh
env -i ./openmsp verify-release --expect "${MANIFEST_SHA256:?select the staging digest}"
```

Require exit 0, empty standard error and exactly one line matching the selected digest. Example with a synthetic digest:

```json
{"ready":true,"release_sha256":"0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"}
```

The [checker](../../adapters/release_check.blood) compares the manifest hash, then independently reconstructs the exact manifest in this order: `openmsp`, `LICENSE`, `BLOOD-WEB-NOTICE.txt`, `package.blood`, `package.lock`, `INSTALL.md`, `RELEASE.json`. Each line has a lowercase SHA-256, two spaces, the fixed name and LF. The checker never interprets filenames from the manifest. It requires eight entries including `SHA256SUMS`, nonempty regular files with one link, a matching `/proc/self/exe` file identity, at most 256 MiB for the executable and 1 MiB per companion file. It then runs the [disposable runtime check](verify-runtime.md), including cleanup. It does not open your configured store.

**Stop on any other result.** A usage error (400) requires a valid staging digest and no other arguments. For a file or identity failure (409), confirm the current directory, procfs, original build record and the installed files. Preserve incomplete or damaged directories. Stage in a fresh location; never regenerate the expected manifest from the suspect copy. For runtime failures, use the [specific recovery steps](verify-runtime.md#diagnose-a-refusal). After recovery repeat both checks, then check [store readiness](../runtime.md#check-readiness), [snapshot identity](../store-recovery.md) and [worker progress](../worker.md#try-a-single-cycle) separately. Never initialize over an existing installation.

## Reproduce the Linux checks

Use a clean trusted checkout with [locked dependencies](../development.md), GNU tools, jq, Python 3 with its standard library, a private local filesystem with at least 1 GiB free and system libraries in `/usr/lib/x86_64-linux-gnu`. An environment-only loader override is insufficient. Do not strip search paths from an existing binary. Start from a clean build with the system linker and verify the selected files instead.

```bash
set -euo pipefail
umask 077
root=$(mktemp -d)
root=$(realpath "$root")
(cd .agents/skills && blood pkg fetch && blood build native_stage.main --dev -o "$root/stage")
blood pkg fetch
blood build openmsp.main --release -o openmsp
selected=$(sha256sum openmsp | cut -d ' ' -f1)
env -i PATH=/usr/bin:/bin bash tests/installed_linux.sh "$root/stage" "$selected" "$root/lab"
```

This [exercise](../../tests/installed_linux.sh) uses a local build digest, not publisher approval. It verifies metadata, checksums and loader selection, makes a fresh v25 database, advances a synthetic order with a one-cycle worker, restarts the worker and checks zero repeated changes. It also requires a synthetic incompatible store to be refused by `status`, `verify-store` and `init-store` without changing its bytes. Each damaged copy must fail without changing the closed database or leaving sidecars. A restored copy must match the saved checkpoint and order revision. The short-lived key is not retained. Preserve the lab on uncertainty. After a successful check and any [image exercise](oci.md), verify there are no remaining processes and remove only that private lab and its unused program copies.

The full Linux [workflow](../../.github/workflows/blood.yml) also compares development and optimized executable hashes and calls both versions of the [standalone PostgreSQL preflight](../verification/postgres-preflight.md) against a private peer. That transaction does not make PostgreSQL the application store.

See the [27-case lab record](qualification.md) for observed results, build identities, image checks and remaining limits.

```sh
blood test tests/release_check.blood tests/state/release_check.blood tests/runtime_check.blood tests/state/runtime_check.blood --engine native
```

Require exhaustive `Proved` for [InstalledRelease](../../tests/state/release_check.blood): 18 states, 324 transitions. Every sample may repeat or recover to either intact stage. It checks the production selection against altered payloads, missing, damaged, stale or reordered evidence, extra entries, platform and executable identity changes, preserving file contents. The model substitutes a filesystem and process identity. It does not cover concurrent replacement, actual Linux loading, signatures, images, power loss or a live worker.
