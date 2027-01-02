"""Rehearse a file restore and a session restart on one disposable Linux desk."""

import argparse
import os
import re
import shutil
import socket
import subprocess
import sys
from hashlib import sha256
from html.parser import HTMLParser
from http.client import HTTPConnection, HTTPException
from pathlib import Path

# Use only the matching, reviewed lab helper next to this script with python -IB.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import rehearse as lab

DETAIL = "/app/item?tenant=acme&id=INC-1"
OTHER = "/app/item?tenant=west&id=INC-1"
PAYLOAD = b"Private installation rehearsal\n" * 2048
BOUNDARY = "----OpenMSP-local-files"
FILE = "Check the ticket, file receipt, uploader, visibility and verified bytes before reopening."
SESSION = "Check current access and sign in again. Never restore a session from a backup."


class Ticket(HTMLParser):
    def __init__(self, page):
        super().__init__()
        self.upload = False
        self.fields = {}
        self.links = []
        self.feed(page.decode("utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if tag == "form":
            self.upload = attr.get("id") == "attachment-upload" and attr.get("action") == "/files"
        if tag == "input" and self.upload and attr.get("name") in {"action_key", "csrf"}:
            self.fields[attr["name"]] = attr["value"]
        if tag == "a" and attr.get("href", "").startswith("/files/objects/"):
            self.links.append(attr["href"])

    def handle_endtag(self, tag):
        if tag == "form":
            self.upload = False


def exchange(path, status, cookie="", body=None, mime="application/x-www-form-urlencoded"):
    conn = HTTPConnection(*lab.ADDRESS, timeout=10)
    headers = {"Origin": "http://127.0.0.1:3000"}
    if cookie:
        headers["Cookie"] = cookie
    if body is not None:
        headers["Content-Type"] = mime
    try:
        conn.request("GET" if body is None else "POST", path, body, headers)
        response = conn.getresponse()
        lab.need(response.status == status,
                 f"Workspace returned {response.status}, expected {status}. Check the current audience and operation.")
        lab.need(response.getheader("Cache-Control") == "no-store", SESSION)
        return response.headers, response.read()
    finally:
        conn.close()


def login(keys, actor, status=303):
    headers, _ = exchange("/login", status, body="key=" + lab.key(keys, actor))
    if status == 303:
        handles = [value.split(";", 1)[0] for value in headers.get_all("Set-Cookie", [])
                   if value.startswith("__Host-openmsp=")]
        lab.need(len(handles) == 1 and handles[0] != "__Host-openmsp=", SESSION)
        return handles[0]


def upload(cookie, form, payload, status):
    fields = dict(action="upload", tenant="acme", id="INC-1", visibility="PUBLIC_REQUESTER", **form)
    parts = [f'--{BOUNDARY}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'
             for k, v in fields.items()]
    parts.append(f'--{BOUNDARY}\r\nContent-Disposition: form-data; name="file"; filename="trial.log"\r\n'
                 'Content-Type: text/plain\r\n\r\n')
    body = "".join(parts).encode() + payload + f"\r\n--{BOUNDARY}--\r\n".encode()
    headers, _ = exchange("/files", status, cookie, body, "multipart/form-data; boundary=" + BOUNDARY)
    if status == 303:
        lab.need(headers["Location"].startswith(DETAIL + "&files_at="), FILE)


def download(cookie):
    ticket = Ticket(exchange(DETAIL, 200, cookie)[1])
    lab.need(len(ticket.links) == 1, FILE)
    headers, content = exchange(ticket.links[0], 200, cookie)
    lab.need(content == PAYLOAD and headers["Content-Type"] == "application/octet-stream" and
             headers["X-Content-Type-Options"] == "nosniff", FILE)
    return ticket.links[0]


def metadata(build, db, keys):
    rows = build.store(db, keys, "call", "ListAttachments",
                       '{"tenant_id":"acme","work_item_id":"INC-1"}')["attachments"]
    lab.need(len(rows) == 1, FILE)
    row = rows[0]
    lab.need(row["uploaded_by_pseudonym_id"] == "river" and "uploaded_by" not in row and
             row["upload_status"] == "VERIFIED" and row["byte_size"] == len(PAYLOAD) and
             row["sha256_digest"] == sha256(PAYLOAD).hexdigest(), FILE)
    return row["id"]


def check_other_company(build, db, keys, ticket):
    work = build.store(db, keys, "call", "GetWorkItem",
                       '{"tenant_id":"west","id_or_display_key":"INC-1"}')["work_item"]
    lab.need(work["id"] == ticket and work["tenant_id"] == "west" and work["version"] == 1, FILE)
    result = build.store(db, keys, "call", "ListAttachments", '{"tenant_id":"west","work_item_id":"INC-1"}')
    lab.need(result["attachments"] == [], FILE)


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
    west = build.store(live, keys, "call", "CreateWorkItem",
                       '{"tenant_id":"west","kind":"TROUBLE_TICKET","title":"West office",'
                       '"requester_pseudonym_id":"river"}')["work_item"]
    lab.need(west["display_key"] == "INC-1" and west["id"] != ticket, FILE)
    check_other_company(build, live, keys, west["id"])
    initial = build.store(live, keys, "verify-store")["snapshot_id"]
    with lab.serving(build, live, keys):
        user = login(keys, "river")
        exchange(OTHER, 403, user)
        first = Ticket(exchange(DETAIL, 200, user)[1])
        lab.need(not first.links and set(first.fields) == {"csrf", "action_key"}, FILE)
        upload(user, first.fields, PAYLOAD, 303)
        checkpoint = build.store(live, keys, "verify-store")["snapshot_id"]
        lab.need(lab.hex64(checkpoint) and checkpoint != initial, lab.STORE)
        upload(user, first.fields, PAYLOAD, 303)
        upload(user, first.fields, b"changed\n", 409)
        link = download(user)
        staff = login(keys, "ada")
        exchange(link, 403, staff)
        lab.need(download(staff) != link, FILE)
        handles = {user, *(login(keys, "river") for _ in range(7))}
        lab.need(len(handles) == 8, SESSION)
        login(keys, "river", 429)
        lab.need(exchange(link, 200, user)[1] == PAYLOAD, FILE)
    image = lab.closed(live)
    attachment = metadata(build, live, keys)
    build.verify(live, keys, checkpoint)
    check_other_company(build, live, keys, west["id"])
    lab.record_checkpoint(parent, checkpoint)
    backup = lab.copy(live, "backup", image)
    build.verify(backup, keys, checkpoint)
    restored = lab.copy(backup, "restored", image)
    lab.require_mismatch(build, restored, keys, initial)
    lab.need(lab.closed(restored) == image, lab.STORE)
    build.verify(restored, keys, checkpoint)
    lab.need(metadata(build, restored, keys) == attachment, FILE)
    with lab.serving(build, restored, keys):
        for handle in handles | {staff}:
            exchange(link, 401, handle)
        current = login(keys, "river")
        lab.need(current not in handles, SESSION)
        exchange(OTHER, 403, current)
        download(current)
        lab.read_incident(keys, ticket)
    check_other_company(build, restored, keys, west["id"])
    build.verify(restored, keys, checkpoint)
    lab.need(all(lab.closed(db) == image for db in (live, backup, restored)), lab.STORE)
    lab.check_checkpoint(parent, checkpoint)
    print("One verified file after replay. Changed retry refused. Nine sessions ended.")
    print("Fresh download matched. West stayed separate. All three closed copies and the recorded checkpoint agree.")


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
