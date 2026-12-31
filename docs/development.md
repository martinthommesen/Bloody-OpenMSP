# Develop OpenMSP on your computer

Use a personal checkout, a private scratch directory and synthetic data. Keep the repository on a local disk. Git applies [LF line endings](../.gitattributes) on every platform. Editors with [EditorConfig](../.editorconfig) use UTF-8, four spaces for Blood and two for YAML. The [CI jobs](../.github/workflows/blood.yml) use the same compiler and run the same application and skill suites.

Put Git on `PATH` so the contributor tests can create temporary checkouts. Check `git --version` in your build shell. All three hosts require a [threaded build](transport.md#dependencies) of OpenSSL 3.5 or later in the 3.x series. Use the default provider, CLI and matching development libraries.

| Host | Prerequisites | Install Blood 0.0.23 |
| --- | --- | --- |
| Linux x86-64 | x86-64-v3 CPU, glibc 2.27+, Clang 16+, OpenSSL development headers and libpq 17 or 18 development files | [Private Linux setup](toolchain.md) |
| [macOS 15+](https://github.com/anomalyco/blood/blob/v0.0.23/docs/targets.md) on Apple Silicon | Xcode Command Line Tools with Clang 16+ and Homebrew’s `openssl@3`. Check the selected version with `openssl version`. | [macOS setup](#macos) |
| Windows x64 | Windows 10 or 11, PowerShell 7.4+, LLVM 16+, Visual Studio C++ Build Tools, Windows SDK and the x64 static OpenSSL libraries for the dynamic C runtime (MD) | [Windows setup](#windows) |

On Linux and macOS, the [native archive test](../tests/state/native_archives.blood) runs `shasum`. The macOS setup also uses it to verify the download.

[Blood on Windows](https://github.com/anomalyco/blood/blob/v0.0.23/docs/windows-bootstrap.md) is experimental upstream. Use native x64 tools. Windows builds and tests [target x86-64-v3 by default](https://github.com/anomalyco/blood/blob/v0.0.23/docs/blood-defaults.md#cpu). We have no CI result for Intel Macs or native Windows on Arm.

Quote paths you pass to a shell. On macOS and Windows, CI builds from a checkout named `OpenMSP 東京` to exercise spaces and non-ASCII characters. Linux uses the default checkout path.

If you already set up this computer, [reuse the installation](#use-an-existing-installation) or [choose a focused test](#choose-tests-while-editing).

For the frontend migration, [compare the Blood Web requester views](blood-web.md) on the synthetic demo.

For a new installation, start in a fresh shell. These commands isolate Blood from other installations, verify the [release](https://github.com/anomalyco/blood/releases/tag/v0.0.23) and change only the current shell's search paths. They need space for an archive of at most 160 MiB, an expanded toolchain of at most 288 MiB and several GiB for compilation. Start over in a new directory if verification fails.

## macOS

Open a native Bash shell. Check that `uname -sm` prints `Darwin arm64`. If it reports `x86_64` on an Apple Silicon Mac, quit the terminal and reopen it without Rosetta. Run `xcode-select --install` if needed and `brew install openssl@3` once. Check `clang --version`. Keep the Homebrew OpenSSL command and libraries together. The built-in TLS command may point to a different implementation.

```bash
set -euo pipefail
umask 077
test "$(uname -sm)" = "Darwin arm64" || { echo 'Use a native arm64 shell on Apple Silicon.' >&2; exit 1; }
test "$EUID" -ne 0 && test "$UID" = "$EUID" || { echo 'Use an unprivileged account.' >&2; exit 1; }
unset BLOOD_TOOLCHAIN BLOOD_STD_STORE
export BLOOD_TOOLCHAIN_AUTO=0
temp=${TMPDIR:-/tmp}
root=$(mktemp -d "${temp%/}/openmsp.XXXXXXXX")
archive=blood-0.0.23-macos-arm64.tar.gz
(
  cd "$root"
  curl --disable --fail --show-error --silent --location --proto '=https' \
    --connect-timeout 20 --max-time 240 --retry 2 --max-filesize 167772160 \
    --output "$archive" "https://github.com/anomalyco/blood/releases/download/v0.0.23/$archive"
  echo "f211878a859e2c230a952092a10b07979783afc18d68ab321f4ea927c3e34355  $archive" | shasum -a 256 --check
  expanded=$(gzip -dc "$archive" | head -c 301989889 | wc -c)
  test "$expanded" -le 301989888
  mkdir tools
  tar -xzf "$archive" -C tools
  bad=$(find -P tools \( ! -user "$(id -un)" -o ! \( -type d -o -type f \) \
    -o \( -type f ! -links 1 \) -o \( -type d ! -perm 0700 \) \
    -o \( -type f ! -perm 0600 ! -perm 0700 \) \) -print)
  test -z "$bad" && test -f tools/std-store/sysroot.k2 || exit 1
  test -f tools/blood && test -x tools/blood || exit 1
  test -f tools/blood-dev && test -x tools/blood-dev || exit 1
)
ssl=$(brew --prefix openssl@3)
export PATH="$root/tools:$ssl/bin:$PATH"
export LIBRARY_PATH="$ssl/lib${LIBRARY_PATH:+:$LIBRARY_PATH}"
test "$(command -v blood)" = "$root/tools/blood"
test "$(command -v openssl)" = "$ssl/bin/openssl"
blood --version
openssl version
```

### macOS OpenSSL in CI

Homebrew is for local setup only; CI does not use Homebrew. The [macOS job](../.github/workflows/blood.yml) uses the GitHub runner’s trusted Apple system tools under `/usr/bin:/bin:/usr/sbin:/sbin` (including `/usr/bin/clang`, `/usr/bin/make`, `/usr/bin/perl`, `/usr/bin/otool`, `/usr/bin/curl`, `/usr/bin/tar`, `/usr/bin/gzip` and `/usr/bin/shasum`) plus private Blood and OpenSSL paths. It invokes `/usr/bin/clang` explicitly for the probe; the runner’s Apple toolchain version remains a trusted-runner assumption. The job builds [OpenSSL 3.5.10](https://github.com/openssl/openssl/releases/tag/openssl-3.5.10) from the 1 December 2026 release archive in a private directory. It checks the compressed bytes against SHA-256 `809c73022dfbda5dc7c6c6908cb838d59cbbace61c02f4e6b5cbf0b3c456ca03` before extraction. A failed check stops the job.

Before running Blood, CI selects the private CLI on `PATH` and only that installation’s `lib` directory on `LIBRARY_PATH`. It checks the configuration file, both library links and the exact CLI and runtime versions. A Clang probe imports a symbol from each library. The probe, `libssl` and the CLI must name the same private `libssl.3.dylib` and `libcrypto.3.dylib` in `otool -L`. The setup step rejects all 13 OpenSSL and dyld override variables before Blood runs: `OPENSSL_CONF`, `OPENSSL_CONF_INCLUDE`, `OPENSSL_MODULES`, `OPENSSL_ENGINES`, `DYLD_LIBRARY_PATH`, `DYLD_FALLBACK_LIBRARY_PATH`, `DYLD_FRAMEWORK_PATH`, `DYLD_ROOT_PATH`, `DYLD_VERSIONED_LIBRARY_PATH`, `DYLD_VERSIONED_FRAMEWORK_PATH`, `DYLD_INSERT_LIBRARIES`, `DYLD_IMAGE_SUFFIX` and `DYLD_FALLBACK_FRAMEWORK_PATH`. Before the CLI smoke test, CI repeats the same 13-variable guard, checks the built `openmsp` executable with `otool -L`, then runs `./openmsp methods --json` under `env -i` with `DYLD_PRINT_LIBRARIES=1`. It canonicalizes expected and observed directories, preserves whole paths including spaces, and requires the loaded `libssl.3.dylib` and `libcrypto.3.dylib` to be exactly those private paths. From the loader log it selects every `libssl.*` and `libcrypto.*` path, ignores only the exact Apple system transitive paths `/usr/lib/libssl.48.dylib` and `/usr/lib/libcrypto.46.dylib`, and refuses any other additional SSL/crypto path, including matching Apple basenames elsewhere, other versions and unversioned names. On failure, the final step writes a fixed label for the failing check to stderr and exits 1; loader-log read failure, missing or unrecognized selection, incomplete selection and excess selection have distinct fixed labels. It never prints paths, environment values, tool stderr or log contents.

To refresh the pin in a pull request, take these steps.

1. Choose a supported 3.5 LTS patch on the [OpenSSL downloads page](https://openssl-library.org/source/). Review its release notes and immutable release assets. Verify the signature of the named release tarball with a trusted OpenSSL signing key. Compare the output of `shasum -a 256` on the tarball with both the published SHA-256 and the GitHub release asset digest. The automatically generated source snapshots have different digests.
2. Update the version, release date and digest in the job and this guide. Check that the archive fits the 64 MiB download and 512 MiB expansion limits. Review the Darwin build options, default configuration and library names. Keep the expected checksum in the workflow.
3. Review the actual setup and final checks before updating the [fixture](../tests/state/macos_openssl.blood). Its two normalized digests cover the setup section beginning at `ssl="$root/openssl"` and the final application section, with ten spaces of YAML indentation removed and no trailing newline. Update the sample release data and the reviewed digests together. Run the focused `blood test tests/state/macos_openssl.blood --engine native`; before CI also run `blood test tests/state/macos_openssl.blood tests/state/native_archives.blood tests/state/native_selection.blood --engine native`.
4. Require a nonempty exhaustive `Proved` result on Linux or macOS. The fixture unsets all 13 OpenSSL and dyld override variables plus `LD_LIBRARY_PATH` before each synthetic case; the `.Inherited` cases export inert values inside the child before that clean-up. Across 19 states and 361 transitions only the complete matching installation passes. A setup model across 15 states and 225 transitions rejects every one of the 13 overrides before Blood, and a runtime model across 38 states and 1,444 transitions validates exact exit status, empty stdout and fixed diagnostics for every case: it rejects wrong `LIBRARY_PATH`, missing expected or linked paths, link query failure, malformed, missing, extra or duplicate link and loaded selections, canonicalization failures, mismatched loaded images, failing CLI observation and every override, accepting only exact, canonical alias and clean inherited output with empty stderr. Accepted observations cover private-only images and the exact Apple system LibreSSL pair; matching Apple basenames elsewhere, foreign other-version libraries and unversioned extras are refused. The test uses a tiny local archive, inert files and simulated version, load-path and loader output. Windows checks the reviewed scripts only. Confirm the actual source build, transport tests and final loader observation on the Apple Silicon runner and check all three CI jobs.

## Windows

Install Git for Windows, the **Desktop development with C++** workload, an x64 Windows SDK and LLVM. Put `git.exe`, `clang.exe` and `lld-link.exe` on `PATH`.

Install a full x64 OpenSSL development kit at version 3.5 or newer in the 3.x series. The [OpenSSL wiki lists Windows distributions](https://github.com/openssl/openssl/wiki/Binaries). Check for `bin\openssl.exe` and both static MSVC libraries, `libssl_static.lib` and `libcrypto_static.lib`, built for the dynamic C runtime (MD). Blood isolates the environment of pure tests. Linking OpenSSL statically keeps those tests independent of the host DLL search path.

The setup looks for the first complete kit in `OpenSSL`, then `OpenSSL-Win64` under Program Files. It checks `lib\VC\x64\MD`, then `lib`, for both libraries together. For a custom installation, set `$env:OPENSSL_ROOT_DIR` to the folder containing `bin` and `lib`. This selects only that installation. If the path is wrong, correct it or clear the override with `$env:OPENSSL_ROOT_DIR = $null` before retrying.

Use PowerShell 7.4 or newer from the x64 developer environment. Check `clang --version` and `lld-link --version`. The archive includes `bdev.exe` alongside the compiler. Avoid running these steps as Administrator.

```powershell
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
if ([Runtime.InteropServices.RuntimeInformation]::OSArchitecture -ne 'X64') { throw 'Use an x64 host' }
if (!$env:VCToolsInstallDir -or $env:VSCMD_ARG_TGT_ARCH -ne 'x64') {
  $vswhere = "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe"
  $vs = & $vswhere -latest -products '*' -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath
  if (!$vs) { throw 'Install the Visual Studio C++ desktop workload and an x64 Windows SDK' }
  Import-Module "$vs\Common7\Tools\Microsoft.VisualStudio.DevShell.dll"
  Enter-VsDevShell -VsInstallPath $vs -Arch amd64 -HostArch amd64 -SkipAutomaticLocation | Out-Null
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
$archive = Join-Path $tools 'blood-0.0.23-windows-x86_64.zip'
$url = 'https://github.com/anomalyco/blood/releases/download/v0.0.23/blood-0.0.23-windows-x86_64.zip'
curl.exe --disable --fail --show-error --silent --location --proto '=https' --connect-timeout 20 --max-time 240 --retry 2 --max-filesize 167772160 --output $archive $url
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $archive).Hash -ne '5db3eb5c56217271f373b0000e5e6f8943a2eb22bf043af9d9da8aa95a2869dc') { throw 'Wrong Blood archive' }
$zip = [IO.Compression.ZipFile]::OpenRead($archive)
try {
  if (($zip.Entries | Measure-Object Length -Sum).Sum -gt 288MB) { throw 'Oversized Blood release' }
} finally { $zip.Dispose() }
[IO.Compression.ZipFile]::ExtractToDirectory($archive, $tools)
foreach ($part in 'bin\blood.exe','bin\bdev.exe','share\blood\std-store\sysroot.k2') {
  if (!(Test-Path -LiteralPath (Join-Path $tools $part) -PathType Leaf)) { throw "Missing $part" }
}
$ssl = $null
$roots = if ($env:OPENSSL_ROOT_DIR) { $env:OPENSSL_ROOT_DIR } else { "$env:ProgramFiles\OpenSSL", "$env:ProgramFiles\OpenSSL-Win64" }
foreach ($root in $roots) {
  if (!(Test-Path -LiteralPath "$root\bin\openssl.exe" -PathType Leaf)) { continue }
  $base = (Get-Item -LiteralPath $root).FullName
  foreach ($dir in 'lib\VC\x64\MD','lib') {
    $lib = Join-Path $base $dir
    if ((Test-Path -LiteralPath "$lib\libssl_static.lib" -PathType Leaf) -and
        (Test-Path -LiteralPath "$lib\libcrypto_static.lib" -PathType Leaf)) {
      $ssl = $base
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
blood --version
openssl version
```

## Use an existing installation

Keep the paths from a successful setup if you plan to open another terminal. Use only your own verified installation on a private local disk. Temporary directories can disappear. If a path has disappeared, changed owners or been replaced, repeat setup in a new directory.

| Host | Record after setup | In the new shell |
| --- | --- | --- |
| Linux | `$tools` and the directory containing `pg_config` | Set `tools` to the Blood directory and run `export PATH="$tools:$PATH"`. If you use private libpq development files, put the trusted `pg_config` directory back on `PATH`. Repeat the [libpq checks](toolchain.md#install-in-a-private-directory) to set `LIBRARY_PATH` for the linker. |
| macOS | `$root` | Set `root` to that directory. Run `ssl=$(brew --prefix openssl@3)`, then `export PATH="$root/tools:$ssl/bin:$PATH"` and `export LIBRARY_PATH="$ssl/lib${LIBRARY_PATH:+:$LIBRARY_PATH}"`. |
| Windows | `$tools`, `$ssl` and `$lib` | Open x64 Developer PowerShell 7.4+ and set the three variables to those paths. Run `$env:PATH = "$tools\bin;$ssl\bin;$env:PATH"` and `$env:LIB = "$lib;$env:LIB"`. |

Clear any `BLOOD_TOOLCHAIN` and `BLOOD_STD_STORE` overrides in this shell. Set `BLOOD_TOOLCHAIN_AUTO` to `0`. Confirm the compiler path with `command -v blood` or `(Get-Command blood).Source` before running it. Then [check the selected tools](#check-the-selected-tools) from the checkout root. The same compiler works across Git worktrees. Each worktree needs its own package check.

## Check the selected tools

Once Blood and Clang can compile a script, check your shell from the checkout root. This command works in Bash, Zsh and PowerShell.

```sh
blood run .agents/skills/guide-setup/doctor.blood
```

The [diagnostic](../.agents/skills/guide-setup/doctor.blood) reads the compiler version required by both packages. It checks the version commands for Blood, Clang and OpenSSL on `PATH`. On Windows it also checks `lld-link` and looks for the x64 SDK, runtime and OpenSSL library filenames on `LIB`. The check never installs tools or edits shell settings.

| Symptom | What to do |
| --- | --- |
| The script cannot start | Check `blood --version` and `clang --version`. Run the setup for this shell first. |
| macOS reports the wrong OpenSSL | Put Homebrew’s `openssl@3` bin directory first on `PATH`. Keep its library directory on `LIBRARY_PATH`. |
| Windows reports missing libraries | Use the x64 developer shell. Add the OpenSSL directory containing the two static MD libraries to `LIB`. |
| A tool failed to print its version | Run its version command directly in the same shell. Use `openssl version` for OpenSSL and `--version` for the others. |

Then run `blood run .agents/skills/check.blood -- host`. Only the native checks establish that the toolchain links and the selected libraries work. A successful version check alone cannot verify the ABI, architecture or runtime library search path.

## Build and test

After selecting Blood, run the same [check command](../.agents/skills/check.blood) from the checkout root in Bash or PowerShell. The first fetch needs network access. Stop any running development binary before replacing it on Windows.

```sh
blood run .agents/skills/check.blood
```

A successful run prints the native state results, the full suite results and the contributor tool results. Each summary should show zero failed, refused and skipped tests. The full suite includes generated tests that use the VM. A failed command stops the run. Follow the last printed package path and command to reproduce it, then run the check again. If a lockfile changed, inspect the diff first.

| To check | Run from the checkout root |
| --- | --- |
| Native TLS, time zones, installation and database behavior | `blood run .agents/skills/check.blood -- host` |
| Application types, [module boundaries](architecture.md#module-boundaries), lint, state models, full suite, build and CLI store check | `blood run .agents/skills/check.blood -- app` |
| [Contributor tool](../.agents/skills/package.blood) types, lint, native tests and build | `blood run .agents/skills/check.blood -- skills` |

See [editor setup and debugging](editors.md) for optional VS Code tasks, language support and caller lookup.

The default runs `app` and then `skills`. Use `host` for a shorter installation check. Those tests also run in the full application suite. To inspect the underlying commands and the limits of the proofs, see [verification](verification.md).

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

The first command lists the model without running it. Blood 0.0.23 rejects `--list` combined with `--engine`. The second command explores the model. The third runs the order scenarios and models with automatic engine selection. Check the test names and the executed and cached counts. A refusal leaves the selected tests unchecked.

Run `blood test --last` in the same package to read the previous report. After a fix, `blood test --failed` reruns just those failures. Save the failing command and any [replay token](verification.md) before starting another selection.

Pointing `blood test` at an implementation file can select many callers. If Blood refuses a selection over 500 tests, choose a test file or directory. To inspect the wider set first, run `blood test domains/orders/decision.blood --all-reaching --list`. Use the [verification guide](verification.md#what-the-proofs-cover) for other areas. Run [both packages](#build-and-test) before submitting.

## Verify the local binary

The application check runs [a disposable store exercise](../.agents/skills/guide-setup/try_store.blood) after building. To repeat just this step, leave the binary in the checkout root and run this command there in Bash or PowerShell.

```sh
blood run .agents/skills/guide-setup/try_store.blood
```

Each command starts a new copy of the local executable. The exercise creates a random key, initializes a new store, checks readiness, registers Acme and submits the same ticket twice. It checks that the receipt matches and that reopening the store yields one `INC-1`, including the quotes and non-ASCII text in the title. It then verifies the company audit chain and the whole store. Look for `CLI store check passed`.

The check then creates a separate store. It links two possible causes to one incident and a corrective change to one of the problems. Each command reopens the store. Look for `CLI problem link check passed` and a report with four work items and three links. The check reads both ends of each link before and after replaying the three writes.

Each exercise uses a fresh working directory. The first database name includes spaces and Unicode characters. The child processes receive their own environment and never use your existing database or application credentials. The check removes the directory on normal exit. If a step fails, note its name and check the executable, libraries and temporary directory before rerunning.

## Try a private store in PowerShell

After [Windows setup](#windows), [build the application](#build-and-test) to create `.\openmsp.exe` in the checkout root. Use PowerShell 7.4 or newer in that directory. This is the [Bash walkthrough](../README.md#try-a-private-local-database) with native Windows paths and JSON arguments. Work in a fresh shell on a local volume. The example creates its own temporary store. Local `call` has owner authority.

```powershell
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
$store = [IO.Directory]::CreateTempSubdirectory('openmsp-store-')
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

Run from the checkout root. When packaging a binary separately, copy [resources/zoneinfo.zip](../resources/README.md) under `resources` in the working directory. This supplies named time zones without a separate system installation. A missing or changed archive stops operations that need those clocks. UTC needs no archive.

Use a local NTFS directory for disposable stores. The [pinned database library](https://github.com/anomalyco/blood/blob/v0.0.23/pkg/bsqlite/README.md) holds an exclusive Windows writer lease until the connection closes. Close other database handles before reopening a store in a different tool. On a busy response, wait and retry the same command with the same key.

## Check a proposed Windows artifact

From a trusted checkout, run the [layout test](../tests/windows_artifact.ps1) with PowerShell 7.4+ and no compiler. It checks the [clock adapter's pin](../adapters/clock/portable.blood) and the Oslo entry in the source archive, then uses tiny inert files in temporary directories. Only `ready` and `recovered` should be true. A mismatch exits nonzero. The test never runs an executable from the layout.

```powershell
pwsh -NoProfile -NonInteractive -File tests/windows_artifact.ps1 -SelfTest
```

The proposed application directory contains `SHA256SUMS` and exactly the four files below. List them in this order in the manifest. Use one lowercase SHA-256 digest, two spaces, the exact path and LF per line. Use UTF-8 without a byte order mark.

| Path | Expected bytes |
| --- | --- |
| `INSTALL.md` | [Windows setup and calendar exercise](windows-install.md) |
| `LICENSE` | [Project license](../LICENSE) |
| `openmsp.exe` | Windows binary matching an independently trusted build digest |
| `resources/zoneinfo.zip` | [Pinned archive](../resources/README.md), unchanged |

For a future candidate, use a private local directory and stop any writers. Supply its absolute path as `$stage` and the expected executable digest from the build record as `$sha256`. Use the matching source revision. The check reads the directory without extracting anything or changing files.

```powershell
pwsh -NoProfile -NonInteractive -File tests/windows_artifact.ps1 -Root $stage -ExecutableSha256 $sha256
```

This verifies layout and bytes only. Before claiming installation support, verify the archive digest independently and run [the release exercise](windows-install.md) on the exact artifact and named Windows version, build and architecture. The [host model](../tests/state/windows_artifact.blood) pins the fixture script. Review changes before updating its digest.

## What CI verifies

macOS and Windows run each selection above. Linux checks each package directly with the pinned compiler. The [contributor model](../.agents/skills/guide-setup/check_model.blood) checks both executable suffixes, all four selections, a clean run and every possible failed step across 64 states and 644 transitions. Simulated process failures test when the sequence stops. The [store model](../.agents/skills/guide-setup/store_model.blood) runs the nine stages with simulated processes across 36 states and 144 transitions. At each step it checks success, empty output, a wrong result and a failed command. All three CI jobs exercise real processes after the build.

The [host selection model](../tests/state/native_selection.blood) exercises the macOS setup in Bash on Linux and macOS. Five cases cover the architecture and account checks. On Windows it exercises PowerShell against eight synthetic OpenSSL layouts, including a missing custom path and static libraries split across folders. It never runs a fixture executable.

The [release model](../tests/state/native_archives.blood) runs the reviewed archive checks with a disposable tar file on macOS and Linux and a ZIP file on Windows. Seven states and 49 transitions cover the accepted tree, a wrong digest, excessive expansion, a missing tool or store and a directory in place of the compiler. The [Linux model](../tests/state/toolchain.blood) also checks twelve ownership and mode scenarios over 144 transitions. Both models require a nonempty exhaustive result. The real release and the ABI are exercised separately by each build job.

A new commit on a pull request supersedes that request’s earlier Blood run. Each push to `main` has an independent run.

## Verify a guide

Run `blood run .agents/skills/check.blood -- skills` from the checkout root. For a shorter edit cycle, use these commands in Bash or PowerShell from a new shell at the root.

```sh
cd .agents/skills
blood pkg fetch
blood test tests/guides --engine native
```

The [reader test](../.agents/skills/tests/guides/checkout.blood) follows local Markdown links from [the README](../README.md). Link a new page under `docs/` from a guide that readers can already find. Recheck links to a renamed file or heading. A path must match the on-disk spelling, even on a case-insensitive volume. A failed JSON check names the page and counts its `json` blocks starting at one.

A `MissingTestPath` finding names a path in a `blood test` example. Check spelling, capitalization and the package directory. Show a switch to the contributor package with `cd .agents/skills` in the same block. The [command check](../.agents/skills/tests/guides/selections.blood) reads literal paths before the first option in code spans and shell blocks. It stops at shell expressions and quoted paths and skips the rest of a block after an unrecognized directory change. Run the example yourself to verify which tests Blood selects.

An `UndocumentedState` finding means a file under `tests/state/` has no link from the [verification guides](verification.md). Add the link where the guide explains the behavior. A link to the immediate suite directory can cover a related group. The [index model](../.agents/skills/tests/guides/proof_index.blood) checks these choices across 28 states and 196 transitions.

The check reads Markdown in the working tree, including unstaged edits. It skips symbolic links, `bin` and hidden directories except the top-level `.agents` and `.github`. It uses [Blood's Markdown parser](https://github.com/anomalyco/blood/tree/v0.0.23/pkg/md) for paragraphs, headings, tables, images and references. The [model](../.agents/skills/tests/guides/model.blood) covers 88 states and 2,112 transitions, including a page that links only to itself.

Inspect unusual heading punctuation and raw HTML in the rendered page. The check uses letters, numbers, spaces, hyphens and underscores to derive anchors. It skips remote destinations and never runs example commands. Verify those separately with disposable inputs. For a command change, also run the [command reference test](../tests/state/reference.blood).

## Manage the build cache

A new worktree starts with a fresh compiler store. Leave several GiB free for the first full build. Blood keeps a store per checkout and shares compiled objects across checkouts. Removing a Git worktree leaves its store on disk.

Use the default [Blood cache](https://github.com/anomalyco/blood/blob/v0.0.23/docs/compiler-workflow.md#the-cache) unless you need a different disk. If Blood reports a cache inside the checkout, clear `BLOOD_CACHE_DIR` or set it to a private absolute path outside your worktrees. The default limit of 10 GiB applies to the shared objects. Separate stores can use more space.

To preview a smaller cache, finish other Blood builds and tests, then run this command from the package you want to inspect.

```sh
blood cache prune --max-gb 1 --dry-run
```

The preview removes nothing. The size is an example, in GiB. Omitting `--dry-run` can evict objects shared by other worktrees as well as files from this package’s store. Running a prune during a build can interrupt it. If that happens, wait for the prune to finish, fetch the locked packages again and restart the check.

## Diagnose setup

- If the wrong compiler runs, check `command -v blood` or `(Get-Command blood).Source`. Run `blood --version` in both package directories. The build expects 0.0.23.
- If the linker cannot find OpenSSL, check `LIBRARY_PATH` on macOS and `$env:LIB` on Windows. Keep the x64 static libraries and CLI from one installation. Confirm `openssl version -a` selects a threaded OpenSSL 3.5+ in the 3.x series with its default provider.
- A failed post-quantum handshake is a failed prerequisite. Keep the [transport policy](transport.md) intact. A local demo can use loopback. Remote endpoints require the configured mutually authenticated profile.
