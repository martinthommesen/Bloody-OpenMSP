# Stage and check a local Linux build

Use a trusted Linux x86-64-v3 host and synthetic data. This pre-alpha exercise runs local owner commands without a listener, service manager or compiler on the receiving host. Distribution qualification and system library installation are outside its scope. Links in the packaged copy refer to the source checkout.

## Stage on the build host

Use an unprivileged account, a clean Git checkout and the [pinned build environment](../development.md). Build and test `./openmsp` from that revision. The [staging tool](../../.agents/skills/guide-setup/stage_native.blood) needs Git, GNU binutils and coreutils in `/usr/bin`, system tzdata and a private local executable filesystem. Keep the checkout and destination under your exclusive control for the whole run.

The staged executable runs with an empty environment. Install its libraries in the system loader's search path, including libpq when linked. The [runtime check](verify-runtime.md) needs writable space under `/tmp` for a private directory and a disposable encrypted store. It uses synthetic records and generates its own key.

Obtain the 64 lowercase hex digits of the approved executable's SHA-256 from your trusted build record. A digest calculated from an unreviewed download cannot establish its origin. Set `APPROVED_SHA256` to that value. Run from the checkout root in Bash.

```bash
set -euo pipefail
umask 077
parent=$(mktemp -d "$HOME/openmsp-stage.XXXXXXXX")
release="$(realpath "$parent")/release"
blood run .agents/skills/guide-setup/stage_native.blood -- "$release" "${APPROVED_SHA256:?select the approved build}"
```

Before writing `SHA256SUMS`, the stager runs three commands from the new directory. Each has a 30-second timeout. The stager captures the output and stops at the first failure.

1. `./openmsp methods --json` must identify `CreateTenant` and `UpsertBusinessCalendar` as writes.
2. `./openmsp verify-runtime` must exit 0 with only `{"ready":true}` and one newline on standard output. Standard error must be empty. This checks the Oslo clock transition, a store write, readback and cleanup.
3. `./openmsp verify-runtime extra` must exit 1 with empty standard output and only `{"status":400,"code":"invalid_argument","message":"verify-runtime takes no arguments"}` and one newline on standard error.

Require the stager to exit zero and print just the SHA-256 of `SHA256SUMS` on one line. Retain it independently with the approved binary digest, source revision and build records. The directory contains only `openmsp`, `INSTALL.md` (this guide), `LICENSE`, `package.blood`, `package.lock`, `RELEASE.json` and `SHA256SUMS`. Keep keys, stores, backups and local settings outside this directory. The release record names the source checkout and direct ELF dependencies. It cannot prove which sources produced an executable. Checksums do not sign a release.

Staging requires a new absolute directory under a canonical mode 0700 parent. It refuses any existing output, even an empty directory. Use regular files with one link, a dynamically linked executable up to 256 MiB and system library names without embedded search paths. Each accompanying file, including the generated `RELEASE.json`, must fit in 1 MiB.

If a check fails or the process stops, leave the incomplete directory alone. Correct the cause and retry with a new name. Only use a release with an independently retained checksum from a completed run.

After an interruption or a failed runtime check, a temporary directory can remain under `/tmp`. Confirm its ownership and contents before removing anything. Never clear a shared temporary directory.

## Verify without Blood

On the receiving host match the tested build's CPU features and runtime. Provision the ELF loader, a threaded OpenSSL 3.x installation at version 3.5 or later, the other direct libraries in `RELEASE.json` and their dependencies. Include libpq when linked. Linux reads named zones from system tzdata. Use an unprivileged account, Bash, coreutils and jq. Keep the files together in a new private directory on a trusted local filesystem that permits execution. Preserve the modes.

Start a clean Bash shell without credentials or shell tracing. Set `release` to the absolute directory and `MANIFEST_SHA256` to the separately saved digest. Verify before executing the copy.

```bash
set +x
set -euo pipefail
umask 077
unset OPENMSP_DB OPENMSP_SECRET OPENMSP_KEYS key
test ! -L "${release:?select the release directory}"
cd -- "$release"
test "$EUID" -ne 0
test -O .
directory_mode=$(stat -c %a .)
test "$directory_mode" = 700
shopt -s dotglob nullglob
files=(*)
test "${#files[@]}" = 7
for name in openmsp INSTALL.md LICENSE package.blood package.lock RELEASE.json SHA256SUMS; do
  test -f "$name" && test ! -L "$name" || exit 1
  test -O "$name"
  metadata=$(stat -c %h:%a -- "$name")
  mode=600
  if test "$name" = openmsp; then mode=700; fi
  test "$metadata" = "1:$mode"
done
[[ ${MANIFEST_SHA256:?use the trusted manifest digest} =~ ^[0-9a-f]{64}$ ]]
printf '%s  SHA256SUMS\n' "$MANIFEST_SHA256" | sha256sum --check --strict -
sha256sum --check --strict SHA256SUMS
cat RELEASE.json
```

