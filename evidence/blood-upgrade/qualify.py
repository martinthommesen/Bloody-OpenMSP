#!/usr/bin/env python3
"""Compare portable business outcomes before promoting a Blood toolchain change.

This script is language-independent: it uses only the Python standard library and
reads the JSON answer keys in tests/qualification/fixtures. It never opens a
Blood store. Compare business values only, never storage layout or ciphertext.
"""

import argparse
import copy
import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
FIXTURE_DIR = REPO_ROOT / "tests" / "qualification" / "fixtures"
INCIDENT_FIXTURE = FIXTURE_DIR / "incident_lost_reply_v1.json"
CARRIER_FIXTURE = FIXTURE_DIR / "carrier_outage_v1.json"
COMPONENT_FIXTURE = FIXTURE_DIR / "component_decisions_v1.json"
RECORD_TEMPLATE = FIXTURE_DIR / "independent_record_template_v1.json"

LABELS = ("incident", "carrier", "carrier_changed")
MARKERS = {
    "OPENMSP_INCIDENT": "incident",
    "OPENMSP_CARRIER": "carrier",
    "OPENMSP_CARRIER_CHANGED": "carrier_changed",
}
MARKER_FOR_LABEL = {label: marker for marker, label in MARKERS.items()}

BASELINE = {
    "blood_version": "0.0.23",
    "upstream_revision": "f3fc22cb0beab5bef698feaf274a7d472deb61af",
    "locks": {
        "package.lock": "7066401bca3babeef471f956a222b2c72b20874aaac3a1ce7e2916a280fa30eb",
        ".agents/skills/package.lock": "62e91113f5db9eea7c02bab73a55c293073a0fbfc06a921ea36ec06e47ae1945",
    },
    "manifests": {
        "package.blood": "fa4c78bac1bb75c2445f9fda36e5b19ce3003d82819e9c0762082bf91de2fb85",
        ".agents/skills/package.blood": "c5b12503e7b3cbdd225ea3e337c3a7e4de3ce950ff15cddf3650e93cf1cc2123",
    },
}

REQUIRED_COMPONENTS = (
    "blood-toolchain",
    "bsqlite",
    "blood-http",
    "openssl",
    "verify",
    "blood-web",
    "libpq-postgres",
    "clang-llvm",
)

REQUIRED_BUSINESS_CHECKS = (
    "identities",
    "authorization",
    "clocks",
    "evidence",
    "notices",
    "balances",
    "retries",
)

ABSENT = object()


class QualificationError(Exception):
    pass


def load_json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise QualificationError(f"cannot read JSON {path}: {error}")


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()


def require(condition, message):
    if not condition:
        raise QualificationError(message)


def expected_values():
    incident = load_json(INCIDENT_FIXTURE)
    carrier = load_json(CARRIER_FIXTURE)
    return {
        "incident": incident["expected"],
        "carrier": carrier["expected"]["carrier"],
        "carrier_changed": carrier["expected"]["carrier_changed"],
    }


def format_value(value):
    if value is ABSENT:
        return "absent"
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def same_value(left, right):
    if type(left) is not type(right):
        return False
    if isinstance(left, dict):
        if set(left) != set(right):
            return False
        return all(same_value(left[key], right[key]) for key in left)
    if isinstance(left, list):
        if len(left) != len(right):
            return False
        return all(same_value(a, b) for a, b in zip(left, right))
    return left == right


def compare_expected(label, expected, observed, prefix=None):
    path = prefix if prefix is not None else label
    differences = []
    if isinstance(expected, dict):
        if not isinstance(observed, dict):
            differences.append({
                "field": path,
                "expected": expected,
                "observed": observed,
                "message": f"{path}: expected {format_value(expected)}, observed {format_value(observed)}",
            })
            return differences
        for key, value in expected.items():
            child = f"{path}.{key}"
            if key not in observed:
                differences.append({
                    "field": child,
                    "expected": value,
                    "observed": ABSENT,
                    "message": f"{child}: expected {format_value(value)}, observed absent",
                })
            else:
                differences.extend(compare_expected(child, value, observed[key], prefix=child))
        for key, value in observed.items():
            if key not in expected:
                child = f"{path}.{key}"
                differences.append({
                    "field": child,
                    "expected": ABSENT,
                    "observed": value,
                    "message": f"{child}: missing expectation",
                })
    elif isinstance(expected, list):
        if not isinstance(observed, list):
            differences.append({
                "field": path,
                "expected": expected,
                "observed": observed,
                "message": f"{path}: expected {format_value(expected)}, observed {format_value(observed)}",
            })
        elif len(expected) != len(observed):
            differences.append({
                "field": path,
                "expected": expected,
                "observed": observed,
                "message": f"{path}: expected {len(expected)} items, observed {len(observed)}",
            })
        else:
            for index, (want, got) in enumerate(zip(expected, observed)):
                child = f"{path}[{index}]"
                differences.extend(compare_expected(child, want, got, prefix=child))
    elif not same_value(expected, observed):
        differences.append({
            "field": path,
            "expected": expected,
            "observed": observed,
            "message": f"{path}: expected {format_value(expected)}, observed {format_value(observed)}",
        })
    return differences


def compare_label(label, expected, observed):
    return compare_expected(label, expected, observed)


