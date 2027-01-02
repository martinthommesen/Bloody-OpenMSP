"""Validate incident growth trial output and emit the published TSV rows."""
import argparse
import csv
import json
import re
import sys

CASES = ("Baseline", "Selected24", "Selected48", "Selected95", "Idle", "Busy", "History", "Attachments")
OPERATIONS = ("Queue", "Detail", "Reply", "Worker")
RUNS = ("A", "B", "C")
HEADER = (
    "run", "case", "operation", "store_bytes", "completed", "over_target",
    "p50_ns", "p95_ns", "p99_ns", "round_1_p95_ns", "round_2_p95_ns", "round_3_p95_ns",
    "dispatch_p50_ns", "dispatch_p95_ns", "dispatch_p99_ns", "milliops_per_second",
    "elapsed_ns", "heap_bytes", "opens", "file_opens", "retries", "retry_ns",
    "reader_ns", "writer_ns", "admit_ns", "load_ns", "command_ns", "commit_ns",
    "open_bytes", "load_bytes", "read_bytes", "written_bytes", "dispatch_ns",
)
TOTAL_FIELDS = (
    ("elapsed_ns", "elapsed"), ("heap_bytes", "heap"), ("opens", "opens"),
    ("file_opens", "file_opens"), ("retries", "retries"), ("retry_ns", "retry_ns"),
    ("reader_ns", "reader_ns"), ("writer_ns", "writer_ns"), ("admit_ns", "admit_ns"),
    ("load_ns", "load_ns"), ("command_ns", "command_ns"), ("commit_ns", "commit_ns"),
    ("open_bytes", "open_bytes"), ("load_bytes", "load_bytes"), ("read_bytes", "read_bytes"),
    ("written_bytes", "written_bytes"), ("dispatch_ns", "dispatch_ns"),
)
EXPECTED_PLANS = {
    "Baseline": {"acme": 0, "west": 0, "history": 0, "attachments": 0, "points": 0},
    "Selected24": {"acme": 24, "west": 0, "history": 0, "attachments": 0, "points": 24},
    "Selected48": {"acme": 48, "west": 0, "history": 0, "attachments": 0, "points": 24},
    "Selected95": {"acme": 95, "west": 0, "history": 0, "attachments": 0, "points": 24},
    "Idle": {"acme": 0, "west": 95, "history": 0, "attachments": 0, "points": 24},
    "Busy": {"acme": 0, "west": 95, "history": 0, "attachments": 0, "points": 24},
    "History": {"acme": 0, "west": 0, "history": 95, "attachments": 0, "points": 0},
    "Attachments": {"acme": 0, "west": 0, "history": 0, "attachments": 95, "points": 0},
}
EXPECTED_OPENS = {"Queue": 2, "Detail": 1, "Reply": 2, "Worker": 2}
EXPECTED_WRITES = {"Queue": False, "Detail": False, "Reply": True, "Worker": True}
COMPLETED = 102
ROUNDS = 3
VISITS = 34
SEED = 627554
TARGET_NS = 200_000_000
SLOWDOWN_RATIO = 2
SLOWDOWN_EXTRA_NS = 5_000_000


class Invalid(ValueError):
    pass


def check(ok, message):
    if not ok:
        raise Invalid(message)


def integer(value, name, minimum=0):
    check(isinstance(value, int) and not isinstance(value, bool) and value >= minimum,
          f"{name}: expected integer >= {minimum}")
    return value


def triple(value, name, positive=True, ordered=True):
    check(isinstance(value, list) and len(value) == 3, f"{name}: expected three values")
    values = [integer(item, name, 1 if positive else 0) for item in value]
    if ordered:
        check(values[0] <= values[1] <= values[2], f"{name}: expected ordered percentiles")
    return values


