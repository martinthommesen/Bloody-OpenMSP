"""Compare one provider's anonymous, paired one-queue exercise. No service connection."""
import argparse
import csv
from datetime import date
from fractions import Fraction
import io
import json
from pathlib import Path
import re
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
OTHER_COSTS = ("deployment", "integration", "desk", "topology", "support", "hosting", "exit")
EXCLUDED = ("proposed_credits", "proposed_claims", "avoided_errors")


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


class InvalidInput(ValueError):
    """Only fixed field descriptions and row numbers may be shown to the observer."""


def check(ok, message):
    if not ok:
        raise InvalidInput(message)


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


def blank_costs(provider):
    def tool():
        return dict(additional_minor=dict.fromkeys(OTHER_COSTS), losses=None, excluded_minor=dict.fromkeys(EXCLUDED))

    return dict(provider=provider, evidence="exercise", start=None, end=None, currency=None, digits=None,
                hourly_minor=dict.fromkeys(k[:-2] for k in ROLES), incumbent=tool(), openmsp=tool())


def fields(record, *names):
    check(isinstance(record, dict) and set(record) == set(names), "check cost sheet fields")


def unique_fields(pairs):
    record = dict(pairs)
    check(len(record) == len(pairs), "duplicate cost field")
    return record


def whole(value, minimum=0):
    check(type(value) is int and value >= minimum, "check amounts and reference codes")
    return value


def reconcile(losses):
    check(isinstance(losses, list), "check losses")
    records, receipts = set(), set()
    outstanding, settled = {}, {}
    for loss in losses:
        fields(loss, "party", "loss_ref", "amount_minor", "recoveries")
        party = whole(loss["party"], 1)
        reference = whole(loss["loss_ref"], 1)
        check(reference not in records, "repeated loss")
        records.add(reference)
        gross = whole(loss["amount_minor"], 1)
        check(isinstance(loss["recoveries"], list), "check recovery entries")
        paid = 0
        for event in loss["recoveries"]:
            fields(event, "receipt", "amount_minor", "status", "recorded_by", "checked_by", "independent_review")
            receipt = whole(event["receipt"], 1)
            check(receipt not in receipts, "repeated receipt")
            receipts.add(receipt)
            check(event["status"] == "settled" and event["independent_review"] is True and
                  whole(event["recorded_by"], 1) != whole(event["checked_by"], 1), "check settlement evidence")
            paid += whole(event["amount_minor"], 1)
        check(paid <= gross, "recovery exceeds loss")
        outstanding[party] = outstanding.get(party, 0) + gross - paid
        settled[party] = settled.get(party, 0) + paid
    return outstanding, settled


def tool_cost(total, plan, rates):
    fields(plan, "additional_minor", "losses", "excluded_minor")
    fields(plan["additional_minor"], *OTHER_COSTS)
    fields(plan["excluded_minor"], *EXCLUDED)
    for amount in plan["excluded_minor"].values():
        if amount is not None:
            whole(amount)
    # Scoring excludes setup from throughput. Cost includes it once, with every attempted case.
    seconds = {k: total["setup"][k] + total["by_role_s"][k] for k in ROLES}
    weighted = sum(seconds[k] * whole(rates[k[:-2]]) for k in ROLES)
    labor = (weighted + 1800) // 3600
    other = sum(whole(value) for value in plan["additional_minor"].values())
    due, paid = reconcile(plan["losses"])
    return dict(staff_s=sum(seconds.values()), labor_minor=labor, other_cost_minor=other,
                outstanding_minor=due, settled_minor=paid, net_minor=labor + other + sum(due.values()),
                excluded_minor=plan["excluded_minor"])


def compare_costs(result, path):
    with Path(path).open("rb") as source:
        data = source.read(65537)
    check(len(data) <= 65536, "cost sheet exceeds 64 KiB")
    plan = json.loads(data.decode("utf-8-sig"), object_pairs_hook=unique_fields)
    fields(plan, "provider", "evidence", "currency", "digits", "start", "end", "hourly_minor", *TOOLS)
    check(plan["provider"] == result["provider"], "provider differs from the observations")
    check(plan["evidence"] == result["evidence"], "evidence type differs from the observations")
    check(isinstance(plan["currency"], str) and re.fullmatch("[A-Z]{3}", plan["currency"]) and
          whole(plan["digits"]) <= 4, "check currency and scale")
    for key in ("start", "end"):
        check(date.fromisoformat(plan[key]).isoformat() == plan[key], "check date")
    check(plan["start"] < plan["end"], "check cost window")
    fields(plan["hourly_minor"], *(k[:-2] for k in ROLES))
    report = {key: plan[key] for key in ("start", "end", "currency", "digits")}
    for name in TOOLS:
        report[name] = tool_cost(result[name], plan[name], plan["hourly_minor"])
    # Use one numbering across tools and omit the private party and receipt codes.
    parties = sorted({party for name in TOOLS for party in report[name]["outstanding_minor"]})
    aliases = {party: str(i) for i, party in enumerate(parties, 1)}
    for name in TOOLS:
        for key in ("outstanding_minor", "settled_minor"):
            report[name][key] = {aliases[k]: v for k, v in report[name][key].items()}
    report["openmsp_minus_incumbent_minor"] = report["openmsp"]["net_minor"] - report["incumbent"]["net_minor"]
    return report


def main():
    parser = argparse.ArgumentParser(description="Score one provider's paired synthetic cases from CSV on stdin.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--blank", choices=("A", "B"), help="write an unscored CSV packet")
    mode.add_argument("--example", choices=("A", "B"), help="write an invented arithmetic control")
    mode.add_argument("--blank-costs", choices=("A", "B"), help="write an empty private JSON cost sheet")
    mode.add_argument("--costs", metavar="FILE", help="compare a private cost sheet with this packet")
    args = parser.parse_args()
    if args.blank or args.example:
        packet(args.blank or args.example, bool(args.example))
        return
    if args.blank_costs:
        print(json.dumps(blank_costs(args.blank_costs), indent=2))
        return
    try:
        data = sys.stdin.buffer.read(65537)
        check(len(data) <= 65536, "packet exceeds 64 KiB")
        result = read_packet(io.StringIO(data.decode("utf-8-sig"), newline=""))
    except (csv.Error, UnicodeError):
        parser.error("expected a UTF-8 CSV packet")
    except ValueError as exc:
        parser.error(str(exc))
    try:
        if args.costs is not None and result["status"] == "complete":
            result["costs"] = compare_costs(result, args.costs)
        report = json.dumps(result, indent=2, allow_nan=False)
    except InvalidInput as exc:
        parser.error(f"no comparison, {exc}")
    except (OSError, TypeError, RecursionError, ValueError):
        parser.error("no comparison, check the private cost file, JSON, dates and whole amounts")
    print(report)


if __name__ == "__main__":
    main()
