#!/usr/bin/env bash
set +x
set -Eeuo pipefail
umask 077
unset OPENMSP_DB OPENMSP_SECRET OPENMSP_SECRET_FILE OPENMSP_KEYS
[[ $# == 3 && $1 == /* && $2 =~ ^[0-9a-f]{64}$ && $3 == /* && $EUID != 0 ]] || {
    echo 'Supply an absolute stager path, selected executable SHA-256 and unused absolute lab path as a non-root user.' >&2
    exit 2
}
stage=$1
approved=$2
lab=$3
mkdir -- "$lab"
[[ $(realpath "$lab") == "$lab" && $(stat -c %a "$lab") == 700 ]]
trap 'echo "Stopped at line $LINENO. Preserve the lab; retry at a fresh path." >&2' ERR
release=$lab/release
revision=$(git rev-parse HEAD)
wrong=$(printf 'another build' | sha256sum | cut -d ' ' -f1)
timeout 90s "$stage" "$release" "$approved" > "$lab/pin"
pin=$(<"$lab/pin")
[[ $pin =~ ^[0-9a-f]{64}$ ]]
printf '%s\n' "$pin" | cmp - "$lab/pin"
status=0
timeout 90s "$stage" "$release" "$approved" > "$lab/out" 2> "$lab/err" || status=$?
[[ $status == 1 && ! -s $lab/out ]]
grep -q 'unused absolute path' "$lab/err"
status=0
timeout 90s "$stage" "$lab/wrong" "$wrong" > "$lab/out" 2> "$lab/err" || status=$?
[[ $status == 1 && ! -s $lab/out && ! -e $lab/wrong ]]
grep -q 'approved SHA-256' "$lab/err"

cd "$release"
printf '%s  SHA256SUMS\n%s  openmsp\n' "$pin" "$approved" | sha256sum --check --strict -
sha256sum --check --strict SHA256SUMS
libraries=$(readelf -Wd ./openmsp | jq -Rn '[inputs | select(contains("(NEEDED)")) | capture("\\[(?<name>[^]]+)\\]").name]')
jq -e --arg rev "$revision" --argjson libs "$libraries" \
    '.source_commit == $rev and .target == "linux-x86_64" and .libraries == $libs' RELEASE.json >/dev/null
env -i /lib64/ld-linux-x86-64.so.2 --list ./openmsp > "$lab/loaded"
for lib in libssl.so.3 libcrypto.so.3 libpq.so.5; do
    path=$(while read -r name arrow file rest; do
        if [[ $name == "$lib" && $arrow == '=>' ]]; then printf '%s\n' "$file"; fi
    done < "$lab/loaded")
    [[ -f $path && $path -ef /usr/lib/x86_64-linux-gnu/$lib ]]
    sha256sum "$path"
done
env -i ./openmsp methods --json | jq -e 'any(.[]; .name == "CreateTenant" and .write)' >/dev/null

mkdir "$lab/live" "$lab/restored"
db=$lab/live/openmsp.db
key=$(env -i ./openmsp generate-key)
app() { OPENMSP_DB=$db OPENMSP_SECRET=$key timeout 30s "$release/openmsp" "$@"; }
app init-store | jq -e '.initialized and .ready and .format == "openmsp/v25/aes-256-gcm"' >/dev/null
app call CreateTenant '{"slug":"acme","display_name":"Acme"}' >/dev/null
app call ApplyBlueprint '{"key":"access.demo","title":"Trial access","json_schema":"{\"type\":\"object\",\"properties\":{}}","fulfillment_workflow_name":"recordInventoryWorkflow"}' >/dev/null
app call CreateWorkItem '{"tenant_id":"acme","title":"Trial","kind":"SERVICE_ORDER","order_items":[{"item_code":"trial","blueprint_id":"access.demo","order_action":"ADD"}]}' |
    jq -e '.work_item.display_key == "ORD-1" and .work_item.version == 1' >/dev/null
printf '%s\n' '{"tenant_id":"acme","actor":"dispatcher"}' > "$lab/worker.json"
for changes in 1 0; do
    app worker "$lab/worker.json" --once | jq -e --argjson n "$changes" '.order_changes == $n' >/dev/null
done
checkpoint=$(app verify-store | jq -er '.snapshot_id | select(test("^[0-9a-f]{64}$"))')
[[ $(ls -A "$lab/live") == openmsp.db ]]
cp "$db" "$lab/backup"
unchanged() {
    cmp "$lab/backup" "$db"
    [[ $(ls -A "${db%/*}") == openmsp.db ]]
}
# Switch custody for the same store. Keep the fixture outside the release and data directories.
keys=$(mktemp -d /tmp/openmsp-key.XXXXXXXX)
clear_key_fixture() {
    [[ -d $keys && ! -L $keys ]] || return 1
    if [[ -f $keys/database && ! -L $keys/database ]]; then unlink "$keys/database"; fi
    rmdir "$keys"
}
trap clear_key_fixture EXIT
printf '%s\n' "$key" > "$keys/database"
mounted() { OPENMSP_DB=$db OPENMSP_SECRET_FILE=$keys/database timeout 30s "$release/openmsp" "$@"; }
mounted verify-store --expect "$checkpoint" | jq -e --arg id "$checkpoint" '.snapshot_id == $id' >/dev/null
mounted worker "$lab/worker.json" --once | jq -e '.order_changes == 0' >/dev/null
unchanged
status=0
OPENMSP_SECRET=$key mounted status > "$lab/out" 2> "$lab/err" || status=$?
[[ $status == 1 && ! -s $lab/out ]]
jq -e '.status == 400 and (.message | contains("exactly one"))' "$lab/err" >/dev/null
unchanged
unlink "$keys/database"
status=0
mounted status > "$lab/out" 2> "$lab/err" || status=$?
[[ $status == 1 && ! -s $lab/out ]]
jq -e '.status == 409 and (.message | contains("OPENMSP_SECRET_FILE"))' "$lab/err" >/dev/null
unchanged

# Restore under a different path. Keep the file selected through loss and recovery.
refuse_mounted_restore() {
    local expected=$1 reason=$2 status=0
    mounted verify-store --expect "$expected" > "$lab/out" 2> "$lab/err" || status=$?
    [[ $status == 1 && ! -s $lab/out ]]
    jq -e --arg reason "$reason" '.status == 409 and (.message | contains($reason))' "$lab/err" >/dev/null
    unchanged
}
check_mounted_restore() {
    local db=$lab/restored/openmsp.db fingerprint
    cp "$lab/backup" "$db"
    refuse_mounted_restore "$checkpoint" OPENMSP_SECRET_FILE
    printf '%s\n' "$key" > "$keys/database"
    fingerprint=$(printf '%s' "$db" | sha256sum | cut -d' ' -f1)
    mounted status | jq -e --arg path "$fingerprint" '.ready and .location_fingerprint == $path' >/dev/null
    refuse_mounted_restore "$wrong" 'does not match the expected snapshot'
    mounted verify-store --expect "$checkpoint" | jq -e --arg id "$checkpoint" '.snapshot_id == $id' >/dev/null
    mounted call GetWorkItem '{"tenant_id":"acme","id_or_display_key":"ORD-1"}' |
        jq -e '.work_item.display_key == "ORD-1" and .work_item.version == 2' >/dev/null
    unchanged
}
check_mounted_restore
clear_key_fixture
trap - EXIT
app verify-store --expect "$checkpoint" | jq -e --arg id "$checkpoint" '.snapshot_id == $id' >/dev/null
unchanged
ready() {
    app verify-runtime > "$lab/out" 2> "$lab/err"
    [[ ! -s $lab/err ]]
    printf '{"ready":true}\n' | cmp - "$lab/out"
    app verify-release --expect "$pin" > "$lab/out" 2> "$lab/err"
    [[ ! -s $lab/err ]]
    printf '{"ready":true,"release_sha256":"%s"}\n' "$pin" | cmp - "$lab/out"
    unchanged
}
ready
refuse() {
    local expected=$1 result=0
    shift
    OPENMSP_DB=$db OPENMSP_SECRET=$key timeout 30s "$@" > "$lab/out" 2> "$lab/err" || result=$?
    [[ $result == 1 && ! -s $lab/out ]]
    jq -es --argjson expected "$expected" 'length == 1 and .[0].status == $expected and (.[0].message | length > 0)' "$lab/err" >/dev/null
    unchanged
}
refuse 400 ./openmsp verify-runtime extra
refuse 400 ./openmsp verify-release
refuse 400 ./openmsp verify-release --expect "sha256:$pin"
refuse 400 ./openmsp verify-release --expect "$(printf '%064d' 0)"
refuse 400 ./openmsp verify-release --expect "$pin" extra
refuse 409 ./openmsp verify-release --expect "$wrong"
refuse 400 env -i OPENMSP_DB="$db" ./openmsp status
jq -e '.code == "invalid_argument" and .message == "Missing or unreadable OPENMSP_SECRET. Check for 64 lowercase hex digits. For an existing store, restore the original key and check status with the matching build. Use generate-key only for a new store."' "$lab/err" >/dev/null
# Keep arbitrary bytes out of timeout and env arguments. Only the application reads the value.
refuse 400 env -i OPENMSP_DB="$db" bash -c 'printf -v OPENMSP_SECRET "\377"; export OPENMSP_SECRET; exec ./openmsp status'
jq -e '.code == "invalid_argument" and (.message | contains("lowercase hex"))' "$lab/err" >/dev/null
refuse 409 ./openmsp verify-store --expect "$wrong"
jq -e '.code == "aborted" and .message == "Store does not match the expected snapshot. Preserve every copy and the trusted checkpoint. Check the backup selection and reconcile later writes before resuming."' "$lab/err" >/dev/null
app verify-store --expect "$checkpoint" | jq -e --arg id "$checkpoint" '.snapshot_id == $id' >/dev/null
unchanged
mkdir "$lab/incompatible"
python3 -I -B - "$lab/incompatible/openmsp.db" <<'PY'
import sqlite3
import sys

connection = sqlite3.connect(sys.argv[1])
try:
    connection.execute("CREATE TABLE tenants (id TEXT PRIMARY KEY, state TEXT NOT NULL)")
    connection.execute("INSERT INTO tenants VALUES ('_provider', '{}')")
    connection.commit()
finally:
    connection.close()
PY
incompatible="$lab/incompatible/openmsp.db"
[[ -f $incompatible && ! -L $incompatible && $(stat -c %a:%h -- "$incompatible") == 600:1 ]]
cp "$incompatible" "$lab/incompatible.original"
unchanged_incompatible() {
    cmp "$lab/incompatible.original" "$incompatible"
    [[ $(ls -A "$lab/incompatible") == openmsp.db ]]
}
for command in status verify-store; do
    result=0
    OPENMSP_DB=$incompatible OPENMSP_SECRET=$key timeout 30s ./openmsp "$command" > "$lab/out" 2> "$lab/err" || result=$?
    [[ $result == 1 && ! -s $lab/out ]]
    jq -e '.status == 409 and .code == "aborted" and .message == "unsupported store format. Preserve the file and protect its original key separately. Check a copy with the matching build. Do not run init-store."' "$lab/err" >/dev/null
    unchanged_incompatible
done
result=0
OPENMSP_DB=$incompatible OPENMSP_SECRET=$key timeout 30s ./openmsp init-store > "$lab/out" 2> "$lab/err" || result=$?
[[ $result == 1 && ! -s $lab/out ]]
jq -e '.status == 409 and .code == "aborted" and .message == "store already exists, check status with the original key"' "$lab/err" >/dev/null
unchanged_incompatible
for damage in missing malformed oversized reordered notice guide metadata substituted symlink hardlink large detached extra; do
    cp -R "$release" "$lab/$damage"
    cd "$lab/$damage"
    executable=./openmsp
    expected=$pin
    case "$damage" in
        missing) mv SHA256SUMS "$lab/removed" ;;
        malformed) printf '!' | dd of=SHA256SUMS conv=notrunc status=none ;;
        oversized) printf 'x' >> SHA256SUMS ;;
        reordered)
            { tail -n +2 SHA256SUMS; head -n 1 SHA256SUMS; } > "$lab/rotated"
            cp "$lab/rotated" SHA256SUMS
            expected=$(sha256sum SHA256SUMS | cut -d ' ' -f1)
            ;;
        notice) mv BLOOD-WEB-NOTICE.txt "$lab/notice.txt" ;;
        guide) printf 'changed' >> INSTALL.md ;;
        metadata) printf '{}' > RELEASE.json ;;
        substituted) printf 'other' > package.lock; sha256sum openmsp LICENSE BLOOD-WEB-NOTICE.txt package.blood package.lock INSTALL.md RELEASE.json > SHA256SUMS ;;
        symlink) ln -sf "$release/LICENSE" LICENSE ;;
        hardlink) ln package.lock "$lab/link" ;;
        large) truncate -s 1048577 INSTALL.md ;;
        detached) executable=$release/openmsp ;;
        extra) printf 'keep' > unrelated ;;
    esac
    refuse 409 "$executable" verify-release --expect "$expected"
    printf 'Refused %s; store unchanged.\n' "$damage"
done
cd "$release"
ready
(key=$(env -i ./openmsp generate-key); refuse 409 ./openmsp status)
db=$lab/restored/openmsp.db
app verify-store --expect "$checkpoint" >/dev/null
app status | jq -e '.ready' >/dev/null
app call GetWorkItem '{"tenant_id":"acme","id_or_display_key":"ORD-1"}' |
    jq -e '.work_item.display_key == "ORD-1" and .work_item.version == 2' >/dev/null
unset key
printf 'Installed Linux checks passed: source=%s executable=%s manifest=%s\n' "$revision" "$approved" "$pin"
