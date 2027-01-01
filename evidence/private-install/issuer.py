"""Check a synthetic issuer change and a fresh company sign-in after a verified restore."""

import argparse
from contextlib import closing
from datetime import datetime, timedelta
from hashlib import sha256
from http.client import HTTPConnection, HTTPException
import json
import os
from pathlib import Path
import shutil
import signal
import socket
import subprocess
import sys
from time import monotonic, sleep, time
from urllib.parse import urlencode
from uuid import UUID

here = Path(__file__).resolve().parent
if __name__ == "__main__":
    source = here / "rehearse.py"
    if not source.is_file() or source.is_symlink() or os.access(source, os.W_OK):
        sys.exit("Provide the reviewed, read-only installation helper beside this fixture.")
sys.path.insert(0, str(here))
import rehearse as lab

GRANT = "Check the synthetic grant and the scheduled review."
REVIEW = "Check both companies' review records and the retained grant."
DESK = "Check the synthetic incident and reviewed provider."


def instant(value):
    stamp = datetime.fromisoformat(value)
    lab.need(stamp.utcoffset() == timedelta(0) and stamp.microsecond == 0, REVIEW)
    return int(stamp.timestamp())


def enroll(call, company, issuer, subject, previous=None):
    version = previous["version"] if previous else 0
    settings = dict(issuer=issuer, subject=subject, operator_actor="responder", required_mfa="SECURITY_KEY", review_days=7)
    row = call(company, "ConfigureCompanySignIn", expected_version=version,
               idempotency_key=f"enroll-{company}-{version}", **settings)["policy"]
    lab.need(row["id"] == row["company"] == company and row["version"] == version + 1 and
             row["audience"] == "openmsp:" + company and row["granted_by"] == "local" and
             all(row[k] == v for k, v in settings.items()) and str(UUID(row["grant_id"])) == row["grant_id"] and
             instant(row["next_review_at"]) == instant(row["granted_at"]) + 7 * 86400, GRANT)
    if previous:
        lab.need(row["evidence_after"] == previous["revoked_at"] and row["operator_actor"] == previous["operator_actor"]
                 and all(row[key] != previous[key] for key in ("issuer", "subject", "grant_id")), GRANT)
    return row


def decide(call, before, decision, reason):
    company, version = before["company"], before["version"]
    result = call(company, "ReviewCompanyAccess", expected_version=version, decision=decision, reason=reason,
                  idempotency_key=f"review-{company}-{version}")
    policy, review = result["policy"], result["review"]
    fields = ("company", "grant_id", "operator_actor", "issuer", "subject", "required_mfa")
    lab.need(all(review[k] == policy[k] == before[k] for k in fields) and
             review["next_review_at"] == before["next_review_at"] and review["reviewed_version"] == version and
             review["reason"] == reason and review["decision"] == decision and review["reviewer"] == "local" and
             str(UUID(review["id"])) == review["id"] and review["decided_at"] == policy["updated_at"] and
             policy["version"] == version + 1 and policy["granted_at"] == before["granted_at"], REVIEW)
    if decision == "REVOKE":
        lab.need(policy["revoked_at"] == review["decided_at"], REVIEW)
    else:
        lab.need(decision == "RETAIN" and instant(policy["next_review_at"]) ==
                 instant(review["decided_at"]) + 7 * 86400, REVIEW)
    return policy, review


def switch(call):
    original = enroll(call, "acme", "desk-id", "id-73")
    west = enroll(call, "west", "desk-id", "id-74")
    other, west_review = decide(call, west, "RETAIN", "West roster confirmed")
    revoked, revoke = decide(call, original, "REVOKE", "Replace the lab issuer")
    new = enroll(call, "acme", "next-desk", "id-91", revoked)
    current, retain = decide(call, new, "RETAIN", "New responder mapping confirmed")
    lab.need(len({original["grant_id"], other["grant_id"], current["grant_id"]}) == 3 and
             len({revoke["id"], retain["id"], west_review["id"]}) == 3, REVIEW)
    return {"acme": (current, [retain, revoke]), "west": (other, [west_review])}


def confirm(call, expected):
    for company, (policy, reviews) in expected.items():
        view = call(company, "GetCompanySignIn")
        lab.need(view["policy"] == dict(policy, status="ACTIVE") and view["reviews"] == reviews and
                 view["page"]["total_count"] == len(reviews) and "next_page_token" not in view["page"], REVIEW)


def visit(child, code, policy):
    # One normal login followed by one visit. Nothing follows redirects or retains the handle.
    path = "/app/item?tenant=acme&id=INC-1"
    origin = "http://127.0.0.1:3000"
    lab.need(child.poll() is None and lab.loopback(child.pid), lab.LISTENER)
    with closing(HTTPConnection(*lab.ADDRESS, timeout=8)) as conn:
        conn.request("POST", "/login", urlencode(dict(company="acme", provider_code=code)),
                     {"Origin": origin, "Content-Type": "application/x-www-form-urlencoded"})
        with conn.getresponse() as response:
            lab.need(response.status == 303 and response.getheader("Location") == "/app/queue?tenant=acme", DESK)
            cookies = [value.split(";", 1)[0] for value in response.headers.get_all("Set-Cookie", [])
                       if value.startswith("__Host-openmsp=")]
            lab.need(len(cookies) == 1 and cookies[0] != "__Host-openmsp=", DESK)
    lab.need(child.poll() is None and lab.loopback(child.pid), lab.LISTENER)
    with closing(HTTPConnection(*lab.ADDRESS, timeout=8)) as conn:
        conn.request("GET", path, headers={"Origin": origin, "Cookie": cookies.pop()})
        with conn.getresponse() as response:
            lab.need(response.status == 200 and response.getheader("Cache-Control") == "no-store", DESK)
            body = response.read().decode()
            lab.need(all(marker in body for marker in (lab.TITLE, "INC-1", "Verified by " + policy["issuer"],
                     policy["subject"] + " · acme", "MFA: security key")), DESK)