def extract_outcomes_from_text(text):
    found = {}
    ansi = re.compile(r"\x1b\[[0-9;]*m")
    for raw in text.splitlines():
        line = ansi.sub("", raw)
        for marker, label in MARKERS.items():
            if line.startswith(marker + " "):
                payload = line[len(marker) + 1:].strip()
                if not payload:
                    raise QualificationError(f"empty {marker} observation")
                if label in found:
                    raise QualificationError(f"duplicate {marker} observation")
                try:
                    value = json.loads(payload)
                except ValueError as error:
                    raise QualificationError(f"malformed {marker} observation: {error}")
                if not isinstance(value, dict):
                    raise QualificationError(f"{marker} observation must be a JSON object")
                found[label] = value
    missing = [MARKER_FOR_LABEL[label] for label in LABELS if label not in found]
    if missing:
        raise QualificationError("missing observation marker(s): " + ", ".join(missing))
    return found


def load_observations(path):
    text = Path(path).read_text(encoding="utf-8")
    try:
        data = json.loads(text)
    except ValueError:
        return extract_outcomes_from_text(text)
    if isinstance(data, dict) and isinstance(data.get("outcomes"), dict):
        data = data["outcomes"]
    if isinstance(data, dict) and any(label in data for label in LABELS):
        return {label: data[label] for label in LABELS if label in data}
    raise QualificationError(f"{path} does not contain portable outcome observations")


def flatten_leaves(value, prefix):
    rows = []
    if isinstance(value, dict):
        if not value:
            rows.append((prefix, {}))
        else:
            for key, item in value.items():
                rows.extend(flatten_leaves(item, f"{prefix}.{key}"))
    elif isinstance(value, list):
        if not value:
            rows.append((prefix, []))
        else:
            for index, item in enumerate(value):
                rows.extend(flatten_leaves(item, f"{prefix}[{index}]"))
    else:
        rows.append((prefix, value))
    return rows


def build_table(label, expected, baseline, candidate):
    expected_map = dict(flatten_leaves(expected, label))
    baseline_map = dict(flatten_leaves(baseline, label))
    candidate_map = dict(flatten_leaves(candidate, label))
    paths = list(expected_map)
    for path in list(baseline_map) + list(candidate_map):
        if path not in paths:
            paths.append(path)
    rows = []
    for path in paths:
        want = expected_map.get(path, ABSENT)
        base = baseline_map.get(path, ABSENT)
        cand = candidate_map.get(path, ABSENT)
        matched = same_value(base, want) and same_value(cand, want)
        rows.append({
            "field": path,
            "expected": want,
            "baseline": base,
            "candidate": cand,
            "result": "match" if matched else "DIFF",
        })
    return rows


def compare_outcomes(expected_map, baseline_map, candidate_map, labels=LABELS):
    missing_expected = [label for label in labels if label not in expected_map]
    missing_baseline = [label for label in labels if label not in baseline_map]
    missing_candidate = [label for label in labels if label not in candidate_map]
    if missing_expected:
        raise QualificationError("missing expected fixture for: " + ", ".join(missing_expected))
    if missing_baseline:
        raise QualificationError("missing baseline observation for: " + ", ".join(missing_baseline))
    if missing_candidate:
        raise QualificationError("missing candidate observation for: " + ", ".join(missing_candidate))
    differences = {"baseline": [], "candidate": [], "baseline_vs_candidate": []}
    tables = {}
    for label in labels:
        want = expected_map[label]
        base = baseline_map[label]
        cand = candidate_map[label]
        differences["baseline"].extend(compare_label(label, want, base))
        differences["candidate"].extend(compare_label(label, want, cand))
        differences["baseline_vs_candidate"].extend(
            compare_expected(f"{label}(baseline)", base, cand)
        )
        tables[label] = build_table(label, want, base, cand)
    matched = not any(differences.values())
    return {
        "status": "match" if matched else "mismatch",
        "decision": "promote-eligible" if matched else "reject-promotion",
        "exit": 0 if matched else 1,
        "labels": list(labels),
        "differences": differences,
        "tables": tables,
        "notes": [
            "Promotion still requires the independent engineer's recorded decision and separate operator acceptance.",
            "This comparison covers business values only; it does not open or compare Blood stores.",
        ],
    }


def markdown_table(rows):
    lines = [
        "| Field | Expected | Baseline | Candidate | Result |",
        "| --- | --- | --- | --- | --- |",
    ]
    for row in rows:
        cells = [
            row["field"],
            format_value(row["expected"]),
            format_value(row["baseline"]),
            format_value(row["candidate"]),
            row["result"],
        ]
        lines.append("| " + " | ".join(str(cell).replace("|", "\\|") for cell in cells) + " |")
    return "\n".join(lines)


def print_comparison_report(report):
    for label in report.get("labels", []):
        print(f"### {label}")
        print(markdown_table(report["tables"][label]))
    for side in ("baseline", "candidate"):
        for difference in report["differences"].get(side, []):
            print(f"{side}: {difference['message']}")
    for difference in report["differences"].get("baseline_vs_candidate", []):
        print(f"difference: {difference['message']}")
    if report["status"] == "match":
        print("match: expected, baseline and candidate business values agree")
    for note in report.get("notes", []):
        print(f"note: {note}")


