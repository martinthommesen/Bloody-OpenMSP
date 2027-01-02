"""Exercise the language-independent Blood upgrade comparison and refusal gate."""

import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

PROGRAM = Path(__file__).with_name("qualify.py")
SPEC = importlib.util.spec_from_file_location("qualify", PROGRAM)
qualify = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(qualify)


def invoke(*args, expected=0):
    run = subprocess.run(
        [sys.executable, "-I", "-B", str(PROGRAM), *args],
        capture_output=True, text=True, timeout=30,
    )
    if run.returncode != expected:
        raise AssertionError((run.returncode, run.stdout[:500], run.stderr[:500]))
    return run


def outcome_log(outcomes):
    lines = []
    for label in ("incident", "carrier", "carrier_changed"):
        lines.append(qualify.MARKER_FOR_LABEL[label] + " " + json.dumps(outcomes[label], sort_keys=True))
    return "\n".join(lines) + "\n"


class Fixtures(unittest.TestCase):
    def test_fixtures_validate_and_do_not_fabricate_independent_approval(self):
        summary = qualify.validate_all()
        self.assertEqual(summary["status"], "valid")
        self.assertFalse(summary["components"]["support_commitment"])
        self.assertIn("build-maintainer", summary["components"]["pending_owner_roles"])
        self.assertIn("blood-toolchain", summary["components"]["ids"])
        self.assertIn("bsqlite", summary["components"]["ids"])
        self.assertIn("blood-http", summary["components"]["ids"])
        self.assertIn("openssl", summary["components"]["ids"])
        self.assertEqual(summary["template"]["status"], "pending")
        self.assertIsNone(summary["template"]["independent_engineer"])

    def test_incident_fixture_records_lost_reply_business_values(self):
        data = qualify.load_json(qualify.INCIDENT_FIXTURE)
        expected = data["expected"]
        self.assertEqual(data["setup"]["tenants"], ["acme", "west"])
        self.assertEqual(data["setup"]["initial_deliveries"], 1)
        self.assertEqual(expected["delivery_count"], 2)
        self.assertEqual(expected["resolution_deliveries"], 1)
        self.assertTrue(expected["creation_retained"])
        self.assertEqual(expected["active_secs"], 7)
        self.assertFalse(expected["clock_running"])
        self.assertEqual(expected["receipts_after_both_retries"], 2)
        self.assertEqual(expected["cross_tenant_status"], 403)

    def test_carrier_fixture_matches_independent_answer_key(self):
        data = qualify.load_json(qualify.CARRIER_FIXTURE)
        answer = qualify.load_json(
            qualify.REPO_ROOT / data["inputs"]["expected_answers"]
        )
        expected = qualify.expected_carrier_observation(answer, changed=False)
        changed = qualify.expected_carrier_observation(answer, changed=True)
        self.assertEqual(expected, data["expected"]["carrier"])
        self.assertEqual(changed, data["expected"]["carrier_changed"])
        self.assertEqual(data["expected"]["carrier"]["warehouse"]["finance"][0]["amount_minor"], 3500)
        self.assertEqual(data["expected"]["carrier"]["store"]["finance"][0]["amount_minor"], 10000)
        self.assertFalse(data["expected"]["carrier"]["store"]["selected"]["target_met"])
        self.assertTrue(data["expected"]["carrier_changed"]["mismatches"]["store"])
        self.assertEqual(data["expected"]["carrier_changed"]["store"]["comparison"], "CONTRADICTORY")
        self.assertEqual(
            set(data["business_checks"]),
            {"identities", "authorization", "clocks", "evidence", "notices", "balances", "retries"},
        )