Compare the source revision and library list with the intended deployment. Stop on a mismatch. Only after both match, check the command registry and [verify the installed release](verify-release.md) on the receiving host. Stay in the directory you just checked. The release check needs the running executable's identity through `/proc/self/exe`.

```bash
env -i ./openmsp methods --json | jq -e 'any(.[]; .name == "CreateTenant" and .write)'
env -i ./openmsp verify-release --expect "$MANIFEST_SHA256"
env -i ./openmsp verify-runtime
```

Expect `true` from the registry check. The release command checks the installed files and runs the [runtime check](verify-runtime.md). Require `ready` to be true and `release_sha256` to match the digest you brought from the build host. The separate runtime command must print only `{"ready":true}`. Each command must exit zero with empty standard error.

A missing library or a filesystem mounted without execution permission can prevent startup even when every checksum matches. Staging establishes behavior only on the build host.

## Rehearse a closed-store restore

Stay in the verified release directory. Use only a new private directory on local storage with SQLite locking. This disposable example keeps a temporary key in the current shell. Closing the shell loses access to the copies. For any retained store arrange independent key custody before initialization. Keep tracing off.

```bash
lab=$(mktemp -d "$HOME/openmsp-check.XXXXXXXX")
lab=$(realpath "$lab")
mkdir "$lab/live" "$lab/backup" "$lab/restored"
key=$(env -i ./openmsp generate-key)
db="$lab/live/openmsp.db"
local_openmsp() {
  OPENMSP_SECRET="$key" OPENMSP_DB="$db" ./openmsp "$@"
}
local_openmsp init-store | jq -e '.initialized and .ready'
local_openmsp status | jq -e '.ready'
local_openmsp call CreateTenant '{"slug":"acme","display_name":"Acme"}'
local_openmsp call UpsertBusinessCalendar '{"tenant_id":"acme","name":"Oslo","iana_timezone":"Europe/Oslo"}'
local_openmsp call ListBusinessCalendars '{"tenant_id":"acme"}' | jq -e '.calendars | length == 1 and .[0].iana_timezone == "Europe/Oslo"'
checkpoint=$(local_openmsp verify-store | jq -er '.snapshot_id | select(test("^[0-9a-f]{64}$"))')
live_files=("$lab/live/"*)
test "${#live_files[@]}" = 1
cp -- "$db" "$lab/backup/openmsp.db"
db="$lab/restored/openmsp.db"
cp -- "$lab/backup/openmsp.db" "$db"
local_openmsp verify-store --expect "$checkpoint"
local_openmsp status | jq -e '.ready'
local_openmsp call ListBusinessCalendars '{"tenant_id":"acme"}' | jq -e '.calendars | length == 1 and .[0].iana_timezone == "Europe/Oslo"'
unset key
unset -f local_openmsp
```

The commands reopen the store between calls. Expect the restored snapshot ID and one Oslo calendar. Only this single-user exercise copies a closed, standalone database. For an occupied installation, stop all writers and workers, account for sidecars and follow [store recovery](../store-recovery.md). Preserve the original database, matching build, original key and trusted pre-copy checkpoint. Never initialize a replacement after a failed start or missing mount. Stage upgrades separately and remove only verified, unused program directories.

## Check the stager

From the checkout root run the [native examples and finite model](../../.agents/skills/guide-setup/native_stage_model.blood).

```sh
cd .agents/skills
blood test guide-setup/native_stage_model.blood --engine native
```

Require a nonempty exhaustive `Proved` result for each of the three staging models on Linux.

* The image model covers nine sample images and three digest choices, with 27 states and 324 edges. Only matching, approved ELF64 little-endian x86-64 executable and PIE headers pass the admission check.
* The path model covers unused, partial and issued directories, with three states and 18 edges. It checks installation, failed startup, timeout and retry at another location against temporary files. A child marked as timed out must fail staging even if it reports exit code zero and prints the expected registry. A 1 MiB release record fits. One extra byte must stop staging before it creates a directory. Attempts at an occupied destination must leave the old executable and manifest status intact.
* `RuntimeModel` covers two runtime commands and eleven outcomes per command, with 22 states and 242 edges. Each action selects a new outcome or repeats one. Only the exact pair can pass. Missing or incorrect output, mixed streams, trailing text, a missing newline, a reversed exit code or exit 2, a signal, a timeout or a failed launch must stop the sequence. A fresh attempt can succeed.

The Linux staging tests use real filesystem calls and synthetic process results. They check that a timeout on the first runtime command or an incorrect usage error leaves no manifest and blocks reuse of the directory. The models exclude the loader, concurrent filesystem changes, power loss and release origin. [Stage the real build](#stage-on-the-build-host) separately.
