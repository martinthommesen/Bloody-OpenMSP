"""Reconcile stored-load observations and run summaries without a service connection.

Reads evidence/stored-load/offers.tsv and evidence/stored-load/runs.jsonl,
recomputes every group and checks the accounting identities from issue #654.
Exits non-zero on any mismatch so a partial or altered matrix cannot be quoted.
"""
import argparse
import csv
import json
import sys

OFFER_HEADER = (
    "mode", "run", "id", "tenant", "operation", "due", "started", "ended",
    "result", "error", "entry", "cpu_ns", "allocated", "read_bytes",
    "written_bytes", "waits", "wait_ns", "retries",
)
RUN_FIELDS = (
    "mode", "run", "workers", "concentrated", "start", "cutoff", "elapsed_ns",
    "peak_active", "pending_at_cutoff", "live_bytes", "backup_bytes",
    "restored_bytes", "restore_check_ns", "peak_rss", "groups",
)
GROUP_FIELDS = (
    "group", "offered", "accepted", "refused", "unknown_admission", "by_cutoff",
    "after_cutoff", "failed", "unresolved", "in_target", "timed_out", "retries",
    "scheduled_ns",
)
RESULTS = ("Verified", "Refused", "Failed", "Unresolved", "UnknownAdmission")
TARGET_NS = 200000000
TIMEOUT_NS = 2000000000
INT_FIELDS = (
    "id", "due", "started", "ended", "cpu_ns", "allocated", "read_bytes",
    "written_bytes", "waits", "wait_ns", "retries",
)
OPTIONAL_INT_FIELDS = ("written_bytes",)


def check(condition, message):
    if not condition:
        raise ValueError(message)


