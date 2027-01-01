"""Exercise the locally built OpenMSP on loopback with a new synthetic store."""

import contextlib
import http.client
import json
import os
from pathlib import Path
import secrets
import socket
import subprocess
import tempfile
import time


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


@contextlib.contextmanager
def server(binary, directory, env, worker):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    process = subprocess.Popen(
        [binary, "serve", str(port)], cwd=directory, env=env,
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    def send(operation, data, token=worker, expected=200):
        require(process.poll() is None, "loopback server exited")
        connection = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
        try:
            if operation:
                headers = {"Content-Type": "application/json", "Authorization": "Bearer " + token}
                connection.request("POST", "/rpc/" + operation, json.dumps(dict(data, tenant_id="acme")), headers)
            else:
                connection.request("GET", "/readyz")
            response = connection.getresponse()
            body = response.read()
            require(response.status == expected, f"{operation or 'readyz'}: HTTP {response.status}")
            if operation:
                return json.loads(body)
        finally:
            connection.close()

    try:
        deadline = time.monotonic() + 8
        while True:
            try:
                send("", {})
                break
            except ConnectionRefusedError:
                require(time.monotonic() < deadline, "server failed to start")
                time.sleep(0.05)
        print(f"Started loopback process {process.pid}", flush=True)
        yield send
    finally:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
            raise


def exercise(binary, directory):
    worker, other = secrets.token_hex(32), secrets.token_hex(32)
    db = directory / "company.db"
    env = {
        "PATH": os.environ["PATH"],
        "OPENMSP_DB": str(db),
        "OPENMSP_SECRET": secrets.token_hex(32),
        "OPENMSP_KEYS": json.dumps({
            worker: {"role": "worker", "tenant": "acme", "actor": "probe"},
            other: {"role": "worker", "tenant": "acme", "actor": "other"},
        }),
    }

    def cli(*arguments, data=None):
        result = subprocess.run(
            [binary, *arguments], input=json.dumps(data) if data else "", cwd=directory,
            env=env, capture_output=True, timeout=15, text=True,
        )
        require(result.returncode == 0, f"{arguments[0]} failed")
        return json.loads(result.stdout)

    def call(operation, **data):
        if operation != "CreateTenant":
            data["tenant_id"] = "acme"
        if operation in ("RegisterSite", "RegisterMonitor"):
            data["idempotency_key"] = operation + "-" + data["code"]
        return cli("call", operation, "-", data=data)

    def enroll(channel):
        signal = {
            "key": "ready", "impact": "AVAILABILITY",
            "policy": {
                "kind": "GAUGE", "unit": "boolean", "history_limit": 2, "stale_after_secs": 20,
                "threshold": {"direction": "LOW", "trigger": 0, "clear": 1, "fire_after": 2, "clear_after": 2},
            },
        }
        result = call(
            "RegisterMonitor", site_id=site, code=channel.lower(), name="Service signal",
            source_actor="probe", resource_uri="urn:asset:" + channel.lower(),
            profile={"format": "DECLARED", "channel": channel, "interval_secs": 5, "measures": [signal]},
        )
        return result["monitor"]["id"]

    cli("init-store")
    call("CreateTenant", slug="acme", display_name="Acme")
    site = call("RegisterSite", code="pier", name="Warehouse pier", iana_timezone="UTC", address="Building 12")["site"]["id"]
    push, poll = enroll("PUSH"), enroll("POLL")
    routes = {"monitors": [{"id": poll, "version": 1}]}
    with server(binary, directory, env, worker) as send:
        first = {"monitor_id": push, "expected_version": 1, "observed_at": int(time.time()), "values": {"ready": {"value": 0}}}
        result = send("RecordMonitorSnapshot", first)
        require(result["samples"] == 1 and result["raised"] == 0, "first sample must leave a pending alarm")
        grant = send("ClaimMonitorPoll", routes)
        require(grant["monitor_id"] == poll and grant["expected_version"] == 1, "missing initial lease")

    initial = cli("verify-store")
    with server(binary, directory, env, worker) as send:
        original = db.read_bytes()
        duplicate = send("RecordMonitorSnapshot", first)
        require(duplicate["samples"] == 0 and duplicate["duplicate"] and db.read_bytes() == original, "duplicate changed state")
        require(send("ClaimMonitorPoll", routes)["idle"] and db.read_bytes() == original, "lease did not survive")
        report = {
            "monitor_id": poll, "expected_version": 1, "lease": grant["lease"],
            "observed_at": int(time.time()), "values": {"ready": {"value": 1}},
        }
        send("ReportMonitorPoll", report, other, 403)
        require(db.read_bytes() == original, "wrong worker changed state")
        require(send("ReportMonitorPoll", report)["samples"] == 1, "valid worker failed to report")
        time.sleep(max(0, first["observed_at"] + 5.05 - time.time()))
        second = send("RecordMonitorSnapshot", dict(first, observed_at=first["observed_at"] + 5))
        require(second["samples"] == 1 and second["raised"] == 1, "second sample did not raise the alarm")

    current = cli("verify-store")
    with server(binary, directory, env, worker) as send:
        before = db.read_bytes()
        send("ReportMonitorPoll", report, expected=403)
        require(db.read_bytes() == before, "spent lease changed state")

    require(current == cli("verify-store") and current != initial, "store inspection disagrees")
    points = call("GetPerformanceHistory", monitor_id=push, metric_key="ready")["points"]
    require(len(points) == 2 and points[-1]["status"]["active"], "unexpected retained history")
    require(call("GetMonitor", monitor_id=poll)["monitor"]["poll"]["outcome"] == "COLLECTED", "missing poll outcome")
    print("Verified the alarm streak, exact retry and single-use lease across three processes.")


if __name__ == "__main__":
    executable = Path(__file__).resolve().parents[2] / "openmsp"
    require(executable.is_file() and not executable.is_symlink(), "build ./openmsp first")
    with tempfile.TemporaryDirectory(prefix="monitor-restart-") as private:
        exercise(executable, Path(private))