def validate_incident_fixture():
    data = load_json(INCIDENT_FIXTURE)
    require(data.get("schema") == "openmsp.incident.lost-reply.v1", "incident fixture schema")
    require(data.get("version") is None, "incident fixture unexpected version")
    setup = data.get("setup", {})
    require(setup.get("tenants") == ["acme", "west"], "incident fixture tenants")
    require(setup.get("operator") == "responder", "incident fixture operator")
    require(setup.get("other_operator") == "relief", "incident fixture other operator")
    require(setup.get("initial_state") == "OPEN" and setup.get("initial_version") == 1,
            "incident fixture initial state")
    require(setup.get("initial_deliveries") == 1, "incident fixture initial deliveries")
    require(data.get("resolve_after_secs") == 7, "incident fixture resolve delay")
    require(data.get("retry_after_secs") == 60, "incident fixture retry delay")
    expected = data.get("expected", {})
    required = {
        "tenant_id", "same_incident", "version", "state", "resolved_at",
        "active_secs", "clock_running", "timeline_entries", "visibility",
        "journal_delta", "creation_retained", "delivery_count",
        "resolution_deliveries", "resolution_delivery_status",
        "resolution_attempts", "resolution_event_matches",
        "receipts_before_west", "receipts_after_both_retries", "same_reply",
        "same_west_reply", "premature_close_status", "stale_version_status",
        "changed_request_status", "other_operator_status", "cross_tenant_status",
    }
    require(set(expected) == required, "incident fixture expected fields")
    require(expected["tenant_id"] == "acme" and expected["same_incident"] is True,
            "incident fixture identity")
    require(expected["state"] == "RESOLVED" and expected["version"] == 2,
            "incident fixture state")
    require(expected["active_secs"] == 7 and expected["clock_running"] is False,
            "incident fixture clock")
    require(expected["creation_retained"] is True, "incident fixture creation delivery")
    require(expected["delivery_count"] == expected["resolution_deliveries"] + setup["initial_deliveries"],
            "incident fixture delivery count")
    require(expected["receipts_after_both_retries"] == expected["receipts_before_west"] + 1,
            "incident fixture receipts")
    require(expected["premature_close_status"] == 409 and expected["stale_version_status"] == 409,
            "incident fixture refusal status")
    require(expected["changed_request_status"] == 409 and expected["other_operator_status"] == 409,
            "incident fixture conflict status")
    require(expected["cross_tenant_status"] == 403, "incident fixture cross-tenant status")
    return {"status": "valid", "expected_fields": len(expected)}


def carrier_selected(calculation):
    return {
        "eligible": calculation["eligible_minutes"],
        "unavailable": calculation["unavailable_minutes"],
        "availability": calculation["availability_percent"],
        "target_met": calculation["target_met"],
        "proposed_minor": calculation["proposed_credit_minor"],
    }


def carrier_finance(site_answer):
    keys = ("kind", "currency", "amount_minor", "status")
    return [{key: offer[key] for key in keys} for offer in site_answer.get("finance", [])]


def expected_carrier_observation(answer, changed=False):
    sites = answer["expected_by_site"]
    report = {}
    for code in ("warehouse", "store", "clinic", "depot"):
        site = sites[code]
        if code == "warehouse":
            report[code] = {
                "status": site["status"],
                "comparison": "MATCHED",
                "selected": carrier_selected(site["calculation"]),
                "finance": carrier_finance(site),
            }
        elif code == "store":
            if changed:
                report[code] = {
                    "status": "UNRESOLVED",
                    "comparison": "CONTRADICTORY",
                    "finance": [],
                }
            else:
                report[code] = {
                    "status": "CREDIT_PROPOSED",
                    "comparison": "MATCHED",
                    "selected": carrier_selected(site["baseline_calculation"]),
                    "finance": carrier_finance(site),
                }
        else:
            report[code] = {
                "status": site["status"],
                "comparison": site["comparison"],
                "finance": [],
            }
    report["mismatches"] = {
        "warehouse": False,
        "store": bool(changed),
        "clinic": False,
        "depot": False,
    }
    report["bills"] = 0
    return report


def validate_carrier_fixture():
    data = load_json(CARRIER_FIXTURE)
    require(data.get("schema") == "openmsp.carrier-outage.portable.v1",
            "carrier fixture schema")
    require(data.get("version") == 1, "carrier fixture version")
    inputs = data.get("inputs", {})
    for name, relative in inputs.items():
        path = REPO_ROOT / relative
        require(path.is_file(), f"carrier fixture input {name} missing: {relative}")
    answer = load_json(REPO_ROOT / inputs["expected_answers"])
    expected = data.get("expected", {})
    baseline = expected_carrier_observation(answer, changed=False)
    changed = expected_carrier_observation(answer, changed=True)
    baseline_diffs = compare_expected("carrier", baseline, expected.get("carrier"))
    require(not baseline_diffs, "carrier fixture disagrees with answer key: " +
            "; ".join(item["message"] for item in baseline_diffs))
    changed_diffs = compare_expected("carrier_changed", changed, expected.get("carrier_changed"))
    require(not changed_diffs, "carrier changed fixture disagrees with answer key: " +
            "; ".join(item["message"] for item in changed_diffs))
    checks = data.get("business_checks", {})
    for category in REQUIRED_BUSINESS_CHECKS:
        require(isinstance(checks.get(category), dict) and checks[category],
                f"carrier fixture missing business check: {category}")
    require(isinstance(data.get("native_gates"), list) and data["native_gates"],
            "carrier fixture native gates")
    require(isinstance(data.get("untested"), list) and data["untested"],
            "carrier fixture untested behaviors")
    return {
        "status": "valid",
        "business_checks": list(REQUIRED_BUSINESS_CHECKS),
        "untested": len(data["untested"]),
    }


