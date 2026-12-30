# Stage and check a local Linux build

Use a trusted Linux x86-64-v3 host and synthetic data. This pre-alpha exercise runs local owner commands without a listener, service manager or compiler on the receiving host. Distribution qualification and system library installation are outside its scope. Links in the packaged copy refer to the source checkout.

## Stage on the build host

Use an unprivileged account, a clean Git checkout and the [pinned build environment](../development.md). Build and test `./openmsp` from that revision. The [staging tool](../../.agents/skills/guide-setup/stage_native.blood) needs Git, GNU binutils and coreutils in `/usr/bin`, system tzdata and a private local executable filesystem. Keep the checkout and destination under your exclusive control for the whole run.

The staged executable runs with an empty environment. Install its libraries in the system loader's search path, including libpq when linked. The [runtime check](verify-runtime.md) needs writable space under `/tmp` for a private directory and a disposable encrypted store. It uses synthetic records and generates its own key.

The [Linux CI job](../../.github/workflows/blood.yml) records the digest of its build, runs the local store and contributor checks, then stages that executable in a private runner directory. It compares the manifest receipt, files, executable, source revision, Linux target and libpq dependency. The job publishes no release.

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

Staging requires a new absolute directory under a canonical mode 0700 parent. It refuses any existing output, even an empty directory. Use regular files with one link, a dynamically linked executable up to 256 MiB and system library names without embedded search paths. If a check fails or the process stops, leave the incomplete directory alone. Correct the cause and retry with a new name. Only use a release with an independently retained checksum from a completed run.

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

Compare the source revision and library list with the intended deployment. Stop on a mismatch. Only after both match, check the command registry and repeat the [runtime check](verify-runtime.md) on the receiving host.

```bash
env -i ./openmsp methods --json | jq -e 'any(.[]; .name == "CreateTenant" and .write)'
env -i ./openmsp verify-runtime
```

