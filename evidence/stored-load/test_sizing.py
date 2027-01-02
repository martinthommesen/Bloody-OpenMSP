"""Exercise the stored-load sizing worksheet and its command-line output."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

PROGRAM = Path(__file__).with_name("sizing.py")


def invoke(*args, expected=0):
    run = subprocess.run([sys.executable, "-I", str(PROGRAM), *args],
                         capture_output=True, text=True, timeout=10)
    if run.returncode != expected:
        raise AssertionError((run.returncode, run.stderr[:300]))
    return run


class Sizing(unittest.TestCase):
    def test_measured_anchors_match_the_two_qualified_seed_sizes(self):
        report = json.loads(invoke().stdout)
        self.assertEqual(report["anchors"]["pilot"]["bytes"], 2408448)
        self.assertEqual(report["anchors"]["small"]["bytes"], 14204928)
        self.assertEqual(report["tiers"]["pilot"]["live_bytes"], 2408448)
        self.assertEqual(report["tiers"]["small"]["live_bytes"], 14204928)
        self.assertTrue(report["tiers"]["small"]["measured_anchor"])
        self.assertFalse(report["tiers"]["reference"]["measured_anchor"])

    def test_reference_and_stress_match_issue_counts_and_prior_envelope(self):
        report = json.loads(invoke().stdout)
        reference = report["tiers"]["reference"]
        stress = report["tiers"]["stress"]
        self.assertEqual(
            (reference["companies"], reference["sites"], reference["assets"],
             reference["nodes"], reference["links"], reference["records"]),
            (300, 90000, 1800000, 7200000, 27000000, 9000000),
        )
        self.assertEqual(
            (stress["companies"], stress["sites"], stress["assets"],
             stress["nodes"], stress["links"], stress["records"]),
            (1000, 500000, 10000000, 40000000, 300000000, 50000000),
        )
        self.assertEqual(reference["prior_modeled_working_space_tib"], "1.23")
        self.assertEqual(stress["prior_modeled_working_space_tib"], "11.45")
        self.assertEqual(report["assumptions"]["reserve_factor"], "1/5")

    def test_working_space_adds_each_component_and_flags_v25_partition_limits(self):
        report = json.loads(invoke().stdout)
        for row in report["tiers"].values():
            subtotal = (row["live_bytes"] + row["index_bytes"] + row["log_bytes"] +
                        row["replica_bytes"] + row["backup_bytes"] + row["temporary_bytes"])
            reserve = -(-(subtotal * 1) // 5)
            self.assertEqual(row["reserve_bytes"], reserve)
            self.assertEqual(row["working_space_bytes"], subtotal + reserve)
        self.assertTrue(report["tiers"]["small"]["v25_envelope_fits"])
        self.assertTrue(report["tiers"]["medium"]["v25_envelope_fits"])
        self.assertFalse(report["tiers"]["reference"]["v25_envelope_fits"])
        self.assertFalse(report["tiers"]["stress"]["v25_envelope_fits"])
        self.assertGreater(report["tiers"]["reference"]["working_space_bytes"],
                           report["tiers"]["medium"]["working_space_bytes"])

    def test_overrides_change_the_model_and_negative_values_are_refused(self):
        base = json.loads(invoke().stdout)
        doubled = json.loads(invoke("--replicas", "3", "--index-factor", "1").stdout)
        self.assertGreater(doubled["tiers"]["reference"]["working_space_bytes"],
                           base["tiers"]["reference"]["working_space_bytes"])
        self.assertEqual(doubled["tiers"]["reference"]["replica_bytes"],
                         3 * doubled["tiers"]["reference"]["live_bytes"])
        self.assertEqual(doubled["tiers"]["reference"]["index_bytes"],
                         doubled["tiers"]["reference"]["live_bytes"])
        refused = invoke("--log-factor", "-1", expected=2)
        self.assertIn("must not be negative", refused.stderr)

    def test_table_lists_every_tier_without_claiming_measurements(self):
        table = invoke("--format", "table").stdout.splitlines()
        self.assertEqual(table[0].split()[0], "tier")
        self.assertEqual([line.split()[0] for line in table[1:]],
                         ["pilot", "small", "medium", "reference", "stress"])
        self.assertTrue(any("reference" in line and "1.23" in line and line.endswith("no")
                            for line in table))
        self.assertTrue(any("stress" in line and "11.45" in line and line.endswith("no")
                            for line in table))


if __name__ == "__main__":
    unittest.main()
