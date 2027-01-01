"""Exercise a short upgrade copy and a stale return on a new, isolated Linux lab."""

import argparse
import json
import os
import shutil
import socket
import subprocess
import sys
from http.client import HTTPConnection, HTTPException
from pathlib import Path
from time import monotonic

# Keep this script and its reviewed lab helper together. Run with python -IB.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import rehearse as lab

TITLE = "Reception desk still offline"
LATER = "Check whether the edit committed. Compare the ticket, audit entries and receipts before choosing a writer."


def save(path, ticket, checkpoint):
    """Keep a private comparison point even if a later step does not return."""
    with path.open("x") as handle:
        json.dump({"incident": ticket, "snapshot_id": checkpoint}, handle)
        handle.write("\n")
        handle.flush()
        os.fsync(handle.fileno())


def incomplete(source, expected):
    """Stop copying halfway into a new directory. Never shorten an existing file."""
    lab.need(lab.closed(source) == expected, lab.STORE)
    target = source.parent.parent / "interrupted" / source.name
    target.parent.mkdir()
    count = source.stat().st_size // 2
    with source.open("rb") as original, target.open("xb") as output:
        lab.need(count > 0 and output.write(original.read(count)) == count, lab.STORE)
        output.flush()
        os.fsync(output.fileno())
    lab.need(lab.closed(source) == expected and target.stat().st_size == count, lab.STORE)
    return target


def identify(item, ticket):
    lab.need((item["id"], item["display_key"], item["tenant_id"], item["version"], item["title"]) ==
             (ticket, "INC-1", "acme", 3, TITLE), LATER)


def rejected(build, db, keys, checkpoint, reason):
    result = subprocess.run(build.command("verify-store", "--expect", checkpoint), cwd=build.path,
                            env=lab.environment(db, keys), stdin=subprocess.DEVNULL, capture_output=True, timeout=30)
    lab.need(result.returncode == 1 and not result.stdout, lab.STORE)
    fault = json.loads(result.stderr)
    message = fault["message"]
    lab.need(fault["status"] == 409 and fault["code"] == "aborted" and
             isinstance(message, str) and message.partition(".")[0].lower() == reason, lab.STORE)


def extension(report, seq, prior, accepted):
    entries = report["entries"]
    seal, position = accepted["audit_seal"], accepted["consistency"]
    lab.need(report["verification"]["chain_intact"] is True and len(entries) == 2 and
             entries[0]["seal"]["tenant_seq"] == seq and entries[0]["hash"] == prior and
             entries[1]["seal"]["tenant_seq"] == seq + 1 == report["head_seq"] == seal["tenant_seq"] ==
             position["jetstream_seq"] and position["store_epoch_id"] and
             entries[1]["hash"] == seal["entry_hash_sha256"] and lab.hex64(entries[1]["hash"]), LATER)


def audit(build, db, keys, **select):
    query = {"tenant_id": "acme", "verify": True, "page": {"page_size": 2}, **select}
    return build.store(db, keys, "call", "ListAuditEntries", json.dumps(query))


def rpc(keys, actor, method, body):
    conn = HTTPConnection(*lab.ADDRESS, timeout=5)
    try:
        conn.request("POST", "/rpc/" + method, json.dumps(body),
                     {"Authorization": "Bearer " + lab.key(keys, actor), "Content-Type": "application/json"})
        response = conn.getresponse()
        lab.need(response.status == 200, LATER)
        return json.loads(response.read())
    finally:
        conn.close()


