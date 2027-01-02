"""Validate and render the four-connection interoperability compatibility record."""

import argparse
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_RECORD = Path(__file__).with_name("matrix.json")
DEFAULT_DOC = "docs/interoperability.md"
START = "<!-- interoperability-matrix:start -->"
END = "<!-- interoperability-matrix:end -->"
LIMIT = 65536

CONNECTION_IDS = ("browser", "identity_provider", "monitoring_input", "service_desk")
TOP_KEYS = {"issue", "candidate_set", "connections", "workflow", "untested"}
CANDIDATE_KEYS = {"agreed", "note", "openmsp"}
OPENMSP_KEYS = {"version", "source", "binary_sha256", "toolchain", "store", "os"}
CONNECTION_KEYS = {
    "id", "connection", "openmsp_version", "peer_version", "path", "authentication",
    "transport", "test_mode", "result", "detail", "evidence", "owner", "blocker",
    "owner_accepted",
}
WORKFLOW_KEYS = {"normal_run", "lost_ack_run", "revoked_access"}
RUN_KEYS = {"passed", "single_visible_update", "evidence"}
REVOKED_KEYS = {"passed", "former_responder_refused", "evidence"}
UNTESTED_KEYS = {"connection", "status", "reason"}
TEST_MODES = {"real", "simulated", "untested"}
RESULTS = {"passed", "blocked", "untested"}
STATUSES = {"blocked", "untested"}
HEX40 = re.compile(r"[0-9a-f]{40}\Z")
HEX64 = re.compile(r"[0-9a-f]{64}\Z")


class MatrixError(ValueError):
    pass