def unit_cost(total_minor, successes):
    if successes == 0:
        return "undefined: zero successes"
    if total_minor is None:
        return "unpriced"
    if total_minor % successes == 0:
        return str(total_minor // successes)
    return "%d/%d" % (total_minor, successes)


def read_offers(source):
    reader = csv.DictReader(source, delimiter="\t")
    check(tuple(reader.fieldnames or ()) == OFFER_HEADER, "unexpected offers.tsv headings")
    rows = []
    seen = set()
    for line, raw in enumerate(reader, 2):
        check(None not in raw and all(value is not None for value in raw.values()),
              "row %d: wrong column count" % line)
        row = {"mode": raw["mode"], "result": raw["result"], "error": raw["error"],
               "entry": raw["entry"], "tenant": raw["tenant"], "operation": raw["operation"]}
        check(row["mode"] in ("pilot", "pressure", "small"), "row %d: unknown mode" % line)
        check(row["result"] in RESULTS, "row %d: unknown result" % line)
        try:
            for key in INT_FIELDS:
                text = raw[key]
                if key in OPTIONAL_INT_FIELDS and text == "":
                    row[key] = None
                else:
                    check(text.isascii() and text.isdecimal(), "row %d: bad %s" % (line, key))
                    row[key] = int(text)
        except ValueError:
            raise
        row["run"] = raw["run"]
        check(raw["run"].isascii() and raw["run"].isdecimal(), "row %d: bad run" % line)
        row["run"] = int(raw["run"])
        key = (row["mode"], row["run"], row["id"])
        check(key not in seen, "row %d: duplicate operation identity %r" % (line, key))
        seen.add(key)
        rows.append(row)
    check(rows, "empty offers table")
    return rows


def read_runs(source):
    runs = []
    seen = set()
    for line, text in enumerate(source, 1):
        if not text.strip():
            continue
        try:
            row = json.loads(text)
        except json.JSONDecodeError as error:
            raise ValueError("runs line %d: %s" % (line, error))
        check(isinstance(row, dict) and tuple(sorted(row.keys())) == tuple(sorted(RUN_FIELDS)),
              "runs line %d: unexpected fields" % line)
        key = (row["mode"], row["run"])
        check(key not in seen, "runs line %d: duplicate run" % line)
        seen.add(key)
        check(isinstance(row["groups"], list), "runs line %d: groups must be a list" % line)
        for group in row["groups"]:
            check(isinstance(group, dict) and tuple(sorted(group.keys())) == tuple(sorted(GROUP_FIELDS)),
                  "runs line %d: unexpected group fields" % line)
            check(isinstance(group["scheduled_ns"], dict) and
                  tuple(sorted(group["scheduled_ns"].keys())) == ("p50", "p95", "p99"),
                  "runs line %d: unexpected percentile fields" % line)
        runs.append(row)
    check(runs, "empty runs file")
    return runs


def ranks(times, offered):
    ordered = sorted(times)
    result = {}
    for percent, name in ((50, "p50"), (95, "p95"), (99, "p99")):
        if offered == 0:
            result[name] = None
            continue
        rank = (offered * percent + 99) // 100
        result[name] = ordered[rank - 1] if rank <= len(ordered) else None
    return result


def summarize_group(rows, cutoff, group):
    offered = accepted = refused = unknown = by_cutoff = after_cutoff = 0
    failed = unresolved = in_target = timed_out = retries = 0
    elapsed = []
    for row in rows:
        if group != "all" and group != row["tenant"] and group != row["operation"]:
            continue
        offered += 1
        retries += row["retries"]
        duration = row["ended"] - row["due"]
        if duration > TIMEOUT_NS:
            timed_out += 1
        if row["result"] == "Refused":
            refused += 1
            continue
        if row["result"] == "UnknownAdmission":
            unknown += 1
            continue
        accepted += 1
        if row["result"] == "Failed":
            failed += 1
        elif row["result"] == "Unresolved":
            unresolved += 1
        else:
            if row["ended"] <= cutoff:
                by_cutoff += 1
            else:
                after_cutoff += 1
            if duration <= TARGET_NS:
                in_target += 1
            if duration <= TIMEOUT_NS:
                elapsed.append(duration)
    return {
        "group": group,
        "offered": offered,
        "accepted": accepted,
        "refused": refused,
        "unknown_admission": unknown,
        "by_cutoff": by_cutoff,
        "after_cutoff": after_cutoff,
        "failed": failed,
        "unresolved": unresolved,
        "in_target": in_target,
        "timed_out": timed_out,
        "retries": retries,
        "scheduled_ns": ranks(elapsed, offered),
    }


def validate_offer(row):
    check(row["started"] >= row["due"], "operation %r started before due" % row["id"])
    check(row["ended"] > row["started"], "operation %r has reversed interval" % row["id"])
    if row["result"] == "Verified" and row["operation"] == "AppendTimelineEntry":
        check(row["entry"] != "", "verified reply %r lacks entry id" % row["id"])


def reconcile(offers, runs):
    by_run = {}
    seen = set()
    for row in offers:
        validate_offer(row)
        identity = (row["mode"], row["run"], row["id"])
        check(identity not in seen, "duplicate operation identity %r" % (identity,))
        seen.add(identity)
        by_run.setdefault((row["mode"], row["run"]), []).append(row)
    run_keys = {(run["mode"], run["run"]) for run in runs}
    check(set(by_run) == run_keys, "offers and runs name different runs")
    checked = []
    for run in sorted(runs, key=lambda item: (item["mode"], item["run"])):
        key = (run["mode"], run["run"])
        rows = by_run[key]
        start, cutoff = run["start"], run["cutoff"]
        check(cutoff > start, "run %r has invalid cutoff" % (key,))
        for row in rows:
            check(start <= row["due"] < cutoff, "operation %r due outside run" % row["id"])
        check(run["elapsed_ns"] == max(cutoff, max(row["ended"] for row in rows)) - start,
              "run %r elapsed mismatch" % (key,))
        pending = sum(1 for row in rows if row["ended"] > cutoff)
        check(run["pending_at_cutoff"] == pending, "run %r pending mismatch" % (key,))
        active = 0
        for row in rows:
            count = sum(1 for other in rows if other["started"] <= row["started"] < other["ended"])
            active = max(active, count)
        check(run["peak_active"] == active, "run %r peak overlap mismatch" % (key,))
        operations = sorted({row["operation"] for row in rows})
        if run["mode"] in ("pilot", "pressure"):
            tenants = ["firm-%d" % index for index in range(5)] + ["*"]
        else:
            tenants = ["firm-0"]
        observed_tenants = {row["tenant"] for row in rows}
        check(observed_tenants.issubset(set(tenants)),
              "run %r contains an unexpected tenant" % (key,))
        expected = {}
        for group in operations + tenants + ["all"]:
            expected[group] = summarize_group(rows, cutoff, group)
        stored = {group["group"]: group for group in run["groups"]}
        check(set(stored) == set(expected), "run %r group set mismatch" % (key,))
        for name, want in expected.items():
            check(stored[name] == want, "run %r group %s mismatch" % (key, name))
        for group in run["groups"]:
            offered = group["offered"]
            check(group["offered"] == group["accepted"] + group["refused"] + group["unknown_admission"],
                  "run %r group %s admission identity" % (key, group["group"]))
            check(group["accepted"] == group["by_cutoff"] + group["after_cutoff"] +
                  group["failed"] + group["unresolved"],
                  "run %r group %s completion identity" % (key, group["group"]))
            check(group["offered"] == offered, "unreachable")
        all_group = stored["all"]
        op_sum = sum(stored[name]["offered"] for name in operations)
        tenant_sum = sum(stored[name]["offered"] for name in tenants)
        check(op_sum == all_group["offered"] == tenant_sum,
              "run %r groups do not sum to all" % (key,))
        check(run["live_bytes"] > 0 and run["backup_bytes"] > 0 and run["restored_bytes"] > 0,
              "run %r missing stored size" % (key,))
        checked.append({
            "mode": run["mode"], "run": run["run"], "workers": run["workers"],
            "concentrated": run["concentrated"], "offered": all_group["offered"],
            "accepted": all_group["accepted"], "by_cutoff": all_group["by_cutoff"],
            "after_cutoff": all_group["after_cutoff"], "refused": all_group["refused"],
            "unknown_admission": all_group["unknown_admission"], "failed": all_group["failed"],
            "unresolved": all_group["unresolved"], "retries": all_group["retries"],
            "timed_out": all_group["timed_out"], "pending_at_cutoff": pending,
            "live_bytes": run["live_bytes"], "backup_bytes": run["backup_bytes"],
            "restored_bytes": run["restored_bytes"], "peak_rss": run["peak_rss"],
            "p50_ns": all_group["scheduled_ns"]["p50"],
            "p95_ns": all_group["scheduled_ns"]["p95"],
            "p99_ns": all_group["scheduled_ns"]["p99"],
        })
    totals = {}
    for row in checked:
        mode = row["mode"]
        bucket = totals.setdefault(mode, {
            "runs": 0, "offered": 0, "accepted": 0, "by_cutoff": 0,
            "after_cutoff": 0, "refused": 0, "unknown_admission": 0,
            "failed": 0, "unresolved": 0, "retries": 0, "timed_out": 0,
        })
        bucket["runs"] += 1
        for key in ("offered", "accepted", "by_cutoff", "after_cutoff", "refused",
                    "unknown_admission", "failed", "unresolved", "retries", "timed_out"):
            bucket[key] += row[key]
    for bucket in totals.values():
        bucket["successes"] = bucket["by_cutoff"] + bucket["after_cutoff"]
        bucket["cost_per_success"] = unit_cost(None, bucket["successes"])
    return {
        "model": "openmsp/stored-load/reconcile-1",
        "runs": checked,
        "totals": totals,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("offers", nargs="?", default="evidence/stored-load/offers.tsv")
    parser.add_argument("runs", nargs="?", default="evidence/stored-load/runs.jsonl")
    parser.add_argument("--cost-minor", type=int, default=None,
                        help="optional total run cost in integer minor units")
    args = parser.parse_args(argv)
    try:
        with open(args.offers, newline="", encoding="utf-8") as handle:
            offers = read_offers(handle)
        with open(args.runs, encoding="utf-8") as handle:
            runs = read_runs(handle)
        report = reconcile(offers, runs)
    except (OSError, ValueError) as error:
        sys.stderr.write("stored-load reconciliation failed: %s\n" % error)
        return 2
    if args.cost_minor is not None:
        for bucket in report["totals"].values():
            bucket["cost_minor"] = args.cost_minor
            bucket["cost_per_success"] = unit_cost(args.cost_minor, bucket["successes"])
    json.dump(report, sys.stdout, indent=2, sort_keys=True)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
