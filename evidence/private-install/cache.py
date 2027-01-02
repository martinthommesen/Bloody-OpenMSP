"""Rebuild one requester's in-memory work list on a disposable Linux installation."""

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

# Run this script and the reviewed installation helper together with python -IB.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import rehearse as lab

CHECK = "Discard the cache. Check current access, visible revisions, search counts and the journal."
SELECT = {"tenant_id": "acme", "subscribed_collections": ["WORK_ITEMS"]}
SCOPE = {"tenant_id": "acme", "collection": "WORK_ITEMS", "ephemeral_ram_only": True}


def saved(rows, epoch, cursors, expected):
    lab.need(rows == expected and isinstance(epoch, str) and epoch and len(cursors) == 1, CHECK)
    cursor = cursors[0]
    lab.need(SCOPE.items() <= cursor.items() and cursor["ephemeral_ram_only"] is True and
             isinstance(cursor["signature"], str) and cursor["signature"] and isinstance(cursor["visible_work_ids"], list) and
             sorted(cursor["visible_work_ids"]) == sorted(rows) and
             type(cursor["last_jetstream_seq"]) is int and cursor["last_jetstream_seq"] > 0, CHECK)
    return rows, epoch, cursors


def bootstrap(snapshot, expected):
    items = snapshot["work_items"]
    lab.need(len(items) == len(expected), CHECK)
    return saved({item["id"]: item for item in items}, snapshot["store_epoch_id"], snapshot["cursors"], expected)


def request(state):
    return dict(SELECT, resume_snapshot=True, expected_store_epoch_id=state[1], cursors=state[2])


def apply(state, batch, expected):
    """Check the entire untimed fixture batch before replacing either rows or cursors."""
    rows, epoch, cursors = state
    lab.need(epoch == batch["store_epoch_id"] and batch["work_timer_updates"] == [], CHECK)
    updated = batch["updated_cursors"]
    changes = batch["deltas"]
    lab.need(isinstance(changes, list), CHECK)
    if not changes:
        lab.need(cursors == updated, CHECK)
        return saved(rows, epoch, updated, expected)
    lab.need(len(changes) == 2 and len(updated) == 1, CHECK)
    removal, edit = changes
    for delta in changes:
        lab.need(delta["ephemeral_ram_only"] is True and type(delta["jetstream_seq"]) is int, CHECK)
    removed, kept = removal["entity_id"], edit["entity_id"]
    lab.need(removed in rows and kept in rows and removed != kept and
             cursors[0]["last_jetstream_seq"] < removal["jetstream_seq"] < edit["jetstream_seq"] <=
             updated[0]["last_jetstream_seq"], CHECK)
    lab.need(removal == dict(SCOPE, kind="TOMBSTONE_SCOPE", entity_id=removed, jetstream_seq=removal["jetstream_seq"])
             and type(edit["entity_version"]) is int and
             edit == dict(SCOPE, kind="UPSERT", entity_id=kept, jetstream_seq=edit["jetstream_seq"],
                              work_item=expected[kept], entity_version=expected[kept]["version"]), CHECK)
    staged = rows.copy()
    del staged[removed]
    staged[kept] = edit["work_item"]
    return saved(staged, epoch, updated, expected)


class Client:
    def __init__(self, keys, user, forbidden=()):
        self.keys, self.user, self.forbidden = keys, user, forbidden

    def call(self, method, query, status=200):
        conn = HTTPConnection(*lab.ADDRESS, timeout=10)
        try:
            conn.request("POST", "/rpc/" + method, json.dumps(query),
                         {"Authorization": "Bearer " + lab.key(self.keys, self.user), "Content-Type": "application/json"})
            response = conn.getresponse()
            lab.need(response.status == status and response.getheader("Cache-Control") == "no-store", CHECK)
            body = json.loads(response.read())
            text = json.dumps(body)
            lab.need(all(value not in text for value in self.forbidden), CHECK)
            return body
        finally:
            conn.close()

    def visible(self, expected):
        rows = {}
        for key, version, title in expected:
            item = self.call("GetWorkItem", {"id_or_display_key": key})["work_item"]
            lab.need((item["tenant_id"], item["id"], item["version"], item["title"]) ==
                     ("acme", key, version, title), CHECK)
            rows[key] = item
        for term in ("", "reception", "annex", "open"):
            matches = {key: row for key, row in rows.items() if term in row["title"].lower()}
            found = self.call("ListWorkItems", {"search_query": term} if term else {})
            items = found["work_items"]
            lab.need(found["page"] == {"total_count": len(matches)} and isinstance(items, list) and
                     len(items) == len(matches) and {item["id"]: item for item in items} == matches, CHECK)
        return rows

    def absent(self, *keys):
        unknown = self.call("GetWorkItem", {"id_or_display_key": "INC-999"}, 404)
        lab.need(unknown["code"] == "not_found", CHECK)
        for key in keys:
            lab.need(self.call("GetWorkItem", {"id_or_display_key": key}, 404) == unknown, CHECK)

    def edit(self, key, version, title, **fields):
        result = self.call("UpdateWorkItem", dict(work_item_id=key, expected_version=version, title=title, **fields))
        row = result["work_item"]
        lab.need((row["id"], row["version"], row["title"]) == (key, version + 1, title), CHECK)
        return row


WEST = "Reception in West"
STAFF = "Reception for staff"
RESTRICTED = "Reception annex restricted"
LATEST = "Reception open"


