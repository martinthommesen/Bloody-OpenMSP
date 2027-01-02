"""Compare fabricated costs with the observations a reviewer supplies to the scorer."""
import csv
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

PROGRAM = Path(__file__).with_name("score.py")


def invoke(*args, data=b"", expected=0):
    result = subprocess.run([sys.executable, "-I", str(PROGRAM), *args], input=data,
                            capture_output=True, timeout=10)
    if result.returncode != expected:
        raise AssertionError((result.returncode, result.stderr[:220]))
    return result


def amounts(hosting):
    receipt = dict(receipt=301, amount_minor=600, status="settled",
                   recorded_by=8, checked_by=9, independent_review=True)
    return dict(
        additional_minor=dict(deployment=1000, integration=500, desk=20, topology=70,
                              support=50, hosting=hosting, exit=40),
        losses=[dict(party=41, loss_ref=201, amount_minor=1600, recoveries=[receipt]),
                dict(party=95, loss_ref=202, amount_minor=200, recoveries=[])],
        excluded_minor=dict(proposed_credits=2000, proposed_claims=6000, avoided_errors=None))


def sheet(provider="A"):
    return dict(evidence="example", provider=provider, currency="GBP", digits=2,
                start="2027-01-01", end="2027-02-01",
                hourly_minor=dict(lead=7200, operator=3600, reviewer=1800, finance=5400),
                incumbent=amounts(220), openmsp=amounts(120))


def score(plan, packet, expected=0):
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "amounts.json"
        path.write_bytes(plan if isinstance(plan, bytes) else json.dumps(plan).encode())
        return invoke("--costs", str(path), data=packet, expected=expected)


