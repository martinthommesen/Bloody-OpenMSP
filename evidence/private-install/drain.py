"""Exercise the configured Linux loopback listener on one synthetic installation."""

import argparse
import json
import os
import shutil
import signal
import socket
import subprocess
import sys
from http.client import HTTPException, HTTPResponse
from pathlib import Path
from time import monotonic, sleep

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rehearse as lab

STOP = "Stop traffic. Check the listener, exit status, active requests and store before restarting."
HOST = b" HTTP/1.1\r\nHost: 127.0.0.1:3000\r\n"


def read(sock, expected, closing):
    with HTTPResponse(sock) as response:
        response.begin()
        lab.need(response.status == 200 and response.read() == expected and response.will_close == closing, STOP)


def exercise(build, db, keys, event, finish):
    env = lab.environment(db, keys)
    env["OPENMSP_KEYS"] = json.dumps({lab.key(keys, "river"): {"actor": "river", "tenant": "acme", "role": "requester"}})
    child = subprocess.Popen(build.command("serve", "3000"), cwd=build.path, env=env,
                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        deadline = monotonic() + 10
        while not lab.loopback(child.pid):
            lab.need(child.poll() is None and monotonic() < deadline, lab.LISTENER)
            sleep(0.01)
        # A request is in progress before the second connection gets a reply.
        with socket.create_connection(lab.ADDRESS, 10) as active:
            active.sendall(b"GET /readyz" + HOST)
            with socket.create_connection(lab.ADDRESS, 10) as idle:
                idle.sendall(b"GET /livez" + HOST + b"\r\n")
                read(idle, b"ok\n", False)
                start = monotonic()
                child.send_signal(event)
                # Closing an idle keep-alive is the observable start of drain.
                lab.need(idle.recv(1) == b"", STOP)
            if finish:
                active.sendall(b"\r\n")
                read(active, b"ready\n", True)
            lab.need(active.recv(1) == b"", STOP)
            elapsed = monotonic() - start
            if not finish:
                lab.need(4.9 <= elapsed <= 5.5, STOP)
            lab.need(child.wait(timeout=10) == 0, STOP)
            outcome = "answered and closed" if finish else "unfinished request closed"
            print(f"{event.name} {outcome} in {elapsed:.3f} seconds, process exited zero")
    finally:
        if child.poll() is None:
            child.kill()
            child.wait()


def run(parent, build):
    os.umask(0o077)
    lab.need(sys.platform == "linux" and os.geteuid() != 0 and os.uname().machine == "x86_64",
             "Select a private, unprivileged Linux x86-64 lab.")
    lab.need(not any(name.startswith("OPENMSP_") for name in os.environ), "Remove inherited OpenMSP settings.")
    lab.private(parent, 0o700, directory=True)
    lab.need(not any(parent.iterdir()) and shutil.disk_usage(parent).free >= 64 * 1024**2,
             "Preserve the directory. Select a new empty lab with 64 MiB available.")
    lab.need(any(line.split()[1:3] == ["/dev/shm", "tmpfs"] for line in Path("/proc/mounts").read_text().splitlines()),
             "Use a private memory-backed /dev/shm for lab keys.")
    lab.need(all(os.access("/proc/self/net/" + name, os.R_OK) for name in ("tcp", "tcp6")), lab.LISTENER)
    with socket.socket() as probe:
        probe.bind(lab.ADDRESS)
    build.check()
    live, keys, _ = lab.install(parent, build)
    image = lab.closed(live)
    checkpoint = build.store(live, keys, "verify-store")["snapshot_id"]
    lab.need(lab.hex64(checkpoint), lab.STORE)
    for event, finish in [(signal.SIGTERM, True), (signal.SIGINT, True), (signal.SIGTERM, False)]:
        exercise(build, live, keys, event, finish)
        build.verify(live, keys, checkpoint)
        lab.need(lab.closed(live) == image, lab.STORE)
    print("The stopped store matched the original bytes and checkpoint after every trial.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parent", type=Path)
    parser.add_argument("--stage", nargs=4, required=True, metavar=("PATH", "COMMIT", "EXE_SHA", "MANIFEST_SHA"))
    args = parser.parse_args()
    try:
        run(args.parent, lab.Release(*args.stage))
    except (lab.Stop, OSError, ValueError, LookupError, TypeError, HTTPException,
            subprocess.SubprocessError, KeyboardInterrupt) as error:
        print("Stopped. Preserve the lab.", error if isinstance(error, lab.Stop) else STOP, file=sys.stderr)
        sys.exit(1)
