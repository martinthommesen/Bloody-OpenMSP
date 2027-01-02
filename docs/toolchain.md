# Select one Blood toolchain

Use Blood **0.0.30** for both the [application](../package.blood) and [contributor tools](../.agents/skills/package.blood). The compiler and the optional `blood-dev` utility have separate version numbers. Both executables must come from the same release directory. Before changing the pinned release, follow the [upgrade qualification procedure](verification/blood-upgrade-qualification.md).

Before changing the pin, [compare the same incident retry and carrier outage](verification/blood-upgrade.md) on both builds. Keep the baseline compiler, locks and disposable store separate from the candidate.

For Apple Silicon or x64 Windows, follow [native contributor setup](development.md). The remaining steps use the Linux x86-64 archive and GNU tools.

## Install in a private directory

Use a fresh Bash shell as the unprivileged build account on Linux. The [pinned compiler archive](https://github.com/anomalyco/blood/blob/v0.0.30/tools/build-linux-compiler-release.sh#L11-L23) requires an x86-64-v3 CPU and glibc 2.27 or newer; the recipe’s `uname -sm` guard cannot confirm CPU features or glibc.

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

In a [full run](development.md#what-ci-verifies), the separate Linux `postgres-source` job qualifies a source-built PostgreSQL 18.7 server and client on `ubuntu-26.04`. The [workflow](../.github/workflows/blood.yml) is the reviewed command sequence and pin source. The [source workflow model](../tests/state/postgres_build_workflow.blood) checks selected fragments on every host. See [how the temporary directory checks work](verification/postgres-build.md) before editing a precondition or its digest.

Run the model from the checkout root to inspect the current finite scope, Linux-only cases and recorded limits:

```sh
blood test tests/state/postgres_build_workflow.blood --engine native
```

The source job's full Linux qualification, real downloads/builds and measured timings remain CI evidence. A failed run preserves its private root; inspect the reported path, free space, permissions, pins and build account before retrying in a fresh directory. See the [verification index](verification/setup.md#set-up-a-contributor-machine) for model scope and exclusions.

The [recovery job](verification/record-linux.md) also builds 17.12 and 18.7 for the two recovery comparisons. Both jobs run the same reviewed time zone guard before tightening permissions. It checks the source digest, installed alias groups, ownership and link counts, then gives each alias its own file. A failed guard stops qualification. Preserve the private build root when cleanup cannot establish ownership or confirm shutdown.

## Validate a sealed PostgreSQL toolchain

A sealed source prefix for PostgreSQL `17.12` or `18.7` is checked by the expected-version CLI:

```bash
env -i PATH="$OPENMSP_TOOLS:/usr/bin:/bin" LC_ALL=C TZ=UTC BLOOD_TOOLCHAIN_AUTO=0 \
  "$OPENMSP_TOOLS/blood" run .agents/skills/guide-setup/postgres_toolchain.blood -- \
  /absolute/private/prefix build-account 18.7
```

The validator reads only the supplied prefix and runs no installer or service. It requires a Linux x86-64 unprivileged account, rejects ambient `PG*`, `OPENMSP_*`, `LD_*` and `DYLD_*`, and requires a normalized absolute prefix owned by the build account and not writable by group or other. The [validator](../.agents/skills/guide-setup/postgres_toolchain.blood) is the current contract for identity, canonical paths, `pg_config`, the five client tools, `libpq` and loaded-library targets; it assumes a trusted build, an immutable run and trusted host tools rather than establishing them.

The [validator model](../.agents/skills/guide-setup/postgres_toolchain_model.blood) and [probe model](../.agents/skills/guide-setup/postgres_toolchain_probe.blood) pin staged order, bounded process capture, cancellation and refusals. Run them from the contributor package:

```sh
cd .agents/skills
blood test guide-setup/postgres_toolchain_model.blood --engine native --all-errors
blood test guide-setup/postgres_toolchain_probe.blood --engine native --all-errors
```

## Install a private compiler from the release archive

Choose an absolute private parent on persistent storage for a lasting installation, or use the temporary parent shown below. The CI [Install pinned Blood](../.github/workflows/blood.yml) step is the CI reference; use the local procedure below rather than copying it. The commands use the pinned installer, digests, size checks and private-tree guards with local `$parent`, `$root` and `$tools`; they change only this shell’s `PATH`. Run them in a fresh Bash shell as the unprivileged build account.

```bash
set -euo pipefail
export BLOOD_VERSION=0.0.30 BLOOD_TOOLCHAIN_AUTO=0
unset BLOOD_TOOLCHAIN BLOOD_STD_STORE
umask 077
test "$EUID" -ne 0 && test "$UID" = "$EUID" || { echo 'Use the unprivileged build account.' >&2; exit 1; }
test "$(uname -sm)" = "Linux x86_64" || { echo 'Use Linux x86_64.' >&2; exit 1; }
temp=${TMPDIR:-/tmp}
case "$temp" in /*) ;; *) echo 'Use an absolute TMPDIR.' >&2; exit 1 ;; esac
parent=$(mktemp -d "${temp%/}/openmsp-blood.XXXXXXXX")
inputs="$parent/inputs"
mkdir -m 0700 "$inputs"
(
  set -euo pipefail
  trap '
    if test "$inputs" = "$parent/inputs" &&
       test -d "$parent" && test ! -L "$parent" &&
       test "$(stat -c %u:%a -- "$parent")" = "$EUID:700" &&
       test -d "$inputs" && test ! -L "$inputs" &&
       test "$(stat -c %u:%a -- "$inputs")" = "$EUID:700"; then
      rm -rf -- "$inputs"
    fi
  ' EXIT
  trap 'exit 1' HUP INT TERM
  cd "$inputs"
  archive="blood-$BLOOD_VERSION-linux-x86_64.tar.gz"
  fetch=(curl --disable --fail --silent --show-error --location --proto '=https'
    --connect-timeout 20 --max-time 240 --retry 2 --retry-delay 2 --retry-max-time 300)
  (
    ulimit -f 64
    "${fetch[@]}" --max-filesize 65536 --output install.sh \
      "https://raw.githubusercontent.com/anomalyco/blood/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/tools/install/install.sh"
  )
  echo 'aa370ee4ec5204e7c76273840e27af55ca55a72f8171f29de323aae0ad6a2a6e  install.sh' | sha256sum --check
  (ulimit -f 163840; "${fetch[@]}" --max-filesize 167772160 --output "$archive" \
    "https://github.com/anomalyco/blood/releases/download/v$BLOOD_VERSION/$archive")
  echo "634709a5df3dcea0b6922ad6d48c426cfe92987f1457c4a13e678ab4915cf1ab  $archive" > SHA256SUMS.txt
  test "$(wc -c < SHA256SUMS.txt)" -le 256
  sha256sum --check SHA256SUMS.txt
  expanded=$(gzip -dc -- "$archive" | head -c 301989889 | wc -c)
  test "$expanded" -le 301989888
  ulimit -f 294912
  TMPDIR="$inputs" sh install.sh --root "$parent" --version "$BLOOD_VERSION" --no-default \
    --archive "$PWD/$archive" --checksums "$PWD/SHA256SUMS.txt"
)
root="$parent"
toolchains="$root/toolchains"
tools="$toolchains/v$BLOOD_VERSION"
for dir in "$root" "$toolchains"; do
  test -d "$dir"
  test ! -L "$dir"
  test "$(stat -c '%u:%a' -- "$dir")" = "$EUID:700"
done
test -d "$tools"
test ! -L "$tools"
test "$(stat -c '%u:%a' -- "$tools")" = "$EUID:755"
chmod 0700 -- "$tools"
test -f "$tools/blood"
test -x "$tools/blood"
test -f "$tools/blood-dev"
test -x "$tools/blood-dev"
test -f "$tools/std-store/sysroot.k2"
tree="./toolchains/v$BLOOD_VERSION"
bad=$(cd "$root" && find -P . \
  \( ! -uid "$EUID" -o ! \( -type d -o -type f \) \
     -o \( -type d ! -perm 0700 \) -o \( -type f ! -links 1 \) \
     -o \( -type f -path "$tree/std-store/*" ! -name 'libblood_rt_dev-*.so' ! -perm 0400 \) \
     -o \( -type f -path "$tree/std-store/*" -name 'libblood_rt_dev-*.so' ! -perm 0500 \) \
     -o \( -type f ! -path "$tree/std-store/*" ! -path "$tree/blood" ! -path "$tree/blood-dev" ! -perm 0600 \) \
     -o \( -type f \( -path "$tree/blood" -o -path "$tree/blood-dev" \) ! -perm 0700 \) \
  \) -print -quit)
test -z "$bad" || { echo "Unexpected ownership, file type or mode at $bad" >&2; exit 1; }
test "$(du -sb -- "$root" | cut -f1)" -le 301989888
selected=$("$tools/blood" --version)
test "${selected%% (*}" = "blood $BLOOD_VERSION"
if ! dev=$("$tools/blood-dev" --version) || test "$dev" != "blood-dev 0.4.0"; then echo "Expected blood-dev 0.4.0 from $tools/blood-dev." >&2; exit 1; fi
export PATH="$tools:$PATH"
test "$(command -v blood)" = "$tools/blood"
test "$(command -v blood-dev)" = "$tools/blood-dev"
blood --version
```

Keep `$tools` first on `PATH` and preserve `$root` for the entire build. Leave the bundled `std-store` files read-only; the development runtime also needs owner execute permission.

When [reusing the installation](development.md#use-an-existing-installation) in another Bash shell, run `unset BLOOD_STD_STORE` to use the compiler’s bundled standard library; an empty value disables it. `blood --version` can succeed even when the configured store is missing.

### What the installer can consume

Both the [application](../package.lock) and [contributor](../.agents/skills/package.lock) locks pin dependencies from the Blood revision used by the [pinned installer](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/tools/install/install.sh); keep them unchanged. The local procedure uses that installer with the exact Linux archive and its reviewed SHA-256. The [workflow](../.github/workflows/blood.yml) is the CI reference for transfer limits and retry bounds. On a transient download failure, retry in a fresh private directory.

The installed-tree size check is not a filesystem quota. Use a quota when you need a hard disk ceiling, and allow several GiB for compilation.

### Ownership and recovery

On refusal, inspect the first failed command, reported path, free space, permissions, approved checksums and build account, then retry in a fresh private directory. The local procedure creates a new temporary root; it does not promise cleanup after interruption, a host crash or forced kill. For an unknown or incomplete root, confirm it belongs to your stopped job before removing it. Keep a working installation and its launchers.

## When a root has to be shared

The [pinned installer](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/tools/install/install.sh) locks publication of each version. Installations of different versions can overlap.

If a shared default is unavoidable, serialize **all** installers and updates for that root, across versions. Use one provisioning job or one common lock held through installation and verification. Do not change the default while another build uses it. A version-specific lock does not cover the shared selection.

For a point-in-time check of an existing shared root, set `shared_root` and run this read-only local Bash check:

```bash
shared_root=/absolute/shared/root
(
  set -euo pipefail
  root=$shared_root ver=0.0.30 tools=$root/toolchains/v$ver
  [[ -d "$root" && ! -L "$root" && -d "$root/toolchains" && ! -L "$root/toolchains" ]] || exit 1
  [[ -d "$root/bin" && ! -L "$root/bin" && -d "$tools" && ! -L "$tools" ]] || exit 1
  [[ -f "$tools/blood" && ! -L "$tools/blood" && -x "$tools/blood" ]] || exit 1
  [[ -L "$root/default" && "$(readlink "$root/default")" = "toolchains/v$ver" ]] || exit 1
  [[ -L "$root/bin/blood" && "$(readlink "$root/bin/blood")" = "../default/blood" ]] || exit 1
  [[ -f "$root/bin/blood" && -x "$root/bin/blood" && "$root/bin/blood" -ef "$tools/blood" ]] || exit 1
  if [[ -f "$tools/blood-dev" && ! -L "$tools/blood-dev" && -x "$tools/blood-dev" ]]; then
    [[ -L "$root/bin/blood-dev" && "$(readlink "$root/bin/blood-dev")" = "../default/blood-dev" ]] || exit 1
    [[ -f "$root/bin/blood-dev" && -x "$root/bin/blood-dev" && "$root/bin/blood-dev" -ef "$tools/blood-dev" ]] || exit 1
  else
    [[ ! -e "$root/bin/blood-dev" && ! -L "$root/bin/blood-dev" ]] || exit 1
  fi
)
```

Stop on a mismatch and use a fresh private installation. The [guide test](../.agents/skills/tests/guides/installer_pins.blood) pins the script on every host and runs it against synthetic layouts on Unix without launching fixture compilers. The [installation checks](verification/setup.md#set-up-a-contributor-machine) cover source selection and private directory layouts. Neither check covers concurrent updates or your live shared root.