def validate_report(case, operation, store_bytes, report):
    check(isinstance(report, dict), f"{case} {operation}: report must be an object")
    check(report.get("completed") == COMPLETED, f"{case} {operation}: incomplete samples")
    over = integer(report.get("over_target", 0), f"{case} {operation}: over_target")
    check(over <= COMPLETED, f"{case} {operation}: over_target exceeds completions")
    latency = triple(report.get("latency_ns"), f"{case} {operation}: latency_ns")
    rounds = triple(report.get("round_p95_ns"), f"{case} {operation}: round_p95_ns", ordered=False)
    dispatch = report.get("dispatch_ns", [])
    if operation == "Worker":
        dispatch = triple(dispatch, f"{case} {operation}: dispatch_ns")
        check(all(a <= b for a, b in zip(dispatch, latency)),
              f"{case} {operation}: dispatch percentiles exceed latency")
    else:
        check(dispatch == [], f"{case} {operation}: unexpected dispatch percentiles")
    totals = report.get("totals")
    check(isinstance(totals, dict), f"{case} {operation}: missing totals")
    total = {}
    for column, key in TOTAL_FIELDS:
        total[column] = integer(totals.get(key, 0), f"{case} {operation}: totals.{key}")
    check(total["elapsed_ns"] > 0 and total["heap_bytes"] > 0, f"{case} {operation}: empty cost")
    check(total["load_ns"] > 0 and total["open_bytes"] > 0 and total["load_bytes"] > 0,
          f"{case} {operation}: missing load measurements")
    check(total["read_bytes"] >= total["open_bytes"] + total["load_bytes"],
          f"{case} {operation}: read bytes below open and load")
    check(total["opens"] == EXPECTED_OPENS[operation] * COMPLETED + total["retries"],
          f"{case} {operation}: acquisition attempts disagree with completions and retries")
    check(total["file_opens"] >= total["opens"], f"{case} {operation}: fewer file opens than attempts")
    check((total["retry_ns"] > 0) == (total["retries"] > 0),
          f"{case} {operation}: retry time and count disagree")
    if case != "Busy":
        check(total["retries"] == 0, f"{case} {operation}: unexpected quiet-case retries")
    writes = EXPECTED_WRITES[operation]
    check((total["written_bytes"] > 0) == writes, f"{case} {operation}: write bytes mismatch")
    check((total["commit_ns"] > 0) == writes, f"{case} {operation}: commit time mismatch")
    check((total["writer_ns"] > 0) == writes, f"{case} {operation}: writer open mismatch")
    check((total["admit_ns"] > 0) == writes, f"{case} {operation}: admission mismatch")
    check((total["reader_ns"] > 0) == (operation != "Worker"),
          f"{case} {operation}: reader open mismatch")
    check((total["dispatch_ns"] > 0) == (operation == "Worker"),
          f"{case} {operation}: dispatch total mismatch")
    phases = sum(total[key] for key in (
        "reader_ns", "writer_ns", "admit_ns", "retry_ns", "load_ns", "command_ns", "commit_ns"))
    check(phases <= total["elapsed_ns"], f"{case} {operation}: phases exceed elapsed time")
    check(latency[2] <= total["elapsed_ns"], f"{case} {operation}: p99 exceeds total time")
    check(max(rounds) <= latency[2], f"{case} {operation}: round p95 exceeds overall p99")
    expected_ops = COMPLETED * 1_000_000_000_000 // total["elapsed_ns"]
    check(report.get("milliops_per_second") == expected_ops,
          f"{case} {operation}: throughput disagrees with elapsed time")
    row = {
        "case": case, "operation": operation, "store_bytes": integer(store_bytes, "store_bytes", 1),
        "completed": COMPLETED, "over_target": over,
        "p50_ns": latency[0], "p95_ns": latency[1], "p99_ns": latency[2],
        "round_1_p95_ns": rounds[0], "round_2_p95_ns": rounds[1], "round_3_p95_ns": rounds[2],
        "dispatch_p50_ns": dispatch[0] if dispatch else "",
        "dispatch_p95_ns": dispatch[1] if dispatch else "",
        "dispatch_p99_ns": dispatch[2] if dispatch else "",
        "milliops_per_second": expected_ops,
    }
    row.update(total)
    return row