class Comparison(unittest.TestCase):
    def test_exact_delivery_count_mismatch_is_flagged(self):
        actual = copy.deepcopy(qualify.expected_values()["incident"])
        wrong = copy.deepcopy(actual)
        wrong["delivery_count"] = 3
        differences = qualify.compare_label("incident", wrong, actual)
        messages = [item["message"] for item in differences]
        self.assertIn("incident.delivery_count: expected 3, observed 2", messages)
        self.assertEqual(len(differences), 1)

    def test_missing_extra_and_wrong_type_fields_are_rejected(self):
        actual = copy.deepcopy(qualify.expected_values()["incident"])
        missing = copy.deepcopy(actual)
        del missing["state"]
        self.assertIn("incident.state: expected \"RESOLVED\", observed absent",
                      [item["message"] for item in qualify.compare_label("incident", actual, missing)])

        extra = copy.deepcopy(actual)
        extra["ciphertext"] = "not a business value"
        messages = [item["message"] for item in qualify.compare_label("incident", actual, extra)]
        self.assertIn("incident.ciphertext: missing expectation", messages)

        wrong_type = copy.deepcopy(actual)
        wrong_type["version"] = "2"
        messages = [item["message"] for item in qualify.compare_label("incident", actual, wrong_type)]
        self.assertIn("incident.version: expected 2, observed \"2\"", messages)

    def test_storage_layout_fields_are_not_business_values(self):
        expected = copy.deepcopy(qualify.expected_values()["carrier"])
        observed = copy.deepcopy(expected)
        observed["store"]["pages"] = ["ciphertext", "not compared"]
        observed["warehouse"]["row_ids"] = [1, 2, 3]
        messages = [item["message"] for item in qualify.compare_label("carrier", expected, observed)]
        self.assertIn("carrier.store.pages: missing expectation", messages)
        self.assertIn("carrier.warehouse.row_ids: missing expectation", messages)

    def test_carrier_changed_outcome_flags_store_mismatch_and_credit(self):
        expected = copy.deepcopy(qualify.expected_values()["carrier_changed"])
        observed = copy.deepcopy(expected)
        observed["store"]["comparison"] = "MATCHED"
        observed["store"]["finance"] = [
            {"kind": "CUSTOMER_CREDIT", "currency": "GBP", "amount_minor": 10000, "status": "PROPOSED"}
        ]
        observed["mismatches"]["store"] = False
        messages = [item["message"] for item in qualify.compare_label("carrier_changed", expected, observed)]
        self.assertIn("carrier_changed.store.comparison: expected \"CONTRADICTORY\", observed \"MATCHED\"",
                      [message.replace("comparison", "comparison") for message in messages])
        self.assertTrue(any("carrier_changed.store.comparison" in message for message in messages))
        self.assertTrue(any("carrier_changed.store.finance" in message for message in messages))
        self.assertIn("carrier_changed.mismatches.store: expected true, observed false", messages)

    def test_side_by_side_table_records_expected_baseline_and_candidate(self):
        expected = qualify.expected_values()
        report = qualify.compare_outcomes(expected, expected, expected)
        self.assertEqual(report["status"], "match")
        self.assertEqual(report["exit"], 0)
        rows = {row["field"]: row for row in report["tables"]["incident"]}
        row = rows["incident.delivery_count"]
        self.assertEqual((row["expected"], row["baseline"], row["candidate"], row["result"]),
                         (2, 2, 2, "match"))

    def test_outcome_extraction_requires_each_marker_once(self):
        expected = qualify.expected_values()
        text = "noise\n" + outcome_log(expected) + "more noise\n"
        self.assertEqual(qualify.extract_outcomes_from_text(text), expected)
        with self.assertRaises(qualify.QualificationError):
            qualify.extract_outcomes_from_text(outcome_log(expected).splitlines()[0])
        duplicated = outcome_log(expected) + outcome_log(expected)
        with self.assertRaises(qualify.QualificationError):
            qualify.extract_outcomes_from_text(duplicated)
        malformed = outcome_log(expected).replace("OPENMSP_INCIDENT ", "OPENMSP_INCIDENT {")
        with self.assertRaises(qualify.QualificationError):
            qualify.extract_outcomes_from_text(malformed)


