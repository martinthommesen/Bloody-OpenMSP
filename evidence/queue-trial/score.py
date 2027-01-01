"""Compare one provider's anonymous, paired one-queue exercise. No service connection."""
import argparse
import csv
from fractions import Fraction
import io
import json
from statistics import median
import sys

TOOLS = ("incumbent", "openmsp")
CASES = ("setup", "return", "ninth", "escalate", "poll", "backup", "stale", "late", "store", "window", "dispute")
ROLES = ("lead_s", "operator_s", "reviewer_s", "finance_s")
ERRORS = ("mistakes", "false_notices", "missed_impacts", "premature_closures", "reopens")
COUNTS = ("interventions", *ERRORS)
HEADER = ("evidence", "provider", "case", "tool", "result", "elapsed_s", "wait_s", *ROLES,
          "first_correct_update_s", *COUNTS, "stop")
STOPS = ("disclosure", "unaccounted", "lost_work")
RESULTS = ("correct", "incorrect", "timeout", "unavailable")


def plan(provider):
    for index, name in enumerate(CASES):
        reverse = (provider == "B") != (index % 2 == 0)
        for tool in TOOLS[::-1] if reverse else TOOLS:
            yield name, tool


def packet(provider, example):
    writer = csv.DictWriter(sys.stdout, fieldnames=HEADER, lineterminator="\n")
    writer.writeheader()
    for i, (name, tool) in enumerate(plan(provider)):
        row = dict(evidence="example" if example else "exercise",
                   provider=provider, case=name, tool=tool)
        if example:
            # Deliberately fabricated arithmetic controls, never participant observations.
            row.update(dict.fromkeys(COUNTS, 0))
            row.update(result="correct", elapsed_s=900 + (i // 2) * 30, wait_s=60, lead_s=60,
                       operator_s=480, reviewer_s=120, finance_s=60, stop="none")
            if tool == "incumbent" and name in ("poll", "window"):
                row.update(result="incorrect", mistakes=1)
            if tool == "openmsp" and provider == "B":
                row.update(operator_s=120)
                if name == "backup":
                    row.update(result="incorrect", false_notices=1)
                if name == "late":
                    row.update(interventions=1)
            if name == "escalate":
                row.update(first_correct_update_s=180)
        writer.writerow(row)


def check(ok, message):
    if not ok:
        raise ValueError(message)


def observation(row, line):
    def number(key, s):
        check(s.isascii() and s.isdecimal() and len(s) <= 9, f"row {line}: check {key}")
        return int(s)

    check(row["stop"] == "none" and row["result"] in RESULTS,
          f"row {line}: incomplete result or stop check")
    for key in ("elapsed_s", "wait_s", *COUNTS):
        row[key] = number(key, row[key])
    for role in ROLES:
        staff = [number(role, part) for part in row[role].split("|")]
        check(max(staff) + row["wait_s"] <= row["elapsed_s"], f"row {line}: check {role} and waits")
        row[role] = sum(staff)
    row["staff_s"] = sum(row[k] for k in ROLES)
    check(row["staff_s"] > 0, f"row {line}: missing active time")
    harm = row["false_notices"] or row["missed_impacts"] or row["premature_closures"]
    check(not harm or row["result"] != "correct", f"row {line}: check the customer outcome")
    if row["first_correct_update_s"]:
        seconds = number("first_correct_update_s", row["first_correct_update_s"])
        check(row["case"] == "escalate" and seconds <= row["elapsed_s"],
              f"row {line}: check update timing")
        row["first_correct_update_s"] = seconds
    else:
        check(row["case"] != "escalate" or row["result"] != "correct",
              f"row {line}: missing update timing")
        row["first_correct_update_s"] = None


def read_packet(source):
    reader = csv.reader(source, strict=True)
    check(tuple(next(reader, ())) == HEADER, "use the original column headings")
    rows = []
    for line, fields in enumerate(reader, 2):
        check(len(fields) == len(HEADER), f"row {line}: check column count")
        row = dict(zip(HEADER, fields))
        rows.append(row)
        if row["stop"] in STOPS:
            break
    check(rows, "empty packet")
    stop = rows[-1]["stop"] in STOPS
    # Check the identity and order of the entire prefix before attributing a stop.
    provider = rows[0]["provider"]
    evidence = rows[0]["evidence"]
    issue = "safety stop, cannot attribute this packet" if stop else "check identity and order"
    check(provider in ("A", "B") and evidence in ("example", "exercise"), issue)
    check(len(rows) <= 2 * len(CASES), issue)
    for line, (row, expected) in enumerate(zip(rows, plan(provider)), 2):
        check(row["provider"] == provider and row["evidence"] == evidence and
              (row["case"], row["tool"]) == expected, f"row {line}: {issue}")
    if stop:
        return dict(status="stopped", stop=rows[-1]["stop"], provider=provider, evidence=evidence)
    check(len(rows) == 2 * len(CASES), "incomplete pairs")
    for line, row in enumerate(rows, 2):
        observation(row, line)
    return compare(provider, evidence, rows)


def spread(values):
    return {"min": min(values), "median": median(values), "max": max(values)}


def summarize(setup, *cases):
    correct = [r for r in cases if r["result"] == "correct"]
    unassisted = [r for r in correct if not r["interventions"]]
    seconds = sum(r["staff_s"] for r in cases)
    return {
        "cases": len(cases), "correct": len(correct), "unassisted_correct": len(unassisted),
        "staff_s": seconds, "by_role_s": {k: sum(r[k] for r in cases) for k in ROLES},
        "wait_s": sum(r["wait_s"] for r in cases),
        "elapsed_s": spread([r["elapsed_s"] for r in cases]),
        "staff_per_case_s": spread([r["staff_s"] for r in cases]),
        "first_correct_update_s": next(r["first_correct_update_s"] for r in cases if r["case"] == "escalate"),
        "correct_per_staff_hour": round(3600 * len(correct) / seconds, 4),
        "unassisted_per_staff_hour": round(3600 * len(unassisted) / seconds, 4),
        "not_correct": [r["case"] for r in cases if r["result"] != "correct"],
        "timeouts": [r["case"] for r in cases if r["result"] == "timeout"],
        "unavailable": [r["case"] for r in cases if r["result"] == "unavailable"],
        "assisted": {r["case"]: r["interventions"] for r in cases if r["interventions"]},
        "setup": {k: setup[k] for k in ("result", "elapsed_s", "wait_s", "staff_s", *ROLES, *COUNTS)},
        **{k: sum(r[k] for r in cases) for k in COUNTS},
    }


def compare(provider, evidence, rows):
    base, candidate = (summarize(*(r for r in rows if r["tool"] == tool)) for tool in TOOLS)

    def relative(key):
        if not base[key]:
            return None
        return Fraction(candidate[key] * base["staff_s"], base[key] * candidate["staff_s"]) - 1

    gain = relative("correct")
    independent = relative("unassisted_correct")
    blocks = []
    if any(d["setup"]["result"] != "correct" for d in (base, candidate)):
        blocks.append("setup_incomplete")
    if base["unavailable"] or candidate["unavailable"]:
        blocks.append("unavailable")
    if candidate["unassisted_correct"] != len(CASES) - 1:
        blocks.append("critical_cases")
    old, new = base["first_correct_update_s"], candidate["first_correct_update_s"]
    if old is not None and (new is None or new > old):
        blocks.append("slower_update")
    for key in COUNTS:
        if candidate[key] > base[key] or candidate["setup"][key] > base["setup"][key]:
            blocks.append(key)
    if gain is None or independent is None:
        blocks.append("baseline_undefined")
    elif min(gain, independent) < Fraction(1, 4):
        blocks.append("gain_below_target")
    return {
        "status": "complete", "evidence": evidence, "provider": provider,
        "incumbent": base, "openmsp": candidate, "blocks": blocks,
        "gain_percent": None if gain is None else round(float(gain * 100), 4),
        "unassisted_gain_percent": None if independent is None else round(float(independent * 100), 4),
    }


def main():
    parser = argparse.ArgumentParser(description="Score one provider's paired synthetic cases from CSV on stdin.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--blank", choices=("A", "B"), help="write an unscored CSV packet")
    mode.add_argument("--example", choices=("A", "B"), help="write an invented arithmetic control")
    args = parser.parse_args()
    if args.blank or args.example:
        packet(args.blank or args.example, bool(args.example))
        return
    try:
        data = sys.stdin.buffer.read(65537)
        check(len(data) <= 65536, "packet exceeds 64 KiB")
        result = read_packet(io.StringIO(data.decode("utf-8-sig"), newline=""))
    except (csv.Error, UnicodeError):
        parser.error("expected a UTF-8 CSV packet")
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