def validate_components():
    data = load_json(COMPONENT_FIXTURE)
    require(data.get("schema") == "openmsp.blood-upgrade.components.v1",
            "component fixture schema")
    require(data.get("version") == 1, "component fixture version")
    require(data.get("status") == "proposed", "component fixture must remain proposed")
    require(data.get("support_commitment") is False, "component fixture cannot claim support")
    policy = data.get("decision_policy", {})
    for decision in ("keep_pin", "isolate_behind_contract", "qualify_replacement"):
        require(isinstance(policy.get(decision), str) and policy[decision].strip(),
                f"component policy missing {decision}")
    baseline = data.get("baseline", {})
    require(baseline.get("blood_version") == BASELINE["blood_version"],
            "component baseline Blood version")
    require(baseline.get("upstream_revision") == BASELINE["upstream_revision"],
            "component baseline upstream revision")
    require(baseline.get("package_locks") == BASELINE["locks"],
            "component baseline package locks")
    require(baseline.get("manifests") == BASELINE["manifests"],
            "component baseline manifests")
    require(baseline.get("blood_dev_version") == "0.4.0", "component baseline blood-dev")
    hosts = data.get("supported_hosts", [])
    require(isinstance(hosts, list) and len(hosts) == 3, "component host matrix")
    for host in hosts:
        require(host.get("id") and host.get("status") and host.get("prerequisites"),
                "component host entry incomplete")
    components = data.get("components", [])
    require(isinstance(components, list) and components, "component list")
    seen = set()
    pending_roles = []
    required_fields = (
        "id", "name", "owner_role", "named_owner", "boundary", "upstream_support",
        "upstream_reference", "decision", "decision_rule", "isolation_contract",
        "revisit_when", "evidence",
    )
    for item in components:
        for field in required_fields:
            require(field in item, f"component {item.get('id')} missing {field}")
        component_id = item["id"]
        require(component_id not in seen, f"duplicate component {component_id}")
        seen.add(component_id)
        require(item["decision"] in policy, f"unknown decision for {component_id}")
        require(isinstance(item["owner_role"], str) and item["owner_role"].strip(),
                f"component {component_id} owner role")
        require(item["named_owner"] is None or
                (isinstance(item["named_owner"], str) and item["named_owner"].strip()),
                f"component {component_id} named owner")
        require(isinstance(item["decision_rule"], str) and item["decision_rule"].strip(),
                f"component {component_id} decision rule")
        require(isinstance(item["revisit_when"], list) and item["revisit_when"],
                f"component {component_id} revisit triggers")
        require(isinstance(item["evidence"], list) and item["evidence"],
                f"component {component_id} evidence")
        if item["named_owner"] is None:
            pending_roles.append(item["owner_role"])
    missing = [name for name in REQUIRED_COMPONENTS if name not in seen]
    require(not missing, "component fixture missing: " + ", ".join(missing))
    pending = data.get("pending_human_actions", [])
    require(isinstance(pending, list) and pending, "pending human actions")
    if pending_roles:
        require(data.get("owner_assignment_status") == "pending",
                "pending owners require pending assignment status")
        require(not data.get("support_commitment"),
                "pending owners cannot support a commitment")
    return {
        "status": "valid",
        "ids": sorted(seen),
        "pending_owner_roles": sorted(set(pending_roles)),
        "support_commitment": data["support_commitment"],
    }


def validate_record_template():
    data = load_json(RECORD_TEMPLATE)
    require(data.get("schema") == "openmsp.blood-upgrade.independent-record.v1",
            "record template schema")
    require(data.get("version") == 1, "record template version")
    require(data.get("status") == "pending", "record template status must remain pending")
    require(data.get("support_commitment") is False, "record template cannot claim support")
    independence = data.get("independence", {})
    require(independence.get("independent_engineer_name") is None,
            "record template cannot fabricate an engineer")
    require(independence.get("independent_of_implementation_author") is None,
            "record template cannot fabricate independence")
    require(independence.get("author_assisted") is None,
            "record template cannot fabricate author assistance")
    baseline = data.get("baseline", {})
    require(baseline.get("blood_version") == BASELINE["blood_version"],
            "record template baseline compiler")
    require(baseline.get("upstream_revision") == BASELINE["upstream_revision"],
            "record template baseline upstream revision")
    require(baseline.get("package_lock_sha256") == BASELINE["locks"]["package.lock"],
            "record template application lock")
    require(baseline.get("contributor_lock_sha256") ==
            BASELINE["locks"][".agents/skills/package.lock"],
            "record template contributor lock")
    candidate = data.get("candidate", {})
    require(candidate.get("blood_version") is None, "record template candidate must be pending")
    decision = data.get("decision", {})
    require(decision.get("promote") is None, "record template decision must be pending")
    require(decision.get("operator_acceptance") == "pending",
            "record template operator acceptance must be pending")
    return {"status": "pending", "independent_engineer": None}


def validate_all():
    incident = validate_incident_fixture()
    carrier = validate_carrier_fixture()
    components = validate_components()
    template = validate_record_template()
    return {
        "status": "valid",
        "incident": incident,
        "carrier": carrier,
        "components": components,
        "template": template,
    }


