# Develop OpenMSP on your computer

For external contributions, [inspect the proposed revision and isolate all checks](../CONTRIBUTING.md#review-external-changes-safely) before setup, package fetch or testing. Apply this to the first run and each rerun.

Use a personal checkout on a local disk, a private scratch directory and synthetic data. The [CI jobs](../.github/workflows/blood.yml) use the same compiler for the application and contributor tools.

Put Git on `PATH` so the contributor tests can create temporary checkouts. Check `git --version` in your build shell. All three hosts require a [threaded build](transport.md#dependencies) of OpenSSL 3.5 or later in the 3.x series. Use the default provider, CLI and matching development libraries.

| Host | Prerequisites | Install Blood 0.0.30 |
| --- | --- | --- |
| Linux x86-64 | x86-64-v3 CPU, glibc 2.27+, Clang 16+, OpenSSL development headers and libpq 17 or 18 development files | [Private Linux setup](toolchain.md) |
| [macOS 15+](https://github.com/anomalyco/blood/blob/v0.0.30/docs/targets.md) on Apple Silicon | Xcode Command Line Tools, Apple Clang 17+ or upstream Clang 18+, and Homebrew’s `openssl@3`. Check the selected version with `openssl version`. | [macOS setup](#macos) |
| Windows x64 | Windows 10 or 11, PowerShell 7.4+, LLVM 16+, Visual Studio C++ Build Tools, Windows SDK and the x64 static OpenSSL libraries for the dynamic C runtime (MD) | [Windows setup](#windows) |

On Linux and macOS, the [native archive test](../tests/state/native_archives.blood) requires `shasum` on `PATH`.

[Blood on Windows](https://github.com/anomalyco/blood/blob/v0.0.30/docs/windows-bootstrap.md) is experimental upstream. Use native x64 tools. Windows builds and tests [target x86-64-v3 by default](https://github.com/anomalyco/blood/blob/v0.0.30/docs/blood-defaults.md#cpu). We have no CI result for Intel Macs or native Windows on Arm.

Quote paths you pass to a shell. On macOS and Windows, CI builds from a checkout named `OpenMSP 東京` to exercise spaces and non-ASCII characters. Linux uses the default checkout path.

If you already set up this computer, [reuse the installation](#use-an-existing-installation) or [choose a focused test](#choose-tests-while-editing).

For the frontend migration, [compare the Blood Web requester views](blood-web.md) on the synthetic demo.

For a new installation, start in a fresh shell. The host setup below installs Blood under a new private directory, verifies the [release](https://github.com/anomalyco/blood/releases/tag/v0.0.30) and changes only the current shell's search paths. The later `blood --version` and `openssl version` checks confirm the selected binaries only; they do not install or isolate anything. Allow space for an archive of at most 160 MiB, an expanded toolchain of at most 288 MiB and several GiB for compilation. Start over in a new directory if verification fails.

## macOS

Open a native Bash shell. If `uname -sm` reports `x86_64` on an Apple Silicon Mac, quit the terminal and reopen it without Rosetta. Run `xcode-select --install` if needed and `brew install openssl@3` once. Check `clang --version` before running a Blood script. [Blood 0.0.30](https://github.com/anomalyco/blood/releases/tag/v0.0.30) requires Apple Clang 17+ or upstream Clang 18+ on this host. Keep the Homebrew OpenSSL command and libraries together; the built-in TLS command may point to a different implementation.

Install the pinned Blood 0.0.30 archive through the [pinned installer](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/tools/install/install.sh) into a new private directory. The CI [Select Apple Silicon Blood and OpenSSL 3](../.github/workflows/blood.yml) step is the CI reference for the pinned archive and private-tree guards. Local contributors use Homebrew's `openssl@3`; CI builds and caches OpenSSL 3.5.10 from source.

```bash
set -euo pipefail
umask 077
test "$EUID" -ne 0 && test "$UID" = "$EUID" || { echo 'Use an unprivileged account.' >&2; exit 1; }
test "$(uname -sm)" = "Darwin arm64" || { echo 'Use a native arm64 shell on Apple Silicon.' >&2; exit 1; }
export BLOOD_VERSION=0.0.30 BLOOD_TOOLCHAIN_AUTO=0
unset BLOOD_TOOLCHAIN BLOOD_STD_STORE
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
       test "$(stat -f %u:%Lp -- "$parent")" = "$EUID:700" &&
       test -d "$inputs" && test ! -L "$inputs" &&
       test "$(stat -f %u:%Lp -- "$inputs")" = "$EUID:700"; then
      rm -rf -- "$inputs"
    fi
  ' EXIT
  trap 'exit 1' HUP INT TERM
  cd "$inputs"
  (
    ulimit -f 64
    curl --disable --fail --show-error --silent --location --proto '=https' \
      --connect-timeout 20 --max-time 240 --retry 2 --retry-delay 2 --retry-max-time 300 \
      --max-filesize 65536 --output install.sh \
      "https://raw.githubusercontent.com/anomalyco/blood/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/tools/install/install.sh"
  )
  echo 'aa370ee4ec5204e7c76273840e27af55ca55a72f8171f29de323aae0ad6a2a6e  install.sh' | shasum -a 256 --check
  archive="blood-$BLOOD_VERSION-macos-arm64.tar.gz"
  (
    ulimit -f 163840
    curl --disable --fail --show-error --silent --location --proto '=https' \
      --connect-timeout 20 --max-time 240 --retry 2 --retry-delay 2 --retry-max-time 300 \
      --max-filesize 167772160 --output "$archive" \
      "https://github.com/anomalyco/blood/releases/download/v$BLOOD_VERSION/$archive"
  )
  echo "302e8fa1c7cdf15822870f8c4577eb7fd1f4796f06beedba6f545f2ac55007ed  $archive" > SHA256SUMS.txt
  shasum -a 256 --check SHA256SUMS.txt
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
  test "$(stat -f '%u:%Lp' -- "$dir")" = "$EUID:700"
done
test -d "$tools"
test ! -L "$tools"
test "$(stat -f '%u' -- "$tools")" = "$EUID"
chmod 0700 "$tools"
test -f "$tools/blood"
test -x "$tools/blood"
test -f "$tools/blood-dev"
test -x "$tools/blood-dev"
test -f "$tools/std-store/sysroot.k2"
tree="./toolchains/v$BLOOD_VERSION"
bad=$(cd "$root" && find -P . \( ! -user "$(id -un)" -o ! \( -type d -o -type f \) \
  -o \( -type d ! -perm 0700 \) -o \( -type f ! -links 1 \) \
  -o \( -type f -path "$tree/std-store/*" ! -perm 0400 \) \
  -o \( -type f ! -path "$tree/std-store/*" ! -path "$tree/blood" ! -path "$tree/blood-dev" ! -perm 0600 \) \
  -o \( -type f \( -path "$tree/blood" -o -path "$tree/blood-dev" \) ! -perm 0700 \) \) -print)
test -z "$bad"
ssl=$(brew --prefix openssl@3)
export PATH="$tools:$ssl/bin:$PATH"
export LIBRARY_PATH="$ssl/lib${LIBRARY_PATH:+:$LIBRARY_PATH}"
test "$(command -v blood)" = "$tools/blood"
test "$(command -v openssl)" = "$ssl/bin/openssl"
selected=$(blood --version)
test "${selected%% (*}" = "blood $BLOOD_VERSION"
if ! dev=$("$tools/blood-dev" --version) || test "$dev" != "blood-dev 0.4.0"; then echo "Expected blood-dev 0.4.0 from $tools/blood-dev." >&2; exit 1; fi
printf '%s\n' "$selected"
openssl version
```

### macOS OpenSSL in CI

The [macOS job](../.github/workflows/blood.yml) builds [OpenSSL 3.5.10](https://github.com/openssl/openssl/releases/tag/openssl-3.5.10) from a pinned release archive with Apple’s system tools. Only main-branch runs save the exact-key cache; a hit is reused only after validation, while a miss or rejected prefix rebuilds. The [macOS OpenSSL fixture](../tests/state/macos_openssl.blood) and [setup verification](verification/setup.md) are the current guard references. If transport tests fail locally, compare `command -v openssl` and `openssl version` with the installation selected by `LIBRARY_PATH`; `otool -L ./openmsp` shows linked libraries.

For a new pin, verify the signature on the [named release tarball](https://openssl-library.org/source/) with a trusted OpenSSL signing key. Compare `shasum -a 256` with both the published checksum and the GitHub release asset digest. The automatically generated source snapshots have different digests. The fixture’s [simulated cases](verification/setup.md) cannot establish which libraries a real runner loads.

## Windows

Install Git for Windows, the **Desktop development with C++** workload, an x64 Windows SDK and LLVM. Put `git.exe`, `clang.exe` and `lld-link.exe` on `PATH`.

Install a full x64 OpenSSL development kit at version 3.5 or newer in the 3.x series. The [OpenSSL wiki lists Windows distributions](https://github.com/openssl/openssl/wiki/Binaries). Check for `bin\openssl.exe` and both static MSVC libraries, `libssl_static.lib` and `libcrypto_static.lib`, built for the dynamic C runtime (MD). Blood isolates the environment of pure tests. Linking OpenSSL statically keeps those tests independent of the host DLL search path.

The setup looks for the first complete kit in `OpenSSL`, then `OpenSSL-Win64` under Program Files. It checks `lib\VC\x64\MD`, then `lib`, for both libraries together. For a custom installation, set `$env:OPENSSL_ROOT_DIR` to the folder containing `bin` and `lib`. This selects only that installation. If the path is wrong, correct it or clear the override with `$env:OPENSSL_ROOT_DIR = $null` before retrying.

Use PowerShell 7.4 or newer on x64 Windows. The recipe enters the current-process x64 Visual Studio Developer Shell when needed; it does not install Visual Studio or change global settings. Check `clang --version` and `lld-link --version`. The archive includes `bdev.exe` alongside the compiler. Avoid running these steps as Administrator. The commands below install into a private temporary directory and set `$tools`, `$ssl` and `$lib` for the current shell; see the CI [Select x64 Windows Blood and OpenSSL 3](../.github/workflows/blood.yml) step for its reference setup.

```powershell
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
if ([Runtime.InteropServices.RuntimeInformation]::OSArchitecture -ne 'X64') { throw 'Use an x64 host' }
if (!$env:VCToolsInstallDir -or $env:VSCMD_ARG_TGT_ARCH -ne 'x64') {
  $vswhere = Join-Path ${env:ProgramFiles(x86)} 'Microsoft Visual Studio\Installer\vswhere.exe'
  if (!(Test-Path -LiteralPath $vswhere -PathType Leaf)) { throw 'Install the Visual Studio C++ desktop workload and an x64 Windows SDK' }
  $vs = & $vswhere -latest -products '*' -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath
  $devShell = $null
  if ($vs) { $devShell = Join-Path $vs 'Common7\Tools\Microsoft.VisualStudio.DevShell.dll' }
  if (!$devShell -or !(Test-Path -LiteralPath $devShell -PathType Leaf)) { throw 'Install the Visual Studio C++ desktop workload and an x64 Windows SDK' }
  Import-Module $devShell
  Enter-VsDevShell -VsInstallPath $vs -Arch amd64 -HostArch amd64 -SkipAutomaticLocation | Out-Null
}
if (!$env:VCToolsInstallDir -or $env:VSCMD_ARG_TGT_ARCH -ne 'x64' -or !$env:WindowsSdkDir -or !$env:WindowsSDKVersion -or !$env:LIB) {
  throw 'Open an x64 Developer PowerShell with the Windows SDK'
}
foreach ($name in 'kernel32.lib','ucrt.lib','msvcrt.lib') {
  if (!($env:LIB.Split(';') | Where-Object { $_ -and (Test-Path -LiteralPath (Join-Path $_ $name)) })) { throw "Missing x64 SDK or CRT library $name" }
}
$env:BLOOD_TOOLCHAIN_AUTO = '0'
$env:BLOOD_TOOLCHAIN = $null
$env:BLOOD_STD_STORE = $null
$tools = [IO.Directory]::CreateTempSubdirectory('openmsp-').FullName
$owner = [Security.Principal.WindowsIdentity]::GetCurrent().User
$acl = Get-Acl -LiteralPath $tools
$acl.SetAccessRuleProtection($true, $false)
$acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($owner, 'FullControl', 'ContainerInherit,ObjectInherit', 'None', 'Allow'))
Set-Acl -LiteralPath $tools -AclObject $acl
$archive = Join-Path $tools 'blood-0.0.30-windows-x86_64.zip'
$url = 'https://github.com/anomalyco/blood/releases/download/v0.0.30/blood-0.0.30-windows-x86_64.zip'
curl.exe --disable --fail --show-error --silent --location --proto '=https' --connect-timeout 20 --max-time 240 --retry 2 --max-filesize 167772160 --output $archive $url
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $archive).Hash -ne 'cd2afe5aeeb4a63d72cf7800b27bb349a99b069ddbae7592852778dbf9fddbec') { throw 'Wrong Blood archive' }
$zip = [IO.Compression.ZipFile]::OpenRead($archive)
try {
  if (($zip.Entries | Measure-Object Length -Sum).Sum -gt 288MB) { throw 'Oversized Blood release' }
} finally { $zip.Dispose() }
[IO.Compression.ZipFile]::ExtractToDirectory($archive, $tools)
foreach ($part in 'bin\blood.exe','bin\bdev.exe','share\blood\std-store\sysroot.k2') {
  if (!(Test-Path -LiteralPath (Join-Path $tools $part) -PathType Leaf)) { throw "Missing $part" }
}
$ssl = $null
$lib = $null
$roots = if ($env:OPENSSL_ROOT_DIR) { $env:OPENSSL_ROOT_DIR } else { "$env:ProgramFiles\OpenSSL", "$env:ProgramFiles\OpenSSL-Win64" }
foreach ($root in $roots) {
  if (!(Test-Path -LiteralPath "$root\bin\openssl.exe" -PathType Leaf)) { continue }
  $base = (Get-Item -LiteralPath $root).FullName
  foreach ($dir in 'lib\VC\x64\MD','lib') {
    $candidate = Join-Path $base $dir
    if ((Test-Path -LiteralPath "$candidate\libssl_static.lib" -PathType Leaf) -and
        (Test-Path -LiteralPath "$candidate\libcrypto_static.lib" -PathType Leaf)) {
      $ssl = $base
      $lib = $candidate
      break
    }
  }
  if ($ssl) { break }
}
if (!$ssl) { throw "No complete x64 OpenSSL kit in $roots. Set OPENSSL_ROOT_DIR to the directory with bin and lib." }
$env:LIB = "$lib;$env:LIB"
$env:PATH = "$tools\bin;$ssl\bin;$env:PATH"
if ((Get-Command blood.exe).Source -ne "$tools\bin\blood.exe") { throw 'Unexpected Blood executable' }
if ((Get-Command openssl.exe).Source -ne (Join-Path $ssl 'bin\openssl.exe')) { throw 'Unexpected OpenSSL executable' }
$selected = (blood --version | Out-String).Trim()
if ($selected -notmatch '^blood 0\.0\.30( |$)') { throw "Unexpected Blood version: $selected" }
$selected
openssl version
```

## Use an existing installation

Keep the paths from a successful setup if you plan to open another terminal. Use only your own verified installation on a private local disk. Temporary directories can disappear. If a path has disappeared, changed owners or been replaced, repeat setup in a new directory.

| Host | Record after setup | In the new shell |
| --- | --- | --- |
| Linux | `$tools` and the directory containing `pg_config` | Set `tools` to the Blood directory and run `export PATH="$tools:$PATH"`. If you use private libpq development files, put the trusted `pg_config` directory back on `PATH`. Repeat the [libpq checks](toolchain.md#install-in-a-private-directory) to set `LIBRARY_PATH` for the linker. |
| macOS | `$root`, `$tools` and the Homebrew OpenSSL directory | Set `root` and `tools` to those directories, run `ssl=$(brew --prefix openssl@3)`, then `export PATH="$tools:$ssl/bin:$PATH"` and `export LIBRARY_PATH="$ssl/lib${LIBRARY_PATH:+:$LIBRARY_PATH}"`. |
| Windows | `$tools`, `$ssl` and `$lib` | Open x64 Developer PowerShell 7.4+ and set the three variables to those paths. Run `$env:PATH = "$tools\bin;$ssl\bin;$env:PATH"` and `$env:LIB = "$lib;$env:LIB"`. |

Clear any `BLOOD_TOOLCHAIN` and `BLOOD_STD_STORE` overrides in this shell: in Bash run `unset BLOOD_TOOLCHAIN BLOOD_STD_STORE; export BLOOD_TOOLCHAIN_AUTO=0`; in PowerShell run `$env:BLOOD_TOOLCHAIN = $null; $env:BLOOD_STD_STORE = $null; $env:BLOOD_TOOLCHAIN_AUTO = '0'`. Confirm the compiler path with `command -v blood` or `(Get-Command blood).Source` before running it. Then [check the selected tools](#check-the-selected-tools) from the checkout root. The same compiler works across Git worktrees. Each worktree needs its own package check.

## Check the selected tools

Once Blood and Clang can compile a script, check your shell from the checkout root. This command works in Bash, Zsh and PowerShell.

```sh
blood run .agents/skills/guide-setup/doctor.blood
```

The [diagnostic](../.agents/skills/guide-setup/doctor.blood) checks the required compiler versions and the Blood, Clang and OpenSSL version commands on `PATH`; on Windows it also checks `lld-link`, the x64 SDK/runtime and OpenSSL filenames on `LIB`. It never installs tools or edits shell settings.

| Symptom | What to do |
| --- | --- |
| The script cannot start | Check `blood --version` and `clang --version`. Run the setup for this shell first. |
| macOS reports the wrong OpenSSL | Put Homebrew’s `openssl@3` bin directory first on `PATH`. Keep its library directory on `LIBRARY_PATH`. |
| Windows reports missing libraries | Use the x64 developer shell. Add the OpenSSL directory containing the two static MD libraries to `LIB`. |
| A version check timed out | Run the named command in the same shell. The diagnostic allows 30 seconds for `clang --version` on Linux and 10 seconds for each other probe. A timeout fails even if a version was printed. |
| A tool failed to print its version | Run its version command directly in the same shell. Use `openssl version` for OpenSSL and `--version` for the others. |

Then run `blood run .agents/skills/check.blood -- host`. Only the native checks establish that the toolchain links and the selected libraries work. A successful version check alone cannot verify the ABI, architecture or runtime library search path.

## Build and test

After selecting Blood, run the [check command](../.agents/skills/check.blood) from the checkout root in Bash or PowerShell. The first fetch needs network access. Stop any running development binary before replacing it on Windows.

```sh
blood run .agents/skills/check.blood
```

The application suite runs once; contributor tests run separately. Blood 0.0.30 lists test IDs and names before selecting engines. The [runner](../.agents/skills/suite.blood) requires a complete native observation for each host and state test in the workspace result at the same revision. Follow the last printed package path and command to reproduce a failure. See [verification](verification.md) for proof scope.

| To check | Run from the checkout root |
| --- | --- |
| Native TLS, time zones, installation and database behavior | `blood run .agents/skills/check.blood -- host` |
| Application checks, state models, full suite and build | `blood run .agents/skills/check.blood -- app` |
| [Contributor tool](../.agents/skills/package.blood) checks and build | `blood run .agents/skills/check.blood -- skills` |

See [editor setup and debugging](editors.md) for optional VS Code tasks, language support and caller lookup.

The default runs `app` then `skills`; `host` is the shorter installation check and also runs in the full suite. To check package capabilities, build from empty caches and compare simulated reloads with three server processes, follow [Dependency and restart checks](verification/dependencies.md).

The [PostgreSQL client tests](verification/postgres.md) use local fixtures. On Linux you can also [check a private PostgreSQL session](verification/postgres-preflight.md) with a separate executable and [test a real peer](verification/postgres-preflight.md#exercise-a-real-peer) in a disposable cluster. The demo, CLI, listener and workers still use the local encrypted store.

To check the [record adapter](adr/0006-record-storage.md), also build the [private PostgreSQL runner](verification/postgres-runner.md#exercise-the-private-database) from `.agents/skills` and run it on Linux with sealed source-built PostgreSQL prefixes and a clean environment. Use one private `BLOOD_PKG_CACHE` outside the checkout for `blood pkg fetch` in both the checkout root and `.agents/skills`, for the skills build, and for every clean `env -i` runner invocation; verify both `package.lock` files are unchanged after each fetch. Pass a custom `BLOOD_CACHE_DIR` explicitly in the build and clean-env commands if you use one. The compiled runner accepts its two or three positional arguments directly, without `--`. CI runs it separately. The default suite exercises the client protocol and builds the local fixture without starting the database server.

On Linux and macOS, run `./openmsp demo 3000`. On Windows, run `.\openmsp.exe demo 3000`. Visit [the local demo](http://127.0.0.1:3000/) and stop it with Ctrl+C. Replace `demo 3000` with `methods --json` to inspect the command inventory. The second binary is `.agents/skills/bin/workflows` or `.agents\skills\bin\workflows.exe`.

## Choose tests while editing

To run a test file from either package, use the [active file task or its terminal command](editors.md#run-tests-for-the-file-youre-editing).

Work from the application root in Bash or PowerShell. After a fresh checkout, run `blood pkg fetch` and `blood check` once. To change [order dispatch](../domains/orders/decision.blood), start with [its state model](../tests/state/orders/decision.blood).

```sh
blood test tests/state/orders/decision.blood --list
blood test tests/state/orders/decision.blood --engine native
blood test tests/orders tests/state/orders
```

The first command lists the model without running it. Blood 0.0.30 rejects `--list` combined with `--engine`. The second command explores the model. The third runs the order scenarios and models with automatic engine selection. Check the test names and the executed and cached counts. A refusal leaves the selected tests unchecked.

Run `blood test --last` in the same package to read the previous report. After a fix, `blood test --failed` reruns just those failures. Save the failing command and any [replay token](verification.md) before starting another selection.

Pointing `blood test` at an implementation file can select many callers. If Blood refuses a selection over 500 tests, choose a test file or directory. To inspect the wider set first, run `blood test domains/orders/decision.blood --all-reaching --list`. Use the [verification guide](verification.md#what-the-proofs-cover) for other areas.

## Verify the local binary

The application check runs [a disposable store exercise](../.agents/skills/guide-setup/try_store.blood) after building. To repeat just this step, leave the binary in the checkout root and run this command there in Bash or PowerShell.

```sh
blood run .agents/skills/guide-setup/try_store.blood
```

Look for `CLI store check passed`, `CLI problem link check passed` and `CLI closed-store restore check passed`. Each check uses a fresh temporary store and child processes with an explicit environment; closed-store children launch from the checkout root while their private absolute database files live under the temporary directory. It never opens your existing database or application credentials and removes its temporary directory on normal exit. If a step fails, note its name and check the executable, libraries and temporary directory before rerunning.

## Try a private store in PowerShell

After [Windows setup](#windows), [build the application](#build-and-test) to create `.\openmsp.exe` in the checkout root. Use PowerShell 7.4 or newer in that directory. This is the [Bash walkthrough](../README.md#try-a-private-local-database) with native Windows paths and JSON arguments. Work in a fresh shell on a local volume. The example creates its own temporary store. Local `call` has owner authority.

```powershell
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
$store = [IO.Directory]::CreateTempSubdirectory('openmsp-store-')
$env:OPENMSP_SECRET_FILE = $null
$env:OPENMSP_SECRET = .\openmsp.exe generate-key
$env:OPENMSP_DB = Join-Path $store.FullName 'openmsp.db'
.\openmsp.exe init-store
if ($LASTEXITCODE -ne 0) { throw 'Store initialization failed' }
.\openmsp.exe status
if ($LASTEXITCODE -ne 0) { throw 'Store is unavailable' }
.\openmsp.exe call CreateTenant '{"slug":"acme","display_name":"Acme"}'
$ticket = '{"tenant_id":"acme","kind":"TROUBLE_TICKET","title":"Lost access","idempotency_key":"first"}'
.\openmsp.exe call CreateWorkItem $ticket
.\openmsp.exe call CreateWorkItem $ticket
.\openmsp.exe call ListWorkItems '{"tenant_id":"acme"}'
.\openmsp.exe call VerifyAuditChain '{"tenant_id":"acme"}'
```

Both submissions should return `INC-1`. The second replays the first receipt. Look for one entry in `work_items` and `chain_intact` set to `true`. To read the ticket by key, run `.\openmsp.exe call GetWorkItem '{"tenant_id":"acme","id_or_display_key":"INC-1"}'`. For an exercise that needs an empty tenant, stop after `CreateTenant`.

To open the same ticket in your browser, stop the demo first. Generate a separate sign-in key for the Acme administrator.

```powershell
$token = .\openmsp.exe generate-key
$env:OPENMSP_KEYS = @{
  $token = @{
    actor = 'ada'
    role = 'admin'
    tenant = 'acme'
  }
} | ConvertTo-Json -Compress
```

Have the value of `$token` ready before starting the server. Keep it out of URLs, logs and screenshots. Run `.\openmsp.exe serve 3000` in this terminal. Enter the key in the [local sign-in form](http://127.0.0.1:3000/) and find `INC-1`. Use the [exact loopback address](workspace.md#retry-a-private-sign-in) printed at startup. Stop the server with Ctrl+C. Closing the shell clears its variables. The database stays on disk and losing `OPENMSP_SECRET` makes it unreadable.

Other guides use POSIX shell syntax. Translate `export NAME=value` to `$env:NAME = 'value'` and pipe JSON to `ConvertFrom-Json` for property access. Use a separate scratch store per branch when changing the storage format.

## Windows storage and clocks

Run from the checkout root. When packaging a binary separately, copy [resources/zoneinfo.zip](../resources/README.md) under `resources` in the working directory and include the notice and other files listed in [Check a proposed Windows artifact](#check-a-proposed-windows-artifact). This supplies named time zones without a separate system installation. A missing or changed archive stops operations that need those clocks. UTC needs no archive.

Use a local NTFS directory for disposable stores. The [pinned database library](https://github.com/anomalyco/blood/blob/v0.0.30/pkg/bsqlite/README.md) holds an exclusive Windows writer lease until the connection closes. Close other database handles before reopening a store in a different tool. On a busy response, wait and retry the same command with the same key.

## Check a proposed Windows artifact

From a trusted checkout, run the [layout test](../tests/windows_artifact.ps1) with PowerShell 7.4+ and no compiler. It checks the [clock adapter's pin](../adapters/clock/portable.blood) and the Oslo entry in the source archive without extracting or running an executable from the layout. Only `ready` and `recovered` should be true. A mismatch exits nonzero.

```powershell
pwsh -NoProfile -NonInteractive -File tests/windows_artifact.ps1 -SelfTest
```

The proposed application directory contains `SHA256SUMS` and exactly the five files below. List them in this order in the manifest. Use one lowercase SHA-256 digest, two spaces, the exact path and LF per line. Use UTF-8 without a byte order mark.

| Path | Expected bytes |
| --- | --- |
| `INSTALL.md` | [Windows setup and calendar exercise](windows-install.md) |
| `LICENSE` | [Project license](../LICENSE) |
| `BLOOD-WEB-NOTICE.txt` | [Upstream Blood Web notice](licenses/blood-web.txt) |
| `openmsp.exe` | Windows binary matching an independently trusted build digest |
| `resources/zoneinfo.zip` | [Pinned archive](../resources/README.md), unchanged |

For a future candidate, use a private local directory and stop any writers. Supply its absolute path as `$stage` and the expected executable digest from the build record as `$sha256`. Use the matching source revision. The check reads the directory without extracting anything or changing files.

```powershell
pwsh -NoProfile -NonInteractive -File tests/windows_artifact.ps1 -Root $stage -ExecutableSha256 $sha256
```

This verifies layout and bytes only. Before claiming installation support, verify the archive digest independently and run [the release exercise](windows-install.md) on the exact artifact and named Windows version, build and architecture. The [host model](../tests/state/windows_artifact.blood) guards the fixture script's digest; review changes before updating it.

## What CI verifies

The [classifier](../.agents/skills/ci.blood) and [selection script](../.github/scripts/ci-selection.sh), with [classifier tests](../.agents/skills/tests/ci.blood) and [selection tests](../.github/scripts/test-ci-selection.sh), define selection. The summary identifies the tested tree and selected checks. On pull requests, the plan resolves the tested base from the first parent of the checked-out merge commit, so advancing `main` after the event does not make the event base SHA stale for prior evidence, scope selection or the title, subject and Unreleased checks.

- `full` runs application and contributor checks, builds and native exercises on all three hosts, plus the Linux PostgreSQL peer, [source build](toolchain.md#ci-postgresql-source-build) and [both recovery comparisons](verification/record-linux.md).
- `guides` runs Linux contributor checks, including installer pin and link checks, for eligible Markdown. Deletions, unknown files and deployment inputs used by release or application checks require `full`.
- `verified` reuses a fresh (at most 24 hours old) full same-repository PR success for the exact tree and base, with intact guard code and final confirmation. Absent, failed, pending or stale former evidence gives no reuse; a failed confirmation forces `full`.

The [review evidence helper](../.github/scripts/review-evidence.sh) and its [synthetic fixtures](../.github/scripts/test-review-evidence.sh) run in `full`; they validate recorded review evidence only, not human approval or branch rules.

Reruns, explicit force, first rollout and changed selection inputs also force `full`; force explicitly by rerunning **all jobs** or setting the Actions repository variable `BLOOD_CI_FULL=true`.

## Verify a guide

For contributed guides and checks, obtain [explicit maintainer approval and isolation](../CONTRIBUTING.md#review-external-changes-safely) before execution. The full suite includes executable checks. Without either prerequisite, read the text in a trusted viewer and report examples unverified.

Run `blood run .agents/skills/check.blood -- skills` from the checkout root. For a shorter edit cycle, use these commands in Bash or PowerShell from a new shell at the root.

```sh
cd .agents/skills
blood pkg fetch
blood test tests/guides --engine native
```

The [guide reader](../.agents/skills/tests/guides/checkout.blood) reads working-tree Markdown, including unstaged edits. It skips symlinks, `bin`, external destinations and hidden directories except top-level `.agents` and `.github`. Raw HTML and unusual heading punctuation can render differently in a browser. It also compares literal `./openmsp` and `.\openmsp.exe` process names with the [CLI help source](../adapters/console.blood) and checks literal Python or PowerShell script paths in documented commands exist in the checkout. See [which guide owns a fact and how to check it](verification/guides.md).

- `Unlinked` means no route from the README reaches that page under `docs/`. Check file and heading spelling. A link cycle alone is not a route.
- `UnknownProcess` names a literal CLI process absent from the [CLI help source](../adapters/console.blood). Check the process name, [process table](runtime.md#choose-a-process) and arguments separately.
- `MissingScript` names a literal Python or PowerShell script path in a documented command that is not in the checkout. Check the spelling and starting directory. Quoted paths and shell variables are not resolved.
- `MissingTestPath` names a literal [test selection](../.agents/skills/tests/guides/selections.blood) or Blood script path. Check capitalization and the starting package. The reader understands a leading `cd .agents/skills`, not arbitrary shell navigation.
- `NativeTape` names a [generated test file](../tests/readiness/installation_comparison/generated.blood) selected directly or by directory with `--engine native`. Leave engine selection automatic for generated examples, as in the [handover checks](readiness.md#maintain-support). Forcing native can refuse a `std.Tape` test on a compiler that requires the VM. Run the state model separately with `--engine native` when native evidence is required.
- `UnknownCommand` names a [literal CLI example](../.agents/skills/tests/guides/calls.blood) without an exact command heading. Compare `./openmsp methods --json` on the matching trusted build with the [reference](reference.md). `InvalidJson` numbers examples in reading order on that page, including JSON fences and recognized single-quoted CLI bodies. A call needs a JSON object.
- `Missing process` names an entry in the [CLI help source](../adapters/console.blood) without a row in the [process table](runtime.md#choose-a-process). Check arguments and output streams against the executable separately.

These are text checks, **not execution of the examples**. The [pinned shared-root Bash check](toolchain.md#when-a-root-has-to-be-shared) is the only example the guide tests execute, and only on Unix. The checker itself and the wider contributor suite are executable code. Record a separate result for each [authorized walkthrough](verification/guides.md#record-a-walkthrough).

## Manage the build cache

A new worktree starts with a fresh compiler store. Leave several GiB free for the first full build. Blood keeps a store per checkout and shares compiled objects across checkouts. Removing a Git worktree leaves its store on disk.

Use the default [Blood cache](https://github.com/anomalyco/blood/blob/v0.0.30/docs/compiler-workflow.md#the-cache) unless you need a different disk. If Blood reports a cache inside the checkout, clear `BLOOD_CACHE_DIR` or set it to a private absolute path outside your worktrees. The default limit of 10 GiB applies to the shared objects. Separate stores can use more space.

To preview a smaller cache, finish other Blood builds and tests, then run this command from the package you want to inspect.

```sh
blood cache prune --max-gb 1 --dry-run
```

The preview removes nothing. The size is an example, in GiB. Omitting `--dry-run` can evict objects shared by other worktrees as well as files from this package’s store. Running a prune during a build can interrupt it. If that happens, wait for the prune to finish, fetch the locked packages again and restart the check.

## Diagnose setup

- If the wrong compiler runs, check `command -v blood` or `(Get-Command blood).Source`. Run `blood --version` in both package directories. The build expects 0.0.30.
- If the linker cannot find OpenSSL, check `LIBRARY_PATH` on macOS and `$env:LIB` on Windows. Keep the CLI and libraries from one installation; on Windows keep the x64 static MD libraries together. Confirm `openssl version -a` satisfies the [native prerequisites](transport.md#dependencies).
- A failed post-quantum handshake is a failed prerequisite. Keep the [transport policy](transport.md) intact. A local demo can use loopback. Remote endpoints require the configured mutually authenticated profile.