Expect `true` from the registry check and `{"ready":true}` from the runtime check. A missing library or a filesystem mounted without execution permission can prevent startup even when every checksum matches. Staging establishes behavior only on the build host. The staging tool keeps child output private. If a direct check on the receiving host returns a fault, follow the [runtime recovery instructions](verify-runtime.md#diagnose-a-failed-check).

## Rehearse a closed-store restore

Can you tell which backup includes the last acknowledged work? All three copies in this exercise should report ready. One lacks a reply. Another has the reply and its audit history but lacks a later retry receipt.

Stay in the verified release directory. To rehearse from a checkout instead, use its root and the same tested executable throughout. Use one fresh, private Bash shell, local storage with SQLite locking and synthetic data only. Keep listeners, scheduled jobs and workers off. The commands run as the local owner and close the store between calls.

### Set up the trial

This example keeps a temporary key and checkpoints in the shell. Exiting loses access to the copies. For any retained store, protect the original key and the trusted checkpoints independently of the backups. Use a private host because the checkpoint passed to `--expect` can be visible to other local processes.

```bash
set +x
set +a
set -euo pipefail
umask 077
unset key OPENMSP_DB OPENMSP_SECRET OPENMSP_KEYS
shopt -s dotglob nullglob
lab=$(mktemp -d "$HOME/openmsp-check.XXXXXXXX")
lab=$(realpath "$lab")
mkdir "$lab/live" "$lab/backup" "$lab/restored"
key=$(env -i ./openmsp generate-key)
db="$lab/live/openmsp.db"
local_openmsp() {
  OPENMSP_SECRET="$key" OPENMSP_DB="$db" ./openmsp "$@"
}
save_cutoff() {
  pin=$(local_openmsp verify-store | jq -er '.snapshot_id | select(test("^[0-9a-f]{64}$"))')
  local files=("$lab/live/"*)
  test "${#files[@]}" = 1
  test "${files[0]}" = "$db"
  test -f "$db"
  test ! -L "$db"
  test ! -e "$lab/backup/$1.db"
  test ! -L "$lab/backup/$1.db"
  cp -- "$db" "$lab/backup/$1.db"
}
local_openmsp init-store | jq -e '.initialized and .ready'
local_openmsp status | jq -e '.ready'
local_openmsp call CreateTenant '{"slug":"acme","display_name":"Acme"}' >/dev/null
local_openmsp call CreateTenant '{"slug":"west","display_name":"West"}' >/dev/null
local_openmsp call CreateTenant '{"slug":"north","display_name":"North"}' >/dev/null
local_openmsp call UpsertBusinessCalendar '{"tenant_id":"acme","name":"Oslo","iana_timezone":"Europe/Oslo"}' >/dev/null
local_openmsp call ListBusinessCalendars '{"tenant_id":"acme"}' | jq -e '.calendars | length == 1 and .[0].iana_timezone == "Europe/Oslo"'
```

### Save three checkpoints

Acme gets a ticket and a public reply. West has no pending audit entries to seal. Its two different keys save separate receipts even though the second call leaves the journal unchanged. North stays in the directory without a separate partition. Keep the returned ticket and reply for comparison.

```bash
created=$(local_openmsp call CreateWorkItem '{"tenant_id":"acme","kind":"TROUBLE_TICKET","title":"Lost access","idempotency_key":"ticket-1"}')
local_openmsp call SealMerkleAnchor '{"tenant_id":"west","idempotency_key":"seal-0"}' | jq -e '.no_unanchored_entries'
save_cutoff ticket
ticket_pin=$pin

posted=$(local_openmsp call AppendTimelineEntry '{"tenant_id":"acme","work_item_id":"INC-1","body_md":"We are checking your connection.","visibility":"PUBLIC_REQUESTER","idempotency_key":"reply-1"}')
save_cutoff reply
reply_pin=$pin

local_openmsp call SealMerkleAnchor '{"tenant_id":"west","idempotency_key":"seal-1"}' | jq -e '.no_unanchored_entries'
save_cutoff latest
latest_pin=$pin
test "$ticket_pin" != "$reply_pin"
```

### Check each restored file

The function selects the copy only for the duration of the check. It first tries the latest checkpoint on both earlier copies. Require the specific snapshot mismatch. A missing file, a busy store or a wrong key would also fail. Before reading any customer records, verify the copy against its own original checkpoint.

```bash
check_cutoff() {
  local db="$lab/restored/$1.db" status=0 expected actual
  test ! -e "$db"
  test ! -L "$db"
  cp -- "$lab/backup/$1.db" "$db"
  local_openmsp status | jq -e '.ready'
  if [[ $1 != latest ]]; then
    local_openmsp verify-store --expect "$latest_pin" >"$lab/out" 2>"$lab/error" || status=$?
    test "$status" = 1
    test ! -s "$lab/out"
    jq -se 'length == 1 and (.[0] | .status == 409 and .code == "aborted" and
      .message == "store does not match the expected snapshot")' "$lab/error"
  fi
  local_openmsp verify-store --expect "$2" |
    jq -e --arg pin "$2" --argjson count "$3" '.snapshot_id == $pin and .partitions == 3 and .receipts == $count'
  local_openmsp call ListAuthorizedTenants '{}' | jq -e '[.tenants[].id] == ["acme","north","west"]'
  local_openmsp call ListAuditEntries '{"tenant_id":"west","verify":true}' |
    jq -e '.verification.chain_intact == true and .head_seq == 0 and .entries == []'
  local_openmsp call ListBusinessCalendars '{"tenant_id":"acme"}' |
    jq -e '.calendars | length == 1 and .[0].iana_timezone == "Europe/Oslo"'
  {
    printf '%s\n' "$created" "$posted"
    local_openmsp call GetWorkItem '{"tenant_id":"acme","id_or_display_key":"INC-1"}'
    local_openmsp call ListTimelineEntries '{"tenant_id":"acme","work_item_id":"INC-1"}'
    local_openmsp call ListAuditEntries '{"tenant_id":"acme","verify":true}'
  } | jq -se --arg stage "$1" '
    def recorded($reply; $operation; $id):
      .entries[$reply.audit_seal.tenant_seq - 1] as $row |
      $row.hash == $reply.audit_seal.entry_hash_sha256 and
      $row.seal.operation == $operation and $row.seal.entity_id == $id;
    . as [$created,$posted,$work,$timeline,$audit] |
    ($stage != "ticket") as $answered |
    length == 5 and ($created.work_item.id | length) > 0 and ($posted.entry.id | length) > 0 and
    $work.work_item.id == $created.work_item.id and $work.work_item.display_key == "INC-1" and
    $posted.entry.work_item_id == $created.work_item.id and
    $posted.entry.visibility == "PUBLIC_REQUESTER" and
    $posted.entry.body_tokenized_md == "We are checking your connection." and
    $timeline.entries == (if $answered then [$posted.entry] else [] end) and
    $audit.verification.chain_intact == true and ($audit.entries | length) == $audit.head_seq and
    $audit.head_seq == (if $answered then $posted else $created end).audit_seal.tenant_seq and
    ($audit | recorded($created; "CreateWorkItem"; $created.work_item.id)) and
    ($audit | recorded($posted; "AppendTimelineEntry"; $posted.entry.id)) == $answered'
  expected=$(sha256sum < "$lab/backup/$1.db")
  actual=$(sha256sum < "$db")
  test "$actual" = "$expected"
  printf 'Checked %s with %s receipts.\n' "$1" "$3"
}
check_cutoff ticket "$ticket_pin" 2
check_cutoff reply "$reply_pin" 3
check_cutoff latest "$latest_pin" 4
unset key pin ticket_pin reply_pin latest_pin created posted
unset -f local_openmsp save_cutoff check_cutoff
```

Require three `Checked` lines with receipt counts 2, 3 and 4. The first copy needs reconciliation of the reply and final receipt. The second lacks only the final receipt in this controlled trial. The third matches the chosen cutoff. The owner can verify the recorded audience and reply. Confirming that the requester actually received it requires independent evidence. On success the shell discards the temporary key. Remove only the disposable `$lab` directory when you finish.

Stop on any unexpected result and preserve the files. Never retry a write to discover whether it happened. No check here authorizes starting workers or switching stores. For an occupied installation, stop all writers, close connections, account for SQLite sidecars and follow [store recovery](../store-recovery.md). Preserve the original store, matching build, key and trusted checkpoints. Never initialize a replacement after a failed start or missing mount. Stage upgrades separately and remove only verified, unused program directories.

## Check the restore and the stager

From the checkout root, run the [restore tests](../verification/core.md#retry-recover-and-verify-the-store) and [stager checks](../../.agents/skills/guide-setup/native_stage_model.blood).

```sh
blood test tests/store_audit/acknowledgements.blood tests/state/store_acknowledgements.blood --engine native
cd .agents/skills
blood test guide-setup/native_stage_model.blood --engine native
```

Require exhaustive `Proved` for all four models on Linux.

* The restore model checks each copy against all three checkpoints in nine states and 27 edges. A mismatched checkpoint must fail, leave the copy unchanged and allow another verification.
* The image model covers nine sample images and three digest choices, with 27 states and 324 edges. Only matching, approved ELF64 little-endian x86-64 executable and PIE headers pass the admission check.
* The path model covers unused, partial and issued directories, with three states and 12 edges. It checks installation, failed startup, timeout and retry at another location against temporary files. A child marked as timed out must fail staging even if it reports exit code zero and prints the expected registry. Attempts at an occupied destination must leave the old executable and manifest status intact.
* `RuntimeModel` covers two runtime commands and eleven outcomes per command, with 22 states and 242 edges. Each action selects a new outcome or repeats one. Only the exact pair can pass. Missing or incorrect output, mixed streams, trailing text, a missing newline, a reversed exit code or exit 2, a signal, a timeout or a failed launch must stop the sequence. A fresh attempt can succeed.

The Linux staging tests use real filesystem calls and synthetic process results. They check that a timeout on the first runtime command or an incorrect usage error leaves no manifest and blocks reuse of the directory. The models exclude the loader, concurrent filesystem changes, power loss and release origin. [Stage the real build](#stage-on-the-build-host) separately.
