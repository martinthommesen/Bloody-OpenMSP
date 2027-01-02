"""Reproduce the checked-in anonymized synthetic exercise and its decision data."""
import csv
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest

PROGRAM = Path(__file__).with_name("score.py")
SYNTHETIC = Path(__file__).with_name("synthetic")


def invoke(*args, data=b"", expected=0):
    result = subprocess.run([sys.executable, "-I", str(PROGRAM), *args], input=data,
                            capture_output=True, timeout=10)
    if result.returncode != expected:
        raise AssertionError((result.returncode, result.stderr[:220]))
    return result


def scored(name, costs):
    return invoke("--costs", str(SYNTHETIC / costs), data=(SYNTHETIC / name).read_bytes()).stdout


class SyntheticExercise(unittest.TestCase):
    def test_checked_in_reports_reproduce_without_private_codes(self):
        for provider in ("a", "b"):
            raw = scored(f"provider-{provider}.csv", f"costs-{provider}.json")
            expected = (SYNTHETIC / f"report-{provider}.json").read_text()
            self.assertEqual(json.loads(raw), json.loads(expected))
            text = raw.decode()
            for key in ('"party"', '"loss_ref"', '"receipt"', '"recorded_by"', '"checked_by"'):
                self.assertNotIn(key, text)
            for code in (41, 95, 201, 202, 301):
                self.assertIsNone(re.search(rf"\b{code}\b", text))

    def test_invented_providers_show_the_quality_and_cost_rules(self):
        a = json.loads((SYNTHETIC / "report-a.json").read_text())
        b = json.loads((SYNTHETIC / "report-b.json").read_text())
        self.assertEqual((a["provider"], a["evidence"], a["status"]), ("A", "example", "complete"))
        self.assertEqual((a["blocks"], a["gain_percent"], a["unassisted_gain_percent"]), ([], 25.0, 25.0))
        self.assertEqual((a["costs"]["incumbent"]["net_minor"], a["costs"]["openmsp"]["net_minor"]), (11350, 11250))
        self.assertEqual(a["costs"]["openmsp_minus_incumbent_minor"], -100)
        self.assertEqual((b["provider"], b["evidence"], b["status"]), ("B", "example", "complete"))
        self.assertEqual((b["blocks"], b["gain_percent"], b["unassisted_gain_percent"]),
                         (["critical_cases", "interventions", "false_notices"], 125.0, 100.0))
        self.assertEqual((b["costs"]["incumbent"]["net_minor"], b["costs"]["openmsp"]["net_minor"]), (11350, 7290))
        self.assertEqual(b["costs"]["openmsp_minus_incumbent_minor"], -4060)
        for result in (a, b):
            incumbent = result["costs"]["incumbent"]
            self.assertEqual(incumbent["outstanding_minor"], {"1": 1000, "2": 200})
            self.assertEqual(incumbent["settled_minor"], {"1": 600, "2": 0})
            self.assertEqual(incumbent["excluded_minor"],
                             {"proposed_credits": 2000, "proposed_claims": 6000, "avoided_errors": None})

    def test_stop_returns_only_the_anonymized_stop_record_and_skips_costs(self):
        data = (SYNTHETIC / "stopped-a.csv").read_bytes()
        stopped = invoke("--costs", str(SYNTHETIC / "missing-costs.json"), data=data).stdout
        self.assertEqual(json.loads(stopped), json.loads((SYNTHETIC / "report-stopped-a.json").read_text()))
        self.assertEqual(set(json.loads(stopped)), {"status", "stop", "provider", "evidence"})
        self.assertNotIn(b"costs", stopped)

    def test_synthetic_records_are_labelled_as_invented_examples(self):
        for provider in ("a", "b"):
            rows = list(csv.DictReader(io.StringIO((SYNTHETIC / f"provider-{provider}.csv").read_text())))
            self.assertEqual({r["evidence"] for r in rows}, {"example"})
            self.assertEqual({r["provider"] for r in rows}, {provider.upper()})
            costs = json.loads((SYNTHETIC / f"costs-{provider}.json").read_text())
            self.assertEqual((costs["evidence"], costs["provider"]), ("example", provider.upper()))
        for name in ("README.md", "decision-record.md"):
            text = (SYNTHETIC / name).read_text().lower()
            self.assertIn("invented", text)
            self.assertIn("not a provider trial", text)


if __name__ == "__main__":
    unittest.main()