def extract_marker(line, marker):
    at = line.find(marker)
    return line[at + len(marker):].strip() if at >= 0 else None


def bare(value, prefix):
    return value[len(prefix):] if value.startswith(prefix) else value


def parse_logs(sources, default_run):
    plans = set()
    reports = {}
    complete = {}
    current = default_run
    for source in sources:
        for raw in source:
            line = raw.rstrip("\r\n")
            if "\x1b[" in line or "^[[" in line or "##[" in line:
                continue
            match = re.search(r"=== RUN ([ABC]) ===", line)
            if match:
                current = match.group(1)
                saw_marker = True
                continue
            plan = extract_marker(line, "GROWTH_PLAN ")
            if plan is not None:
                parts = plan.split(None, 1)
                case, body = parts
                case = bare(case, "GrowthCase.")
                check(case in CASES, f"unknown case in plan: {case}")
                check((current, case) not in plans, f"repeated plan for {current} {case}")
                try:
                    size = json.loads(body)
                except json.JSONDecodeError as error:
                    raise Invalid(f"invalid plan JSON for {case}: {error}") from error
                check(size == EXPECTED_PLANS[case], f"unexpected plan for {case}")
                plans.add((current, case))
                continue
            cost = extract_marker(line, "GROWTH_COST ")
            if cost is not None:
                parts = cost.split(None, 3)
                if len(parts) != 4 or not parts[3].startswith("{"):
                    continue
                case, operation, store_bytes, body = parts
                case = bare(case, "GrowthCase.")
                operation = bare(operation, "GrowthOp.")
                check(case in CASES and operation in OPERATIONS, "unknown cost case or operation")
                key = (current, case, operation)
                check(key not in reports, f"repeated cost row for {key}")
                check(store_bytes.isascii() and store_bytes.isdecimal(), "invalid store bytes")
                try:
                    report = json.loads(body)
                except json.JSONDecodeError as error:
                    raise Invalid(f"invalid cost JSON for {key}: {error}") from error
                reports[key] = validate_report(case, operation, int(store_bytes), report)
                continue
            footer = extract_marker(line, "GROWTH_COMPLETE ")
            if footer is not None:
                fields = dict(part.split("=", 1) for part in footer.split() if "=" in part)
                if "seed" not in fields:
                    continue
                check(fields.get("seed") == str(SEED), "unexpected seed")
                check(fields.get("rounds") == str(ROUNDS) and fields.get("visits") == str(VISITS),
                      "unexpected trial bounds")
                check(integer(int(fields.get("elapsed_ns", "-1")), "elapsed_ns") > 0,
                      "invalid trial duration")
                check(current not in complete, f"repeated completion for run {current}")
                complete[current] = footer
    if not reports:
        raise Invalid("no GROWTH_COST rows found")
    check(set(complete) == {key[0] for key in reports}, "GROWTH_COMPLETE does not match runs")
    for run in sorted({key[0] for key in reports}):
        for case in CASES:
            check((run, case) in plans, f"missing GROWTH_PLAN for {run} {case}")
    for run in sorted({key[0] for key in reports}):
        for case in CASES:
            for operation in OPERATIONS:
                check((run, case, operation) in reports, f"missing row for {run} {case} {operation}")
    ordered = []
    for run in sorted({key[0] for key in reports}):
        for case in CASES:
            for operation in OPERATIONS:
                row = {"run": run}
                row.update(reports[(run, case, operation)])
                ordered.append(row)
    return ordered