class Gate(unittest.TestCase):
    def test_failed_candidate_build_is_refused_even_with_matching_outcomes(self):
        with tempfile.TemporaryDirectory() as work:
            baseline, candidate, _, _ = qualify.rehearsal_records(work)
            failed = copy.deepcopy(candidate)
            failed["build"]["exit"] = 2
            failed["build"]["executable_sha256"] = None
            report = qualify.evaluate_records(baseline, failed)
            self.assertEqual(report["status"], "refused")
            self.assertEqual(report["exit"], 2)
            self.assertEqual(report["decision"], "reject-promotion")
            self.assertTrue(any("build failed" in item for item in report["refusals"]))
            self.assertNotIn("tables", report)

    def test_lock_drift_and_incomplete_native_gates_refuse_promotion(self):
        with tempfile.TemporaryDirectory() as work:
            baseline, candidate, _, _ = qualify.rehearsal_records(work)
            drifted = copy.deepcopy(candidate)
            drifted["locks_after"]["package.lock"] = "0" * 64
            report = qualify.evaluate_records(baseline, drifted)
            self.assertEqual((report["status"], report["exit"]), ("refused", 2))
            self.assertTrue(any("lock drift" in item for item in report["refusals"]))

            incomplete = copy.deepcopy(candidate)
            incomplete["native_gates"]["commands"][1]["receipt"] = \
                "ok listed=0 picked=4 executed=4 passed=3 failed=1 skipped=0 refused=0"
            report = qualify.evaluate_records(baseline, incomplete)
            self.assertEqual((report["status"], report["exit"]), ("refused", 2))
            self.assertTrue(any("failed=1" in item for item in report["refusals"]))

    def test_missing_observation_refuses_promotion(self):
        with tempfile.TemporaryDirectory() as work:
            baseline, candidate, _, _ = qualify.rehearsal_records(work)
            del candidate["outcomes"]["carrier_changed"]
            report = qualify.evaluate_records(baseline, candidate)
            self.assertEqual((report["status"], report["exit"]), ("refused", 2))
            self.assertTrue(any("missing candidate observation" in item for item in report["refusals"]))

    def test_clean_candidate_is_only_promotion_eligible_not_approved(self):
        with tempfile.TemporaryDirectory() as work:
            baseline, candidate, baseline_root, candidate_root = qualify.rehearsal_records(work)
            report = qualify.evaluate_records(
                baseline, candidate,
                baseline_root=baseline_root, candidate_root=candidate_root,
            )
            self.assertEqual(report["status"], "match")
            self.assertEqual(report["exit"], 0)
            self.assertEqual(report["decision"], "promote-eligible")
            self.assertTrue(any("independent engineer" in note for note in report["notes"]))
            self.assertNotIn("approved", report)

    def test_cli_compare_prints_side_by_side_and_flags_mismatch(self):
        expected = qualify.expected_values()
        with tempfile.TemporaryDirectory() as work:
            base = Path(work) / "baseline.log"
            good = Path(work) / "candidate.log"
            bad = Path(work) / "candidate-bad.log"
            base.write_text(outcome_log(expected), encoding="utf-8")
            good.write_text(outcome_log(expected), encoding="utf-8")
            wrong = copy.deepcopy(expected)
            wrong["incident"]["delivery_count"] = 3
            bad.write_text(outcome_log(wrong), encoding="utf-8")
            matched = invoke("compare", "--baseline", str(base), "--candidate", str(good))
            self.assertIn("| Field | Expected | Baseline | Candidate | Result |", matched.stdout)
            self.assertIn("incident.delivery_count", matched.stdout)
            mismatch = invoke("compare", "--baseline", str(base), "--candidate", str(bad), expected=1)
            self.assertIn("incident.delivery_count: expected 2, observed 3", mismatch.stdout)
            disposable = Path(work) / "disposable-incident.json"
            fixture = qualify.load_json(qualify.INCIDENT_FIXTURE)
            fixture["expected"]["delivery_count"] = 3
            disposable.write_text(json.dumps(fixture), encoding="utf-8")
            override = invoke(
                "compare", "--baseline", str(base), "--candidate", str(base),
                "--label", "incident", "--expected-file", f"incident={disposable}", expected=1,
            )
            self.assertIn("incident.delivery_count: expected 3, observed 2", override.stdout)

    def test_cli_validate_extract_and_rehearse(self):
        validated = invoke("validate", "--json")
        self.assertEqual(json.loads(validated.stdout)["status"], "valid")
        expected = qualify.expected_values()
        with tempfile.TemporaryDirectory() as work:
            log = Path(work) / "test.log"
            out = Path(work) / "outcomes.json"
            log.write_text(outcome_log(expected), encoding="utf-8")
            invoke("extract", "--log", str(log), "--out", str(out))
            self.assertEqual(json.loads(out.read_text(encoding="utf-8")), expected)
        rehearsal = invoke("rehearse", "--json")
        report = json.loads(rehearsal.stdout)
        self.assertEqual(report["status"], "rehearsal-passed")
        self.assertTrue(report["synthetic"])
        self.assertIn("not a Blood build", report["note"])
        controls = report["controls"]
        self.assertEqual(controls["clean_candidate"]["decision"], "promote-eligible")
        self.assertEqual(controls["intentional_mismatch"]["status"], "mismatch")
        self.assertEqual(controls["intentional_mismatch"]["message"],
                         "incident.delivery_count: expected 3, observed 2")
        self.assertEqual(controls["failed_candidate_build"]["status"], "refused")
        self.assertEqual(controls["failed_candidate_build"]["exit"], 2)
        self.assertEqual(controls["lock_drift"]["status"], "refused")
        self.assertEqual(controls["incomplete_native_gate"]["status"], "refused")
        returned = controls["baseline_return"]
        self.assertEqual(returned["status"], "match")
        self.assertTrue(returned["baseline_store_unchanged"])
        self.assertTrue(returned["candidate_store_untouched"])
        self.assertTrue(returned["fresh_baseline_store_used"])
        self.assertTrue(returned["baseline_outcomes_match"])


if __name__ == "__main__":
    unittest.main()
