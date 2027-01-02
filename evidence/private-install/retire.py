"""Withdraw only a new synthetic program copy and prove a separate restart."""

import argparse
import json
import os
import shutil
import socket
import subprocess
import sys
from http.client import HTTPException
from pathlib import Path
from time import monotonic

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rehearse as lab

PROFILE = b'{"tenant_id":"acme","actor":"dispatch","orders":true,"timers":false,"actions":false,"max_per_cycle":1}\n'
HOLD = "Leave both locations untouched. Check the program directory, profile and retirement destination."
WORKER = "Check the worker profile, work and receipts. An idle cycle alone cannot clear a real queue."
COUNTERS = """
missing_credentials unavailable_orders unavailable_subscriptions unavailable_tools
unavailable_monitors collected repeat_samples poll_failures unavailable_inventory_sources
inventory_collected inventory_duplicates inventory_poll_failures unavailable_link_sources
links_collected link_duplicates link_poll_failures local_lookups tool_calls tool_failures
timer_changes timer_journal_changes impact_changes impact_investigations impact_reviews_pending
recoveries recovery_reviews order_changes submitted reviewed_later blocked delivered deferred
cancelled dead_letters
""".split()


def inspect_idle(record):
    lab.need(isinstance(record, dict) and record.get("tenant_id") == "acme"
             and record.keys() == {*COUNTERS, "tenant_id", "supplier_handoffs"}
             and record.get("supplier_handoffs") == [], WORKER)
    lab.need(all(type(record[name]) is int and record[name] == 0 for name in COUNTERS), WORKER)


def credentials(keys):
    return tuple(lab.key(keys, name) for name in ("database", "ada", "river"))


def recorded(path, expected, error):
    lab.private(path)
    lab.need(path.stat().st_size == len(expected) and path.read_bytes() == expected, error)


def eligible(parent, archive, active, keys, ticket, checkpoint, expected, key_set):
    installed = parent / "installed"
    lab.private(installed, 0o700, directory=True)
    lab.need(active.path == installed / "release" and not os.path.lexists(parent / "retired"), HOLD)
    lab.need({p.name for p in installed.iterdir()} == {"release", "worker.json"}, HOLD)
    recorded(installed / "worker.json", PROFILE, HOLD)
    recorded(parent / "key-directory", os.fsencode(keys) + b"\n", lab.KEY)
    recorded(parent / "ticket", ticket.encode() + b"\n", lab.STORE)
    recorded(parent / "checkpoint", checkpoint.encode() + b"\n", lab.STORE)
    lab.need(credentials(keys) == key_set, lab.KEY)
    active.check()
    archive.check()
    for name in ("live", "backup", "restored"):
        db = parent / name / "openmsp.db"
        lab.need(lab.closed(db) == expected, lab.STORE)
        archive.verify(db, keys, checkpoint)
        lab.need(lab.closed(db) == expected, lab.STORE)


def move_to_free_path(source, target):
    # The lab has one operator and no other writers. Check again after the child processes.
    lab.need(not os.path.lexists(target), HOLD)
    return source.rename(target)


