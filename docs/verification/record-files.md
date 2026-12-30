# Recover one protected ticket file

Use a disposable [PostgreSQL target](../adr/0006-record-storage.md) and synthetic records. This exercise compares the [record transaction](record-commands.md) with v25. It leaves the application, browser and worker store unchanged.

## Follow the file

An assigned provider operator calls [UploadAttachment](../reference/workspace.md#uploadattachment) for a tenant-internal log. One commit must publish the declaration, the file body, their row positions, both audit entries and the new checkpoint. A keyed upload also saves the reply and its position. The [writer](../../adapters/database/postgres/file_write.blood) verifies the body against the declaration again before staging. A retry checks the fingerprint, then the saved ticket and current audience. It never reloads the body or writes a second copy.

[CreateAttachmentDownloadUrl](../reference/workspace.md#createattachmentdownloadurl) needs the declaration and ticket. [ReadAttachment](../reference/workspace.md#readattachment) also needs a signed GET grant for the current caller and an unexpired deadline. The [reader](../../adapters/database/postgres/file_read.blood) checks access and the declaration before loading the body. The [handler](../../domains/attachments.blood) verifies the actual bytes. Keep grants, customer identifiers and file contents out of logs.

## Check the finite models

From the checkout root, [prepare Blood and libpq](postgres.md). Let Blood choose the engine for the two generated test suites. Leave all database exercise settings unset.

```sh
blood test tests/postgres/file_read.blood tests/postgres/file_write.blood
blood test tests/postgres/file_recovery.blood tests/state/record_file_recovery.blood --engine native
blood test tests/state/record_file_read.blood tests/state/record_file_write.blood --engine native
blood test tests/state/record_commands.blood tests/state/record_read_admission.blood --engine native
```

Require nonempty exhaustive `Proved` results. Check [command scope](record-commands.md#check-route-coverage) and [fixture selection](record-read-cycles.md) alongside these cases.

| Model | States | Transitions | Invariant |
| --- | ---: | ---: | --- |
| [Upload](../../tests/state/record_file_write.blood) | 66 | 990 | Across three roles, two ticket references and eleven outcomes, match the local change, replay or refusal. Preserve the original on rejection or discard. |
| [Read](../../tests/state/record_file_read.blood) | 168 | 2,856 | Six file conditions, seven readers and four requests must agree with the full command. Only authorized reads of verified files need the body. |
| [Recovery](../../tests/state/record_file_recovery.blood) | 2 | 27 | Accept the exact upload, reject ten altered images and preserve state through sixteen timed decisions. |

The models exclude SQL, external storage and process restarts. The [upload tests](../../tests/postgres/file_write.blood) check a 1 MiB file and reject one extra byte. The live trial uses three bytes. It does not measure large-file throughput.

## Install once

Follow the [private lab setup](stage-lab.md) through the preflight and `require_layout` after restart. Stay in the same Bash shell. Use a fresh cluster for each matching Linux x86-64 server and client pair, 17 and 18. The other database runners use different fixtures.

```sh
ticket_file_trial() (
    case "$1" in file-install|file-reopen) ;; *) return 2 ;; esac
    unset OPENMSP_TEST_MEASURE OPENMSP_TEST_CYCLES OPENMSP_TEST_STREAM
    unset OPENMSP_TEST_INVENTORY OPENMSP_TEST_CHECKED_ALARM
    export OPENMSP_TEST_SOCKET="$SOCKET" OPENMSP_TEST_USER="$ACCOUNT"
    export OPENMSP_TEST_RECOVERY="$1" LD_LIBRARY_PATH="$CLIENT_LIB"
    export BLOOD_NO_VERDICT_CACHE=1 BLOOD_TOOLCHAIN_AUTO=0
    timeout 7200s blood test tests/postgres/file_recovery.blood --engine native --show-output
)
ticket_file_image() {
    owner_psql qualification -At -c "
        SELECT (SELECT count(*) FROM work.source_snapshot),
               (SELECT count(*) FROM work.transfer_progress),
               count(*) FILTER (WHERE family='position'),
               count(*) FILTER (WHERE family='attachment'),
               count(*) FILTER (WHERE family='blob'),
               encode(sha256(convert_to(jsonb_build_array(
                   (SELECT jsonb_agg(s ORDER BY singleton) FROM work.source_snapshot s),
                   (SELECT jsonb_agg(p ORDER BY ordinal) FROM work.transfer_progress p),
                   jsonb_agg(r ORDER BY tenant, family, row_id),
                   (SELECT jsonb_agg(m ORDER BY tenant, selection, position) FROM work.members m)
               )::text, 'UTF8')), 'hex')
        FROM work.records r"
}
initial=$(owner_psql qualification -At -c "
    SELECT (SELECT count(*) FROM work.source_snapshot),
           (SELECT count(*) FROM work.transfer_progress),
           (SELECT count(*) FROM work.records),
           (SELECT count(*) FROM work.members)")
test "$initial" = '0|0|0|0'
ticket_file_trial file-install
installed=$(ticket_file_image)
[[ $installed =~ ^1\|3\|2\|1\|1\|[0-9a-f]{64}$ ]]
```

For **each** invocation require exit 0, one executed and passing test, no skips, refusals or cache hits and exactly one `PostgreSQL ticket attachment verified.` line. An offline pass alone cannot establish recovery. The owner checks one source, three transfer markers, two checkpoints and one declaration and body. Keep the digest private. The comparison aggregates all four logical tables in memory. It reads records and memberships through their parents, so check [attachment, isolation and record format](postgres-runner.md#check-the-record-layout) before trusting the digest.

The [live test](../../tests/postgres/file_recovery.blood) checks the committed records, order and receipt before retrying. The [rollback check](../../tests/postgres/file_rollback.blood) collides with the second row position of another upload, then tries a separate transaction with an error after both rows are present. Both commits must fail. A second connection must see the original image during the complete provisional write and after each rollback.

## Restart and restore

Stop all other clients. Reopen without reinstalling.

```sh
clean_pg "$BIN/pg_ctl" -D "$DATA" -m fast -w stop
clean_pg "$BIN/pg_ctl" -D "$DATA" -l "$SOCKET/server.log" -w start
require_layout
ticket_file_trial file-reopen
restarted=$(ticket_file_image)
test "$restarted" = "$installed"
```

Restore only this lab’s own full dump. Keep the installed database under a new name. [Load through the partition roots](postgres-runner.md#check-the-record-layout) so the target routes the declaration, body and related rows. Stop on any error or mismatch and preserve the cluster for inspection.

```sh
archive=$(mktemp "$SOCKET/ticket.XXXXXXXX")
connection="dbname=qualification requirepeer=$ACCOUNT require_auth=none passfile=$SOCKET/unused connect_timeout=5"
flags=(-w -h "$SOCKET" -p 57543 -U "$ACCOUNT" -d "$connection")
clean_pg "$BIN/pg_dump" "${flags[@]}" -Fc --quote-all-identifiers --load-via-partition-root --file "$archive"
owner_psql postgres \
    -c 'ALTER DATABASE qualification RENAME TO installed_ticket' \
    -c 'CREATE DATABASE qualification TEMPLATE template0' \
    -c 'REVOKE ALL ON DATABASE qualification FROM PUBLIC' \
    -c 'GRANT CONNECT ON DATABASE qualification TO openmsp'
clean_pg "$BIN/pg_restore" "${flags[@]}" --single-transaction --exit-on-error "$archive"
require_layout
ticket_file_trial file-reopen
restored=$(ticket_file_image)
test "$restored" = "$installed"
```

Check the [sixteen requests](../../tests/postgres/file_recovery.blood) against v25. A client can use its own grant. The requester cannot obtain a link to this internal file. Another requester cannot see the ticket. An operator’s link works at 299 seconds and expires at 300. A fresh link issued just before shift end still has time left when the assignment ends. Both download and upload replay must then fail with 403.

[Stop the lab](stage-lab.md#stop-the-cluster). This procedure checks restart and logical restore with the same synthetic secret. It excludes key rotation, remote access, staged upload commands, deletion and activation.
