# Take a private Linux installation out of service

Before removing an installation, keep an independently verified release
and prove you can restore its backup. Moving the program does not stop a process
that has already opened it. Do not use this exercise on an existing service.

## Before withdrawing a real path

1. Identify the exact service, launcher, worker profiles, program directory,
   database volume and backup owner. Keep data, key custody and recovery
   media outside the program directory. Preserve the selected build record
   and a known-good copy of the whole release, including its libraries'
   identities. If another installation shares a path, stop here.
2. Stop new traffic and claims. Inhibit restarts, drain and account for every
   process and outstanding action. Resolve [uncertain deliveries](../worker.md)
   with the recipient before reassigning work. A free port, a dead process or
   an idle worker report cannot establish that no work is pending.
3. Record the [closed-store checkpoint](../store-recovery.md#record-a-checkpoint)
   independently. Keep the matching keys and any older keys required for retained
   copies under separate custody. Verify a consistent backup, restore it on an
   isolated path and compare the expected incident, receipts and checkpoint.
   If later writes exist, [reconcile them first](../store-recovery.md#preserve-work-since-the-backup).
4. With exclusive control of the directory, confirm every entry against the
   independent inventory. Hold on an unknown file, extra link, changed worker
   profile or occupied destination. Withdraw only the verified, unused program
   and its launcher configuration. Keep them offline through the agreed
   recovery period. Record the path and time. Verify the old path is absent
   and no launcher has restarted. Treat final disposal, credential retirement
   and retained backups as separate operator decisions.

## Rehearse with an empty lab

Use the [private Linux prerequisites](../deployment/single-server.md#1-receive-two-selected-builds)
and one trusted [received stage](../deployment/native.md#verify-without-blood).
Keep that stage under its unprivileged owner's control and unchanged.
Reserve loopback port 3000 in a disconnected lab without other clients,
workers, a supervisor or inherited OpenMSP settings. Use a canonical absolute
local volume with SQLite locking, execution enabled, and space for another
stage plus 64 MiB. Provide private memory-backed `/dev/shm` for temporary
keys. Rebooting loses those keys.

From the checkout root, keep [retire.py](../../evidence/private-install/retire.py)
beside [rehearse.py](../../evidence/private-install/rehearse.py). Set `stage` and
`volume` to the absolute directories. Supply the source commit, executable
SHA-256 and stager's SHA-256 of `SHA256SUMS` from your independent record.

```bash
set +x
set -euo pipefail
umask 077
lab=$(mktemp -d "${volume:?choose the empty lab volume}/retire.XXXXXXXX")
printf 'Lab %s\n' "$lab"
python3 -I -B evidence/private-install/retire.py "$lab" \
  --stage "${stage:?select the verified stage}" "${revision:?commit}" \
  "${executable_sha:?executable digest}" "${manifest_sha:?staging digest}"
```

The exercise makes its own `installed/release` and an order-only
`installed/worker.json` with timers and actions off, one item per cycle and
no peers. River submits Acme's first synthetic incident. Ada updates it.
One `worker --once` cycle must report Acme, no handoffs and zero for each
counter. There are no orders or external deliveries in this example.

After a verified restore and an authenticated read, an extra test file must
block withdrawal. The exercise preserves its own marker as `exercise-note`
and rechecks both stages, the exact profile, original keys and all three
closed copies. One directory rename withdraws the generated installation to
`retired`. The independently retained stage must reopen the restored database
and serve River the same incident UUID at revision 2. Require the original
checkpoint and identical closed bytes for `live`, `backup` and `restored`.

On success, keep the output and compare with the private `ticket` and
`checkpoint` files. The reported interval starts after the rename and ends
at the matching read. It excludes earlier work to stop traffic, take the
backup and check the restore. Neither elapsed time measures staff effort.

On any stop, leave the lab intact. Check which of `installed` and `retired`
exists. Inspect both if uncertain. Preserve all sidecars, key references
and the independent checkpoint. Never rerun against the same directory or
initialize a replacement. Before a return, repeat the receiving checks,
verify the chosen copy, account for later work and select one writer.
Keep traffic off until a matching authorized read succeeds.

This reversible rehearsal retains both releases. It does not erase data,
configure a host service manager, certify a remote backup or authorize disposal.
