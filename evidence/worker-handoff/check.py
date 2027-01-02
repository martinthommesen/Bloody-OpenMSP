"""Replace local worker clients across restarts. Only the loopback RPC is contacted."""

import argparse
import contextlib
import hashlib
import http.client
import json
import multiprocessing
import os
from pathlib import Path
import secrets
import signal
import socket
import subprocess
import tempfile
import time

CALLBACK = "https://receiver.example.test/receive"


def check(condition, reason):
    if not condition:
        raise RuntimeError(reason)


def rpc(port, key, name, data, status=200, tenant="acme", discard=False):
    with contextlib.closing(http.client.HTTPConnection("127.0.0.1", port, timeout=8)) as client:
        if name:
            client.request("POST", "/rpc/" + name, json.dumps(dict(data, tenant_id=tenant)),
                           {"Content-Type": "application/json", "Authorization": "Bearer " + key})
        else:
            client.request("GET", "/readyz")
        response = client.getresponse()
        check(response.status == status, f"{name or 'readyz'} returned {response.status}, expected {status}")
        if name and not discard:
            return json.loads(response.read())


def owns_listener(process, port):
    proc = Path("/proc") / str(process.pid)
    sockets = set()
    for entry in (proc / "fd").iterdir():
        try:
            sockets.add(os.readlink(entry))
        except FileNotFoundError:
            continue
    bound = []
    for family in ("tcp", "tcp6"):
        for line in (proc / "net" / family).read_text().splitlines()[1:]:
            row = line.split()
            if row[3] == "0A" and f"socket:[{row[9]}]" in sockets:
                bound.append(row[1])
    return bound == [f"0100007F:{port:04X}"]