def check_native_gates(gates, role):
    refusals = []
    if not isinstance(gates, dict):
        return [f"{role} native gates must be an object"]
    commands = gates.get("commands")
    if not isinstance(commands, list) or not commands:
        return [f"{role} native gates must record at least one command"]
    for index, command in enumerate(commands):
        name = command.get("name") if isinstance(command, dict) else None
        label = name or f"command {index + 1}"
        if not isinstance(command, dict):
            refusals.append(f"{role} native gate {label} is malformed")
            continue
        if command.get("exit") != 0:
            refusals.append(f"{role} native gate {label} failed with exit {command.get('exit')}")
            continue
        receipt = command.get("receipt")
        if not isinstance(receipt, str) or not receipt.strip():
            refusals.append(f"{role} native gate {label} has no receipt")
            continue
        required_line = command.get("required_line")
        if required_line is not None and required_line not in receipt:
            refusals.append(f"{role} native gate {label} missing required receipt line")
        for token in ("failed", "refused"):
            match = re.search(token + r"=(\d+)", receipt)
            if match and int(match.group(1)) != 0:
                refusals.append(f"{role} native gate {label} reports {token}={match.group(1)}")
        passed = re.search(r"passed=(\d+)", receipt)
        picked = re.search(r"picked=(\d+)", receipt)
        if passed and int(passed.group(1)) == 0:
            refusals.append(f"{role} native gate {label} executed no passing tests")
        if passed and picked and int(passed.group(1)) != int(picked.group(1)):
            refusals.append(f"{role} native gate {label} passed {passed.group(1)} of {picked.group(1)}")
        if not passed and not re.search(r"\bok\b", receipt):
            refusals.append(f"{role} native gate {label} receipt is not a success summary")
    return refusals


def check_locks(record, role):
    refusals = []
    before = record.get("locks_before")
    after = record.get("locks_after")
    required = list(BASELINE["locks"])
    if not isinstance(before, dict) or not isinstance(after, dict):
        return [f"{role} lock digests are missing"]
    for path in required:
        value = before.get(path)
        if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{64}", value):
            refusals.append(f"{role} lock {path} is missing a SHA-256 digest")
        if before.get(path) != after.get(path):
            refusals.append(f"{role} lock drift detected in {path}")
    return refusals


def validate_record_shape(record, role):
    refusals = []
    if not isinstance(record, dict):
        return [f"{role} record must be a JSON object"]
    if record.get("schema") != "openmsp.blood-upgrade.run.v1":
        refusals.append(f"{role} record schema must be openmsp.blood-upgrade.run.v1")
    if record.get("role") != role:
        refusals.append(f"{role} record has role {record.get('role')!r}")
    revision = record.get("revision")
    if not isinstance(revision, str) or not re.fullmatch(r"[0-9a-f]{40}", revision):
        refusals.append(f"{role} revision must be a 40-character lowercase hex commit")
    compiler = record.get("compiler")
    if not isinstance(compiler, str) or not compiler.strip():
        refusals.append(f"{role} compiler version is missing")
    host = record.get("host")
    if not isinstance(host, dict) or not host.get("os") or not host.get("architecture"):
        refusals.append(f"{role} host os and architecture are required")
    return refusals


def evaluate_records(baseline_record, candidate_record, baseline_root=None, candidate_root=None):
    refusals = []
    refusals.extend(validate_record_shape(baseline_record, "baseline"))
    refusals.extend(validate_record_shape(candidate_record, "candidate"))
    if refusals:
        return {
            "status": "refused",
            "decision": "reject-promotion",
            "exit": 2,
            "refusals": refusals,
            "notes": ["Malformed run records are refused before any promotion decision."],
        }

    if baseline_record.get("compiler") != BASELINE["blood_version"]:
        refusals.append(
            f"baseline compiler {baseline_record.get('compiler')!r} does not match recorded "
            f"{BASELINE['blood_version']}"
        )
    if baseline_record.get("locks_before") != BASELINE["locks"] or \
            baseline_record.get("locks_after") != BASELINE["locks"]:
        refusals.append("baseline lock digests do not match the recorded 0.0.23 baseline")
    refusals.extend(check_locks(baseline_record, "baseline"))
    refusals.extend(check_native_gates(baseline_record.get("native_gates"), "baseline"))
    baseline_build = baseline_record.get("build", {})
    if not isinstance(baseline_build, dict) or baseline_build.get("exit") != 0:
        refusals.append("baseline build did not succeed")
    baseline_sha = baseline_build.get("executable_sha256") if isinstance(baseline_build, dict) else None
    if not isinstance(baseline_sha, str) or not re.fullmatch(r"[0-9a-f]{64}", baseline_sha):
        refusals.append("baseline executable SHA-256 is missing")

    refusals.extend(check_locks(candidate_record, "candidate"))
    candidate_build = candidate_record.get("build", {})
    if not isinstance(candidate_build, dict):
        refusals.append("candidate build record is missing")
    else:
        exit_code = candidate_build.get("exit")
        if exit_code != 0:
            refusals.append(f"candidate build failed with exit {exit_code}; no executable may be promoted")
        candidate_sha = candidate_build.get("executable_sha256")
        if not isinstance(candidate_sha, str) or not re.fullmatch(r"[0-9a-f]{64}", candidate_sha):
            refusals.append("candidate build produced no executable")
        elif candidate_root is not None:
            root = Path(candidate_root)
            executable = None
            for name in ("openmsp", "openmsp.exe"):
                if (root / name).is_file():
                    executable = root / name
                    break
            if executable is None:
                refusals.append("candidate executable is missing from the candidate root")
            elif sha256_file(executable) != candidate_sha:
                refusals.append("candidate executable SHA-256 does not match the build record")
    refusals.extend(check_native_gates(candidate_record.get("native_gates"), "candidate"))

    if baseline_root is not None:
        root = Path(baseline_root)
        baseline_build = baseline_record.get("build", {})
        executable = None
        for name in ("openmsp", "openmsp.exe"):
            if (root / name).is_file():
                executable = root / name
                break
        if executable is None:
            refusals.append("baseline executable is missing from the baseline root")
        elif not isinstance(baseline_build, dict) or \
                sha256_file(executable) != baseline_build.get("executable_sha256"):
            refusals.append("baseline executable SHA-256 does not match the baseline record")

    if refusals:
        return {
            "status": "refused",
            "decision": "reject-promotion",
            "exit": 2,
            "refusals": refusals,
            "notes": [
                "A failed build, lock drift or incomplete native gate stops promotion before outcomes are trusted.",
                "Stop candidate processes and return to the unchanged baseline checkout, compiler, locks and binary.",
                "Never open, reset, downgrade or copy a candidate store with the baseline build.",
            ],
        }

    expected = expected_values()
    baseline_outcomes = baseline_record.get("outcomes", {})
    candidate_outcomes = candidate_record.get("outcomes", {})
    try:
        report = compare_outcomes(expected, baseline_outcomes, candidate_outcomes)
    except QualificationError as error:
        return {
            "status": "refused",
            "decision": "reject-promotion",
            "exit": 2,
            "refusals": [str(error)],
            "notes": ["Missing portable observations refuse promotion."],
        }
    if report["status"] != "match":
        report["notes"] = [
            "Reject promotion for the exact mismatch shown; do not merge the candidate.",
            "Keep candidate and baseline stores separate. Return to the unchanged baseline and fresh synthetic stores.",
        ]
    return report


