# Return safely after an incomplete upgrade

A backup that passes its own checkpoint can still be too old. This exercise compares two decisions on the same synthetic ticket. If no one wrote to the candidate, restore the verified backup. If the candidate accepted an edit, preserve that edit and its receipt before returning to a compatible build.

**Use only a new disposable lab.** For an existing installation, keep writers and workers stopped, preserve all copies and follow [store recovery](../store-recovery.md#preserve-work-since-the-backup). A short copy is unsafe to serve. Never submit an edit again to find out if it was accepted.

## Repeat with two installed builds

Complete [the receiving checks](../deployment/single-server.md#1-receive-two-selected-builds) for two different staged builds with the same indexed v25 layout. Keep both complete stages under exclusive control. Keep the operator's independent build records separate from the stages. Use the same private account, local storage, memory-backed key directory, clean shell, isolated loopback port 3000 and variable names as the single-server exercise. Set `OLD_REV` and `NEW_REV` to the complete lowercase commit IDs from the independent build records: 40 hex digits for SHA-1 or 64 for SHA-256. Never shorten them. Allow 128 MiB free for this small lab. Keep remote access, gateways, extra clients, delivery and workers off.

Keep the reviewed [interruption driver](../../evidence/private-install/interrupt.py) beside the matching [installation helper](../../evidence/private-install/rehearse.py). Run from the checkout root with Python 3.11 or later. The driver uses the staged executables and exits after the two decisions.

```bash
set +x
set -euo pipefail
umask 077
lab=$(mktemp -d "${volume:?select the private lab volume}/return.XXXXXXXX")
printf 'Disposable lab: %s\n' "$lab"
python3 -IB evidence/private-install/interrupt.py "$lab" \
  --old "$OLD" "$OLD_REV" "$OLD_SHA" "$OLD_PIN" \
  --new "$NEW" "$NEW_REV" "$NEW_SHA" "$NEW_PIN"
```

Require exit zero and one JSON report. Record both manifest pins, the incident UUID, revision, checkpoint and times for each decision. Preserve the temporary keys separately if the lab needs investigation. On any unexpected result, stop and keep all files and sidecars. Use a fresh directory for a new run.

Before copying the original, the driver saves the ticket UUID and verified snapshot ID in `before.json` in the private lab directory. After a confirmed edit and inspection of the closed candidate, it saves that pair in `after.json`. These files are comparison points only. Missing, incomplete or conflicting records leave the outcome uncertain. Keep both builds stopped. Verify each preserved copy separately and reconcile its ticket, audit history and receipts before choosing a writer. A missing reply or missing `after.json` does not rule out a committed edit.

## Check each decision

1. **The copy stopped early.** River submits `INC-1`. Ada edits it to revision 2. After restart, the last successful read starts the first clock. With the service stopped, the driver records a checkpoint and verifies a backup. It writes only the first half of that backup into a new directory. The candidate must refuse `verify-store --expect` with exit 1, empty stdout and status 409. The driver keeps the fragment and verifies a new copy of the intact backup with the original build. River's matching read ends `short_copy.read_gap_seconds`.
2. **The candidate accepted work.** On a fresh complete copy the candidate accepts one keyed edit from Ada, then stops. The earlier backup must still open at its own checkpoint and fail against the later checkpoint. Require an intact audit chain, the identical earlier last entry, exactly one subsequent entry matching the accepted sequence and hash, and one more receipt. Take a new verified backup of the later file. The original build must verify a fresh restore of that later backup, including matching inspection and audit results. River must see the same incident at revision 3. The second clock measures from acceptance to that read. `after_write.from_start_seconds` also includes preparing the candidate.

The original, earlier backup and early return must stay byte-identical. The candidate, later backup and current return form a second identical set. The fragment must remain unchanged. All seven files must be closed and free of sidecars at the end.

Use these measurements only for a stopped-writer rehearsal with a controlled partial copy. It does not simulate a power cut, an unreachable candidate, conflicting writers, a format migration or outstanding supplier effects. See the [two-company transfer](v25-return.md) and [delivery reconciliation](recovery-direction.md) exercises for other recovery decisions.

## Two local returns

On 1 January 2027 two separate runs used the optimized [original build](https://github.com/martinthommesen/Bloody-OpenMSP/commit/506cb62f1d0ca6454a436d7684983f2f2dee9d06) and the [installed candidate](../deployment/installed-trial.md#which-files-ran) on disconnected Debian 13 x86-64. The original executable had SHA-256 `000a2dcee36e63faab3ea0f065833d466dfd6ab7d6fe46773185794a52afe91a` and its manifest had SHA-256 `7f8b3efe2399fcd18bcc38193d3da170c12a2e9bbe20e0439053065bb641a597`. The candidate manifest had SHA-256 `9439d3574b7fcd36ef2ed8632bdc03dfef8277ed70e0b09e52a06535f4e63c80`. Obtain independent pins before repeating.

| Run | Read gap after short copy | Accepted edit to read | Candidate preparation through read | Whole driver |
| --- | --- | --- | --- | --- |
| 1 | 5.277 s | 5.505 s | 8.099 s | 22.34 s |
| 2 | 4.612 s | 3.919 s | 7.008 s | 26.84 s |

Both rejected a 16,384-byte fragment and returned the original ticket at revision 2. Both rejected the earlier backup against the later checkpoint and recovered revision 3 with one additional receipt and audit head 3. Times cover automated work on a shared builder with a temporary memory-backed volume. They exclude container startup, operator decisions and durable disk latency.