def sign_in(build, db, keys, policy):
    # Evidence is strictly newer than both revocation and the final review.
    after = max(instant(policy[k]) for k in ("evidence_after", "granted_at", "updated_at"))
    wait = max(0, after + 1.05 - time())
    lab.need(wait <= 2, DESK)
    sleep(wait)
    issued = int(time())
    lab.need(after < issued < instant(policy["next_review_at"]), DESK)
    evidence = dict(tenant_id="acme", issuer=policy["issuer"], subject=policy["subject"],
                    audience=policy["audience"], factor="SECURITY_KEY", issued_at=issued, expires_at=issued+300)
    code = os.urandom(32).hex()
    env = lab.environment(db, keys)
    env["OPENMSP_FIXTURE_IDP"] = json.dumps([dict(code_sha256=sha256(code.encode()).hexdigest(), evidence=evidence)])
    # serve requires one local binding. It is never used for sign-in.
    env["OPENMSP_KEYS"] = json.dumps({os.urandom(32).hex(): dict(tenant="acme", actor="ada", role="admin")})
    child = subprocess.Popen(build.command("serve", str(lab.ADDRESS[1])), cwd=build.path, env=env,
                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        deadline = monotonic() + 10
        while not lab.loopback(child.pid):
            lab.need(child.poll() is None and monotonic() < deadline, lab.LISTENER)
            sleep(0.02)
        lab.request("/readyz")
        visit(child, code, policy)
        lab.need(child.poll() is None, lab.LISTENER)
    finally:
        child.terminate()
        try:
            lab.need(child.wait(timeout=10) in (0, -signal.SIGTERM), lab.LISTENER)
        except subprocess.TimeoutExpired:
            child.kill()
            child.wait()
            raise lab.Stop(lab.LISTENER)


def exercise(parent, build):
    os.umask(0o077)
    lab.need(sys.platform == "linux" and os.geteuid() != 0 and os.uname().machine == "x86_64",
             "Use an unprivileged account on the selected Linux x86-64 host.")
    lab.need(not any(k.startswith("OPENMSP_") for k in os.environ),
             "Start a clean shell without inherited OpenMSP settings.")
    lab.private(parent, 0o700, directory=True)
    lab.need(not any(parent.iterdir()), "Preserve this directory. Select a fresh, empty lab directory.")
    lab.need(shutil.disk_usage(parent).free >= 64 * 1024**2, "Provide 64 MiB free on the intended local volume.")
    lab.need(any(row.split()[1:3] == ["/dev/shm", "tmpfs"] for row in Path("/proc/mounts").read_text().splitlines()),
             "Use a private memory-backed /dev/shm for the temporary keys.")
    lab.need(build.path.is_dir(), "Select the private directory of the staged build.")
    lab.need(lab.ADDRESS == ("127.0.0.1", 3000) and
             all(os.access("/proc/self/net/" + n, os.R_OK) for n in ("tcp", "tcp6")), lab.LISTENER)
    with socket.socket() as sock:
        sock.bind(lab.ADDRESS)
    build.check()
    live, keys, ticket = lab.install(parent, build)
    db = live

    def call(company, method, **data):
        return build.store(db, keys, "call", method, json.dumps(dict(data, tenant_id=company)))

    west = build.store(live, keys, "call", "CreateTenant", '{"slug":"west","display_name":"West"}')
    lab.need(west["tenant"]["id"] == "west", DESK)
    expected = switch(call)
    confirm(call, expected)
    checkpoint = build.store(live, keys, "verify-store")["snapshot_id"]
    lab.need(lab.hex64(checkpoint), lab.STORE)
    build.verify(live, keys, checkpoint)
    image = lab.closed(live)
    with (parent / "checkpoint").open("x") as handle:
        handle.write(checkpoint + "\n")
    backup = lab.copy(live, "backup", image)
    build.verify(backup, keys, checkpoint)
    db = lab.copy(backup, "restored", image)
    build.verify(db, keys, checkpoint)
    confirm(call, expected)
    print("Two active company grants and three ordered reviews matched after restore.")
    item = call("acme", "GetWorkItem", id_or_display_key="INC-1")["work_item"]
    lab.need(item["id"] == ticket and item["tenant_id"] == "acme" and item["title"] == lab.TITLE, DESK)
    sign_in(build, db, keys, expected["acme"][0])
    confirm(call, expected)
    build.verify(db, keys, checkpoint)
    lab.need(all(lab.closed(path) == image for path in (live, backup, db)), lab.STORE)
    print("One fresh local sign-in showed the replacement issuer and original incident. All three copies stayed intact.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parent", type=Path)
    parser.add_argument("--stage", nargs=4, required=True, metavar=("PATH", "COMMIT", "EXE_SHA", "MANIFEST_SHA"))
    args = parser.parse_args()
    try:
        exercise(args.parent, lab.Release(*args.stage))
    except (lab.Stop, OSError, ValueError, LookupError, TypeError, HTTPException,
            subprocess.SubprocessError, KeyboardInterrupt) as error:
        print("Stopped. Preserve the private lab.", error if isinstance(error, lab.Stop) else
              "Check the selected build, listener and recorded access reviews.", file=sys.stderr)
        sys.exit(1)