def rehearsal_records(workdir):
    work = Path(workdir)
    baseline_root = work / "baseline-root"
    candidate_root = work / "candidate-root"
    baseline_root.mkdir(parents=True, exist_ok=True)
    candidate_root.mkdir(parents=True, exist_ok=True)
    baseline_executable = baseline_root / "openmsp"
    candidate_executable = candidate_root / "openmsp"
    baseline_executable.write_bytes(b"synthetic baseline executable\n")
    candidate_executable.write_bytes(b"synthetic candidate executable\n")
    expected = expected_values()
    synthetic_gates = {
        "commands": [
            {
                "name": "full-check",
                "command": "blood run .agents/skills/check.blood",
                "exit": 0,
                "receipt": "ok picked=2860 executed=2860 passed=2860 cached=0 skipped=0 refused=0 required_native=808",
            },
            {
                "name": "portable-examples",
                "command": "blood test tests/qualification tests/decisions/carrier/reopen.blood --engine native --show-output",
                "exit": 0,
                "receipt": "ok listed=0 picked=4 executed=4 passed=4 failed=0 skipped=0 refused=0",
                "required_line": "ok listed=0 picked=4 executed=4 passed=4 failed=0 skipped=0 refused=0",
            },
        ]
    }
    baseline_record = {
        "schema": "openmsp.blood-upgrade.run.v1",
        "role": "baseline",
        "synthetic": True,
        "revision": hashlib.sha256(b"synthetic-baseline-revision").hexdigest()[:40],
        "compiler": BASELINE["blood_version"],
        "host": {"os": "synthetic", "architecture": "synthetic"},
        "locks_before": dict(BASELINE["locks"]),
        "locks_after": dict(BASELINE["locks"]),
        "build": {
            "command": "blood build --dev -o openmsp",
            "exit": 0,
            "executable_sha256": sha256_file(baseline_executable),
        },
        "native_gates": copy.deepcopy(synthetic_gates),
        "outcomes": copy.deepcopy(expected),
    }
    candidate_locks = {
        "package.lock": hashlib.sha256(b"synthetic candidate package lock").hexdigest(),
        ".agents/skills/package.lock": hashlib.sha256(b"synthetic candidate contributor lock").hexdigest(),
    }
    candidate_record = {
        "schema": "openmsp.blood-upgrade.run.v1",
        "role": "candidate",
        "synthetic": True,
        "revision": hashlib.sha256(b"synthetic-candidate-revision").hexdigest()[:40],
        "compiler": "0.0.30-synthetic",
        "host": {"os": "synthetic", "architecture": "synthetic"},
        "locks_before": dict(candidate_locks),
        "locks_after": dict(candidate_locks),
        "build": {
            "command": "blood build --dev -o openmsp",
            "exit": 0,
            "executable_sha256": sha256_file(candidate_executable),
        },
        "native_gates": copy.deepcopy(synthetic_gates),
        "outcomes": copy.deepcopy(expected),
    }
    return baseline_record, candidate_record, baseline_root, candidate_root