class TrialCosts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packet = invoke("--example", "A").stdout

    def refused(self, plan, reason=None):
        result = score(plan, self.packet, 2)
        self.assertFalse(result.stdout)
        self.assertNotIn(b"Traceback", result.stderr)
        self.assertNotIn(b"private-note", result.stderr)
        if reason:
            self.assertIn(reason, result.stderr)

    def test_use_the_scored_time_and_count_only_independently_settled_amounts(self):
        plan = sheet()
        for name in ("incumbent", "openmsp"):
            first, second = plan[name]["losses"]
            first.update(party=71245681, loss_ref=71245682)
            first["recoveries"][0].update(receipt=71245683, recorded_by=71245684, checked_by=71245685)
            second["party"] = 71245686
        report = score(plan, self.packet).stdout
        for field in (b"receipt", b"loss_ref", b"recorded_by", b"checked_by", b"7124568"):
            self.assertNotIn(field, report)
        result = json.loads(report)
        costs = result.pop("costs")
        self.assertEqual(result, json.loads(invoke(data=self.packet).stdout))
        base = costs["incumbent"]
        # Eleven tasks including setup. Each uses 720 staff seconds at four role rates.
        self.assertEqual((base["staff_s"], base["labor_minor"], base["other_cost_minor"]), (7920, 8250, 1900))
        self.assertEqual(base["outstanding_minor"], {"1": 1000, "2": 200})
        self.assertEqual(base["settled_minor"], {"1": 600, "2": 0})
        self.assertEqual(base["net_minor"], 11350)
        self.assertEqual(costs["openmsp"]["net_minor"], 11250)
        self.assertEqual(costs["openmsp_minus_incumbent_minor"], -100)
        self.assertEqual(base["excluded_minor"]["proposed_claims"], 6000)

    def test_private_blank_distinguishes_unknown_costs_from_an_explicit_zero(self):
        for provider in ("A", "B"):
            blank = json.loads(invoke("--blank-costs", provider).stdout)
            self.assertEqual((blank["provider"], blank["evidence"]), (provider, "exercise"))
            self.assertEqual(set(blank), set(sheet()))
            self.assertEqual(blank["hourly_minor"], dict(lead=None, operator=None, reviewer=None, finance=None))
            for tool in ("incumbent", "openmsp"):
                self.assertIsNone(blank[tool]["losses"])
                self.assertEqual(blank[tool]["additional_minor"], dict.fromkeys(amounts(0)["additional_minor"]))
            control = invoke("--example", provider).stdout
            exercise = control.replace(b"example,", b"exercise,")
            self.assertFalse(score(blank, exercise, 2).stdout)

    def test_quality_hold_survives_a_cheaper_rehearsal(self):
        packet = invoke("--example", "B").stdout
        result = json.loads(score(sheet("B"), packet).stdout)
        self.assertEqual(result["costs"]["openmsp_minus_incumbent_minor"], -4060)
        self.assertEqual(result["blocks"], ["critical_cases", "interventions", "false_notices"])

    def test_safety_stop_precedes_even_opening_the_private_sheet(self):
        rows = list(csv.reader(io.StringIO(self.packet.decode())))
        for reason in ("disclosure", "unaccounted", "lost_work"):
            rows[-1][-1] = reason
            stream = io.StringIO()
            csv.writer(stream, lineterminator="\n").writerows(rows)
            with tempfile.TemporaryDirectory() as folder:
                missing = Path(folder) / "private-note.json"
                status = json.loads(invoke("--costs", str(missing), data=stream.getvalue().encode()).stdout)
            self.assertEqual(status, dict(status="stopped", stop=reason, provider="A", evidence="example"))

    def test_never_match_examples_to_observations_or_to_another_provider(self):
        self.refused(sheet("B"), b"provider")
        self.refused(dict(sheet(), evidence="exercise"), b"evidence")

    def test_check_each_independent_receipt_and_disallow_excess_or_repeated_recovery(self):
        for change in (dict(status="requested"), dict(status="accepted"), dict(independent_review=1),
                       dict(recorded_by=True), dict(checked_by=8), dict(amount_minor=1601), dict(amount_minor=0)):
            bad = sheet()
            bad["openmsp"]["losses"][0]["recoveries"][0].update(change)
            self.refused(bad)
        bad = sheet()
        first, second = bad["openmsp"]["losses"]
        second["recoveries"] = [dict(first["recoveries"][0], amount_minor=100)]
        self.refused(bad, b"repeated receipt")
        second.update(recoveries=[], loss_ref=first["loss_ref"])
        self.refused(bad, b"repeated loss")

    def test_share_one_party_mapping_even_if_a_tool_has_fewer_losses(self):
        plan = sheet()
        first, second = plan["incumbent"]["losses"]
        first["recoveries"][0]["amount_minor"] = 1600
        second["party"] = first["party"]
        plan["openmsp"]["losses"].pop(0)
        costs = json.loads(score(plan, self.packet).stdout)["costs"]
        self.assertEqual(costs["incumbent"]["settled_minor"], {"1": 1600})
        self.assertEqual(costs["incumbent"]["outstanding_minor"], {"1": 200})
        self.assertEqual(costs["openmsp"]["outstanding_minor"], {"2": 200})

    def test_refuse_incomplete_or_ambiguous_inputs_without_printing_private_fields(self):
        for value in (False, -1, None, 1.5, "private-note"):
            bad = sheet()
            bad["openmsp"]["additional_minor"]["exit"] = value
            self.refused(bad)
        for change in (dict(start="2027-02-01"), dict(end="private-note"), dict(currency="gbp"),
                       dict(digits=True), dict(digits=5), dict(extra="private-note")):
            self.refused(dict(sheet(), **change))
        self.refused(b'{"currency":"GBP",' + json.dumps(sheet()).encode()[1:], b"duplicate")
        self.refused(b" " * 65537, b"64 KiB")
        self.refused(b"\xff")

    def test_round_once_per_tool_and_treat_empty_losses_as_explicit(self):
        plan = sheet()
        plan["hourly_minor"] = dict(lead=1, operator=0, reviewer=1, finance=0)
        plan["openmsp"].update(losses=[], additional_minor=dict.fromkeys(plan["openmsp"]["additional_minor"], 0))
        # Lead and reviewer contribute 660 and 1,320 seconds. Rounding each role first gives zero.
        candidate = json.loads(score(plan, self.packet).stdout)["costs"]["openmsp"]
        self.assertEqual((candidate["labor_minor"], candidate["net_minor"]), (1, 1))
        self.assertEqual(candidate["outstanding_minor"], {})

    def test_half_a_minor_unit_includes_concurrent_staff_on_an_incorrect_attempt(self):
        rows = list(csv.DictReader(io.StringIO(self.packet.decode())))
        poll = next(row for row in rows if row["case"] == "poll" and row["tool"] == "incumbent")
        self.assertEqual(poll["result"], "incorrect")
        plan = sheet()
        plan["hourly_minor"] = dict(lead=0, operator=1, reviewer=0, finance=0)
        # Eleven shifts of 480 seconds give 5,280. A second person contributes the rest.
        for added, charge in [(119, 1), (120, 2)]:
            poll["operator_s"] = f"480|{added}"
            stream = io.StringIO()
            writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
            base = json.loads(score(plan, stream.getvalue().encode()).stdout)["costs"]["incumbent"]
            self.assertEqual((base["staff_s"], base["labor_minor"]), (7920 + added, charge))


if __name__ == "__main__":
    unittest.main()