@contextlib.contextmanager
def server(executable, directory, env, actors):
    keys = {role: secrets.token_hex(32) for role in actors}
    credentials = {keys[role]: dict(role="worker", actor=actor, tenant=tenant)
                   for role, (tenant, actor) in actors.items()}
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    process = subprocess.Popen([executable, "serve", str(port)], cwd=directory,
                               env=dict(env, OPENMSP_KEYS=json.dumps(credentials)),
                               stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        deadline = time.monotonic() + 12
        while not owns_listener(process, port):
            check(process.poll() is None and time.monotonic() < deadline, "loopback startup failed")
            time.sleep(0.05)
        rpc(port, "", "", {})
        check(process.poll() is None, "loopback server stopped during startup")
        yield port, keys
        check(process.poll() is None, "loopback server stopped early")
    finally:
        process.terminate()
        try:
            process.wait(timeout=8)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
            raise


def claim_and_hold(channel, port, token, peer, ticket):
    # There is deliberately no destination or completion code in this process.
    grant = rpc(port, token, "ClaimDelivery", dict(destinations=[peer]))["delivery"]
    digest = check_grant(grant, peer, ticket, "first", 1)
    channel.send((grant["id"], grant["version"], grant["next_attempt_at"], digest))
    channel.recv()


def check_grant(grant, peer, ticket, actor, attempt):
    event = json.loads(grant["payload"])["event"]
    check(grant["tenant_id"] == event["tenant_id"] == "acme" and event["id"] == ticket
          and grant["subscription_id"] == peer["id"] and grant["subscription_version"] == peer["version"]
          and grant["callback_url"] == peer["url"] and grant["status"] == "sending"
          and grant["lease_actor"] == actor and grant["attempt_count"] == attempt, "wrong claim or event")
    return hashlib.sha256(grant["payload"].encode()).hexdigest()


def interrupt(port, token, peer, ticket):
    ctx = multiprocessing.get_context("spawn")
    with contextlib.ExitStack() as scope:
        parent, child = (scope.enter_context(end) for end in ctx.Pipe())
        worker = ctx.Process(target=claim_and_hold, args=(child, port, token, peer, ticket))
        worker.start()
        try:
            check(parent.poll(15), "worker failed to claim")
            grant = parent.recv()
            check(worker.is_alive(), "consumer exited before interruption")
        finally:
            worker.terminate()
            worker.join(timeout=8)
            if worker.is_alive():
                worker.kill()
                worker.join(timeout=8)
            check(worker.exitcode == -signal.SIGTERM, "consumer interruption was not confirmed")
            worker.close()
        return grant


def exercise(executable, directory):
    db = directory / "test.db"
    env = {"OPENMSP_DB": str(db), "OPENMSP_SECRET": secrets.token_hex(32)}

    def cli(*args, data=None):
        result = subprocess.run([executable, *args], cwd=directory, env=env, text=True, capture_output=True,
                                input=json.dumps(data) if data is not None else "", timeout=20)
        check(result.returncode == 0 and not result.stderr, f"{args[:2]} failed")
        return json.loads(result.stdout)

    def call(method, **data):
        if method != "CreateTenant":
            data["tenant_id"] = "acme"
        if not method.startswith(("List", "Get")):
            data["idempotency_key"] = secrets.token_hex(16)
        return cli("call", method, "-", data=data)

    def history(version):
        return call("GetPerformanceHistory", monitor_id=monitor, metric_key="ready", profile_version=version)["points"]

    def queue():
        values = call("ListWebhookDeliveries", subscription_id=route["id"])["deliveries"]
        check(all("payload" not in item and "lease" not in item for item in values), "private claim in public list")
        return values

    def reading(version):
        return dict(monitor_id=monitor, expected_version=version, observed_at=int(time.time()),
                    values={"ready": {"value": 1}})

    cli("init-store")
    for tenant in ["acme", "west"]:
        call("CreateTenant", slug=tenant, display_name=tenant.title())
    site = call("RegisterSite", code="pier", name="Warehouse pier", iana_timezone="UTC", address="Building 12")["site"]
    policy = dict(kind="GAUGE", unit="boolean", history_limit=2, stale_after_secs=180,
                  threshold=dict(direction="LOW", trigger=0, clear=1, fire_after=2, clear_after=2))
    profile = dict(format="DECLARED", channel="PUSH", interval_secs=1,
                   measures=[dict(key="ready", impact="AVAILABILITY", policy=policy)])
    monitor = call("RegisterMonitor", site_id=site["id"], code="door", name="Door signal",
                   resource_uri="urn:asset:door", source_actor="sensor", profile=profile)["monitor"]["id"]
    route = call("RegisterHubSubscription", tmf_api_code="TMF621", callback_url=CALLBACK,
                 delivery_policy=dict(max_attempts=2, lease_seconds=31,
                                      retry_base_seconds=1, retry_limit_seconds=1))["subscription"]
    check(route["delivery_policy"]["lease_seconds"] == 32, "lease was not normalized")
    peer = dict(id=route["id"], version=route["version"], url=CALLBACK, secret_ref_uri="")
    request = dict(destinations=[peer])
    ticket = call("CreateWorkItem", title="First synthetic ticket", kind="TROUBLE_TICKET")["work_item"]["id"]
    initial_queue = queue()
    check(len(initial_queue) == 1 and initial_queue[0]["status"] == "pending", "expected one initial event")
    actors = {"sensor": ("acme", "sensor"), "sender": ("acme", "first"), "west": ("west", "sensor")}
    with server(executable, directory, env, actors) as (port, initial):
        observed = []
        for k in range(3):
            if k:
                delay = max(0, sample["observed_at"] + 1.05 - time.time())
                check(delay <= 2, "clock moved backwards")
                time.sleep(delay)
            sample = reading(1)
            observed.append(sample["observed_at"])
            result = rpc(port, initial["sensor"], "RecordMonitorSnapshot", sample)
            check(result["samples"] == 1, "sample missing")
        retained = history(1)
        check([row["sample"]["observed_at"] for row in retained] == observed[1:], "retention limit failed")
        before = db.read_bytes()
        rpc(port, initial["west"], "RecordMonitorSnapshot", sample, 403, tenant="west")
        foreign = rpc(port, initial["west"], "ClaimDelivery", request, tenant="west")
        check(foreign["idle"] and foreign["unavailable"] == 1 and db.read_bytes() == before, "cross-company mutation")
        delivery_id, version, deadline, payload = interrupt(port, initial["sender"], peer, ticket)
        lost_at = time.monotonic()
        check(delivery_id == initial_queue[0]["id"] and queue()[0]["status"] == "sending", "lost claim")
    print("Stopped an isolated consumer before dispatch. Two retained samples and one open lease.", flush=True)

    actors["sender"] = ("acme", "replacement")
    with server(executable, directory, env, actors) as (port, current):
        before = db.read_bytes()
        rpc(port, initial["sensor"], "RecordMonitorSnapshot", sample, 401)
        rpc(port, initial["sender"], "ClaimDelivery", request, 401)
        rpc(port, current["sender"], "RecordMonitorSnapshot", sample, 403)
        result = rpc(port, current["sensor"], "RecordMonitorSnapshot", sample)
        check(result["duplicate"] and result["samples"] == 0, "retained sample repeated")
        rpc(port, current["sensor"], "RecordMonitorSnapshot", dict(sample, observed_at=observed[0]), 409)
        row = {k: v for k, v in sample.items() if k != "observed_at"}
        frame = dict(readings=[row] * 129, observed_at=int(time.time()))
        fault = rpc(port, current["sensor"], "RecordMonitorFrame", frame, 400)
        check("Supply 1 to 128 monitor readings." in json.dumps(fault), "wrong frame refusal")
        stale = rpc(port, current["sender"], "ClaimDelivery", dict(destinations=[dict(peer, version=2)]))
        check(stale["idle"] and stale["unavailable"] == 1, "unpinned route")
        early = rpc(port, current["sender"], "ClaimDelivery", request)
        check(time.time() < deadline, "host too slow to verify a live lease")
        check(early["idle"], "live lease was stolen")
        check(db.read_bytes() == before, "refusal or duplicate changed the store")
        revision = call("UpdateMonitor", monitor_id=monitor, expected_version=1,
                        name="Replacement door signal", reason="Local collector cutover")["monitor"]
        check(revision["version"] == 2 and history(2) == [], "new series was not empty")
        before = db.read_bytes()
        rpc(port, current["sensor"], "RecordMonitorSnapshot", sample, 409)
        check(db.read_bytes() == before, "old revision changed the store")
        rpc(port, current["sensor"], "RecordMonitorSnapshot", reading(2))
        check(history(1) == retained and len(history(2)) == 1, "historical series changed")

        remaining = deadline - time.time()
        check(0 < remaining <= 33, "repeat on an idle host with a stable clock")
        time.sleep(remaining + 0.05)
        grant = rpc(port, current["sender"], "ClaimDelivery", request)["delivery"]
        interruption = time.monotonic() - lost_at
        check(grant["id"] == delivery_id and grant["version"] == version + 1
              and check_grant(grant, peer, ticket, "replacement", 2) == payload,
              "replacement did not receive the same event")
        # The simulated destination is an exclusive local receipt. Never follow the URL.
        receipt = directory / "receipt"
        with receipt.open("x") as target:
            target.write(delivery_id + " " + payload)
        report = dict(delivery_id=delivery_id, lease=grant["lease"], http_status=202, idempotency_key="receipt")
        rpc(port, current["sender"], "CompleteDelivery", report, discard=True)
    settled = cli("verify-store")["snapshot_id"]
    print(f"Reclaimed the same event after {interruption:.3f} s. Discarded the completion response body.", flush=True)

    with server(executable, directory, env, actors) as (port, replacement):
        before = db.read_bytes()
        result = rpc(port, replacement["sender"], "CompleteDelivery", report)
        check(result["status"] == "delivered" and db.read_bytes() == before, "completion replay changed state")
        check(cli("verify-store")["snapshot_id"] == settled, "receipt or snapshot changed on replay")
        call("CreateWorkItem", title="Second synthetic ticket", kind="TROUBLE_TICKET")
        call("UnregisterHubSubscription", subscription_id=route["id"], expected_version=route["version"])
        off = rpc(port, replacement["sender"], "ClaimDelivery", request)
        check(off["idle"] and off["unavailable"] == 1, "retired destination still available")
    rows = queue()
    check(len(rows) == 2 and sorted((r["status"], r["attempt_count"]) for r in rows)
          == [("cancelled", 0), ("delivered", 2)], "unexpected delivery history")
    check(next(r for r in rows if r["id"] == delivery_id)["last_http_status"] == 202, "receipt did not match")
    check(receipt.read_text() == delivery_id + " " + payload and history(1) == retained and len(history(2)) == 1,
          "destination or collector history diverged")
    cli("verify-store")
    print("Verified one simulated receipt, one unsent cancellation and both observation windows.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("executable", type=Path)
    args = parser.parse_args()
    check(os.geteuid() != 0 and not any(k.startswith("OPENMSP_") for k in os.environ), "Use a clean unprivileged shell.")
    check(args.executable.is_file() and not args.executable.is_symlink(), "Select the installed executable.")
    os.umask(0o077)
    with tempfile.TemporaryDirectory(prefix="worker-handoff-") as folder:
        exercise(args.executable.resolve(), Path(folder))
