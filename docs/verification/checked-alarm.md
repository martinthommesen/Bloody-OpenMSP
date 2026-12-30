# Read one alarm from a frozen PostgreSQL copy

Use this [native exercise](../../tests/postgres/checked_alarm.blood) to check whether a fresh connection can return the same alarm and consistency fields as the verified local copy. It uses the existing [GetAlarm](../reference/incidents.md#getalarm) handler. Ordinary application commands and workers stay on v25. Keep both stores offline to writers. Use only disposable synthetic data.

## Prepare one alarm

Follow [Prepare a private target](stage-lab.md) through the preflight after restart. Use the same private Bash shell and checkout root, an unprivileged Linux x86-64 account, `jq`, and matching PostgreSQL and libpq versions. Repeat on a separate cluster for the other supported major. Exclude other sessions and keep tracing off.

Create the source in a fresh private directory. The shell holds the disposable key until cleanup. Restrict access to this account and its process environments.

```sh
set -euo pipefail
unset alarm_key OPENMSP_SECRET
alarm_dir=$(mktemp -d /tmp/openmsp-alarm.XXXXXXXX)
alarm_db="$alarm_dir/source.db"
alarm_key=$(clean_pg ./openmsp generate-key)
alarm_cli() {
    LD_LIBRARY_PATH="$CLIENT_LIB" OPENMSP_DB="$alarm_db" OPENMSP_SECRET="$alarm_key" \
        timeout 300s ./openmsp "$@"
}
alarm_cli init-store >/dev/null
alarm_cli call CreateTenant '{"slug":"acme","display_name":"Acme"}' >/dev/null
alarm_cli call IngestAlarm '{"tenant_id":"acme","affected_resource_uri":"sid:array","dedup_fingerprint":"disk-a","perceived_severity":"CRITICAL","specific_problem":"Disk failure"}' |
    jq -e '.alarm.alarm_state == "RAISED" and (.alarm.work_item_id | length > 0)'
chmod 400 "$alarm_db"
chmod 500 "$alarm_dir"
alarm_pin=$(alarm_cli verify-store | jq -er '.snapshot_id')
alarm_cli stage-records --synthetic "$SOCKET" "$ACCOUNT" "$ACCOUNT" --expect "$alarm_pin"
alarm_comparison=$(alarm_cli verify-stage --synthetic "$SOCKET" "$ACCOUNT" "$ACCOUNT" --expect "$alarm_pin")
printf '%s\n' "$alarm_comparison"
```

Require the same snapshot ID and two verified scopes, the provider and Acme. Save the [comparison](verify-stage.md) privately outside the cluster. Run the **first block** of the [owner check](stage-owner.md) with 2 and the transfer fingerprint. Require both results to be 1 and a confirmed commit. Keep the cluster running and the function available. File permissions alone cannot exclude existing writers or stop an administrator from resuming the installation.

## Reject a writable role

Set `OPENMSP_TEST_CHECKED_ALARM` to the trusted source ID. The socket alone cannot select this exercise. The [shared test profile](../../tests/postgres/live.blood) rejects an invalid ID or any other exercise setting, even an empty one, before connecting. A valid ID selects only the frozen reader. Leave it unset for all other trials.

Each invocation opens a fresh connection. The two negative controls must fail the selected test and print the specific refusal marker. A generic connection or compilation failure gives no evidence about grants.

```sh
checked_alarm_trial() (
    unset OPENMSP_TEST_RECOVERY OPENMSP_TEST_MEASURE OPENMSP_TEST_CYCLES
    unset OPENMSP_TEST_STREAM OPENMSP_TEST_INVENTORY
    export OPENMSP_TEST_SOCKET="$SOCKET" OPENMSP_TEST_USER="$ACCOUNT"
    export OPENMSP_TEST_CHECKED_ALARM="$alarm_pin"
    export OPENMSP_DB="$alarm_db" OPENMSP_SECRET="$alarm_key"
    LD_LIBRARY_PATH="$CLIENT_LIB" BLOOD_NO_VERDICT_CACHE=1 BLOOD_TOOLCHAIN_AUTO=0 \
        timeout 7200s blood test tests/postgres/checked_alarm.blood --engine native --show-output
)
expect_alarm_refusal() {
    local log status=0
    log=$(mktemp "$SOCKET/alarm-refusal.XXXXXXXX")
    checked_alarm_trial >"$log" 2>&1 || status=$?
    test "$status" -ne 0
    test "$status" -ne 124
    grep -F 'PostgreSQL frozen reader refused.' "$log"
    if grep -Fq 'PostgreSQL frozen alarm verified.' "$log"; then return 1; fi
}
expect_alarm_refusal
owner_psql qualification <<'SQL'
BEGIN;
REVOKE INSERT ON work.source_snapshot, work.transfer_progress, work.records, work.members FROM openmsp;
REVOKE UPDATE (revision) ON work.records FROM openmsp;
COMMIT;
SQL
expect_alarm_refusal
```

The second refusal matters because the role still has permission to update `sealed` on `work.records`. Remove this final grant and retry.

```sh
owner_psql qualification -c 'REVOKE UPDATE (sealed) ON work.records FROM openmsp'
checked_alarm_trial
alarm_cli verify-store --expect "$alarm_pin" >/dev/null
alarm_recheck=$(alarm_cli verify-stage --synthetic "$SOCKET" "$ACCOUNT" "$ACCOUNT" --expect "$alarm_pin")
test "$alarm_recheck" = "$alarm_comparison"
check_stage_owner
```

Require three executed and passing tests with no skip, refusal or cached verdict and **one** `PostgreSQL frozen alarm verified.` line. Enter the original count and fingerprint at the owner prompts. Require the same owner results and commit. A timeout, changed receipt, missing marker or unknown outcome leaves the trial unconfirmed. Preserve both stores for investigation. After a successful trial, continue in this shell to [repeat the alarm read from the CLI](checked-alarm-cli.md). If you finish here, unset `alarm_key` and [stop the private cluster](stage-lab.md#stop-the-cluster). Never resume an old installation on the strength of this exercise.

## What the read checks

The [adapter](../../adapters/database/postgres/checked_alarm.blood) checks the peer and restricted role, starts a serializable read-only transaction and checks all four tables. It requires effective read access, no mutation grants and active row security on records and members. Control of the host, schema, policies and other writers stays with the operator.

Preparation reconciles the full source and target, then binds the header token, comparison, principal, company, alarm ID, both initial checkpoints and selected records in that transaction. Keep this evidence independent of the target. The ordinary `verify-stage` receipt retains its existing format.

A subsequent read uses a new session and checks completion against the exact sealed header and retained token. It rechecks [current authority](../../application/authorization.blood) and consistency. It opens the two checkpoints, settings, alarm and any required schedule, approval, lease and supporting ticket. Only a confirmed commit permits a reply. This read has no source path. The test separately compares v25 replies, rechecks the full transfer and compares up to 200 records and 200 memberships for each of the two owners before and after the reads.

## Verify the decisions offline

```sh
blood test tests/state/record_checked_alarm.blood --engine native
```

Require a nonempty exhaustive `Proved` result from the [model](../../tests/state/record_checked_alarm.blood) over 21 observations and 441 transitions. Each observation starts from the same projection and can follow any other, including retry after refusal. An assigned operator has five seconds of ticket-backed access and ten seconds left on duty. Only the initial read and the last second before lease expiry return the full reference reply. At handoff the model loads and validates the second approved assignment before requiring the prior lease to fail.

The remaining checks cover expiry, missing approval, closed ticket, three grant or inventory failures, another transfer, changed generations and checkpoints, changed settings or ticket, a missing alarm, an authenticated replacement at the same address and revision, and three failed commit outcomes. Every attempt preserves both selected partitions. The [admission model](record-read-cycles.md#check-each-read-starts-clean) checks exercise selection separately.

The model substitutes query and commit reports. It excludes SQL execution, operating system ownership, concurrency, recovery and unrelated companies. The live read tests one local owner. Neither check qualifies a production handoff or a read from a changing installation.