def after_write(old, new, backup, image, before, keys, ticket):
    start = monotonic()
    db = lab.copy(backup, "candidate", image)
    new.verify(db, keys, before["snapshot_id"])
    earlier = audit(old, backup, keys, descending=True)
    seq = earlier["head_seq"]
    entry = earlier["entries"][0]
    lab.need(earlier["verification"]["chain_intact"] is True and entry["seal"]["tenant_seq"] == seq > 0
             and lab.hex64(entry["hash"]), LATER)
    with lab.serving(new, db, keys):
        lab.read_incident(keys, ticket)
        accepted = rpc(keys, "ada", "UpdateWorkItem", {"work_item_id": ticket, "expected_version": 2,
                                                       "title": TITLE, "idempotency_key": "candidate-edit"})
        identify(accepted["work_item"], ticket)
        last = monotonic()
    changed = lab.closed(db)
    after = new.store(db, keys, "verify-store")
    checkpoint = after["snapshot_id"]
    lab.need(lab.hex64(checkpoint) and checkpoint != before["snapshot_id"] and changed != image and
             after["receipts"] == before["receipts"] + 1, LATER)
    save(db.parent.parent / "after.json", ticket, checkpoint)
    # A healthy earlier copy is still the wrong choice. Never retry the edit to find out.
    old.verify(backup, keys, before["snapshot_id"])
    rejected(old, backup, keys, checkpoint, "store does not match the expected snapshot")
    lab.need(lab.closed(backup) == image, LATER)
    tail = audit(new, db, keys, from_seq=seq)
    extension(tail, seq, entry["hash"], accepted)
    current = lab.copy(db, "after-edit", changed)
    new.verify(current, keys, checkpoint)
    restored = lab.copy(current, "current-return", changed)
    old.verify(restored, keys, checkpoint)
    lab.need(old.store(restored, keys, "verify-store") == after and
             audit(old, restored, keys, from_seq=seq) == tail, LATER)
    with lab.serving(old, restored, keys):
        item = rpc(keys, "river", "GetWorkItem", {"id_or_display_key": "INC-1"})["work_item"]
        identify(item, ticket)
        first = monotonic()
    lab.need(all(lab.closed(path) == changed for path in (db, current, restored)), LATER)
    return {"from_start_seconds": round(first - start, 3), "accepted_to_read_seconds": round(first - last, 3),
            "snapshot_id": checkpoint, "additional_receipts": 1, "head_seq": tail["head_seq"], "revision": 3}


def run(parent, old, new):
    os.umask(0o077)
    lab.need(sys.platform == "linux" and os.geteuid() != 0 and os.uname().machine == "x86_64",
             "Select an isolated, unprivileged Linux x86-64 account.")
    lab.need(not any(name.startswith("OPENMSP_") for name in os.environ), "Remove inherited OpenMSP settings.")
    lab.private(parent, 0o700, directory=True)
    lab.need(not any(parent.iterdir()) and shutil.disk_usage(parent).free >= 128 * 1024**2,
             "Use an empty private directory with 128 MiB free.")
    lab.need(any(line.split()[1:3] == ["/dev/shm", "tmpfs"] for line in Path("/proc/mounts").read_text().splitlines()),
             "Use a private memory-backed /dev/shm for the lab keys.")
    lab.need(all(os.access("/proc/self/net/" + table, os.R_OK) for table in ("tcp", "tcp6")), lab.LISTENER)
    lab.need(old.revision != new.revision and old.executable != new.executable, lab.SELECTION)
    old.check()
    new.check()
    with socket.socket() as sock:
        sock.bind(lab.ADDRESS)
    live, keys, ticket = lab.install(parent, old)
    with lab.serving(old, live, keys):
        last = lab.read_incident(keys, ticket)
    image = lab.closed(live)
    before = old.store(live, keys, "verify-store")
    checkpoint = before["snapshot_id"]
    lab.need(lab.hex64(checkpoint), lab.STORE)
    save(parent / "before.json", ticket, checkpoint)
    backup = lab.copy(live, "backup", image)
    old.verify(backup, keys, checkpoint)
    partial = incomplete(backup, image)
    fragment = lab.closed(partial)
    rejected(new, partial, keys, checkpoint, "could not read a complete database snapshot")
    lab.need(lab.closed(partial) == fragment and lab.closed(live) == image, lab.STORE)
    old.verify(backup, keys, checkpoint)
    restored = lab.copy(backup, "early-return", image)
    old.verify(restored, keys, checkpoint)
    with lab.serving(old, restored, keys):
        first = lab.read_incident(keys, ticket)
    lab.need(all(lab.closed(path) == image for path in (live, backup, restored)), lab.STORE)
    later = after_write(old, new, backup, image, before, keys, ticket)
    lab.need(all(lab.closed(path) == image for path in (live, backup, restored)) and
             lab.closed(partial) == fragment, lab.STORE)
    print(json.dumps({"old_manifest": old.pin, "new_manifest": new.pin, "incident": ticket,
                      "short_copy": {"snapshot_id": checkpoint, "revision": 2, "bytes": partial.stat().st_size,
                                     "read_gap_seconds": round(first - last, 3)}, "after_write": later}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parent", type=Path)
    for name in ("old", "new"):
        parser.add_argument("--" + name, nargs=4, required=True, metavar=("PATH", "COMMIT", "EXE_SHA", "MANIFEST_SHA"))
    args = parser.parse_args()
    try:
        run(args.parent, lab.Release(*args.old), lab.Release(*args.new))
    except (lab.Stop, OSError, ValueError, LookupError, TypeError, HTTPException,
            subprocess.SubprocessError, KeyboardInterrupt) as error:
        print("Stopped. Preserve all copies, checkpoint records and original keys. Never initialize or replay.",
              error if isinstance(error, lab.Stop) else "Check both releases, permissions, listener and incident.",
              file=sys.stderr)
        sys.exit(1)
