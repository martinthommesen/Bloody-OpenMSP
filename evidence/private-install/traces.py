"""Replace a trace reader on a verified copy of a disposable Linux desk."""

import argparse
import csv
import io
import json
import os
import shutil
import signal
import socket
import subprocess
import sys
from contextlib import contextmanager
from hashlib import sha256
from http.client import HTTPConnection, HTTPException
from pathlib import Path
from time import monotonic, sleep

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rehearse as lab

MONTH = "2026-01"
TRACE = "Check the execution, current work visibility and last processed step. Do not skip to the head."
USAGE = "Reconcile both usage revisions with the trace. Preserve the original statement."
ACTORS = {"writer": ("acme", "worker"), "reader": ("acme", "client"), "river": ("acme", "requester"),
          "west": ("west", "worker"), "other": ("west", "client")}


@contextmanager
def clients(build, db, keys):
    # Each process gets fresh, local-only bindings for the same synthetic actors.
    access = {actor: os.urandom(32).hex() for actor in ACTORS}
    env = lab.environment(db, keys)
    env["OPENMSP_KEYS"] = json.dumps({access[a]: dict(actor=a, tenant=t, role=r) for a, (t, r) in ACTORS.items()})
    child = subprocess.Popen(build.command("serve", "3000"), cwd=build.path, env=env,
                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def rpc(actor, method, data, status=200, discard=False):
        lab.need(child.poll() is None and lab.loopback(child.pid), lab.LISTENER)
        conn = HTTPConnection(*lab.ADDRESS, timeout=10)
        try:
            conn.request("POST", "/rpc/" + method, json.dumps(dict(data, tenant_id=ACTORS[actor][0])),
                         {"Authorization": "Bearer " + access[actor], "Content-Type": "application/json"})
            with conn.getresponse() as response:
                lab.need(response.status == status, f"{method} returned {response.status}, expected {status}. " + TRACE)
                lab.need(response.getheader("Cache-Control") == "no-store", TRACE)
                if discard:
                    return
                result = json.loads(response.read())
            if status != 200:
                code, message = {
                    403: ("permission_denied", "access denied"),
                    404: ("not_found", "execution not found"),
                    409: ("aborted", "idempotency key reused with different input"),
                }[status]
                lab.need(result == dict(status=status, code=code, message=message), TRACE)
            return result
        finally:
            conn.close()

    try:
        deadline = monotonic() + 10
        while not lab.loopback(child.pid):
            lab.need(child.poll() is None and monotonic() < deadline, lab.LISTENER)
            sleep(0.01)
        lab.request("/readyz")
        yield rpc
        lab.need(child.poll() is None, lab.LISTENER)
    finally:
        child.terminate()
        try:
            lab.need(child.wait(timeout=10) in (0, -signal.SIGTERM), lab.LISTENER)
        except subprocess.TimeoutExpired:
            child.kill()
            child.wait()
            raise lab.Stop(lab.LISTENER)


def frame(tenant, step):
    return dict(frame_id=f"step-{step}", step_index=step, phase="observe", summary=f"{tenant} observation {step}",
                timestamp=MONTH + "-15T12:00:00Z", tokenized_detail_json='{"prompt_tokens":2,"completion_tokens":1}')


def check_page(result, tenant, execution, after, head):
    last = min(after + 16, head)
    rows = result["frames"]
    expected = dict(total_count=head)
    if last < head:
        expected["next_page_token"] = str(last)
    lab.need(result["page"] == expected and result["latest_step_index"] == last and len(rows) == last - after, TRACE)
    for step, row in enumerate(rows, after + 1):
        fields = frame(tenant, step)
        detail = json.loads(fields.pop("tokenized_detail_json"))
        lab.need(row["tenant_id"] == tenant and row["agent_execution_id"] == execution and
                 all(row[k] == v for k, v in fields.items()) and json.loads(row["tokenized_detail_json"]) == detail, TRACE)
    return rows


def checked_cursor(path, expected):
    lab.private(path)
    with path.open("rb") as handle:
        actual = handle.read(len(expected) + 1)
    lab.need(actual == expected, TRACE)
    saved = json.loads(actual)
    return dict(agent_execution_id=saved["agent_execution_id"], since_step_index=saved["since_step_index"])


def copy_with_cursor(live, image, path, checkpoint, last):
    # Save the processed prefix and original checkpoint together before copying anything.
    execution, step = last["agent_execution_id"], last["step_index"]
    lab.need(last["tenant_id"] == "acme" and isinstance(execution, str) and execution
             and type(step) is int and step == 19, TRACE)
    lab.need(lab.hex64(checkpoint), lab.STORE)
    saved = dict(tenant_id="acme", agent_execution_id=execution, snapshot_id=checkpoint, since_step_index=step)
    encoded = (json.dumps(saved, sort_keys=True) + "\n").encode()
    with path.open("xb") as handle:
        handle.write(encoded)
        handle.flush()
        os.fsync(handle.fileno())
    directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)
    checked_cursor(path, encoded)
    return lab.copy(live, "backup", image), encoded