def parse_tsv(path):
    with open(path, newline="", encoding="utf-8") as handle:
        reader = csv.reader(handle, delimiter="\t", strict=True)
        header = tuple(next(reader, ()))
        check(header == HEADER, "unexpected TSV header")
        rows = []
        for line, fields in enumerate(reader, 2):
            check(len(fields) == len(HEADER), f"row {line}: wrong column count")
            raw = dict(zip(HEADER, fields))
            check(raw["run"] in RUNS, f"row {line}: invalid run")
            check(raw["case"] in CASES and raw["operation"] in OPERATIONS,
                  f"row {line}: invalid case or operation")
            for key in HEADER:
                if key in ("run", "case", "operation"):
                    continue
                if raw[key] == "" and key.startswith("dispatch_"):
                    check(raw["operation"] != "Worker", f"row {line}: missing worker dispatch")
                    continue
                check(raw[key].isascii() and raw[key].isdecimal(), f"row {line}: invalid {key}")
                raw[key] = int(raw[key])
            for key in ("dispatch_p50_ns", "dispatch_p95_ns", "dispatch_p99_ns"):
                if raw[key] == "":
                    raw[key] = ""
            rows.append(raw)
    check(rows, "empty TSV")
    check(len(rows) == len(RUNS) * len(CASES) * len(OPERATIONS), "unexpected row count")
    seen = set()
    for index, row in enumerate(rows):
        key = (row["run"], row["case"], row["operation"])
        check(key not in seen, f"duplicate row for {key}")
        seen.add(key)
        expected_index = RUNS.index(row["run"]) * len(CASES) * len(OPERATIONS) + \
            CASES.index(row["case"]) * len(OPERATIONS) + OPERATIONS.index(row["operation"])
        check(index == expected_index, f"row {index + 2}: expected canonical order")
        validate_tsv_row(row, index + 2)
    return rows


def validate_tsv_row(row, line):
    prefix = f"row {line} {row['run']} {row['case']} {row['operation']}"
    check(row["completed"] == COMPLETED, f"{prefix}: incomplete")
    check(row["over_target"] <= COMPLETED, f"{prefix}: over_target")
    check(row["p50_ns"] <= row["p95_ns"] <= row["p99_ns"], f"{prefix}: percentiles")
    rounds = [row["round_1_p95_ns"], row["round_2_p95_ns"], row["round_3_p95_ns"]]
    check(max(rounds) <= row["p99_ns"], f"{prefix}: round p95 exceeds overall p99")
    if row["operation"] == "Worker":
        dispatch = [row["dispatch_p50_ns"], row["dispatch_p95_ns"], row["dispatch_p99_ns"]]
        check(all(isinstance(item, int) for item in dispatch), f"{prefix}: missing dispatch")
        check(dispatch[0] <= dispatch[1] <= dispatch[2], f"{prefix}: dispatch percentiles")
        check(all(a <= b for a, b in zip(dispatch, [row["p50_ns"], row["p95_ns"], row["p99_ns"]])),
              f"{prefix}: dispatch exceeds latency")
        check(row["dispatch_ns"] > 0, f"{prefix}: missing dispatch total")
    else:
        check(row["dispatch_p50_ns"] == row["dispatch_p95_ns"] == row["dispatch_p99_ns"] == "",
              f"{prefix}: unexpected dispatch")
        check(row["dispatch_ns"] == 0, f"{prefix}: unexpected dispatch total")
    check(row["store_bytes"] > 0 and row["elapsed_ns"] > 0 and row["heap_bytes"] > 0 and
          row["load_ns"] > 0, f"{prefix}: empty cost")
    check(row["open_bytes"] > 0 and row["load_bytes"] > 0 and
          row["read_bytes"] >= row["open_bytes"] + row["load_bytes"], f"{prefix}: read bytes")
    check(all(row[f"round_{index}_p95_ns"] > 0 for index in range(1, 4)),
          f"{prefix}: empty round p95")
    check(row["opens"] == EXPECTED_OPENS[row["operation"]] * COMPLETED + row["retries"],
          f"{prefix}: acquisition attempts")
    check(row["file_opens"] >= row["opens"], f"{prefix}: file opens")
    check((row["retry_ns"] > 0) == (row["retries"] > 0), f"{prefix}: retry accounting")
    if row["case"] != "Busy":
        check(row["retries"] == 0, f"{prefix}: quiet-case retries")
    writes = EXPECTED_WRITES[row["operation"]]
    check((row["written_bytes"] > 0) == writes and (row["commit_ns"] > 0) == writes and
          (row["writer_ns"] > 0) == writes and (row["admit_ns"] > 0) == writes,
          f"{prefix}: write phases")
    check((row["reader_ns"] > 0) == (row["operation"] != "Worker"), f"{prefix}: reader phase")
    phases = sum(row[key] for key in (
        "reader_ns", "writer_ns", "admit_ns", "retry_ns", "load_ns", "command_ns", "commit_ns"))
    check(phases <= row["elapsed_ns"], f"{prefix}: phases exceed elapsed")
    check(row["p99_ns"] <= row["elapsed_ns"], f"{prefix}: p99 exceeds total")
    check(row["milliops_per_second"] == COMPLETED * 1_000_000_000_000 // row["elapsed_ns"],
          f"{prefix}: throughput")


