"""Recompute the paired alarm timings from the retained pgcheck receipts."""

import argparse
import csv
import hashlib
import json
import math
import os
import re
import subprocess
from decimal import Decimal
from pathlib import Path
from statistics import stdev


def statements(tree):
    """Read the literals in source order from the recorded Git tree, without a checkout."""
    paths = {
        "adapters/database/postgres": (
            "client/connect", "client/session", "client/preflight", "records", "membership",
            "transfer", "readback", "verify_members", "directory_pair",
        ),
        "tests/postgres": (
            "measure_evidence", "updates", "qualification", "progress", "rollback_timeout",
            "recovery", "rows", "access",
        ),
    }
    for directory, files in paths.items():
        for stem in files:
            path = f"{directory}/{stem}.blood"
            raw = subprocess.check_output(
                ["git", "cat-file", "blob", f"{tree}:{path}"],
                env={**os.environ, "GIT_NO_LAZY_FETCH": "1"},
            ).decode("utf-8")
            literals = re.findall(r'\bc("(?:[^"\\\n]|\\.)*")', raw)
            queries = (json.loads(s) for s in literals if re.match(
                r'"(?:SELECT|DELETE|BEGIN|ROLLBACK|COMMIT|INSERT|WITH|UPDATE|SET|RESET|CREATE)\b', s))
            for ordinal, query in enumerate(queries, 1):
                yield (path, str(ordinal)), hashlib.sha256(query.encode()).hexdigest()


def check_sql():
    before = dict(statements("7c2da5c7991add699536bda32217181e862e4199"))
    after = dict(statements("5b26e06a44e779fe3639217e0f0c02c8c96dc668"))
    expected = [[path, n, digest, after.get((path, n), "-")] for (path, n), digest in before.items()]
    with Path(__file__).with_name("alarm-statements.tsv").open(encoding="utf-8", newline="") as stream:
        rows = csv.reader(stream, delimiter="\t")
        if (next(rows) != ["path", "ordinal", "before_sha256", "after_sha256"] or list(rows) != expected
                or len(before) != 50 or len(after) != 49 or not after.keys() <= before.keys()):
            raise ValueError("SQL inventory differs from the measured source")
    print("Verified 50 before and 49 after SQL literals against the recorded Git trees.")


def load(name):
    path = Path(__file__).with_name("alarm-" + name + ".json")
    raw = path.read_text(encoding="utf-8")
    value = json.loads(raw)
    if json.dumps(value, separators=(",", ":"), ensure_ascii=False) + "\n" != raw or value["valid"] is not True:
        raise ValueError(f"{name}: expected a canonical, accepted receipt")
    return value


def check_environment(receipt):
    collector = receipt["collector"]
    expected = dict(sessions_per_snapshot=1, transactions_per_snapshot=2, queries_per_snapshot=13,
                    statements_per_snapshot=15, visible_commits_in_delta=3, visible_sessions_in_delta=1,
                    after_explicit_commit_visible=False)
    if any(collector[k] != v for k, v in expected.items()):
        raise ValueError("unexpected collector activity")
    for side in ("before", "after"):
        polls = collector["barrier_polls_" + side]
        host = receipt["host_" + side]
        if not (0 < polls <= 100 and collector["barrier_queries_" + side] == 3 * polls
                and host["available"] and host["postgres"]["available"] and host["postgres"]["threads"] > 0
                and re.fullmatch("[0-9a-f]{64}", host["cpu_model_digest"])
                and 0 <= Decimal(host["load1"]) <= 2 and 1048576 <= host["mem_available_kb"] <= host["mem_total_kb"]):
            raise ValueError(f"invalid {side} collector or host sample")
    a, b = receipt["host_before"], receipt["host_after"]
    busy, idle = b["cpu_busy"] - a["cpu_busy"], b["cpu_idle"] - a["cpu_idle"]
    if not (0 <= busy <= idle and idle > 0):
        raise ValueError("invalid or contended CPU interval")
    hardware = ("cpu_count", "cpu_model_digest", "mem_total_kb")
    if any(a[k] != b[k] for k in hardware) or a["cpu_count"] <= 0 or a["mem_total_kb"] <= 0:
        raise ValueError("host changed during run")
    if any(b[k] < a[k] for k in ("disk_sectors_read", "disk_sectors_written", "net_rx_bytes", "net_tx_bytes")):
        raise ValueError("host counters moved backwards")
    if any(b["postgres"][k] < a["postgres"][k] for k in ("utime_ticks", "stime_ticks")):
        raise ValueError("postmaster counters moved backwards")
    print(f"host: load {a['load1']} to {b['load1']}, CPU busy {100 * busy / (busy + idle):.3f}%")
    return tuple(a[k] for k in hardware)


