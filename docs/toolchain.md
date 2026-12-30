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

The demo and ordinary test suite need no PostgreSQL server. Install matching server and client programs for the [Linux preflight](verification/postgres-preflight.md) and [live alarm comparison](verification/postgres-runner.md#exercise-the-private-database).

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
