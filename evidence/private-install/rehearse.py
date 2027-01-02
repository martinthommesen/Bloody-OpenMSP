"""Time two already staged Linux builds on a new, single-user synthetic lab."""

import argparse
import json
import os
import re
import select
import signal
import shutil
import socket
import sqlite3
import stat
import subprocess
import sys
import tempfile
from contextlib import contextmanager
from hashlib import file_digest, sha256
from http.client import HTTPConnection, HTTPException
from pathlib import Path
from time import monotonic, sleep
from uuid import UUID

ADDRESS = ("127.0.0.1", 3000)
STANDBY = ("127.0.0.1", 3001)
WORKER = "Check local worker progress, order revisions and the verified backup. Do not replay orders."
FORMAT = "openmsp/v25/aes-256-gcm"
TITLE = "Lost access at reception"
PRIVATE = "Use a canonical, owner-only directory (0700), regular files (0600) and executable (0700)."
SELECTION = "Check both trusted build records and all staged files. Restage separately; never repin this copy."
KEY = "Recover the original private key files separately. Do not generate replacements."
STORE = "Check the mount, original build, key, snapshot and incident. Do not initialize or replay writes."
LISTENER = "Reserve 127.0.0.1:3000 on an isolated host with procfs. Stop other listeners and check serve."
NETWORK_FILESYSTEMS = {
    "9p", "afs", "ceph", "cifs", "davfs", "fuse.cephfs", "fuse.gcsfuse", "fuse.glusterfs",
    "fuse.rclone", "fuse.s3fs", "fuse.sshfs", "glusterfs", "ncpfs", "nfs", "nfs4", "smb3",
}


class Stop(Exception):
    pass


def need(condition, action):
    if not condition:
        raise Stop(action)


def private(path, mode=0o600, directory=False):
    need(path.resolve() == path, PRIVATE)
    info = path.lstat()
    kind = stat.S_ISDIR(info.st_mode) if directory else stat.S_ISREG(info.st_mode) and info.st_nlink == 1
    need(kind and info.st_uid == os.geteuid() and stat.S_IMODE(info.st_mode) == mode, PRIVATE)


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def hex64(value):
    return re.fullmatch("[0-9a-f]{64}", value) and value != "0" * 64


def key(keys, name):
    private(keys, 0o700, directory=True)
    path = keys / name
    need(path.is_file(), KEY)
    private(path)
    value = path.read_bytes()
    need(re.fullmatch(b"[0-9a-f]{64}\n", value), KEY)
    return value[:-1].decode()


def environment(db, keys):
    return {"OPENMSP_DB": str(db), "OPENMSP_SECRET": key(keys, "database")}


class Release:
    def __init__(self, path, revision, executable, pin):
        self.path = Path(path)
        self.revision = revision
        self.executable = executable
        self.pin = pin

    def command(self, *args):
        private(self.path / "openmsp", 0o700)
        need(digest(self.path / "openmsp") == self.executable, SELECTION)
        return ["./openmsp", *args]

    def run(self, *args, env=None, refusal=None):
        action = SELECTION if not env else STORE
        try:
            result = subprocess.run(self.command(*args), cwd=self.path, env=env or {}, check=False,
                                    capture_output=True, timeout=30, stdin=subprocess.DEVNULL)
        except (OSError, subprocess.TimeoutExpired):
            raise Stop(action)
        if refusal:
            need(result.returncode == 1 and not result.stdout, STORE)
            fault = json.loads(result.stderr)
            need(isinstance(fault, dict) and type(fault.get("status")) is int and fault["status"] == refusal, STORE)
            return fault
        need(result.returncode == 0 and not result.stderr, action)
        return result.stdout

    def check(self):
        private(self.path, 0o700, directory=True)
        need(hex64(self.executable) and hex64(self.pin), SELECTION)
        need(len(self.revision) in (40, 64) and re.fullmatch("[0-9a-f]+", self.revision) and
             self.revision != "0" * len(self.revision),
             "Check the selected Git commit. Use all 40 or 64 lowercase hex digits from the trusted build record.")
        for entry in self.path.iterdir():
            private(entry, 0o700 if entry.name == "openmsp" else 0o600)
        need((self.path / "SHA256SUMS").is_file() and digest(self.path / "SHA256SUMS") == self.pin, SELECTION)
        receipt = self.run("verify-release", "--expect", self.pin)
        need(receipt == f'{{"ready":true,"release_sha256":"{self.pin}"}}\n'.encode(), SELECTION)
        record = json.loads((self.path / "RELEASE.json").read_bytes())
        need(record["target"] == "linux-x86_64" and record["source_commit"] == self.revision, SELECTION)

    def store(self, db, keys, *args):
        return json.loads(self.run(*args, env=environment(db, keys)))

    def ready(self, db, keys):
        status = self.store(db, keys, "status")
        need(status["initialized"] and status["ready"] and status["format"] == FORMAT and
             status["location_fingerprint"] == sha256(os.fsencode(db)).hexdigest(), STORE)

    def verify(self, db, keys, checkpoint):
        self.ready(db, keys)
        report = self.store(db, keys, "verify-store", "--expect", checkpoint)
        need(report["snapshot_id"] == checkpoint and report["format"] == FORMAT, STORE)