def rank(values, percentile=50):
    return sorted(values)[math.ceil(len(values) * percentile / 100) - 1]


def compare(label, pairs, unit):
    left = [p["v25"]["elapsed_" + unit] for p in pairs]
    right = [p["record"]["elapsed_" + unit] for p in pairs]
    delta = [b - a for a, b in zip(left, right)]
    scale = 1_000_000 if unit == "ns" else 1_000
    times = [rank(left), rank(right), *(rank(delta, p) for p in (25, 50, 75, 95)), stdev(delta)]
    print(label, len(pairs), *(f"{v / scale:.3f}" for v in times),
          sum(v > 0 for v in delta), sum(v < 0 for v in delta))


def breakdown(label, pairs):
    setup = [p["record"]["setup_ns"] - p["v25"]["setup_ns"] for p in pairs]
    rest = [p["difference_ns"] - d for p, d in zip(pairs, setup)]
    print("stages", label, len(pairs), f"{rank(setup) / 1e6:.3f}", f"{rank(rest) / 1e6:.3f}",
          sum(d < 0 for d in setup), sum(d < 0 for d in rest))


def updates(name):
    receipt = load(name)
    host = check_environment(receipt)
    expected = dict(offered=84, committed=84, refused=0, timed_out=0, unresolved=0, failed=0,
                    receipts=42, delivered=42, entries=168, sessions=127, commits=381, rollbacks=0,
                    inserts=336, updates=252, accounting_ok=True, environment_ok=True, uncontended=True)
    pairs = receipt["pairs"]
    phases = [receipt[k] for k in ("setup_ns", "interval_ns", "reconciliation_ns")]
    if (len(pairs) != 42 or any(receipt[k] != v for k, v in expected.items())
            or min(phases) <= 0 or sum(phases) > 480_000_000_000 or receipt["blocks_hit"] <= 0
            or not re.fullmatch("[0-9a-f]{64}", receipt["source_digest"])):
        raise ValueError(f"{name}: incomplete or mismatched run")
    outside = receipt["interval_ns"]
    for i, pair in enumerate(pairs):
        if not (pair["matched"] and pair["trial"] == i and pair["seed"] == 6450187 + i
                and pair["record_first"] == (i % 4 in (1, 2)) and pair["warmup"] == (i < 6)
                and pair["acknowledged"] == (i % 2 == 0)
                and pair["difference_ns"] == pair["record"]["elapsed_ns"] - pair["v25"]["elapsed_ns"]):
            raise ValueError(f"{name}: inconsistent pair {i}")
        for store in ("v25", "record"):
            t = pair[store]
            if (t["outcome"] != "Committed" or t["status"] != 0
                    or not 0 < t["setup_ns"] < t["elapsed_ns"] or t["allocated"] <= 0):
                raise ValueError(f"{name}: invalid {store} result {i}")
            outside -= t["elapsed_ns"]
    if outside <= 0 or min(receipt[k] for k in ("wal_bytes", "wal_writes", "wal_syncs")) <= 0:
        raise ValueError(f"{name}: invalid enclosing interval or WAL observations")
    measured = pairs[6:]
    print(f"{name}: {outside / 1e9:.3f} s outside timed calls in loop")
    print("WAL bytes, writes, syncs:", receipt["wal_bytes"], receipt["wal_writes"], receipt["wal_syncs"])
    compare("all", measured, "ns")
    for key, labels in (("record_first", ("v25-first", "record-first")),
                        ("acknowledged", ("release", "acknowledge"))):
        for flag, label in enumerate(labels):
            compare(label, [p for p in measured if p[key] == flag], "ns")
    compare("early", measured[:18], "ns")
    compare("late", measured[18:], "ns")
    print("stages group n setup_delta50_ms remainder_delta50_ms record_setup_wins record_remainder_wins")
    breakdown("all", measured)
    breakdown("early", measured[:18])
    breakdown("late", measured[18:])
    for store in ("v25", "record"):
        calls = [p[store] for p in measured]
        elapsed = [t["elapsed_ns"] for t in calls]
        setup = [t["setup_ns"] for t in calls]
        remainder = [t - s for t, s in zip(elapsed, setup)]
        print(store, f"p95 {rank(elapsed, 95) / 1e6:.3f} ms, setup p50 {rank(setup) / 1e6:.3f} ms, "
              f"remainder p50 {rank(remainder) / 1e6:.3f} ms")
    return host, receipt["source_digest"], pairs


