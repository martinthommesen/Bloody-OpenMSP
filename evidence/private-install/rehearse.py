"""Time two already staged Linux builds on a new, single-user synthetic lab."""

import argparse
import json
import os
import re
import shutil
import socket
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
FORMAT = "openmsp/v25/aes-256-gcm"
TITLE = "Lost access at reception"
PRIVATE = "Use a canonical, owner-only directory (0700), regular files (0600) and executable (0700)."
SELECTION = "Check both trusted build records and all staged files. Restage separately; never repin this copy."
KEY = "Recover the original private key files separately. Do not generate replacements."
STORE = "Check the mount, original build, key, snapshot and incident. Do not initialize or replay writes."
LISTENER = "Reserve 127.0.0.1:3000 on an isolated host with procfs. Stop other listeners and check serve."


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
        need(hex64(self.executable) and hex64(self.pin) and re.fullmatch("[0-9a-f]{40}", self.revision), SELECTION)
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


def loopback(pid):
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
    return listeners == [f"0100007F:{ADDRESS[1]:04X}"]


def request(route, body=None, token=None):
    conn = HTTPConnection(*ADDRESS, timeout=5)
    try:
        if body is None:
            conn.request("GET", route)
        else:
            conn.request("POST", "/rpc/" + route, json.dumps(body),
                         {"Authorization": "Bearer " + token, "Content-Type": "application/json"})
        response = conn.getresponse()
        need(response.status == 200, STORE)
        data = response.read()
        if body is not None:
            return json.loads(data)["work_item"]
    finally:
        conn.close()


@contextmanager
def serving(build, db, keys):
    env = environment(db, keys)
    env["OPENMSP_KEYS"] = json.dumps({
        key(keys, "ada"): {"actor": "ada", "tenant": "acme", "role": "admin"},
        key(keys, "river"): {"actor": "river", "tenant": "acme", "role": "requester"},
    })
    child = subprocess.Popen(build.command("serve", str(ADDRESS[1])), cwd=build.path, env=env,
                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        deadline = monotonic() + 10
        while not loopback(child.pid):
            need(child.poll() is None and monotonic() < deadline, LISTENER)
            sleep(0.01)
        request("/readyz")
        yield
        need(child.poll() is None, LISTENER)
    finally:
        child.terminate()
        try:
            child.wait(timeout=5)
        except subprocess.TimeoutExpired:
            child.kill()
            child.wait()
            raise Stop("Shutdown timed out. Check all connections and SQLite sidecars.")


def read_incident(keys, ticket):
    item = request("GetWorkItem", {"id_or_display_key": "INC-1"}, key(keys, "river"))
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


def confirm(pauses, step, message):
    if pauses is not None:
        start = monotonic()
        need(input(message + " Type go to proceed: ") == "go", "Hold here for operator review.")
        pauses[step] = round(monotonic() - start, 3)


def preflight(parent, old, new, pauses):
    need(sys.platform == "linux" and os.uname().machine == "x86_64" and os.geteuid() != 0,
         "Use an unprivileged account on the selected Linux x86-64 host.")
    need(not any(name.startswith("OPENMSP_") for name in os.environ), "Start a clean shell without OpenMSP settings.")
    need(old.revision != new.revision and old.executable != new.executable, "Select two different builds.")
    need(all(os.access("/proc/self/net/" + table, os.R_OK) for table in ["tcp", "tcp6"]), LISTENER)
    private(parent, 0o700, directory=True)
    need(not any(parent.iterdir()), "Preserve this directory. Select a fresh, empty private lab parent.")
    need(shutil.disk_usage(parent).free >= 64 * 1024**2, "Check the intended local mount; provide 64 MiB free for this drill.")
    need(any(line.split()[1:3] == ["/dev/shm", "tmpfs"] for line in Path("/proc/mounts").read_text().splitlines()),
         "Provide a private memory-backed /dev/shm for the temporary keys.")
    old.check()
    new.check()
    confirm(pauses, "install", "Confirm the new volume, separate key storage and isolated listener.")
    with socket.socket() as probe:
        try:
            probe.bind(ADDRESS)
        except OSError:
            raise Stop(LISTENER)


def install(parent, old):
    live = parent / "live" / "openmsp.db"
    live.parent.mkdir()
    private(live.parent, 0o700, directory=True)
    keys = Path(tempfile.mkdtemp(prefix="openmsp.", dir="/dev/shm"))
    with (parent / "key-directory").open("x") as handle:
        handle.write(str(keys) + "\n")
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
                                         "idempotency_key": "first"}, key(keys, "river"))
        ticket = str(UUID(item["id"]))
        need(item["display_key"] == "INC-1" and item["version"] == 1, STORE)
        request("UpdateWorkItem", {"work_item_id": ticket, "expected_version": 1, "title": TITLE}, key(keys, "ada"))
        read_incident(keys, ticket)
    return live, keys, ticket


