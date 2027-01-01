"""Exercise the same stdin/stdout interface an observer uses."""
import csv
import io
import json
from pathlib import Path
import subprocess
import sys
import unittest

PROGRAM = Path(__file__).with_name("score.py")


def invoke(*args, data="", expected=0):
    run = subprocess.run([sys.executable, "-I", str(PROGRAM), *args], input=data,
                         capture_output=True, text=True, timeout=10)
    if run.returncode != expected:
        raise AssertionError((run.returncode, run.stderr[:200]))
    return run


def rows(provider="A", mode="--example"):
    return list(csv.DictReader(io.StringIO(invoke(mode, provider).stdout)))


def send(records, expected=0):
    stream = io.StringIO()
    # The text-mode pipe supplies the platform line ending.
    writer = csv.DictWriter(stream, fieldnames=records[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
    return invoke(data=stream.getvalue(), expected=expected)


def report(records):
    return json.loads(send(records).stdout)


def case(records, name, tool="openmsp"):
    return next(r for r in records if r["case"] == name and r["tool"] == tool)


class Trial(unittest.TestCase):
    def test_blank_packets_counterbalance_and_cannot_claim_an_outcome(self):
        a, b = (rows(p, "--blank") for p in ("A", "B"))
        self.assertEqual(len(a), 22)
        self.assertEqual([r["case"] for r in a], [r["case"] for r in b])
        self.assertTrue(all(x["tool"] != y["tool"] for x, y in zip(a, b)))
        self.assertNotEqual(a[0]["tool"], a[2]["tool"])
        self.assertEqual([r["tool"] for r in a[2:6]], ["incumbent", "openmsp", "openmsp", "incumbent"])
        self.assertIn("incomplete", send(a, expected=2).stderr)

    def test_eight_then_ten_in_two_staff_hours_with_setup_excluded(self):
        scored = report(rows())
        self.assertEqual(scored["evidence"], "example")
        self.assertEqual(scored["gain_percent"], 25)
        self.assertEqual(scored["unassisted_gain_percent"], 25)
        self.assertEqual(scored["blocks"], [])
        for tool, correct, rate in [("incumbent", 8, 4), ("openmsp", 10, 5)]:
            item = scored[tool]
            self.assertEqual((item["cases"], item["correct"]), (10, correct))
            self.assertEqual((item["staff_s"], item["correct_per_staff_hour"]), (7200, rate))
            self.assertEqual(sum(item["by_role_s"].values()), 7200)
            self.assertGreater(item["setup"]["staff_s"], 0)
            self.assertGreater(item["elapsed_s"]["max"], item["elapsed_s"]["min"])
            self.assertGreater(item["first_correct_update_s"], 0)
        self.assertNotIn("approved", scored)

    def test_faster_with_a_critical_miss_or_help_does_not_clear_quality(self):
        scored = report(rows("B"))
        self.assertEqual(scored["provider"], "B")
        self.assertGreater(scored["gain_percent"], 25)
        self.assertIn("backup", scored["openmsp"]["not_correct"])
        self.assertIn("critical_cases", scored["blocks"])
        self.assertIn("false_notices", scored["blocks"])
        self.assertIn("interventions", scored["blocks"])
        self.assertLess(scored["openmsp"]["unassisted_correct"], scored["openmsp"]["correct"])

    def test_bad_or_assisted_effort_stays_in_denominator(self):
        records = rows()
        case(records, "window")["interventions"] = "2"
        case(records, "poll")["result"] = "timeout"
        case(records, "late")["result"] = "unavailable"
        scored = report(records)
        candidate = scored["openmsp"]
        self.assertEqual(candidate["staff_s"], 7200)
        self.assertEqual(candidate["correct_per_staff_hour"], 4)
        self.assertEqual(candidate["unassisted_per_staff_hour"], 3.5)
        self.assertEqual(candidate["assisted"], {"window": 2})
        self.assertEqual(candidate["timeouts"], ["poll"])
        self.assertEqual(candidate["unavailable"], ["late"])
        self.assertIn("gain_below_target", scored["blocks"])

    def test_zero_baseline_and_unassisted_zero_stay_undefined(self):
        for field, value in [("result", "incorrect"), ("interventions", "1")]:
            data = rows()
            for r in data:
                if r["tool"] == "incumbent" and r["case"] != "setup":
                    r[field] = value
            scored = report(data)
            self.assertIsNone(scored["unassisted_gain_percent"])
            if field == "result":
                self.assertIsNone(scored["gain_percent"])
            else:
                self.assertEqual(scored["gain_percent"], 25)
            self.assertIn("baseline_undefined", scored["blocks"])

    def test_safety_stops_take_precedence_over_unfinished_timing(self):
        for reason in ["disclosure", "unaccounted", "lost_work"]:
            data = rows("B", "--blank")[:3]
            data[-1]["stop"] = reason
            scored = report(data)
            self.assertEqual(scored["status"], "stopped")
            self.assertEqual(scored["stop"], reason)
            self.assertNotIn("gain_percent", scored)

    def test_stops_cannot_be_credited_to_a_different_provider_or_run(self):
        for index, key, value in [(2, "provider", "B"), (2, "evidence", "exercise"),
                                  (2, "case", "poll"), (2, "tool", "openmsp"),
                                  (1, "provider", "B")]:
            data = rows()[:3]
            data[index][key] = value
            data[-1]["stop"] = "lost_work"
            run = send(data, expected=2)
            self.assertIn("safety stop", run.stderr)
            self.assertFalse(run.stdout)

    def test_a_second_above_target_time_cannot_round_up_to_a_pass(self):
        data = rows()
        case(data, "poll")["operator_s"] = str(int(case(data, "poll")["operator_s"]) + 1)
        self.assertIn("gain_below_target", report(data)["blocks"])

    def test_recorded_waits_are_separate_from_overlapping_staff_effort(self):
        data = rows()
        setup = case(data, "setup")
        setup.update(elapsed_s="500", wait_s="20")
        candidate = report(data)["openmsp"]
        self.assertEqual(candidate["setup"]["wait_s"], 20)
        self.assertEqual(candidate["setup"]["staff_s"], 720)
        self.assertEqual(candidate["wait_s"], 600)
        setup["wait_s"] = "21"
        send(data, expected=2)

    def test_two_operators_can_help_simultaneously_without_hiding_effort(self):
        data = rows()
        row = case(data, "poll")
        row.update(operator_s="480|480", elapsed_s="540", wait_s="60", interventions="1")
        result = report(data)["openmsp"]
        self.assertEqual(result["staff_s"], 7680)
        self.assertEqual(result["by_role_s"]["operator_s"], 5280)
        for invalid in ("480|481", "480|", "|480", "480||60", "480|-10"):
            row["operator_s"] = invalid
            send(data, expected=2)

    def test_cannot_claim_a_correct_case_after_a_harmful_decision(self):
        for key in ("false_notices", "missed_impacts", "premature_closures"):
            data = rows()
            case(data, "backup")[key] = "1"
            send(data, expected=2)

    def test_a_gap_in_either_workflow_prevents_a_comparable_score(self):
        for tool in ("incumbent", "openmsp"):
            data = rows()
            case(data, "late", tool)["result"] = "unavailable"
            self.assertIn("unavailable", report(data)["blocks"])
            case(data, "setup", tool)["result"] = "timeout"
            self.assertIn("setup_incomplete", report(data)["blocks"])

    def test_no_trade_of_correct_update_time_for_higher_throughput(self):
        data = rows()
        case(data, "escalate")["first_correct_update_s"] = "181"
        self.assertIn("slower_update", report(data)["blocks"])

    def test_no_free_text_extra_columns_or_mixed_demonstration_rows(self):
        data = rows()
        case(data, "return")["evidence"] = "exercise"
        send(data, expected=2)
        text = invoke("--example", "B").stdout
        for bad in [text.replace("tool,", "note,", 1), text + "private-text\n",
                    text.replace("incorrect", "unlisted", 1), "x" * 65537]:
            run = invoke(data=bad, expected=2)
            self.assertFalse(run.stdout)
            self.assertNotIn("private-text", run.stderr)

    def test_rejects_missing_duplicate_reordered_or_mixed_pairs(self):
        data = rows()
        for bad in [data[:-1], data + [data[0]], [data[1], data[0]] + data[2:],
                    [data[0], data[0]] + data[2:], data[:4] + rows("B")[4:]]:
            self.assertFalse(send(bad, expected=2).stdout)

    def test_rejects_impossible_or_unscored_rows_without_echoing_input(self):
        for column, value in [("operator_s", "-1"), ("reviewer_s", "99999"),
                              ("elapsed_s", "0"), ("first_correct_update_s", "31"),
                              ("stop", ""), ("result", "private-text"),
                              ("mistakes", "0.1"), ("interventions", "2e3"),
                              ("result", "correct,extra")]:
            data = rows()
            case(data, "ninth")[column] = value
            run = send(data, expected=2)
            self.assertFalse(run.stdout)
            self.assertNotIn("private-text", run.stderr)
        data = rows()
        case(data, "escalate")["first_correct_update_s"] = ""
        send(data, expected=2)
        for key in ["operator_s", "reviewer_s", "lead_s", "finance_s"]:
            case(data, "escalate")[key] = "0"
        case(data, "escalate")["first_correct_update_s"] = "1"
        send(data, expected=2)


if __name__ == "__main__":
    unittest.main()
