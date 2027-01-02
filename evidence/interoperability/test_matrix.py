"""Exercise the compatibility record, verdict and documentation check without a store."""

import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import matrix

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DOC = ROOT / "docs" / "interoperability.md"


def qualified_record():
    record = matrix.load(HERE / "matrix.json")
    record["candidate_set"]["agreed"] = True
    for row in record["connections"]:
        row["test_mode"] = "real"
        row["result"] = "passed"
        row["blocker"] = ""
        row["owner_accepted"] = True
    return record


class CompatibilityRecord(unittest.TestCase):
    def test_current_record_is_valid_and_keeps_end_to_end_open(self):
        record = matrix.load(HERE / "matrix.json")
        state, reasons = matrix.verdict(record)
        self.assertEqual(state, "open")
        joined = "; ".join(reasons)
        for expected in ["candidate set is not agreed", "identity_provider", "monitoring_input",
                         "service_desk", "lack owner acceptance"]:
            self.assertIn(expected, joined)
        block = matrix.render_block(record)
        for expected in ["Computed end-to-end verdict: open", "Browser → OpenMSP",
                         "Keycloak 26.6.3", "Zabbix 7.0.26", "GLPI 11.0.9",
                         "Untested and disabled combinations", "Remote browser → OpenMSP",
                         "Real test installation, passed", "Simulated peer, passed"]:
            self.assertIn(expected, block)

    def test_document_matches_the_record(self):
        record = matrix.load(HERE / "matrix.json")
        matrix.check_document(record, DOC)

    def test_only_an_agreed_complete_real_trace_qualifies(self):
        record = qualified_record()
        matrix.validate(record)
        self.assertEqual(matrix.verdict(record), ("qualified", []))
        self.assertIn("Computed end-to-end verdict: qualified", matrix.render_block(record))

        for change in [
            lambda r: r["candidate_set"].update(agreed=False),
            lambda r: r["connections"][0].update(owner_accepted=False),
            lambda r: r["connections"][1].update(test_mode="simulated",
                                                  blocker="No isolated realm", owner_accepted=False),
            lambda r: r["connections"][2].update(result="blocked",
                                                  blocker="No isolated sender", owner_accepted=False),
            lambda r: r["connections"][3].update(blocker="Pending readback", owner_accepted=False),
            lambda r: r["workflow"]["normal_run"].update(single_visible_update=False),
            lambda r: r["workflow"]["lost_ack_run"].update(passed=False),
            lambda r: r["workflow"]["revoked_access"].update(former_responder_refused=False),
        ]:
            mutated = copy.deepcopy(record)
            change(mutated)
            matrix.validate(mutated)
            state, reasons = matrix.verdict(mutated)
            self.assertEqual(state, "open")
            self.assertTrue(reasons)

    def test_missing_duplicate_and_malformed_rows_are_rejected(self):
        base = matrix.load(HERE / "matrix.json")
        cases = []
        missing = copy.deepcopy(base)
        missing["connections"].pop()
        cases.append(missing)
        duplicate = copy.deepcopy(base)
        duplicate["connections"][3]["id"] = "browser"
        cases.append(duplicate)
        unknown = copy.deepcopy(base)
        unknown["connections"][0]["unexpected"] = True
        cases.append(unknown)
        bad_mode = copy.deepcopy(base)
        bad_mode["connections"][0]["test_mode"] = "assumed"
        cases.append(bad_mode)
        bad_result = copy.deepcopy(base)
        bad_result["connections"][0]["result"] = "maybe"
        cases.append(bad_result)
        no_evidence = copy.deepcopy(base)
        no_evidence["connections"][0]["evidence"] = []
        cases.append(no_evidence)
        missing_evidence = copy.deepcopy(base)
        missing_evidence["connections"][0]["evidence"] = ["evidence/missing.py"]
        cases.append(missing_evidence)
        escaped_evidence = copy.deepcopy(base)
        escaped_evidence["connections"][0]["evidence"] = ["../outside.txt"]
        cases.append(escaped_evidence)
        simulated_without_blocker = copy.deepcopy(base)
        simulated_without_blocker["connections"][1]["blocker"] = ""
        cases.append(simulated_without_blocker)
        accepted_simulated = copy.deepcopy(base)
        accepted_simulated["connections"][1]["owner_accepted"] = True
        cases.append(accepted_simulated)
        accepted_blocker = copy.deepcopy(base)
        accepted_blocker["connections"][1]["owner_accepted"] = True
        accepted_blocker["connections"][1]["test_mode"] = "real"
        cases.append(accepted_blocker)
        bad_sha = copy.deepcopy(base)
        bad_sha["candidate_set"]["openmsp"]["binary_sha256"] = "A" * 64
        cases.append(bad_sha)
        bad_source = copy.deepcopy(base)
        bad_source["candidate_set"]["openmsp"]["source"] = "9f39e48d"
        cases.append(bad_source)
        bad_untested = copy.deepcopy(base)
        bad_untested["untested"][0]["status"] = "passed"
        cases.append(bad_untested)
        for record in cases:
            with self.subTest(record=record):
                self.assertTrue(matrix.errors_for(record))

    def test_duplicate_json_keys_and_oversized_records_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "record.json"
            path.write_text('{"issue": 623, "issue": 623}', encoding="utf-8")
            with self.assertRaises(matrix.MatrixError):
                matrix.load(path)
            path.write_bytes(b" " * (matrix.LIMIT + 1))
            with self.assertRaises(matrix.MatrixError):
                matrix.load(path)

    def test_document_drift_and_overclaim_are_rejected(self):
        record = matrix.load(HERE / "matrix.json")
        text = DOC.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as directory:
            changed = Path(directory) / "changed.md"
            changed.write_text(text.replace("Computed end-to-end verdict: open",
                                            "Computed end-to-end verdict: qualified"), encoding="utf-8")
            with self.assertRaises(matrix.MatrixError):
                matrix.check_document(record, changed)
            missing = Path(directory) / "missing.md"
            missing.write_text(text.replace(matrix.START, ""), encoding="utf-8")
            with self.assertRaises(matrix.MatrixError):
                matrix.check_document(record, missing)
            drift = Path(directory) / "drift.md"
            drift.write_text(text.replace("Keycloak 26.6.3 (proposed)", "Keycloak 26.6.4"), encoding="utf-8")
            with self.assertRaises(matrix.MatrixError):
                matrix.check_document(record, drift)

    def test_cli_checks_current_document_and_refuses_an_overclaim(self):
        run = subprocess.run([sys.executable, "-I", "-B", str(HERE / "matrix.py"),
                              "--check", str(DOC)], capture_output=True, text=True, timeout=10)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("End-to-end verdict: open", run.stdout)
        text = DOC.read_text(encoding="utf-8").replace(
            "Computed end-to-end verdict: open", "Computed end-to-end verdict: qualified")
        with tempfile.TemporaryDirectory() as directory:
            changed = Path(directory) / "changed.md"
            changed.write_text(text, encoding="utf-8")
            run = subprocess.run([sys.executable, "-I", "-B", str(HERE / "matrix.py"),
                                  "--check", str(changed)], capture_output=True, text=True, timeout=10)
            self.assertNotEqual(run.returncode, 0)
            self.assertIn("documentation matrix differs", run.stderr)


if __name__ == "__main__":
    unittest.main()