def rehearse(parent, old, new, pauses):
    start = monotonic()
    os.umask(0o077)
    preflight(parent, old, new, pauses)
    live, keys, ticket = install(parent, old)
    with serving(old, live, keys):
        installed = read_incident(keys, ticket)
        print("Restart verified: INC-1", ticket, "revision 2", flush=True)
        new.check()
        confirm(pauses, "upgrade", "Record this incident. Confirm no other clients or workers.")
        original_read = read_incident(keys, ticket)
    image = closed(live)
    checkpoint = old.store(live, keys, "verify-store")["snapshot_id"]
    need(hex64(checkpoint), STORE)
    with (parent / "checkpoint").open("x") as handle:
        handle.write(checkpoint + "\n")
    backup = copy(live, "backup", image)
    old.verify(backup, keys, checkpoint)
    upgraded = copy(backup, "upgraded", image)
    new.verify(upgraded, keys, checkpoint)
    with serving(new, upgraded, keys):
        upgraded_read = read_incident(keys, ticket)
        print("Upgrade verified: INC-1 revision 2", flush=True)
        old.check()
        confirm(pauses, "recovery", "Confirm original selection and no later writes before return.")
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
    old.run("verify-store", "--expect", sha256(b"other").hexdigest(), env=environment(restored, keys), refusal=409)
    need(closed(restored) == image, STORE)
    old.verify(restored, keys, checkpoint)
    need(all(closed(db) == image for db in [live, backup, upgraded, restored]), STORE)
    seconds = {
        "install": installed - start, "upgrade": upgraded_read - installed,
        "upgrade_downtime": upgraded_read - original_read,
        "recovery": returned - upgraded_read, "recovery_downtime": returned - last_read,
        "original_to_return": returned - original_read, "total": monotonic() - start,
    }
    print(json.dumps({
        "old_manifest": old.pin, "new_manifest": new.pin, "incident": ticket, "revision": 2,
        "snapshot_id": checkpoint, "closed_sha256": image, "prompt_seconds": pauses,
        "seconds": {name: round(value, 3) for name, value in seconds.items()},
    }, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parent", type=Path)
    for name in ["old", "new"]:
        parser.add_argument("--" + name, nargs=4, required=True, metavar=("PATH", "COMMIT", "EXE_SHA", "MANIFEST_SHA"))
    parser.add_argument("--attended", action="store_true")
    args = parser.parse_args()
    try:
        rehearse(args.parent, Release(*args.old), Release(*args.new), {} if args.attended else None)
    except (Stop, OSError, ValueError, LookupError, TypeError, EOFError, HTTPException,
            subprocess.SubprocessError, KeyboardInterrupt) as error:
        print("Stopped. Preserve the lab.", error if isinstance(error, Stop) else
              "Check prerequisites, keys, permissions, listener and selected files. Never reset.", file=sys.stderr)
        sys.exit(1)