def loopback(pid, address=ADDRESS):
    proc = Path("/proc") / str(pid)
    sockets = set()
    for entry in (proc / "fd").iterdir():
        try:
            sockets.add(os.readlink(entry))
        except FileNotFoundError:
            continue
    listeners = []
    for table in ["tcp", "tcp6"]:
        for line in (proc / "net" / table).read_text().splitlines()[1:]:
            row = line.split()
            if row[3] == "0A" and f"socket:[{row[9]}]" in sockets:
                listeners.append(row[1])
    return listeners == [f"0100007F:{address[1]:04X}"]


def request(route, body=None, token=None, *, address=ADDRESS, expected=200):
    conn = HTTPConnection(*address, timeout=5)
    try:
        if body is None:
            conn.request("GET", route)
        else:
            conn.request("POST", "/rpc/" + route, json.dumps(body),
                         {"Authorization": "Bearer " + token, "Content-Type": "application/json"})
        response = conn.getresponse()
        need(response.status == expected, STORE)
        data = response.read()
        if body is not None:
            return json.loads(data)
    finally:
        conn.close()


def stop(child):
    if child.poll() is None:
        child.terminate()
    try:
        child.wait(timeout=5)
    except subprocess.TimeoutExpired:
        child.kill()
        child.wait()
        raise Stop("Shutdown timed out. Check all connections and SQLite sidecars.")


