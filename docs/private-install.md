# Keep a private workspace across restarts

**Installing on a clean Linux host?** [Run the single-server guide](deployment/single-server.md) with two selected, staged builds. It checks the installed files, times a real loopback restart, upgrade and rollback and shows how to reopen the verified copy. The source-build exercise below uses one executable, not a release selection or a measured upgrade.

Use this Linux walkthrough to create a synthetic company, exchange a ticket and recover it on the same computer. The [demo](workspace.md#compare-two-companies) resets when you stop it. Here, River requests help and Ada administers Acme. Their ticket and reply stay in an encrypted database on disk.

Use one private account on a trusted local computer, called `acme-lab` here. Start with the [source build](../README.md#build) in the checkout root, Bash, GNU coreutils, a memory-backed `/dev/shm` and a local browser. Stop the demo and leave port 3000 free. Keep workers and remote access off.

**Already have a store?** Skip creation. Find the [original absolute filename and key](runtime.md#select-a-database) and [check the store with its matching build](store-formats.md#check-an-existing-installation). If the file is missing, check the mount, path and permissions. Never initialize a replacement to pass a check.

## Create Acme once

Confirm that your private home directory is on the intended persistent volume. The database will be at `$HOME/openmsp-lab/live/openmsp.db`. Use a dedicated Bash terminal and stop on any error. The first `mkdir` refuses to reuse an existing lab.

```bash
set +x
set -euo pipefail
umask 077
unset OPENMSP_SECRET OPENMSP_SECRET_FILE OPENMSP_KEYS
[[ $HOME == /* ]]
lab="$HOME/openmsp-lab"
mkdir "$lab"
mkdir "$lab/app" "$lab/live"
cp ./openmsp "$lab/app/"
cd "$lab/app"
keys=$(mktemp -d /dev/shm/openmsp.XXXXXXXX)
printf '%s\n' "$keys" > "$lab/key-directory"
sha256sum openmsp > "$keys/build.sha256"
for name in database ada river; do
  ./openmsp generate-key > "$keys/$name"
done
export OPENMSP_DB="$lab/live/openmsp.db"
OPENMSP_SECRET=$(<"$keys/database") ./openmsp init-store
OPENMSP_SECRET=$(<"$keys/database") ./openmsp status
OPENMSP_SECRET=$(<"$keys/database") ./openmsp call CreateTenant '{"slug":"acme","display_name":"Acme"}'
```

Expect `initialized` and `ready` to be true in the status result, then `acme` in the tenant result. The local `call` runs as owner. Leave the first ticket for River. If initialization is interrupted, run `status` with the same path and key before deciding how to proceed. An existing file or SQLite sidecar blocks initialization.

**Protect the keys before closing your session or rebooting.** `key-directory` records only a path. The three keys and build checksum live in memory and can disappear. Keep them in approved private storage separate from the database and backups. Losing the database key makes the store unreadable. To resume after losing the memory directory, restore those four original files to a new owner-only memory directory and update `key-directory` with its absolute path. Never put keys in logs, screenshots or command arguments.

## Start from a fresh shell

Open a new Bash terminal as the same user. Run this block before every start and before the backup exercise. It selects the saved executable and original store, checks both and defines the command to start the workspace.

```bash
set +x
set -euo pipefail
umask 077
unset OPENMSP_SECRET OPENMSP_SECRET_FILE OPENMSP_KEYS
lab="$HOME/openmsp-lab"
cd "$lab/app"
unset OPENMSP_RUNTIME_PROFILE OPENMSP_RUNTIME_TOKEN OPENMSP_LOGIN_POLICY
unset OPENMSP_SESSION_SECONDS OPENMSP_MAX_SESSIONS OPENMSP_SESSIONS_PER_PRINCIPAL
keys=$(<"$lab/key-directory")
sha256sum --check "$keys/build.sha256"
export OPENMSP_DB="$lab/live/openmsp.db"
OPENMSP_SECRET=$(<"$keys/database") ./openmsp status
serve_acme() {
  local ada river
  ada=$(<"$keys/ada")
  river=$(<"$keys/river")
  OPENMSP_KEYS="{\"$ada\":{\"actor\":\"ada\",\"role\":\"admin\",\"tenant\":\"acme\"},\"$river\":{\"actor\":\"river\",\"role\":\"requester\",\"tenant\":\"acme\"}}" \
    OPENMSP_SECRET=$(<"$keys/database") ./openmsp serve 3000
}
```

Require a matching checksum and successful [status](runtime.md#check-readiness). The `location_fingerprint` identifies the path. It cannot confirm a particular backup or ticket. To start, run the following in the same terminal.

```bash
serve_acme
```

## Exchange a ticket and restart

Open the printed [loopback address](http://127.0.0.1:3000/) on `acme-lab`. Find the private directory named in `$HOME/openmsp-lab/key-directory`. Open only the `river` and `ada` sign-in files privately. Paste the appropriate value into **Access key** and choose **Sign in**. Never enter the database key in the browser. Use **Sign out** in the account menu between people.

1. Sign in with `river`. Open **My requests**, then **New request**, enter `Lost access` as the title and choose **Submit**. Expect `INC-1`.
2. Sign in with `ada`. Open **Work queue**, then **INC-1**, then **Write an update**. Enter `We are checking your connection.` and choose **Reply to requester**.
3. Sign in with `river` again. Open **My requests**, then **INC-1** and check the title and reply. Sign out.
4. Stop the server with Ctrl+C. Repeat [Start from a fresh shell](#start-from-a-fresh-shell), then repeat step 3 without submitting another ticket. Restarting ends existing [browser sessions](workspace.md#use-a-private-local-store).

## Restore a separate copy

Stop the server again. Close every database connection and keep writers stopped. In a fresh terminal repeat **only the first block** under [Start from a fresh shell](#start-from-a-fresh-shell). Record a checkpoint on the original.

```bash
OPENMSP_SECRET=$(<"$keys/database") ./openmsp verify-store
```

Save the original 64-character `snapshot_id` independently with the backup time and executable checksum. Keep a trusted off-host record for any backup you intend to retain. This rehearsal copies a single closed file. If a journal, WAL or other file remains in `live`, preserve everything and follow the [consistent SQLite backup procedure](store-recovery.md#record-a-checkpoint).

```bash
(
  read -r -p 'Original snapshot_id: ' snapshot
  [[ $snapshot =~ ^[0-9a-f]{64}$ ]]
  unset GLOBIGNORE
  shopt -s nullglob dotglob
  files=("$lab/live"/*)
  [[ ${#files[@]} == 1 && ${files[0]} == "$OPENMSP_DB" && -f $OPENMSP_DB && ! -L $OPENMSP_DB ]]
  mkdir "$lab/backup" "$lab/restored"
  cp openmsp "$OPENMSP_DB" "$lab/backup/"
  cp "$lab/backup/openmsp" "$lab/backup/openmsp.db" "$lab/restored/"
  cd "$lab/restored"
  sha256sum --check "$keys/build.sha256"
  export OPENMSP_DB="$PWD/openmsp.db"
  OPENMSP_SECRET=$(<"$keys/database") ./openmsp verify-store --expect "$snapshot"
  OPENMSP_SECRET=$(<"$keys/database") ./openmsp status
  serve_acme
)
```

The subshell starts the server on the restored copy. Expect a different location fingerprint and the same snapshot ID. Repeat River's read in step 3, then stop with Ctrl+C. The original stays in `live`.

On any mismatch or [unsupported format](store-formats.md), stop and preserve the files. Use the matching build and original key. If work continued after backup, [compare the histories](store-recovery.md#preserve-work-since-the-backup) and [reconcile external effects](store-recovery.md#before-resuming-work) before resuming. Never replay a write to check whether it happened.