def reconcile(call, statements):
    export = call("ExportTenantUsageStatements", billing_period=MONTH)
    rows = list(csv.DictReader(io.StringIO(export["content"])))
    lab.need(sha256(export["content"].encode()).hexdigest() == export["sha256"] and
             export["row_count"] == len(rows) == len(statements) == 2, USAGE)
    for revision, (saved, row, steps) in enumerate(zip(statements, rows, (35, 36)), 1):
        proof = call("VerifyUsageStatementSignature", statement_id=saved["id"])
        lab.need(proof["digest_valid"] is True and proof["signature_valid"] is True and
                 proof["statement"] == saved and proof["computed_sha256"] == saved["statement_sha256"], USAGE)
        fields = dict(tenant_id="acme", billing_period=MONTH, statement_revision=revision,
                      llm_prompt_tokens_total=2 * steps, llm_completion_tokens_total=steps,
                      statement_sha256=saved["statement_sha256"], signature=saved["signature"])
        lab.need(row["statement_id"] == saved["id"] and
                 all(saved[k] == v and row[k] == str(v) for k, v in fields.items()), USAGE)


def exercise(parent, build):
    os.umask(0o077)
    lab.need(sys.platform == "linux" and os.geteuid() != 0 and os.uname().machine == "x86_64",
             "Select a private, unprivileged Linux x86-64 lab.")
    lab.need(not any(name.startswith("OPENMSP_") for name in os.environ), "Remove inherited OpenMSP settings.")
    lab.private(parent, 0o700, directory=True)
    lab.need(not any(parent.iterdir()) and shutil.disk_usage(parent).free >= 64 * 1024**2,
             "Use a fresh, empty private lab with 64 MiB free.")
    lab.need(any(line.split()[1:3] == ["/dev/shm", "tmpfs"] for line in Path("/proc/mounts").read_text().splitlines()),
             "Use private memory-backed /dev/shm for lab keys.")
    lab.need(all(os.access("/proc/self/net/" + name, os.R_OK) for name in ("tcp", "tcp6")), lab.LISTENER)
    with socket.socket() as probe:
        probe.bind(lab.ADDRESS)
    build.check()
    live, keys, ticket = lab.install(parent, build)

    def call(method, tenant="acme", **fields):
        return build.store(db, keys, "call", method, json.dumps(dict(fields, tenant_id=tenant)))

    db = live
    build.store(db, keys, "call", "CreateTenant", '{"slug":"west","display_name":"West"}')
    call("CreateWorkItem", "west", title="West desk", kind="TROUBLE_TICKET")
    west = call("CreateAgentExecution", "west", work_item_id="INC-1")["execution"]["id"]
    acme = call("CreateAgentExecution", work_item_id=ticket)["execution"]["id"]
    lab.need(west != acme, TRACE)
    batch = dict(agent_execution_id=acme, frames=[frame("acme", i) for i in range(1, 36)], idempotency_key="trace-batch")
    query = dict(agent_execution_id=acme)
    with clients(build, db, keys) as rpc:
        rpc("west", "AppendAgentTraceFrames", dict(agent_execution_id=west, frames=[frame("west", 1)]))
        rpc("writer", "AppendAgentTraceFrames", batch, discard=True)
        first = rpc("reader", "StreamAgentTrace", query)
        processed = check_page(first, "acme", acme, 0, 35)
        second = rpc("reader", "StreamAgentTrace", dict(query, page=dict(page_token=first["page"]["next_page_token"])))
        processed += check_page(second, "acme", acme, 16, 35)[:3]
    original = call("GenerateTenantUsageStatement", billing_period=MONTH)["statement"]
    call("UpdateWorkItem", work_item_id=ticket, expected_version=2, visibility="MSP_INTERNAL")
    checkpoint = build.store(db, keys, "verify-store")["snapshot_id"]
    image = lab.closed(live)
    record = parent / "trace-resume.json"
    backup, expected = copy_with_cursor(live, image, record, checkpoint, processed[-1])
    build.verify(backup, keys, checkpoint)
    db = lab.copy(backup, "restored", image)
    build.verify(db, keys, checkpoint)
    resume = checked_cursor(record, expected)

    with clients(build, db, keys) as rpc:
        saved = rpc("writer", "AppendAgentTraceFrames", batch)
        lab.need(saved["latest_step_index"] == 35, TRACE)
        rpc("writer", "AppendAgentTraceFrames", dict(batch, frames=[frame("acme", 36)]), 409)
        rpc("reader", "StreamAgentTrace", resume, 404)
        rpc("river", "StreamAgentTrace", resume, 403)
        rpc("other", "StreamAgentTrace", resume, 404)
        other = rpc("other", "StreamAgentTrace", dict(agent_execution_id=west))
        check_page(other, "west", west, 0, 1)
    processed += check_page(call("StreamAgentTrace", **resume), "acme", acme, 19, 35)
    lab.need([row["step_index"] for row in processed] == list(range(1, 36)), TRACE)
    tail = dict(query, since_step_index=35)
    check_page(call("StreamAgentTrace", **tail), "acme", acme, 35, 35)
    build.verify(db, keys, checkpoint)
    lab.need(lab.closed(db) == image, lab.STORE)
    print("Restored 35 observations. Resumed at step 20. The former reader and other company were refused.")

    checked_cursor(record, expected)
    # Only the restored copy takes a new observation. Keep both source copies intact.
    with clients(build, db, keys) as rpc:
        rpc("writer", "AppendAgentTraceFrames", dict(query, frames=[frame("acme", 36)], idempotency_key="late"))
    check_page(call("StreamAgentTrace", **tail), "acme", acme, 35, 36)
    latest = call("GenerateTenantUsageStatement", billing_period=MONTH, allow_new_revision=True,
                  expected_revision=1, idempotency_key="revise")["statement"]
    reconcile(call, [original, latest])
    updated = build.store(db, keys, "verify-store")["snapshot_id"]
    lab.need(lab.hex64(updated) and updated != checkpoint, lab.STORE)
    build.verify(db, keys, updated)
    lab.need(all(lab.closed(path) == image for path in (live, backup)), lab.STORE)
    checked_cursor(record, expected)
    print("Both saved usage statements and the export matched. Prompt/completion totals were 70/35 and 72/36.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parent", type=Path)
    parser.add_argument("--stage", nargs=4, required=True, metavar=("PATH", "COMMIT", "EXE_SHA", "MANIFEST_SHA"))
    args = parser.parse_args()
    try:
        exercise(args.parent, lab.Release(*args.stage))
    except (lab.Stop, OSError, ValueError, LookupError, TypeError, HTTPException, csv.Error,
            subprocess.SubprocessError, KeyboardInterrupt) as error:
        print("Stopped. Preserve the private lab.", error if isinstance(error, lab.Stop) else
              "Check the selected release, listener, trace and usage records.", file=sys.stderr)
        sys.exit(1)