def rehearse():
    with tempfile.TemporaryDirectory(prefix="openmsp-blood-qualification-") as temporary:
        work = Path(temporary)
        baseline_record, candidate_record, baseline_root, candidate_root = rehearsal_records(work)
        expected = expected_values()

        clean = evaluate_records(
            baseline_record, candidate_record,
            baseline_root=baseline_root, candidate_root=candidate_root,
        )
        require(clean["status"] == "match" and clean["exit"] == 0 and
                clean["decision"] == "promote-eligible",
                "clean synthetic rehearsal must be promotion-eligible")

        baseline_store = work / "stores" / "baseline.db"
        candidate_store = work / "stores" / "candidate.db"
        fresh_baseline_store = work / "stores" / "baseline-fresh.db"
        baseline_store.parent.mkdir(parents=True, exist_ok=True)
        baseline_store.write_bytes(b"synthetic baseline store bytes")
        candidate_store.write_bytes(b"synthetic candidate store bytes")
        baseline_bytes = baseline_store.read_bytes()
        candidate_bytes = candidate_store.read_bytes()
        fresh_baseline_store.write_bytes(b"synthetic fresh baseline store bytes")

        disposable_expected = copy.deepcopy(expected)
        disposable_expected["incident"]["delivery_count"] = 3
        disposable_copy = work / "disposable-incident-lost-reply.json"
        disposable_fixture = load_json(INCIDENT_FIXTURE)
        disposable_fixture["expected"]["delivery_count"] = 3
        disposable_copy.write_text(json.dumps(disposable_fixture, indent=2) + "\n", encoding="utf-8")
        mismatch = compare_outcomes(
            disposable_expected, baseline_record["outcomes"], candidate_record["outcomes"],
            labels=("incident",),
        )
        mismatch_messages = [item["message"] for item in mismatch["differences"]["candidate"]]
        exact = "incident.delivery_count: expected 3, observed 2"
        require(mismatch["status"] == "mismatch" and mismatch["exit"] == 1 and exact in mismatch_messages,
                "intentional mismatch must flag the exact delivery count difference")

        failed_build = copy.deepcopy(candidate_record)
        failed_build["build"]["exit"] = 2
        failed_build["build"]["executable_sha256"] = None
        failed_report = evaluate_records(baseline_record, failed_build)
        require(failed_report["status"] == "refused" and failed_report["exit"] == 2 and
                failed_report["decision"] == "reject-promotion" and
                any("build failed" in item for item in failed_report["refusals"]),
                "failed candidate build must be refused before outcomes are trusted")

        lock_drift = copy.deepcopy(candidate_record)
        lock_drift["locks_after"]["package.lock"] = hashlib.sha256(b"drifted lock").hexdigest()
        lock_report = evaluate_records(baseline_record, lock_drift)
        require(lock_report["status"] == "refused" and lock_report["exit"] == 2 and
                any("lock drift" in item for item in lock_report["refusals"]),
                "lock drift must refuse promotion")

        incomplete_gate = copy.deepcopy(candidate_record)
        incomplete_gate["native_gates"]["commands"][0]["exit"] = 1
        gate_report = evaluate_records(baseline_record, incomplete_gate)
        require(gate_report["status"] == "refused" and gate_report["exit"] == 2 and
                any("native gate" in item for item in gate_report["refusals"]),
                "incomplete native gate must refuse promotion")

        require(baseline_store.read_bytes() == baseline_bytes, "baseline store changed")
        require(candidate_store.read_bytes() == candidate_bytes, "candidate store changed")
        returned_record = copy.deepcopy(baseline_record)
        returned_record["role"] = "candidate"
        baseline_return = evaluate_records(
            baseline_record, returned_record,
            baseline_root=baseline_root, candidate_root=baseline_root,
        )
        require(baseline_return["status"] == "match" and
                fresh_baseline_store.is_file() and
                fresh_baseline_store.read_bytes() == b"synthetic fresh baseline store bytes",
                "returned baseline must still match expected on a fresh store")
        require(sha256_file(baseline_root / "openmsp") ==
                baseline_record["build"]["executable_sha256"],
                "baseline executable changed after refusals")

        return {
            "status": "rehearsal-passed",
            "synthetic": True,
            "note": "This uses synthetic records and observations. It is not a Blood build, independent review or support commitment.",
            "controls": {
                "clean_candidate": {
                    "status": clean["status"],
                    "decision": clean["decision"],
                    "exit": clean["exit"],
                },
                "intentional_mismatch": {
                    "status": mismatch["status"],
                    "decision": mismatch["decision"],
                    "exit": mismatch["exit"],
                    "message": exact,
                    "disposable_fixture_created": True,
                },
                "failed_candidate_build": {
                    "status": failed_report["status"],
                    "decision": failed_report["decision"],
                    "exit": failed_report["exit"],
                    "refusals": failed_report["refusals"],
                },
                "lock_drift": {
                    "status": lock_report["status"],
                    "exit": lock_report["exit"],
                    "refusals": lock_report["refusals"],
                },
                "incomplete_native_gate": {
                    "status": gate_report["status"],
                    "exit": gate_report["exit"],
                    "refusals": gate_report["refusals"],
                },
                "baseline_return": {
                    "status": baseline_return["status"],
                    "baseline_store_unchanged": True,
                    "candidate_store_untouched": True,
                    "fresh_baseline_store_used": True,
                    "baseline_outcomes_match": True,
                },
            },
        }


