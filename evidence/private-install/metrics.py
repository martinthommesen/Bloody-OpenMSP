"""Compare two companies' local gauges before a store outage and after a verified restore."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from threading import Barrier, BrokenBarrierError
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rehearse as lab


WINDOWS = {"acme": 900, "west": 1800}
GAUGES = "Stop collection. Compare the company, window, gauges and current operations."
GAP = "Treat this as a gap. Check the selected volume and preserve the original store."


def parse_gauges(payload):
    """Read the integer samples emitted by this application, rejecting duplicate series."""
    samples = {}
    for line in payload.decode("ascii").splitlines():
        if line.startswith(("# TYPE ", "# HELP ")):
            continue
        match = re.fullmatch(r"openmsp_([^ ]+) ([0-9]+)", line)
        lab.need(match and match[1] not in samples, GAUGES)
        samples[match[1]] = int(match[2])
    lab.need(samples, GAUGES)
    return samples


def gauge_values(report):
    """Project the public GetCompanyOperations fields onto the documented series."""
    signals = report["signals"]
    backlog = report["backlog"]
    reviews = report["fulfillment"]
    values = {
        "monitors": signals["monitors"],
        "monitors_missing": signals["missing"],
        'monitor_alerts{state="unacknowledged"}': signals["unacknowledged"],
        'monitor_alerts{state="acknowledged"}': signals["firing"] - signals["unacknowledged"],
        "open_cases": report["overview"]["open_cases"],
        "active_impacts": report["impacts"]["active"],
        "order_reviews": reviews["eligible"] + reviews["needs_peer"] + reviews["expired"],
        "action_reviews": report["uncertain_actions"],
        "deadline_window_seconds": report["window_seconds"],
        "delivery_oldest_due_seconds": backlog["oldest_due_seconds"],
        "journal_sequence": backlog["journal_sequence"],
        "journal_sealed_through": backlog["sealed_through"],
    }
    for state in ("healthy", "reduced", "impaired", "failed", "unknown"):
        values[f'services{{state="{state}"}}'] = report["overview"]["unaffected" if state == "healthy" else state]
    for state in ("ready", "unprepared", "blocked", "awaiting_sign_off"):
        values[f'sites{{readiness="{state}"}}'] = report["readiness"]["waiting" if state == "awaiting_sign_off" else state]
    for state in ("assigned", "unassigned"):
        values[f'investigations{{state="{state}"}}'] = report["impacts"][state]
    for party in ("customer", "supplier"):
        timers = report[party]
        for state in ("paused", "breached"):
            values[f'agreement_clocks{{party="{party}",state="{state}"}}'] = timers[state]
        values[f'agreement_clocks{{party="{party}",state="running"}}'] = (
            timers["active"] - timers["paused"] - timers["breached"]
        )
        values[f'agreement_clocks_upcoming{{party="{party}"}}'] = timers["upcoming"]
    for state in ("triggered", "acknowledged", "exhausted"):
        values[f'oncall_pages{{state="{state}"}}'] = backlog[state]
    for state in ("ready", "delayed", "leased", "expired", "dead_letter"):
        values[f'deliveries{{state="{state}"}}'] = backlog["dead_letters" if state == "dead_letter" else state]
    return values


def call(build, db, keys, method, **fields):
    return build.store(db, keys, "call", method, json.dumps(fields))


def read_pair(build, db, keys, sites, expected):
    image = lab.closed(db)
    checkpoint = build.store(db, keys, "verify-store")["snapshot_id"]
    lab.need(lab.hex64(checkpoint), lab.STORE)
    ready = Barrier(len(WINDOWS), timeout=30)

    def read(company):
        window = WINDOWS[company]
        site = sites[company]
        health = call(build, db, keys, "GetSiteHealth", tenant_id=company, site_id=site)
        count = expected[company]
        lab.need(health["site_id"] == site and health["health"] == "UNKNOWN" and
                 health["monitored"] == health["unknown"] == count, GAUGES)
        report = call(build, db, keys, "GetCompanyOperations", tenant_id=company, window_seconds=window)["operations"]
        ready.wait()
        raw = build.run("metrics", company, str(window), env=lab.environment(db, keys))
        samples = parse_gauges(raw)
        lab.need(report["as_of"] <= samples.pop("snapshot_timestamp_seconds") <= int(time.time()), GAUGES)
        lab.need(samples == gauge_values(report) and samples["deadline_window_seconds"] == window and
                 samples["monitors"] == samples["monitors_missing"] == count and
                 samples['sites{readiness="unprepared"}'] == 1 and samples["journal_sequence"] > 0, GAUGES)
        return samples

    with ThreadPoolExecutor(max_workers=len(WINDOWS)) as pool:
        results = dict(zip(WINDOWS, pool.map(read, WINDOWS), strict=True))
    build.verify(db, keys, checkpoint)
    lab.need(lab.closed(db) == image, lab.STORE)
    return results, checkpoint


def require_gap(result):
    lab.need(result.returncode == 1 and not result.stdout, GAP)
    error = json.loads(result.stderr)
    lab.need(error["status"] == 503 and error["code"] == "store_missing", GAP)


def register_monitor(build, db, keys, company, site, code):
    policy = dict(kind="GAUGE", unit="boolean", history_limit=2, stale_after_secs=20,
                  threshold=dict(direction="LOW", trigger=0, clear=1, fire_after=2, clear_after=2))
    profile = dict(format="DECLARED", channel="PUSH", interval_secs=5,
                   measures=[dict(key="ready", impact="AVAILABILITY", policy=policy)])
    call(build, db, keys, "RegisterMonitor", tenant_id=company, site_id=site, code=code, name="Warehouse signal",
         source_actor="probe", resource_uri="urn:asset:" + code, profile=profile, idempotency_key="add-" + code)


def exercise(parent, build):
    os.umask(0o077)
    lab.need(sys.platform == "linux" and os.geteuid() != 0 and os.uname().machine == "x86_64",
             "Use an unprivileged Linux x86-64 lab.")
    lab.need(not any(name.startswith("OPENMSP_") for name in os.environ), "Remove inherited OpenMSP settings.")
    lab.private(parent, 0o700, directory=True)
    lab.need(not any(parent.iterdir()) and shutil.disk_usage(parent).free >= 64 * 1024**2,
             "Use a fresh, empty private lab with 64 MiB free.")
    lab.need(any(line.split()[1:3] == ["/dev/shm", "tmpfs"] for line in Path("/proc/mounts").read_text().splitlines()),
             "Provide a private memory-backed /dev/shm for the lab key.")
    build.check()
    keys = Path(tempfile.mkdtemp(prefix="openmsp.", dir="/dev/shm"))
    with (parent / "key-directory").open("x") as handle:
        handle.write(str(keys) + "\n")
    with (keys / "database").open("xb") as handle:
        handle.write(build.run("generate-key"))
    db = parent / "live" / "openmsp.db"
    db.parent.mkdir()
    lab.need(build.store(db, keys, "init-store")["ready"], lab.STORE)
    sites = {}
    for company in WINDOWS:
        call(build, db, keys, "CreateTenant", slug=company, display_name=company.title())
        site = call(build, db, keys, "RegisterSite", tenant_id=company, code="pier", name="Warehouse pier",
                    iana_timezone="UTC", address="Building 12", idempotency_key="site")["site"]
        lab.need(site["tenant_id"] == company, GAUGES)
        sites[company] = site["id"]
    lab.need(sites["acme"] != sites["west"], GAUGES)
    for code in ("door", "pump"):
        register_monitor(build, db, keys, "acme", sites["acme"], code)
    first, previous = read_pair(build, db, keys, sites, {"acme": 2, "west": 0})
    register_monitor(build, db, keys, "west", sites["west"], "door")
    counts = {"acme": 2, "west": 1}
    latest, checkpoint = read_pair(build, db, keys, sites, counts)
    lab.need(previous != checkpoint and first["acme"] == latest["acme"] and
             first["west"]["journal_sequence"] < latest["west"]["journal_sequence"], GAUGES)
    print("Both company reads agreed. West changed from zero monitors to one. Acme retained two.")

    image = lab.closed(db)
    lab.record_checkpoint(parent, checkpoint)
    backup = lab.copy(db, "backup", image)
    build.verify(backup, keys, checkpoint)
    # No service, writers or open database handles. Keep the original lab file.
    held = parent / "held" / db.name
    held.parent.mkdir()
    db.rename(held)
    for company, window in WINDOWS.items():
        result = subprocess.run(build.command("metrics", company, str(window)), cwd=build.path,
                                env=lab.environment(db, keys), capture_output=True, stdin=subprocess.DEVNULL, timeout=30)
        require_gap(result)
        lab.need(not any(db.parent.iterdir()), GAP)
    print("Both unavailable reads reported store_missing with no samples or replacement database.")

    restored = lab.copy(backup, "restored", image)
    lab.require_mismatch(build, restored, keys, previous)
    lab.need(lab.closed(restored) == image, lab.STORE)
    build.verify(restored, keys, checkpoint)
    lab.need(read_pair(build, restored, keys, sites, counts) == (latest, checkpoint), GAUGES)
    lab.need(all(lab.closed(path) == image for path in (held, backup, restored)), lab.STORE)
    lab.check_checkpoint(parent, checkpoint)
    print("The restored checkpoint and both gauge sets matched. All three closed copies agree.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parent", type=Path)
    parser.add_argument("--stage", nargs=4, required=True, metavar=("PATH", "COMMIT", "EXE_SHA", "MANIFEST_SHA"))
    args = parser.parse_args()
    try:
        exercise(args.parent, lab.Release(*args.stage))
    except (lab.Stop, OSError, ValueError, LookupError, TypeError, BrokenBarrierError,
            subprocess.SubprocessError, KeyboardInterrupt) as error:
        print("Stopped. Preserve the private lab.", error if isinstance(error, lab.Stop) else
              "Check the selected build, store and collector inputs.", file=sys.stderr)
        sys.exit(1)
