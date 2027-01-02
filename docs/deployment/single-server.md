# Install, upgrade and roll back one private server

Use one unprivileged account on an isolated Linux host and synthetic data. River will submit `INC-1` to Acme. Ada will edit it. A successful return means **River can read the same ID and revision** through a restarted service. This exercise uses the local v25 store and `serve` on `127.0.0.1:3000`. The [optional process exercise](#optional-process-exercise) also uses port 3001 and local order workers. Keep demo, gateway, remote access and production data out of both exercises. To size the host, repeat the matched queue workload and budget a trial, see [size and budget one private server](single-server-reference.md).

**Have an existing installation?** Skip creation entirely. Preserve all its files, the matching executable and its separately protected key. Follow [store selection](../store-formats.md) and [recovery](../store-recovery.md). Never point the rehearsal at a live volume or initialize a missing or unreadable store.

## 1. Receive two selected builds

1. Prepare a Linux x86-64-v3 host with procfs (including `net/tcp` and `net/tcp6`), writable local storage with SQLite locking, a private account, `/tmp`, writable memory-backed `/dev/shm`, system tzdata including Europe/Oslo and matching libraries. Include threaded OpenSSL 3.5+ in the 3.x series, libpq when linked, Bash, coreutils, jq and Python 3.11+ with its standard library. No compiler is needed here.
2. On the build host [stage each release separately](native.md#stage-on-the-build-host). Select two different source revisions and executables that each support [the tested installed check](https://github.com/martinthommesen/Bloody-OpenMSP/blob/d5a8619c96089906b048b831e0f37b40a8d8c4ef/docs/deployment/verify-release.md). If either lacks `verify-release --expect`, stop; `verify-runtime` alone is not enough. Keep the source commit, executable SHA-256 and the **stager's** SHA-256 of `SHA256SUMS` independently for each. Use trusted builds only; a receipt is not a publisher signature.
3. Transfer both complete directories privately, preserving modes. Perform the [receiving checks](native.md#verify-without-blood) for **each** before executing it. Verify the approved source, library selection and executable digest as well as the manifest. Keep the directories read-only or exclusively controlled throughout. Do not take expected values from the received files.
4. Stop the demo. Reserve port 3000 and disable remote forwarding. Check the intended persistent mount is local storage and has available quota; allow at least 64 MiB free for this tiny four-copy lab, not as production sizing. Verify that the original keys can be protected separately. The exercise uses temporary keys, **lost on reboot** unless secured separately. Use a fresh shell without inherited `OPENMSP_*` settings or tracing.

## 2. Run the timed exercise

Use the reviewed [rehearsal](../../evidence/private-install/rehearse.py) from the checkout or copy just that file. In Bash set `OLD` and `NEW` to the canonical absolute release directories. Set `OLD_REV`, `OLD_SHA`, `OLD_PIN` and their `NEW_` counterparts from the independent records above, in that order. These are not keys. `volume` is the absolute path to the private lab volume you checked.

For `OLD_REV` and `NEW_REV`, use the complete lowercase commit ID from each trusted build record. Git repositories using SHA-1 have 40 hexadecimal digits and those using SHA-256 have 64. Never shorten a commit ID or substitute the executable or manifest digest. If the [selected source differs](../verification/private-install.md#check-the-source-selection), stop before installation and recheck the original records.

```bash
set +x
set -euo pipefail
umask 077
: "${volume:?select the lab volume}"
volume=${volume%/}
[[ $volume == /* && -d $volume && $(realpath -e -- "$volume") == "$volume" ]] ||
  { echo "Select the canonical absolute path to the private lab volume." >&2; exit 1; }
lab=$(mktemp -d "$volume/openmsp.XXXXXXXX")
printf 'Private lab: %s\n' "$lab"
python3 -I -B evidence/private-install/rehearse.py "$lab" --attended \
  --old "$OLD" "$OLD_REV" "$OLD_SHA" "$OLD_PIN" \
  --new "$NEW" "$NEW_REV" "$NEW_SHA" "$NEW_PIN"
```

At each stop review the evidence, then type `go` only if safe. Any other response stops and leaves the lab. After each `go` the driver verifies both staged releases again. Before creating keys or a database it also confirms that the same private lab directory is still empty and has enough space. Keep both stages and the lab under your control throughout. Omit `--attended` for an unattended disposable run.

1. **Install.** Confirm an empty, private parent on local storage, writable key storage and listener scope. The script requires the exact `verify-release --expect` receipt for both stages, checks free space and tests the loopback bind. It creates separate owner-only database, Ada and River keys in memory, checks all three and initializes `live/openmsp.db` once. The `key-directory` file records only a path. The original process creates Acme through the local owner command. River submits `Lost access` and Ada changes it to `Lost access at reception` over authenticated loopback RPC. The script stops and starts `serve`, checks the bound socket and `/readyz`, and reads the incident as River again.
2. **Upgrade.** Record the printed UUID, `INC-1` and revision 2 **before backup**. Confirm no other clients, jobs or outstanding work. The script reads once more, stops the original server, requires a standalone closed file and records `verify-store`'s `snapshot_id` in `checkpoint`. It copies to `backup`, verifies that copy with the original build and key against the pre-copy ID and copies it to `upgraded`. The candidate must pass `status`, `verify-store --expect` and River's matching read, on its own path. This is a compatible replacement, not a conversion.
3. **Roll back.** Confirm the original selection and no intervening writes. The script reads on the candidate, stops it and compares the closed files. It rechecks the backup and restores it into a fresh `restored` directory, never over `live`. It verifies the original checkpoint, path and readiness, then starts the original build with the original keys on the restored copy. A matching read ends recovery. It stops the service, checks that all four database files are identical and runs three refusal checks: a missing key, a mismatched snapshot and a synthetic incompatible store. Each refusal must preserve the lab. Exit 0 and a final report are required.

The driver saves and syncs the private `checkpoint` file before its first copy. Keep it with the lab for [recovery](../store-recovery.md). The deliberately wrong ID must fail specifically because the store does not match the expected snapshot. A busy or unreadable database can also return 409. Stop on those errors. Require a subsequent successful check against the recorded ID and unchanged files.

Record `seconds.install` against the proposed 900 s and `seconds.upgrade` against 1,800 s. Record both `*_downtime` intervals, `original_to_return`, `recovery` and `total` separately. The three prompt intervals include decision and waiting time, **not** total staff effort. Time active preparation, checks, input and follow-up on a separate operator clock. See the [measurement boundaries and observed run](../verification/private-install.md).

### Optional process exercise

For a new isolated run, reserve loopback ports 3000 and 3001, allow 128 MiB free and add `--processes` to the command in step 2. Use a private network namespace or an isolated test host. Only the driver should have access to this lab. The driver first completes the timed rehearsal. It then runs the candidate on three separate copies of the verified backup. It signals only children it started. No commands target an existing service.

| Copy | Interruption | Evidence required |
| --- | --- | --- |
| `pair` | After the primary accepts Ada's edit, the driver kills that process and retries the same request on the second listener. | The entire saved result matches, including the consistency position and audit seal. River reads revision 3, and the receipt count increases by one. A fresh `after-edit` restore returns that same result without another change. |
| `dependency` | While the only listener is idle, the driver moves this copy's directory aside, checks health, then restores the directory. | Readiness goes from 200 to 503 and back to 200. The liveness probe returns 200 once during the outage. `status` reports `store_missing`, no replacement appears, and the original checkpoint still verifies. |
| `workers` | One worker completes one of three local inventory orders, then the driver kills it. Two new worker processes each have a one-order budget. | Each worker reports one change and no supplier handoff. Each order reaches revision 2 with a single published journal step, a matching local receipt and a different worker. A restarted worker changes nothing. |

Require exit 0, the final `process_exercise` report and unchanged `live`, `backup`, `upgraded` and `restored` copies. On failure stop, preserve the whole lab including any `offline` directory and compare the original backup with its checkpoint. Never promote one of the three test copies, recreate the missing path or rerun an order to clear an error.

These checks cover a local service after a **confirmed** response and a worker **between** cycles. They cannot establish delivery to an external destination, recovery from an in-flight claim, database failover or Kubernetes availability. Use local storage only. Never share v25 over a network filesystem.

## 3. Reopen the recovered workspace

Only after success and reconciliation, stay in the same private account and clean shell. Retain the original build records, incident UUID and reported `snapshot_id` separately. Before retaining any work, secure the three original keys in approved private storage separate from the backups. For a retained backup also keep the checkpoint, time, path and release selection in a trusted off-host record.

Repeat the original receiving checks. Set `ticket` and `checkpoint` from your independent record. Keep `lab`, `OLD` and `OLD_PIN` as above. Select **one** closed copy in this synthetic lab before running the block.

- After a successful rehearsal, set `RESTORED_DB="$lab/restored/openmsp.db"`.
- After a refusal, follow [the recovery steps](#if-a-check-fails) first. For a fresh copy in `restored-2`, set `RESTORED_DB="$lab/restored-2/openmsp.db"`.

Use only a private restore directory directly under `lab`, named `restored` or `restored-` followed by letters or digits. Never select `live`, `backup`, `upgraded`, `incompatible` or a production volume. Keep other processes off the copy throughout verification and startup.

```bash
set +x
set -euo pipefail
umask 077
: "${RESTORED_DB:?select a closed lab restore}"
restore_dir=${RESTORED_DB%/*}
[[ $lab == /* && ${restore_dir%/*} == "$lab" && ${restore_dir##*/} =~ ^restored(-[a-zA-Z0-9]+)?$ ]]
[[ $RESTORED_DB == "$restore_dir/openmsp.db" && $(realpath -e -- "$RESTORED_DB") == "$RESTORED_DB" ]]
[[ -O $restore_dir && $(stat -c %a -- "$restore_dir") == 700 ]]
[[ -f $RESTORED_DB && -O $RESTORED_DB && $(stat -c %a:%h -- "$RESTORED_DB") == 600:1 ]]
(
  unset GLOBIGNORE
  shopt -s dotglob nullglob
  files=("$restore_dir"/*)
  [[ ${#files[@]} == 1 && ${files[0]} == "$RESTORED_DB" ]]
)
cd -- "$OLD"
env -i ./openmsp verify-release --expect "$OLD_PIN"
keys=$(<"$lab/key-directory")
[[ $keys == /dev/shm/* && ! -L $keys && -O $keys && $(stat -c %a "$keys") == 700 ]]
for name in database ada river; do
  file="$keys/$name"
  [[ -f $file && ! -L $file && -O $file && $(stat -c %a:%h "$file") == 600:1 ]]
  [[ $(<"$file") =~ ^[0-9a-f]{64}$ ]]
done
unset OPENMSP_SECRET_FILE
export OPENMSP_DB="$RESTORED_DB"
owner() { OPENMSP_SECRET=$(<"$keys/database") ./openmsp "$@"; }
owner verify-store --expect "${checkpoint:?use the original snapshot ID}"
owner status | jq -e '.initialized and .ready'
owner call GetWorkItem '{"tenant_id":"acme","id_or_display_key":"INC-1"}' |
  jq -e --arg id "${ticket:?use the recorded UUID}" \
  '.work_item | .id == $id and .version == 2 and .title == "Lost access at reception"'
ada=$(<"$keys/ada")
river=$(<"$keys/river")
OPENMSP_KEYS="{\"$ada\":{\"actor\":\"ada\",\"role\":\"admin\",\"tenant\":\"acme\"},\"$river\":{\"actor\":\"river\",\"role\":\"requester\",\"tenant\":\"acme\"}}" \
  OPENMSP_SECRET=$(<"$keys/database") ./openmsp serve 3000
```

Use [local sign-in](../private-install.md#exchange-a-ticket-and-restart) with River's access key only. Check **My requests**, then **INC-1** without submitting again. Stop with Ctrl+C. A new write changes the recovery point: take a new verified backup rather than expecting the old checkpoint to match forever.

## If a check fails

Stop traffic and preserve the lab, builds, keys and any sidecars. Keep raw key values out of arguments, logs and screenshots. Never rerun initialization to clear a failure.

To practice the decision, [rehearse an interrupted upgrade](../verification/interrupted-upgrade.md) on a separate disposable lab. Compare returning before any new write with returning after the candidate accepts an edit.

| Stop | Corrective action |
| --- | --- |
| Host, package or runtime mismatch | Check CPU, procfs, the loader and dependencies, [time zones and scratch](verify-runtime.md). Compare both build records. Obtain a fresh complete stage at another path; never regenerate the pin from the suspect copy. |
| Open permissions, occupied path or insufficient storage | Check ownership, the intended local mount (never a network filesystem), free space, quota and writable `/dev/shm`. Reserve a new, empty, owner-only directory for a new drill. Never empty the old one. |
| Port occupied or wrong scope | Stop the conflicting process under its owner's control or use a separate isolated host. Keep metrics profiles and forwarding off. Do not switch to a wildcard address. |
| Missing key or interrupted creation | Retrieve the exact originals from custody, restore private file modes and check the selected path with `status` using the matching build. If unavailable, hold. Do not guess, replace the key or automatically repeat `init-store`. |
| Incompatible v25, failed snapshot, wrong revision or changed bytes | Reject the candidate. Hold all copies. Verify the frozen original or another consistent copy against the independently retained checkpoint using its matching build and key. A shared format label does not establish compatibility. |
| Extra file, uncertain shutdown or later writes | Preserve everything. Use a [consistent backup](../store-recovery.md#record-a-checkpoint). [Compare histories](../store-recovery.md#preserve-work-since-the-backup) and reconcile deliveries before choosing one writer. Never roll back over accepted work or replay a write to test it. |

To resume after a refusal, use **only** a positively identified, verified copy. Close all connections. Check the [single-file rule](../private-install.md#restore-a-separate-copy) on the frozen source. Require a regular file with a link count of one, no symlink and no extra files. With the original keys and matching release, run `verify-store --expect` against that file using the pre-copy checkpoint. Copy the checked database as `openmsp.db` (0600) into a new private directory (0700) such as `$lab/restored-2`. Preserve the rejected copy. Set `RESTORED_DB` to the new absolute filename and repeat [step 3](#3-reopen-the-recovered-workspace). Retain the whole matching release separately. If no such copy or checkpoint exists, keep the installation stopped for investigation.