def io_layout():
    """Tracked operations in the PostgreSQL 18.7 pg_stat_io view, including WAL and temporary data."""
    result = {}
    relation = {"reads", "writes", "writebacks", "extends", "hits", "evictions"}
    default = {"init": relation | {"fsyncs"}, "normal": relation | {"fsyncs"},
               "bulkread": (relation - {"extends"}) | {"reuses"},
               "bulkwrite": relation | {"reuses"}, "vacuum": relation | {"reuses"}}
    temp = {"background worker", "client backend", "io worker", "slotsync worker", "walsender"}
    writers = {"background writer", "checkpointer"}
    vacuum = {"autovacuum launcher", "autovacuum worker"}
    for backend in temp | {"standalone backend", "startup"} | writers | vacuum:
        if backend in temp:
            result[backend, "temp relation", "normal"] = relation - {"writebacks"}
        for context, ops in default.items():
            if backend in writers:
                if context not in ("init", "normal"):
                    continue
                ops = {"writes", "writebacks", "fsyncs"}
            if backend in vacuum and context == "bulkwrite":
                continue
            if backend == "autovacuum launcher":
                if context == "vacuum":
                    continue
                ops = ops - {"extends"}
            result[backend, "relation", context] = ops
    readers = temp | {"standalone backend", "startup", "checkpointer", "walsummarizer"}
    for backend in readers | vacuum | {"walreceiver", "walwriter", "background writer"}:
        result[backend, "wal", "init"] = {"writes", "fsyncs"}
        result[backend, "wal", "normal"] = {"writes", "fsyncs"} | ({"reads"} if backend in readers else set())
    return result


def check_io(before, after):
    layout = io_layout()
    names = {"backend_type", "object", "context"}
    counters = {"reads", "writes", "writebacks", "extends", "hits", "evictions", "reuses", "fsyncs"}
    if not len(before) == len(after) == len(layout) == 79:
        raise ValueError("incomplete I/O matrix")
    for key, first, last in zip(sorted(layout), before, after):
        for row in (first, last):
            if set(row) != names | counters or (row["backend_type"], row["object"], row["context"]) != key:
                raise ValueError(f"unexpected I/O category at {key}")
            for field in counters:
                value = row[field]
                if field in layout[key]:
                    if type(value) is not int or not 0 <= value <= 2**64 - 1:
                        raise ValueError(f"invalid {key} counter: {field}")
                elif value is not None:
                    raise ValueError(f"unexpected {key} counter: {field}")
        if any(first[k] > last[k] for k in layout[key]):
            raise ValueError(f"I/O counter moved backwards: {key}")
        changes = [f"{k}={last[k] - first[k]}" for k in sorted(layout[key]) if last[k] != first[k]]
        if changes:
            print("I/O:", *key, *changes)
    print("Verified all 79 PostgreSQL 18.7 I/O categories and tracked operations in both snapshots.")


def check_snapshots(evidence):
    a, b, state = evidence["before"], evidence["after"], evidence["state"]
    if not (state["available"] and state["progress_before"] == state["progress_after"]
            and state["checkpoint"] == state["local_before"] == state["local_after"] == a["header"]["source_snapshot_id"]
            and state["local_rows_before"] == state["local_rows_after"] == a["header"]["rows"]
            and state["local_receipts_before"] == state["local_receipts_after"] == a["header"]["receipts"]):
        raise ValueError("changed fixture or local readback")
    if a["settings"] != dict(available=True, version="PostgreSQL 18.7", version_num=180007,
                             data_checksums=True, fsync=True, full_page_writes=True, synchronous_commit=True,
                             shared_buffers="32MB", max_connections=20, jit=False,
                             log_statement="none", transaction_isolation="serializable"):
        raise ValueError("unexpected database settings")
    if any(a["database"][k] != b["database"][k] for k in
           ("deadlocks", "conflicts", "temp_files", "temp_bytes", "tup_inserted", "tup_updated", "tup_deleted")):
        raise ValueError("unexpected database activity")

    def counters(snapshot):
        if not (snapshot["complete"] and all(snapshot[k]["available"] for k in
                ("io", "tables", "database", "activity", "header", "bgwriter", "checkpointer"))
                and snapshot["activity"]["database_sessions"] == 1 and snapshot["activity"]["other_sessions"] == 0):
            raise ValueError("incomplete counters or other sessions")
        tables = [(r["table"], r["n_tup_ins"], r["n_tup_upd"], r["n_tup_del"]) for r in snapshot["tables"]["rows"]]
        if [t[0] for t in tables] != ["members", "records", "source_snapshot"]:
            raise ValueError("incomplete table observations")
        return tables

    if counters(a) != counters(b):
        raise ValueError("unexpected table mutations")
    check_io(a["io"]["rows"], b["io"]["rows"])


