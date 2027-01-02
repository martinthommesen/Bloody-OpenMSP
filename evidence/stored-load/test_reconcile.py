"""Exercise stored-load accounting and reconciliation without altering evidence."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest

HERE = Path(__file__).resolve().parent
PROGRAM = HERE / "reconcile.py"
SPEC = importlib.util.spec_from_file_location("stored_load_reconcile", str(PROGRAM))
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def offer(identity, result="Verified", due=10, started=11, ended=20, retries=0,
          tenant="firm-0", operation="read", mode="pilot", run=1):
    return {
        "mode": mode, "run": run, "id": identity, "tenant": tenant,
        "operation": operation, "due": due, "started": started, "ended": ended,
        "result": result, "error": "", "entry": "entry" if result == "Verified" else "",
        "cpu_ns": 1, "allocated": 1, "read_bytes": 1, "written_bytes": 1,
        "waits": 0, "wait_ns": 0, "retries": retries,
    }


class Accounting(unittest.TestCase):
    def test_one_hundred_offers_reconcile_five_unaccepted_and_three_accepted_outcomes(self):
        rows = []
        for identity in range(100):
            if identity < 5:
                rows.append(offer(identity, result="Refused"))
            elif identity == 5:
                rows.append(offer(identity, result="Failed"))
            elif identity == 6:
                rows.append(offer(identity, result="Unresolved"))
            elif identity == 7:
                rows.append(offer(identity, ended=21, retries=2))
            else:
                rows.append(offer(identity))
        rows.reverse()
        summary = MODULE.summarize_group(rows, 20, "all")
        self.assertEqual(
            (summary["offered"], summary["accepted"], summary["refused"],
             summary["by_cutoff"], summary["after_cutoff"], summary["failed"],
             summary["unresolved"], summary["retries"]),
            (100, 95, 5, 92, 1, 1, 1, 2),
        )
        self.assertEqual(summary["scheduled_ns"]["p50"], 10)
        self.assertIsNone(summary["scheduled_ns"]["p95"])
        self.assertIsNone(summary["scheduled_ns"]["p99"])

    def test_percentiles_use_all_offers_and_rank_ceil_offered_percent(self):
        rows = [offer(identity, ended=20 + identity) for identity in range(100)]
        summary = MODULE.summarize_group(rows, 1000, "all")
        self.assertEqual(summary["scheduled_ns"]["p50"], 10 + 49)
        self.assertEqual(summary["scheduled_ns"]["p95"], 10 + 94)
        self.assertEqual(summary["scheduled_ns"]["p99"], 10 + 98)
        missing = MODULE.summarize_group(rows[:19], 1000, "all")
        self.assertEqual(missing["scheduled_ns"]["p95"], 10 + 18)
        refused = rows[:93] + [offer(100 + i, result="Refused") for i in range(7)]
        self.assertIsNone(MODULE.summarize_group(refused, 1000, "all")["scheduled_ns"]["p95"])

    def test_retries_are_cost_and_zero_successes_have_no_unit_cost(self):
        self.assertEqual(MODULE.unit_cost(930, 93), "10")
        self.assertEqual(MODULE.unit_cost(931, 93), "931/93")
        self.assertEqual(MODULE.unit_cost(None, 93), "unpriced")
        self.assertEqual(MODULE.unit_cost(0, 0), "undefined: zero successes")
        self.assertEqual(MODULE.unit_cost(930, 0), "undefined: zero successes")

    def test_reconcile_rejects_duplicates_tampering_and_wrong_group_sums(self):
        rows = [offer(0, tenant="firm-0"), offer(1, tenant="firm-1")]
        all_group = MODULE.summarize_group(rows, 100, "all")
        groups = [MODULE.summarize_group(rows, 100, "firm-0"),
                  MODULE.summarize_group(rows, 100, "firm-1"),
                  MODULE.summarize_group(rows, 100, "read"), all_group]
        run = {"mode": "pilot", "run": 1, "workers": 1, "concentrated": False,
               "start": 0, "cutoff": 100, "elapsed_ns": 100, "peak_active": 2,
               "pending_at_cutoff": 0, "live_bytes": 1, "backup_bytes": 1,
               "restored_bytes": 1, "restore_check_ns": 1, "peak_rss": 1,
               "groups": groups}
        # The pilot matrix expects five firm groups and the provider group.
        with self.assertRaises(ValueError):
            MODULE.reconcile(rows, [run])
        groups = [MODULE.summarize_group(rows, 100, "firm-%d" % i) for i in range(5)]
        groups.append(MODULE.summarize_group(rows, 100, "*"))
        groups.append(MODULE.summarize_group(rows, 100, "read"))
        groups.append(all_group)
        run["groups"] = groups
        self.assertEqual(MODULE.reconcile(rows, [run])["runs"][0]["offered"], 2)
        tampered = [dict(group) for group in groups]
        tampered[-1]["by_cutoff"] = 1
        run["groups"] = tampered
        with self.assertRaises(ValueError):
            MODULE.reconcile(rows, [run])
        duplicate = [offer(0), offer(0)]
        run["groups"] = [MODULE.summarize_group(duplicate, 100, "firm-%d" % i) for i in range(5)]
        run["groups"].extend([MODULE.summarize_group(duplicate, 100, "*"),
                              MODULE.summarize_group(duplicate, 100, "read"),
                              MODULE.summarize_group(duplicate, 100, "all")])
        with self.assertRaises(ValueError):
            MODULE.reconcile(duplicate, [run])


class PublishedEvidence(unittest.TestCase):
    def test_published_matrix_recomputes_all_groups_and_totals(self):
        run = subprocess.run(
            [sys.executable, "-I", str(PROGRAM),
             str(HERE / "offers.tsv"), str(HERE / "runs.jsonl")],
            capture_output=True, text=True, timeout=10,
        )
        self.assertEqual(run.returncode, 0, run.stderr)
        report = json.loads(run.stdout)
        self.assertEqual(len(report["runs"]), 17)
        self.assertEqual(report["totals"]["pilot"]["offered"], 800)
        self.assertEqual(report["totals"]["pressure"]["offered"], 800)
        self.assertEqual(report["totals"]["small"]["offered"], 10)
        self.assertEqual(report["totals"]["pilot"]["by_cutoff"], 800)
        self.assertEqual(report["totals"]["pressure"]["by_cutoff"], 777)
        self.assertEqual(report["totals"]["pressure"]["after_cutoff"], 23)
        self.assertEqual(report["totals"]["small"]["by_cutoff"], 10)
        self.assertEqual(sum(item["retries"] for item in report["runs"]), 17)
        self.assertEqual(sum(item["accepted"] for item in report["runs"]), 1610)
        self.assertEqual(report["totals"]["pilot"]["cost_per_success"], "unpriced")

    def test_optional_cost_reports_ratio_or_undefined_denominator(self):
        run = subprocess.run(
            [sys.executable, "-I", str(PROGRAM),
             str(HERE / "offers.tsv"), str(HERE / "runs.jsonl"), "--cost-minor", "1611"],
            capture_output=True, text=True, timeout=10,
        )
        self.assertEqual(run.returncode, 0, run.stderr)
        report = json.loads(run.stdout)
        self.assertEqual(report["totals"]["pilot"]["cost_per_success"], "1611/800")
        self.assertEqual(report["totals"]["small"]["cost_per_success"], "1611/10")

    def test_damaged_evidence_is_refused(self):
        run = subprocess.run(
            [sys.executable, "-I", str(PROGRAM),
             str(HERE / "missing.tsv"), str(HERE / "runs.jsonl")],
            capture_output=True, text=True, timeout=10,
        )
        self.assertEqual(run.returncode, 2)
        self.assertIn("reconciliation failed", run.stderr)


if __name__ == "__main__":
    unittest.main()