def _pairs(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise MatrixError("duplicate JSON key: " + key)
        value[key] = item
    return value


def load(path):
    try:
        raw = Path(path).read_bytes()
    except OSError as error:
        raise MatrixError("cannot read record: " + str(error)) from None
    if len(raw) > LIMIT:
        raise MatrixError("record exceeds 65536 bytes")
    try:
        record = json.loads(raw.decode("utf-8"), object_pairs_hook=_pairs)
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise MatrixError("record is not valid UTF-8 JSON: " + str(error)) from None
    validate(record)
    return record


def _object(value, keys, where, errors):
    if not isinstance(value, dict):
        errors.append(where + " must be an object")
        return False
    unknown = sorted(set(value) - keys)
    missing = sorted(keys - set(value))
    if unknown:
        errors.append(where + " has unknown keys: " + ", ".join(unknown))
    if missing:
        errors.append(where + " is missing keys: " + ", ".join(missing))
    return not unknown and not missing


def _text(obj, key, where, errors, empty=False):
    value = obj.get(key)
    if not isinstance(value, str):
        errors.append(f"{where}.{key} must be a string")
        return ""
    if not empty and not value.strip():
        errors.append(f"{where}.{key} must not be empty")
    if "\n" in value or "\r" in value:
        errors.append(f"{where}.{key} must be one line")
    return value


def _cell(obj, key, where, errors, empty=False):
    value = _text(obj, key, where, errors, empty=empty)
    if "|" in value:
        errors.append(f"{where}.{key} cannot contain a table pipe")
    return value


def _boolean(obj, key, where, errors):
    value = obj.get(key)
    if not isinstance(value, bool):
        errors.append(f"{where}.{key} must be a boolean")
        return False
    return value


def _list(obj, key, where, errors):
    value = obj.get(key)
    if not isinstance(value, list):
        errors.append(f"{where}.{key} must be a list")
        return []
    return value


def _evidence(value, where, errors):
    if not isinstance(value, list):
        errors.append(where + " must be a list")
        return
    for index, item in enumerate(value):
        label = f"{where}[{index}]"
        if not isinstance(item, str) or not item:
            errors.append(label + " must be a non-empty path string")
            continue
        path = Path(item)
        if path.is_absolute() or ".." in path.parts or "\\" in item:
            errors.append(label + " must be a repository-relative path")
            continue
        full = (ROOT / path).resolve()
        try:
            full.relative_to(ROOT)
        except ValueError:
            errors.append(label + " leaves the repository")
            continue
        if not full.is_file():
            errors.append(label + " does not exist: " + item)


def errors_for(record):
    errors = []
    if not _object(record, TOP_KEYS, "record", errors):
        return errors
    if record.get("issue") != 623:
        errors.append("record.issue must be 623")

    candidate = record.get("candidate_set")
    if _object(candidate, CANDIDATE_KEYS, "candidate_set", errors):
        _boolean(candidate, "agreed", "candidate_set", errors)
        _text(candidate, "note", "candidate_set", errors)
        openmsp = candidate.get("openmsp")
        if _object(openmsp, OPENMSP_KEYS, "candidate_set.openmsp", errors):
            for key in ("version", "toolchain", "store", "os"):
                _text(openmsp, key, "candidate_set.openmsp", errors)
            source = _text(openmsp, "source", "candidate_set.openmsp", errors)
            if source and not HEX40.match(source):
                errors.append("candidate_set.openmsp.source must be 40 lowercase hex characters")
            digest = _text(openmsp, "binary_sha256", "candidate_set.openmsp", errors)
            if digest and not HEX64.match(digest):
                errors.append("candidate_set.openmsp.binary_sha256 must be 64 lowercase hex characters")

    connections = _list(record, "connections", "record", errors)
    seen = []
    for index, row in enumerate(connections):
        where = f"connections[{index}]"
        if not _object(row, CONNECTION_KEYS, where, errors):
            continue
        ident = _text(row, "id", where, errors)
        seen.append(ident)
        if ident and ident not in CONNECTION_IDS:
            errors.append(where + ".id is not a required connection")
        for key in ("connection", "openmsp_version", "peer_version", "path",
                    "authentication", "transport", "detail", "owner"):
            _cell(row, key, where, errors)
        mode = _text(row, "test_mode", where, errors)
        result = _text(row, "result", where, errors)
        blocker = _cell(row, "blocker", where, errors, empty=True)
        accepted = _boolean(row, "owner_accepted", where, errors)
        evidence = _list(row, "evidence", where, errors)
        _evidence(evidence, where + ".evidence", errors)
        if mode and mode not in TEST_MODES:
            errors.append(where + ".test_mode must be real, simulated or untested")
        if result and result not in RESULTS:
            errors.append(where + ".result must be passed, blocked or untested")
        if result == "passed":
            if mode == "untested":
                errors.append(where + " cannot pass as untested")
            if not evidence:
                errors.append(where + " needs evidence for a pass")
        if mode == "untested" and result == "passed":
            errors.append(where + " cannot pass as untested")
        if result in ("blocked", "untested") and not blocker.strip():
            errors.append(where + " needs a blocker for a non-pass")
        if mode == "simulated" and result == "passed" and not blocker.strip():
            errors.append(where + " needs the remaining real blocker for a simulated pass")
        if accepted and (mode != "real" or result != "passed" or blocker.strip()):
            errors.append(where + " cannot record owner acceptance without a real pass and no blocker")
    if sorted(seen) != sorted(CONNECTION_IDS):
        errors.append("connections must contain one row each for: " + ", ".join(CONNECTION_IDS))

    workflow = record.get("workflow")
    if _object(workflow, WORKFLOW_KEYS, "workflow", errors):
        for name, keys in (("normal_run", RUN_KEYS), ("lost_ack_run", RUN_KEYS),
                           ("revoked_access", REVOKED_KEYS)):
            step = workflow.get(name)
            where = "workflow." + name
            if _object(step, keys, where, errors):
                for key in sorted(keys - {"evidence"}):
                    _boolean(step, key, where, errors)
                evidence = _list(step, "evidence", where, errors)
                _evidence(evidence, where + ".evidence", errors)
                if not evidence:
                    errors.append(where + " needs evidence")

    untested = _list(record, "untested", "record", errors)
    for index, item in enumerate(untested):
        where = f"untested[{index}]"
        if _object(item, UNTESTED_KEYS, where, errors):
            _text(item, "connection", where, errors)
            status = _text(item, "status", where, errors)
            if status and status not in STATUSES:
                errors.append(where + ".status must be blocked or untested")
            _text(item, "reason", where, errors)
    return errors


def validate(record):
    errors = errors_for(record)
    if errors:
        raise MatrixError("; ".join(errors))


def verdict(record):
    reasons = []
    if not record["candidate_set"]["agreed"]:
        reasons.append("candidate set is not agreed")
    rows = record["connections"]
    modes = [row["id"] for row in rows if row["test_mode"] != "real"]
    if modes:
        reasons.append(", ".join(modes) + " are not real test installations")
    results = [f"{row['id']} ({row['result']})" for row in rows if row["result"] != "passed"]
    if results:
        reasons.append("not passed: " + ", ".join(results))
    blockers = [row["id"] for row in rows if row["blocker"].strip()]
    if blockers:
        reasons.append(", ".join(blockers) + " have remaining blockers")
    missing = [row["id"] for row in rows if not row["owner_accepted"]]
    if missing:
        reasons.append(", ".join(missing) + " lack owner acceptance")
    workflow = record["workflow"]
    if not (workflow["normal_run"]["passed"] and workflow["normal_run"]["single_visible_update"]):
        reasons.append("normal run did not leave one visible update")
    if not (workflow["lost_ack_run"]["passed"] and workflow["lost_ack_run"]["single_visible_update"]):
        reasons.append("lost acknowledgement run did not leave one visible update")
    if not (workflow["revoked_access"]["passed"] and workflow["revoked_access"]["former_responder_refused"]):
        reasons.append("revoked access did not refuse the former responder")
    return ("qualified" if not reasons else "open"), reasons


def _links(paths):
    return "<br>".join(f"[{path}](../{path})" for path in paths)


def _mode_label(mode):
    return {"real": "Real test installation", "simulated": "Simulated peer",
            "untested": "Untested"}[mode]


def render_block(record):
    state, reasons = verdict(record)
    if state == "qualified":
        line = ("**Computed end-to-end verdict: qualified.** All four connections passed as "
                "real test installations on the agreed candidate set, both runs left one visible "
                "update and the revoked responder was refused.")
    else:
        line = "**Computed end-to-end verdict: open.** Not qualified: " + "; ".join(reasons) + "."
    lines = [
        START,
        line,
        "",
        "| Connection | Versions | Path, authentication and transport | Test mode, result and detail | Evidence | Owner and blocker |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for row in record["connections"]:
        versions = f"{row['openmsp_version']}; {row['peer_version']}"
        path = (f"{row['path']}. Authentication: {row['authentication']}. "
                f"Transport: {row['transport']}")
        outcome = f"**{_mode_label(row['test_mode'])}, {row['result']}.** {row['detail']}"
        if row["blocker"].strip():
            owner = f"{row['owner']}. {row['blocker']}"
        else:
            owner = f"{row['owner']}. No blocker recorded for this proposed connection."
        lines.append("| " + " | ".join([
            row["connection"], versions, path, outcome, _links(row["evidence"]), owner,
        ]) + " |")
    lines.extend(["", "**Untested and disabled combinations:**", ""])
    for item in record["untested"]:
        lines.append(f"- **{item['connection']}** — {item['status']}: {item['reason']}")
    lines.append(END)
    return "\n".join(lines)


def check_document(record, path):
    try:
        text = Path(path).read_text(encoding="utf-8")
    except OSError as error:
        raise MatrixError("cannot read document: " + str(error)) from None
    if text.count(START) != 1 or text.count(END) != 1:
        raise MatrixError("document needs exactly one matrix block")
    start = text.index(START)
    end = text.index(END)
    if end < start:
        raise MatrixError("matrix markers are out of order")
    actual = text[start:end + len(END)]
    expected = render_block(record)
    if actual != expected:
        raise MatrixError("documentation matrix differs from the record; rerun matrix.py --render")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", type=Path, default=DEFAULT_RECORD)
    parser.add_argument("--render", action="store_true", help="print the Markdown compatibility block")
    parser.add_argument("--check", nargs="?", const=DEFAULT_DOC, metavar="DOC",
                        help="validate the record and compare the block in DOC")
    args = parser.parse_args(argv)
    try:
        record = load(args.record)
        if args.check is not None:
            path = Path(args.check)
            if not path.is_absolute() and not path.exists():
                path = ROOT / path
            check_document(record, path)
            state, reasons = verdict(record)
            print("Compatibility record: valid")
            print("End-to-end verdict: " + state)
            if reasons:
                print("Open because: " + "; ".join(reasons))
            if args.check is not None:
                print("Documentation matches the record: " + str(path))
        else:
            print(render_block(record))
    except MatrixError as error:
        print("Compatibility record failed: " + str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