def exercise(build, db, keys, ticket, west):
    with lab.serving(build, db, keys):
        ada = Client(keys, "ada")
        second = ada.call("CreateWorkItem", {"kind": "TROUBLE_TICKET", "requester_pseudonym_id": "river",
                                             "title": "Reception annex"})["work_item"]["id"]
        hidden = ada.call("CreateWorkItem", {"kind": "TROUBLE_TICKET", "requester_pseudonym_id": "river",
                                             "title": STAFF, "visibility": "MSP_INTERNAL"})["work_item"]["id"]
        lab.need(len({ticket, second, hidden, west}) == 4, CHECK)
        river = Client(keys, "river", (hidden, west, WEST, STAFF, RESTRICTED))
        initial = river.visible([(ticket, 2, lab.TITLE), (second, 1, "Reception annex")])
        river.absent(hidden, west)
        state = bootstrap(river.call("BootstrapSyncSnapshot", SELECT), initial)
        ada.edit(ticket, 2, "Reception closed")
        removed = ada.edit(second, 1, RESTRICTED, visibility="MSP_INTERNAL")
        lab.need(removed["visibility"] == "MSP_INTERNAL", CHECK)
        ada.edit(ticket, 3, LATEST)
        ada.edit(hidden, 1, STAFF + " only")
        current = river.visible([(ticket, 4, LATEST)])
        # Validate the response in the harness but leave the requester at the original cursor.
        apply(state, river.call("StreamDeltas", request(state)), current)
        river.absent(second, hidden, west)
    return river, state, current, second, hidden


def recover(build, db, keys, river, state, current, second, hidden, west):
    ticket, = current
    with lab.serving(build, db, keys):
        start = monotonic()
        next_state = apply(state, river.call("StreamDeltas", request(state)), current)
        recovered = monotonic()
        lab.need(apply(next_state, river.call("StreamDeltas", request(next_state)), current) == next_state, CHECK)
        river.absent(second, hidden, west)
        # A replacement client sends no old cursor or rows. Keep the reference copy only for comparison.
        cold = Client(keys, "river", (*river.forbidden, second, "Reception annex"))
        start_fresh = monotonic()
        reset = bootstrap(cold.call("BootstrapSyncSnapshot", SELECT), current)
        fresh = monotonic()
        lab.need(reset == next_state and cold.visible([(ticket, 4, LATEST)]) == current, CHECK)
        Client(keys, "ada").visible([(ticket, 4, LATEST), (second, 2, RESTRICTED), (hidden, 2, STAFF + " only")])
    return round(recovered - start, 3), round(fresh - start_fresh, 3)


def run(parent, build):
    os.umask(0o077)
    lab.need(sys.platform == "linux" and os.geteuid() != 0 and os.uname().machine == "x86_64",
             "Select an isolated, unprivileged Linux x86-64 account.")
    lab.need(not any(name.startswith("OPENMSP_") for name in os.environ), "Remove inherited OpenMSP settings.")
    lab.private(parent, 0o700, directory=True)
    lab.need(not any(parent.iterdir()) and shutil.disk_usage(parent).free >= 64 * 1024**2,
             "Use an empty private directory with 64 MiB available.")
    lab.need(any(line.split()[1:3] == ["/dev/shm", "tmpfs"] for line in Path("/proc/mounts").read_text().splitlines()),
             "Use a private memory-backed /dev/shm for the lab keys.")
    lab.need(all(os.access("/proc/self/net/" + name, os.R_OK) for name in ("tcp", "tcp6")), lab.LISTENER)
    with socket.socket() as sock:
        sock.bind(lab.ADDRESS)
    build.check()
    live, keys, ticket = lab.install(parent, build)
    build.store(live, keys, "call", "CreateTenant", '{"slug":"west","display_name":"West"}')
    west = build.store(live, keys, "call", "CreateWorkItem", json.dumps(
        dict(tenant_id="west", kind="TROUBLE_TICKET", title=WEST, requester_pseudonym_id="river")))["work_item"]
    lab.need(west["tenant_id"] == "west" and west["display_key"] == "INC-1" and west["id"] != ticket, CHECK)
    evidence = exercise(build, live, keys, ticket, west["id"])
    image = lab.closed(live)
    checkpoint = build.store(live, keys, "verify-store")["snapshot_id"]
    lab.need(lab.hex64(checkpoint), lab.STORE)
    with (parent / "checkpoint").open("x") as handle:
        handle.write(checkpoint + "\n")
        handle.flush()
        os.fsync(handle.fileno())
    backup = lab.copy(live, "backup", image)
    build.verify(backup, keys, checkpoint)
    restored = lab.copy(backup, "restore", image)
    build.verify(restored, keys, checkpoint)
    replay, fresh = recover(build, restored, keys, *evidence, west["id"])
    other = build.store(restored, keys, "call", "GetWorkItem",
                        '{"tenant_id":"west","id_or_display_key":"INC-1"}')["work_item"]
    lab.need((other["id"], other["tenant_id"], other["version"], other["title"]) == (west["id"], "west", 1, WEST), CHECK)
    build.verify(restored, keys, checkpoint)
    lab.need(all(lab.closed(db) == image for db in (live, backup, restored)), lab.STORE)
    print(json.dumps({"manifest": build.pin, "snapshot_id": checkpoint, "visible_before": 2, "visible_after": 1,
                      "retained_revision": 4, "retry_seconds": replay, "bootstrap_seconds": fresh}, indent=2))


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
              "Check the selected release, loopback listener, keys and store. Never reset.", file=sys.stderr)
        sys.exit(1)