def run(parent, archive):
    os.umask(0o077)
    lab.need(sys.platform == "linux" and os.geteuid() != 0 and os.uname().machine == "x86_64",
             "Use an isolated unprivileged Linux x86-64 account.")
    lab.need(not any(k.startswith("OPENMSP_") for k in os.environ), "Use a clean shell without OpenMSP settings.")
    lab.private(parent, 0o700, directory=True)
    lab.need(not any(parent.iterdir()), "Keep this directory. Use a new empty lab.")
    lab.need(any(line.split()[1:3] == ["/dev/shm", "tmpfs"] for line in Path("/proc/mounts").read_text().splitlines()),
             "Use a private memory-backed /dev/shm for the disposable keys.")
    lab.need(all(os.access("/proc/self/net/" + table, os.R_OK) for table in ("tcp", "tcp6")), lab.LISTENER)
    with socket.socket() as probe:
        try:
            probe.bind(lab.ADDRESS)
        except OSError:
            raise lab.Stop(lab.LISTENER)
    archive.check()
    size = sum(entry.stat().st_size for entry in archive.path.iterdir())
    lab.need(shutil.disk_usage(parent).free >= size + 64 * 1024**2,
             "Use a local executable volume with room for another release and 64 MiB for this drill.")

    start = monotonic()
    installed = parent / "installed"
    installed.mkdir()
    selected = (archive.revision, archive.executable, archive.pin)
    active = lab.Release(shutil.copytree(archive.path, installed / "release"), *selected)
    active.check()
    profile = installed / "worker.json"
    with profile.open("xb") as handle:
        handle.write(PROFILE)
    recorded(profile, PROFILE, HOLD)
    live, keys, ticket = lab.install(parent, active)
    key_set = credentials(keys)
    image = lab.closed(live)
    point = active.store(live, keys, "verify-store")["snapshot_id"]
    lab.need(lab.hex64(point), lab.STORE)
    for name, value in (("ticket", ticket), ("checkpoint", point)):
        with (parent / name).open("x") as handle:
            handle.write(value + "\n")
            handle.flush()
            os.fsync(handle.fileno())
    inspect_idle(active.store(live, keys, "worker", str(profile), "--once"))
    active.verify(live, keys, point)
    backup = lab.copy(live, "backup", image)
    archive.verify(backup, keys, point)
    restored = lab.copy(backup, "restored", image)
    archive.verify(restored, keys, point)
    with lab.serving(archive, restored, keys):
        lab.read_incident(keys, ticket)

    # This marker belongs to the exercise. Never move an unknown operator file.
    marker = installed / "exercise-note"
    with marker.open("xb") as handle:
        handle.write(b"retain\n")
    args = (parent, archive, active, keys, ticket, point, image, key_set)
    try:
        eligible(*args)
    except lab.Stop as error:
        lab.need(str(error) == HOLD, HOLD)
    else:
        raise lab.Stop(HOLD)
    recorded(marker, b"retain\n", HOLD)
    move_to_free_path(marker, parent / "exercise-note")

    # No client, worker or supervisor can restart this private copy.
    eligible(*args)
    retired = move_to_free_path(installed, parent / "retired")
    withdrawn = monotonic()
    lab.need(not os.path.lexists(installed), HOLD)
    recorded(retired / "worker.json", PROFILE, HOLD)
    lab.Release(retired / "release", *selected).check()
    archive.check()
    archive.verify(restored, keys, point)
    with lab.serving(archive, restored, keys):
        returned = lab.read_incident(keys, ticket)
    for db in (live, backup, restored):
        archive.verify(db, keys, point)
        lab.need(lab.closed(db) == image, lab.STORE)
    lab.need(credentials(keys) == key_set and not os.path.lexists(installed), HOLD)
    print(json.dumps({"release_sha256": archive.pin, "incident": ticket, "revision": 2,
                      "snapshot_id": point, "extra_file_refused": True, "order_changes": 0,
                      "withdrawal_to_read_seconds": round(returned - withdrawn, 3),
                      "total_seconds": round(monotonic() - start, 3)}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parent", type=Path)
    parser.add_argument("--stage", nargs=4, required=True, metavar=("PATH", "COMMIT", "EXE_SHA", "MANIFEST_SHA"))
    args = parser.parse_args()
    try:
        run(args.parent, lab.Release(*args.stage))
    except (lab.Stop, OSError, ValueError, LookupError, TypeError, HTTPException,
            subprocess.SubprocessError, KeyboardInterrupt) as error:
        print("Stopped. Preserve the lab.", error if isinstance(error, lab.Stop) else
              "Check the release, both locations, private files, listener and verified backup.", file=sys.stderr)
        sys.exit(1)