def print_rehearsal_report(report):
    print(f"status: {report['status']} (synthetic rehearsal, not independent approval)")
    controls = report["controls"]
    print(f"clean candidate: {controls['clean_candidate']['decision']} (exit {controls['clean_candidate']['exit']})")
    mismatch = controls["intentional_mismatch"]
    print(f"intentional mismatch: {mismatch['status']} (exit {mismatch['exit']}) {mismatch['message']}")
    failed = controls["failed_candidate_build"]
    print(f"failed candidate build: {failed['status']} (exit {failed['exit']}) {failed['refusals'][0]}")
    print(f"lock drift: {controls['lock_drift']['status']} (exit {controls['lock_drift']['exit']})")
    print(f"incomplete native gate: {controls['incomplete_native_gate']['status']} "
          f"(exit {controls['incomplete_native_gate']['exit']})")
    returned = controls["baseline_return"]
    print(f"baseline return: {returned['status']}; baseline store unchanged={returned['baseline_store_unchanged']}; "
          f"candidate store untouched={returned['candidate_store_untouched']}; "
          f"fresh baseline store used={returned['fresh_baseline_store_used']}")
    print(f"note: {report['note']}")


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    validate = subparsers.add_parser("validate", help="validate portable fixtures and decision records")
    validate.add_argument("--json", action="store_true", help="print JSON")

    extract = subparsers.add_parser("extract", help="extract OPENMSP outcome markers from a build test log")
    extract.add_argument("--log", required=True, help="Blood test log containing OPENMSP_* lines")
    extract.add_argument("--out", default="-", help="output JSON file or - for stdout")

    compare = subparsers.add_parser("compare", help="compare baseline and candidate outcomes side by side")
    compare.add_argument("--baseline", required=True, help="baseline outcome log, observations JSON or run record")
    compare.add_argument("--candidate", required=True, help="candidate outcome log, observations JSON or run record")
    compare.add_argument("--expected-file", action="append", default=[],
                         help="override one expected fixture as LABEL=PATH (disposable copies only)")
    compare.add_argument("--label", action="append", choices=list(LABELS),
                         help="compare only selected labels (default: all)")
    compare.add_argument("--json", action="store_true", help="print JSON")

    evaluate = subparsers.add_parser("evaluate", help="gate candidate promotion from baseline and candidate run records")
    evaluate.add_argument("--baseline-record", required=True)
    evaluate.add_argument("--candidate-record", required=True)
    evaluate.add_argument("--baseline-root", help="optional directory containing the baseline openmsp executable")
    evaluate.add_argument("--candidate-root", help="optional directory containing the candidate openmsp executable")
    evaluate.add_argument("--json", action="store_true", help="print JSON")

    rehearse = subparsers.add_parser("rehearse", help="exercise mismatch and failed-build refusal with synthetic records")
    rehearse.add_argument("--json", action="store_true", help="print JSON")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.command == "validate":
            report = validate_all()
            if args.json:
                print(json.dumps(report, indent=2, sort_keys=True))
            else:
                print(f"fixtures valid: incident={report['incident']['expected_fields']} fields; "
                      f"carrier={len(report['carrier']['business_checks'])} business checks; "
                      f"components={len(report['components']['ids'])}; "
                      f"independent record={report['template']['status']}")
            return 0
        if args.command == "extract":
            outcomes = extract_outcomes_from_text(Path(args.log).read_text(encoding="utf-8"))
            text = json.dumps(outcomes, indent=2, sort_keys=True) + "\n"
            if args.out == "-":
                sys.stdout.write(text)
            else:
                Path(args.out).write_text(text, encoding="utf-8")
                print(f"extracted {len(outcomes)} outcomes to {args.out}")
            return 0
        if args.command == "compare":
            expected = expected_values()
            for override in args.expected_file:
                if "=" not in override:
                    raise QualificationError("--expected-file requires LABEL=PATH")
                label, path = override.split("=", 1)
                if label not in LABELS:
                    raise QualificationError(f"unknown expected label: {label}")
                data = load_json(path)
                if isinstance(data, dict) and "expected" in data and label == "incident":
                    expected[label] = data["expected"]
                elif isinstance(data, dict) and "expected" in data and label in ("carrier", "carrier_changed"):
                    expected[label] = data["expected"][label]
                else:
                    raise QualificationError(f"expected override {path} is not a portable fixture")
            labels = tuple(args.label) if args.label else LABELS
            baseline = load_observations(args.baseline)
            candidate = load_observations(args.candidate)
            report = compare_outcomes(expected, baseline, candidate, labels=labels)
            if args.json:
                print(json.dumps(report, indent=2, sort_keys=True))
            else:
                print_comparison_report(report)
            return report["exit"]
        if args.command == "evaluate":
            baseline_record = load_json(args.baseline_record)
            candidate_record = load_json(args.candidate_record)
            report = evaluate_records(
                baseline_record, candidate_record,
                baseline_root=args.baseline_root, candidate_root=args.candidate_root,
            )
            if args.json:
                print(json.dumps(report, indent=2, sort_keys=True))
            else:
                if report["status"] == "refused":
                    print("refused: " + report["decision"])
                    for refusal in report["refusals"]:
                        print(f"refusal: {refusal}")
                    for note in report.get("notes", []):
                        print(f"note: {note}")
                else:
                    print_comparison_report(report)
            return report["exit"]
        if args.command == "rehearse":
            report = rehearse()
            if args.json:
                print(json.dumps(report, indent=2, sort_keys=True))
            else:
                print_rehearsal_report(report)
            return 0
    except QualificationError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    except OSError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    sys.exit(main())