def reads():
    receipt = load("reads")
    evidence = load("evidence")
    host = check_environment(evidence)
    shared = {"settings_stable", "durability_on", "settings_expected", "accounting_match",
              "no_deadlocks", "no_temp", "no_table_writes", "no_other_sessions", "state_unchanged",
              "host_available", "host_stable", "host_uncontended"}
    facts = shared | {"baseline_available", "counters_available", "measurement_valid"}
    if not (receipt["unchanged"] and len(receipt["trials"]) == 42 and receipt["refused_calls"] == 14
            and receipt["warmup_pairs"] == 6 and receipt["measured_pairs"] == 36
            and receipt["unexpected_calls"] == receipt["invalid_clocks"] == receipt["mismatched_pairs"] == 0
            and evidence["schema"] == "openmsp.measure.evidence.v1" and evidence["inconclusive"] is False
            and evidence["facts"] == dict.fromkeys(facts, True)
            and evidence["verdict"] == dict(dict.fromkeys(shared, True), valid=True, inconclusive=False)):
        raise ValueError("read control failed")
    a, b, accounting = evidence["before"], evidence["after"], evidence["accounting"]
    if not (a["header"] == b["header"] and a["settings"] == b["settings"]
            and a["settings"]["version_num"] == 180007 and accounting["available"] and accounting["matches"]):
        raise ValueError("read fixture or database settings changed")
    check_snapshots(evidence)
    for key, field, expected in (("sessions", "sessions", 64), ("commits", "xact_commit", 185),
                                 ("rollbacks", "xact_rollback", 7)):
        observed = b["database"][field] - a["database"][field]
        if not observed == accounting["observed_" + key] == accounting["expected_" + key] == expected:
            raise ValueError(f"incorrect read accounting: {key}")
    for field in ("blks_read", "blks_hit"):
        observed = b["database"][field] - a["database"][field]
        if observed < 0:
            raise ValueError(f"counter moved backwards: {field}")
        print("database:", field, observed)
    for i, name in enumerate(("ListAlarmsPage", "ListAlarmsFiltered", "GetAlarm",
                              "AcknowledgeAlarmReplay", "ClaimDeliveryIdle", "CompleteDeliveryRefused")):
        group = receipt["trials"][7 * i:7 * (i + 1)]
        for j, pair in enumerate(group):
            if not (pair["workload"] == name and pair["trial"] == j and pair["matched"]
                    and pair["record_first"] == (j in (2, 4, 6))):
                raise ValueError(f"{name}: inconsistent pair {j}")
            for store in ("v25", "record"):
                result = pair[store]
                if not (result["expected"] and result["clock_valid"] and result["elapsed_us"] > 0
                        and result["fault_status"] == (404 if name == "CompleteDeliveryRefused" else 0)):
                    raise ValueError(f"{name}: unexpected {store} result {j}")
        compare(name, group[1:], "us")
    return host


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-sql", action="store_true", help="verify SQL digests using local Git history")
    args = parser.parse_args()
    print("group n v25_ms record_ms delta25_ms delta50_ms delta75_ms delta95_ms sd_ms v25_wins record_wins")
    before, after = updates("before"), updates("after")
    if before[1] == after[1] or before[2] == after[2]:
        raise ValueError("expected two independent restores and timing series")
    if len({before[0], after[0], reads()}) != 1:
        raise ValueError("the three runs used different hosts")
    if args.check_sql:
        check_sql()