@contextmanager
def serving(build, db, keys, address=ADDRESS, *, lose=False):
    env = environment(db, keys)
    env["OPENMSP_KEYS"] = json.dumps({
        key(keys, "ada"): {"actor": "ada", "tenant": "acme", "role": "admin"},
        key(keys, "river"): {"actor": "river", "tenant": "acme", "role": "requester"},
    })
    child = subprocess.Popen(build.command("serve", str(address[1])), cwd=build.path, env=env,
                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        deadline = monotonic() + 10
        while not loopback(child.pid, address):
            need(child.poll() is None and monotonic() < deadline, LISTENER)
            sleep(0.01)
        request("/readyz", address=address)
        yield
        need(child.poll() is None, LISTENER)
        if lose:
            child.kill()
            need(child.wait(timeout=5) == -signal.SIGKILL, LISTENER)
    finally:
        stop(child)


def read_incident(keys, ticket):
    item = request("GetWorkItem", {"id_or_display_key": "INC-1"}, key(keys, "river"))["work_item"]
    need(item["id"] == ticket and item["display_key"] == "INC-1" and item["tenant_id"] == "acme"
         and item["version"] == 2 and item["title"] == TITLE, STORE)
    return monotonic()


def closed(db):
    private(db.parent, 0o700, directory=True)
    need(list(db.parent.iterdir()) == [db], "Stop all writers and preserve every file. Use a consistent SQLite backup.")
    private(db)
    return digest(db)


def check_checkpoint(parent, checkpoint):
    record = parent / "checkpoint"
    private(record)
    need(record.read_bytes() == checkpoint.encode() + b"\n", STORE)


def record_checkpoint(parent, checkpoint):
    need(hex64(checkpoint), STORE)
    with (parent / "checkpoint").open("x") as handle:
        handle.write(checkpoint + "\n")
        handle.flush()
        os.fsync(handle.fileno())
    directory = os.open(parent, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)
    check_checkpoint(parent, checkpoint)


def require_mismatch(build, db, keys, previous):
    fault = build.run("verify-store", "--expect", previous, env=environment(db, keys), refusal=409)
    # Newer builds append recovery advice after the same first sentence.
    message = fault.get("message")
    need(fault.get("code") == "aborted" and isinstance(message, str) and
         message.partition(".")[0].lower() == "store does not match the expected snapshot", STORE)


def unescape_mount(value):
    return re.sub(r"\\([0-7]{3})", lambda match: chr(int(match.group(1), 8)), value)


def mount_type(path, table=Path("/proc/self/mountinfo")):
    target = os.fsencode(path)
    best = -1
    kind = ""
    for line in table.read_text(errors="surrogateescape").splitlines():
        left, separator, right = line.partition(" - ")
        if not separator:
            continue
        fields = left.split()
        if len(fields) < 5:
            continue
        mount = os.fsencode(unescape_mount(fields[4]))
        prefix = b"/" if mount == b"/" else mount.rstrip(b"/") + b"/"
        if target == mount or target.startswith(prefix):
            if len(mount) >= best:
                best = len(mount)
                kind = right.split()[0] if right.split() else ""
    return kind


def local_storage(path):
    try:
        kind = mount_type(path)
    except OSError:
        raise Stop("Check the local filesystem for the lab volume and procfs mounts.")
    need(kind and kind not in NETWORK_FILESYSTEMS,
         "Use local storage for the lab volume. Never share v25 over a network filesystem.")


def create_incompatible(db):
    private(db.parent, 0o700, directory=True)
    need(not any(db.parent.iterdir()), "Select a fresh private directory for the synthetic incompatible store.")
    connection = sqlite3.connect(db)
    try:
        connection.execute("CREATE TABLE tenants (id TEXT PRIMARY KEY, state TEXT NOT NULL)")
        connection.execute("INSERT INTO tenants VALUES ('_provider', '{}')")
        connection.commit()
    finally:
        connection.close()
    private(db)


def require_incompatible(build, db, keys):
    before = closed(db)
    for args in [("status",), ("verify-store",)]:
        fault = build.run(*args, env=environment(db, keys), refusal=409)
        message = fault.get("message")
        need(fault.get("code") == "aborted" and isinstance(message, str) and
             message.partition(".")[0].lower() == "unsupported store format" and
             "Preserve the file" in message and "Do not run init-store" in message, STORE)
    fault = build.run("init-store", env=environment(db, keys), refusal=409)
    message = fault.get("message")
    need(fault.get("code") == "aborted" and isinstance(message, str) and
         message.startswith("store already exists, check status with the original key"), STORE)
    need(closed(db) == before, STORE)


def copy(source, name, expected):
    need(closed(source) == expected, STORE)
    target = source.parent.parent / name / "openmsp.db"
    target.parent.mkdir()
    with source.open("rb") as original, target.open("xb") as output:
        shutil.copyfileobj(original, output)
        output.flush()
        os.fsync(output.fileno())
    need(closed(target) == expected, STORE)
    return target


def confirm(pauses, step, message, old, new):
    if pauses is not None:
        start = monotonic()
        need(input(message + " Type go to proceed: ") == "go", "Hold here for operator review.")
        pauses[step] = round(monotonic() - start, 3)
        # An attended decision can outlast either staging mount.
        old.check()
        new.check()


def empty_lab(parent, processes):
    private(parent, 0o700, directory=True)
    local_storage(parent)
    need(not any(parent.iterdir()), "Preserve this directory. Select a fresh, empty private lab parent.")
    space = 128 if processes else 64
    need(shutil.disk_usage(parent).free >= space * 1024**2, f"Check the local mount and allow {space} MiB free.")
    try:
        shm = Path("/dev/shm")
        info = shm.lstat()
        writable = stat.S_ISDIR(info.st_mode) and os.access(shm, os.W_OK | os.X_OK)
        free = shutil.disk_usage(shm).free
        mounted = any(line.split()[1:3] == ["/dev/shm", "tmpfs"]
                      for line in Path("/proc/mounts").read_text(errors="surrogateescape").splitlines())
    except OSError:
        raise Stop("Provide a writable private memory-backed /dev/shm for the temporary keys.")
    need(mounted, "Provide a private memory-backed /dev/shm for the temporary keys.")
    need(writable and free >= 1024**2, "Provide a writable /dev/shm with at least 1 MiB free for the temporary keys.")
    return parent.stat()


def preflight(parent, old, new, pauses, processes):
    need(sys.platform == "linux" and os.uname().machine == "x86_64" and os.geteuid() != 0,
         "Use an unprivileged account on the selected Linux x86-64 host.")
    need(not any(name.startswith("OPENMSP_") for name in os.environ), "Start a clean shell without OpenMSP settings.")
    need(old.revision != new.revision and old.executable != new.executable, "Select two different builds.")
    need(all(os.access("/proc/self/net/" + table, os.R_OK) for table in ["tcp", "tcp6"]), LISTENER)
    before = empty_lab(parent, processes)
    old.check()
    new.check()
    confirm(pauses, "install", "Confirm the new volume, separate key storage and isolated listener.", old, new)
    need(os.path.samestat(before, empty_lab(parent, processes)), "Preserve both directories. Check the intended volume.")
    for address in [ADDRESS, STANDBY] if processes else [ADDRESS]:
        with socket.socket() as probe:
            try:
                probe.bind(address)
            except OSError:
                raise Stop(f"Reserve 127.0.0.1:{address[1]} in the isolated lab and retry.")


def install(parent, old):
    live = parent / "live" / "openmsp.db"
    live.parent.mkdir()
    private(live.parent, 0o700, directory=True)
    keys = Path(tempfile.mkdtemp(prefix="openmsp.", dir="/dev/shm"))
    key_record = parent / "key-directory"
    with key_record.open("x") as handle:
        handle.write(str(keys) + "\n")
    private(key_record)
    private(keys, 0o700, directory=True)
    need(str(keys).startswith("/dev/shm/"), KEY)
    for name in ["database", "ada", "river"]:
        with (keys / name).open("xb") as handle:
            handle.write(old.run("generate-key"))
    need(len({key(keys, name) for name in ["database", "ada", "river"]}) == 3, KEY)
    need(not any(live.parent.iterdir()), STORE)
    old.store(live, keys, "init-store")
    old.ready(live, keys)
    company = old.store(live, keys, "call", "CreateTenant", '{"slug":"acme","display_name":"Acme"}')
    need(company["tenant"]["id"] == "acme", STORE)
    with serving(old, live, keys):
        item = request("CreateWorkItem", {"title": "Lost access", "kind": "TROUBLE_TICKET",
                                         "idempotency_key": "first"}, key(keys, "river"))["work_item"]
        ticket = str(UUID(item["id"]))
        need(item["display_key"] == "INC-1" and item["version"] == 1, STORE)
        request("UpdateWorkItem", {"work_item_id": ticket, "expected_version": 1, "title": TITLE}, key(keys, "ada"))
        read_incident(keys, ticket)
    return live, keys, ticket


def exercise_application(build, db, keys, ticket):
    before = build.store(db, keys, "verify-store")
    title = "Reception badge still unavailable"
    edit = {"work_item_id": ticket, "title": title, "expected_version": 2, "idempotency_key": "reception-edit"}
    with serving(build, db, keys, STANDBY):
        with serving(build, db, keys, lose=True):
            accepted = request("UpdateWorkItem", edit, key(keys, "ada"))
            item = accepted["work_item"]
            need((item["id"], item["version"], item["title"]) == (ticket, 3, title), STORE)
            position, seal = accepted["consistency"], accepted["audit_seal"]
            need(position["store_epoch_id"] and position["jetstream_seq"] == seal["tenant_seq"] > 0
                 and hex64(seal["entry_hash_sha256"]), STORE)
            last = monotonic()
        replay = request("UpdateWorkItem", edit, key(keys, "ada"), address=STANDBY)
        need(replay == accepted, STORE)
        matched = monotonic()
        latest = request("GetWorkItem", {"id_or_display_key": "INC-1"}, key(keys, "river"), address=STANDBY)["work_item"]
        need((latest["id"], latest["version"], latest["title"]) == (ticket, 3, title), STORE)
    after = build.store(db, keys, "verify-store")
    need(after["receipts"] == before["receipts"] + 1 and after["snapshot_id"] != before["snapshot_id"], STORE)
    changed = closed(db)
    restored = copy(db, "after-edit", changed)
    build.verify(restored, keys, after["snapshot_id"])
    with serving(build, restored, keys):
        replayed = request("UpdateWorkItem", edit, key(keys, "ada"))
        recovered = request("GetWorkItem", {"id_or_display_key": "INC-1"}, key(keys, "river"))["work_item"]
        need(replayed == accepted and (recovered["id"], recovered["version"], recovered["title"]) == (ticket, 3, title),
             STORE)
    need(closed(restored) == changed and closed(db) == changed, STORE)
    return {"accepted_revision": item["version"], "restored_revision": recovered["version"],
            "edit_sequence": seal["tenant_seq"], "edit_hash": seal["entry_hash_sha256"],
            "additional_receipts": after["receipts"] - before["receipts"], "snapshot_id": after["snapshot_id"],
            "accepted_to_matching_replay_seconds": round(matched - last, 3)}


def exercise_dependency(build, db, keys, checkpoint, image):
    # Only this private copy is in use. No workers, other clients or SQLite sidecars.
    held = db.parent.with_name("offline")
    need(not os.path.lexists(held) and closed(db) == image, STORE)
    with serving(build, db, keys):
        last = monotonic()
        db.parent.rename(held)
        request("/readyz", expected=503)
        request("/livez")
        fault = build.run("status", env=environment(db, keys), refusal=503)
        need(fault["code"] == "store_missing", STORE)
        need(not os.path.lexists(db.parent) and closed(held / db.name) == image, STORE)
        returning = monotonic()
        held.rename(db.parent)
        request("/readyz")
        ready = monotonic()
        build.verify(db, keys, checkpoint)
    need(closed(db) == image, STORE)
    return {"liveness": 200, "readiness": [200, 503, 200], "status_error": fault["code"], "unchanged": True,
            "outage_exercise_seconds": round(ready - last, 3), "restore_to_ready_seconds": round(ready - returning, 3)}


@contextmanager
def order_worker(build, db, keys, actor, lose=False):
    profile = db.parent.parent / (actor + ".json")
    with profile.open("x") as handle:
        json.dump({"tenant_id": "acme", "actor": actor, "orders": True, "timers": False, "actions": False,
                   "interval_ms": 60000, "max_per_cycle": 1}, handle)
    child = subprocess.Popen(build.command("worker", str(profile)), cwd=build.path, env=environment(db, keys),
                             stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    try:
        yield child
        need(child.poll() is None, WORKER)
        if lose:
            child.kill()
            need(child.wait(timeout=5) == -signal.SIGKILL, WORKER)
    finally:
        stop(child)
        child.stdout.close()


def first_cycle(child):
    data = bytearray()
    until = monotonic() + 20
    while not data.endswith(b"\n"):
        remaining = until - monotonic()
        need(remaining > 0 and select.select([child.stdout], [], [], remaining)[0], WORKER)
        chunk = os.read(child.stdout.fileno(), 8192)
        need(chunk and len(data) + len(chunk) <= 8192, WORKER)
        data.extend(chunk)
    return checked_cycle(json.loads(data), 1)


def checked_cycle(cycle, expected):
    need(cycle["tenant_id"] == "acme" and cycle["supplier_handoffs"] == []
         and type(cycle["order_changes"]) is int and cycle["order_changes"] == expected, WORKER)
    for field, value in cycle.items():
        if field not in ("tenant_id", "supplier_handoffs", "order_changes"):
            need(type(value) is int and value == 0, WORKER)
    return expected


def exercise_workers(build, db, keys):
    def call(method, **fields):
        return build.store(db, keys, "call", method, json.dumps({"tenant_id": "acme", **fields}))

    def completed():
        results = {}
        for display, identity in orders.items():
            item = call("GetWorkItem", id_or_display_key=display)["work_item"]
            need(item["id"] == identity and item["tenant_id"] == "acme", WORKER)
            journal = call("GetOrderJournal", order_work_item_id=display)
            need(journal["order_version"] == item["version"], WORKER)
            if item["lifecycle_state"] == "COMPLETED":
                need(item["version"] == 2 and len(journal["steps"]) == 1, WORKER)
                step = journal["steps"][0]
                receipt = step["receipt"]
                need(step["work_item_id"] == identity and step["direction"] == "apply" and step["phase"] == "published"
                     and receipt["outcome"] == "applied" and receipt["operation_id"] == step["operation_id"]
                     and receipt["reference"] == step["target_cfs_uri"], WORKER)
                results[display] = (item["version"], step["actor"], step["operation_id"], step["version"])
            else:
                need(item["version"] == 1 and not journal["steps"], WORKER)
        return results

    build.store(db, keys, "call", "ApplyBlueprint", json.dumps({
        "key": "access.demo", "title": "Trial access", "json_schema": '{"type":"object","properties":{}}',
        "fulfillment_workflow_name": "recordInventoryWorkflow",
    }))
    orders = {}
    for number in range(1, 4):
        item = call("CreateWorkItem", title=f"Access {number}", kind="SERVICE_ORDER",
                    order_items=[{"item_code": f"trial{number}", "blueprint_id": "access.demo",
                                  "order_action": "ADD"}])["work_item"]
        # The incident already holds the first work-item number in this copy.
        display = item["display_key"]
        need(re.fullmatch(r"ORD-[1-9][0-9]*", display) and display not in orders and item["version"] == 1, WORKER)
        orders[display] = str(UUID(item["id"]))
    need(len(set(orders.values())) == 3 and not completed(), WORKER)
    before = build.store(db, keys, "verify-store")
    with order_worker(build, db, keys, "worker-one", lose=True) as one:
        counts = [first_cycle(one)]
        last = monotonic()
    partial = completed()
    need(len(partial) == 1 and next(iter(partial.values()))[1] == "worker-one", WORKER)
    with order_worker(build, db, keys, "worker-two") as two, order_worker(build, db, keys, "worker-three") as three:
        counts.extend([first_cycle(two), first_cycle(three)])
    done = completed()
    elapsed = monotonic() - last
    need(len(done) == 3 and partial.items() <= done.items(), WORKER)
    owners = {order: row[1] for order, row in done.items()}
    need(set(owners.values()) == {"worker-one", "worker-two", "worker-three"}, WORKER)
    need(len({row[2] for row in done.values()}) == 3, WORKER)
    after = build.store(db, keys, "verify-store")
    need(after["receipts"] == before["receipts"] and after["snapshot_id"] != before["snapshot_id"], WORKER)
    idle = build.store(db, keys, "worker", str(db.parent.parent / "worker-one.json"), "--once")
    need(checked_cycle(idle, 0) == 0 and completed() == done, WORKER)
    build.verify(db, keys, after["snapshot_id"])
    return {"completed_revisions": {order: row[0] for order, row in done.items()}, "worker_by_order": owners,
            "progress_per_worker": counts, "published_local_receipts": len(done), "restart_changes": idle["order_changes"],
            "first_progress_to_all_verified_seconds": round(elapsed, 3), "snapshot_id": after["snapshot_id"]}


def exercise_processes(build, backup, keys, ticket, checkpoint, image):
    def fresh(name):
        db = copy(backup, name, image)
        build.verify(db, keys, checkpoint)
        return db

    start = monotonic()
    pair = exercise_application(build, fresh("pair"), keys, ticket)
    dependency = exercise_dependency(build, fresh("dependency"), keys, checkpoint, image)
    workers = exercise_workers(build, fresh("workers"), keys)
    need(closed(backup) == image, STORE)
    return {"application": pair, "store_path": dependency, "workers": workers,
            "seconds": round(monotonic() - start, 3)}


def rehearse(parent, old, new, pauses, processes):
    start = monotonic()
    os.umask(0o077)
    preflight(parent, old, new, pauses, processes)
    live, keys, ticket = install(parent, old)
    with serving(old, live, keys):
        installed = read_incident(keys, ticket)
        print("Restart verified: INC-1", ticket, "revision 2", flush=True)
        new.check()
        confirm(pauses, "upgrade", "Record this incident. Confirm no other clients or workers.", old, new)
        original_read = read_incident(keys, ticket)
    image = closed(live)
    checkpoint = old.store(live, keys, "verify-store")["snapshot_id"]
    record_checkpoint(parent, checkpoint)
    backup = copy(live, "backup", image)
    old.verify(backup, keys, checkpoint)
    upgraded = copy(backup, "upgraded", image)
    new.verify(upgraded, keys, checkpoint)
    with serving(new, upgraded, keys):
        upgraded_read = read_incident(keys, ticket)
        print("Upgrade verified: INC-1 revision 2", flush=True)
        old.check()
        confirm(pauses, "recovery", "Confirm original selection and no later writes before return.", old, new)
        last_read = read_incident(keys, ticket)
    need(all(closed(db) == image for db in [live, backup, upgraded]), STORE)
    old.verify(backup, keys, checkpoint)
    restored = copy(backup, "restored", image)
    old.verify(restored, keys, checkpoint)
    with serving(old, restored, keys):
        returned = read_incident(keys, ticket)
    need(all(closed(db) == image for db in [live, backup, upgraded, restored]), STORE)
    old.run("status", env={"OPENMSP_DB": str(restored)}, refusal=400)
    need(closed(restored) == image, STORE)
    require_mismatch(old, restored, keys, sha256(b"other").hexdigest())
    need(closed(restored) == image, STORE)
    old.verify(restored, keys, checkpoint)
    incompatible = parent / "incompatible" / "openmsp.db"
    incompatible.parent.mkdir()
    create_incompatible(incompatible)
    require_incompatible(old, incompatible, keys)
    need(all(closed(db) == image for db in [live, backup, upgraded, restored]), STORE)
    seconds = {
        "install": installed - start, "upgrade": upgraded_read - installed,
        "upgrade_downtime": upgraded_read - original_read,
        "recovery": returned - upgraded_read, "recovery_downtime": returned - last_read,
        "original_to_return": returned - original_read, "total": monotonic() - start,
    }
    report = {
        "old_manifest": old.pin, "new_manifest": new.pin, "incident": ticket, "revision": 2,
        "snapshot_id": checkpoint, "closed_sha256": image, "prompt_seconds": pauses,
        "refusals": ["missing_key", "snapshot_mismatch", "incompatible_store"],
        "seconds": {name: round(value, 3) for name, value in seconds.items()},
    }
    if processes:
        report["process_exercise"] = exercise_processes(new, backup, keys, ticket, checkpoint, image)
        need(all(closed(db) == image for db in [live, backup, upgraded, restored]), STORE)
    check_checkpoint(parent, checkpoint)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parent", type=Path)
    for name in ["old", "new"]:
        parser.add_argument("--" + name, nargs=4, required=True, metavar=("PATH", "COMMIT", "EXE_SHA", "MANIFEST_SHA"))
    parser.add_argument("--attended", action="store_true")
    parser.add_argument("--processes", action="store_true",
                        help="Also stop disposable application and worker processes and disconnect a lab copy.")
    args = parser.parse_args()
    try:
        rehearse(args.parent, Release(*args.old), Release(*args.new), {} if args.attended else None, args.processes)
    except (Stop, OSError, ValueError, LookupError, TypeError, EOFError, HTTPException,
            subprocess.SubprocessError, KeyboardInterrupt) as error:
        print("Stopped. Preserve the lab.", error if isinstance(error, Stop) else
              "Check prerequisites, keys, permissions, listener and selected files. Never reset.", file=sys.stderr)
        sys.exit(1)