def slowdown_matrix(rows):
    indexed = {(row["run"], row["case"], row["operation"]): row for row in rows}
    matrix = {}
    for case in CASES[1:]:
        control_case = "Idle" if case == "Busy" else "Baseline"
        matrix[case] = {}
        for operation in OPERATIONS:
            count = 0
            for run in RUNS:
                control = indexed[(run, control_case, operation)]
                candidate = indexed[(run, case, operation)]
                for index in range(1, 4):
                    base = control[f"round_{index}_p95_ns"]
                    value = candidate[f"round_{index}_p95_ns"]
                    if value >= base * SLOWDOWN_RATIO and value - base >= SLOWDOWN_EXTRA_NS:
                        count += 1
            matrix[case][operation] = count
    return matrix


def write_tsv(rows, stream):
    writer = csv.DictWriter(stream, fieldnames=HEADER, delimiter="\t", lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({key: row[key] for key in HEADER})


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="*", help="raw trial output; stdin when omitted")
    parser.add_argument("--run", default="A", help="run label for input without RUN markers")
    parser.add_argument("--labeled", action="append", default=[], metavar="RUN=PATH",
                        help="label a raw trial output file with run A, B or C")
    parser.add_argument("--check-tsv", metavar="PATH", help="validate a published TSV and print its summary")
    parser.add_argument("--slowdown", action="store_true", help="include the matched slowdown matrix")
    args = parser.parse_args(argv)
    try:
        if args.check_tsv:
            if args.files:
                parser.error("--check-tsv does not accept input files")
            rows = parse_tsv(args.check_tsv)
            summary = {
                "rows": len(rows),
                "runs": len(RUNS),
                "cases": len(CASES),
                "operations": len(OPERATIONS),
                "completions": sum(row["completed"] for row in rows),
                "retries": sum(row["retries"] for row in rows),
                "transactions": sum(row["opens"] - row["retries"] for row in rows),
                "file_opens": sum(row["file_opens"] for row in rows),
            }
            if args.slowdown:
                summary["slowdown"] = slowdown_matrix(rows)
            json.dump(summary, sys.stdout, indent=2, sort_keys=True)
            sys.stdout.write("\n")
            return 0
        if args.labeled:
            if args.files:
                parser.error("--labeled cannot be combined with positional files")
            sources = []
            opened = []
            try:
                for item in args.labeled:
                    label, separator, path = item.partition("=")
                    check(separator and label in RUNS and path, "use --labeled A=path, B=path or C=path")
                    handle = open(path, encoding="utf-8", errors="replace")
                    opened.append(handle)
                    sources.append(iter([f"=== RUN {label} ===\n", *handle.readlines()]))
                rows = parse_logs(sources, args.run)
            finally:
                for handle in opened:
                    handle.close()
        else:
            sources = [open(path, encoding="utf-8", errors="replace") for path in args.files] or [sys.stdin]
            try:
                rows = parse_logs(sources, args.run)
            finally:
                for source in sources:
                    if source is not sys.stdin:
                        source.close()
        write_tsv(rows, sys.stdout)
        return 0
    except Invalid as error:
        print(f"incident growth report rejected: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
