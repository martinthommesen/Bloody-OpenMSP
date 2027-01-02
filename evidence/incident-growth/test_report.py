"""Exercise the incident growth report parser and its published-evidence checks."""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import report

HERE = Path(__file__).resolve().parent


def sample_report(case, operation, store_bytes=1000):
    retries = 2 if case == "Busy" and operation == "Reply" else 0
    opens = report.EXPECTED_OPENS[operation] * report.COMPLETED + retries
    totals = {
        "elapsed": 500000, "heap": 1000, "opens": opens, "file_opens": opens,
        "retries": retries, "retry_ns": 500 if retries else 0,
        "reader_ns": 0 if operation == "Worker" else 10,
        "writer_ns": 5 if operation in ("Reply", "Worker") else 0,
        "admit_ns": 5 if operation in ("Reply", "Worker") else 0,
        "load_ns": 20, "command_ns": 30,
        "commit_ns": 40 if operation in ("Reply", "Worker") else 0,
        "open_bytes": 100, "load_bytes": 200, "read_bytes": 300,
        "written_bytes": 100 if operation in ("Reply", "Worker") else 0,
        "dispatch_ns": 81600 if operation == "Worker" else 0,
    }
    return {
        "completed": report.COMPLETED, "over_target": 0,
        "round_p95_ns": [1500, 1600, 1700],
        "latency_ns": [1000, 2000, 3000],
        "dispatch_ns": [500, 800, 900] if operation == "Worker" else [],
        "milliops_per_second": report.COMPLETED * 1_000_000_000_000 // totals["elapsed"],
        "totals": totals,
    }


def sample_log(runs=("A",), seed=report.SEED, rounds=report.ROUNDS, visits=report.VISITS):
    lines = []
    for run in runs:
        lines.append(f"prefix === RUN {run} ===")
        for case in report.CASES:
            lines.append(f"2027-01-02T00:00:00Z GROWTH_PLAN {case} {json.dumps(report.EXPECTED_PLANS[case], sort_keys=True)}")
        for case in report.CASES:
            for operation in report.OPERATIONS:
                lines.append(f"2027-01-02T00:00:00Z GROWTH_COST {case} {operation} 1000 "
                             f"{json.dumps(sample_report(case, operation))}")
        lines.append(f"GROWTH_COMPLETE seed={seed} rounds={rounds} visits={visits} elapsed_ns=1000000")
    return lines


class Report(unittest.TestCase):
    def parse(self, lines, run="A"):
        return report.parse_logs([iter(lines)], run)

    def rejects(self, lines, message):
        with self.assertRaises(report.Invalid) as caught:
            self.parse(lines)
        self.assertIn(message, str(caught.exception))

    def test_complete_log_becomes_canonical_tsv_rows(self):
        rows = self.parse(sample_log(("A", "B", "C")))
        self.assertEqual(len(rows), 96)
        self.assertEqual([(r["case"], r["operation"]) for r in rows[:4]],
                         [("Baseline", op) for op in report.OPERATIONS])
        stream = io.StringIO()
        report.write_tsv(rows, stream)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "runs.tsv"
            path.write_text(stream.getvalue(), encoding="utf-8")
            parsed = report.parse_tsv(path)
        self.assertEqual(parsed, rows)

    def test_three_marked_runs_are_kept_separate(self):
        rows = self.parse(sample_log(("A", "B", "C")))
        self.assertEqual(len(rows), 96)
        self.assertEqual([row["run"] for row in rows], ["A"] * 32 + ["B"] * 32 + ["C"] * 32)

    def test_partial_or_duplicate_runs_are_rejected(self):
        lines = sample_log()
        self.rejects([line for line in lines if "GROWTH_COST Baseline Queue" not in line], "missing row")
        self.rejects([*lines, lines[10]], "repeated")
        self.rejects(lines[:-1], "GROWTH_COMPLETE")
        missing_plan = [line for line in lines if "GROWTH_PLAN Selected48" not in line]
        self.rejects(missing_plan, "missing GROWTH_PLAN")
        bad_plan = [line.replace('"acme": 24', '"acme": 25') if "GROWTH_PLAN Selected24" in line else line
                    for line in lines]
        self.rejects(bad_plan, "unexpected plan")
        self.rejects(sample_log(seed=1), "unexpected seed")
        self.rejects(sample_log(rounds=2), "unexpected trial bounds")

    def test_cost_rows_fail_closed_on_inconsistent_accounting(self):
        base = sample_log()
        index = next(i for i, line in enumerate(base) if "GROWTH_COST Baseline Queue" in line)
        for mutate, message in [
            (lambda r: r.__setitem__("completed", 101), "incomplete samples"),
            (lambda r: r["totals"].__setitem__("opens", 100), "acquisition attempts"),
            (lambda r: r["totals"].__setitem__("retry_ns", 5), "retry time and count"),
            (lambda r: r["totals"].__setitem__("written_bytes", 5), "write bytes"),
            (lambda r: r["totals"].__setitem__("reader_ns", 0), "reader open"),
            (lambda r: (r["totals"].__setitem__("elapsed", 100),
                        r["totals"].__setitem__("command_ns", 100),
                        r.__setitem__("latency_ns", [10, 20, 30]),
                        r.__setitem__("round_p95_ns", [15, 16, 17])), "phases exceed elapsed"),
            (lambda r: (r["totals"].__setitem__("elapsed", 20),
                        r["totals"].__setitem__("reader_ns", 1),
                        r["totals"].__setitem__("load_ns", 1),
                        r["totals"].__setitem__("command_ns", 0),
                        r.__setitem__("latency_ns", [10, 15, 30]),
                        r.__setitem__("round_p95_ns", [12, 14, 16])), "p99 exceeds total time"),
            (lambda r: r.__setitem__("milliops_per_second", 1), "throughput"),
            (lambda r: r.__setitem__("latency_ns", [3000, 2000, 1000]), "ordered percentiles"),
            (lambda r: r.__setitem__("dispatch_ns", [1, 2, 3]), "unexpected dispatch"),
        ]:
            item = sample_report("Baseline", "Queue")
            mutate(item)
            lines = list(base)
            lines[index] = f"GROWTH_COST Baseline Queue 1000 {json.dumps(item)}"
            self.rejects(lines, message)

        # A quiet case may not carry retries.
        lines = list(base)
        item = sample_report("Baseline", "Reply")
        item["totals"]["retries"] = 1
        item["totals"]["retry_ns"] = 10
        item["totals"]["opens"] += 1
        item["totals"]["file_opens"] += 1
        lines[index] = f"GROWTH_COST Baseline Reply 1000 {json.dumps(item)}"
        self.rejects(lines, "quiet-case retries")

    def test_slowdown_rule_counts_only_both_conditions(self):
        rows = []
        for run in report.RUNS:
            for case in report.CASES:
                for operation in report.OPERATIONS:
                    row = {key: 0 for key in report.HEADER}
                    row.update(run=run, case=case, operation=operation)
                    row.update(round_1_p95_ns=1000, round_2_p95_ns=1000, round_3_p95_ns=1000)
                    rows.append(row)
        indexed = {(r["run"], r["case"], r["operation"]): r for r in rows}
        # Selected24 Reply doubles and adds 5 ms in all three rounds of run A only.
        for index in range(1, 4):
            indexed[("A", "Selected24", "Reply")][f"round_{index}_p95_ns"] = 6_000_000
            indexed[("A", "Selected24", "Queue")][f"round_{index}_p95_ns"] = 1_999_999
            indexed[("A", "Selected24", "Detail")][f"round_{index}_p95_ns"] = 5_000_000
        # Busy compares against Idle, not Baseline.
        for index in range(1, 4):
            indexed[("A", "Baseline", "Worker")][f"round_{index}_p95_ns"] = 10_000_000
            indexed[("A", "Idle", "Worker")][f"round_{index}_p95_ns"] = 10_000_000
            indexed[("A", "Busy", "Worker")][f"round_{index}_p95_ns"] = 20_000_000
        matrix = report.slowdown_matrix(rows)
        self.assertEqual(matrix["Selected24"]["Reply"], 3)
        self.assertEqual(matrix["Selected24"]["Queue"], 0)
        self.assertEqual(matrix["Selected24"]["Detail"], 0)
        self.assertEqual(matrix["Busy"]["Worker"], 3)
        self.assertEqual(matrix["Idle"]["Worker"], 0)

    def test_published_evidence_matches_documented_aggregates(self):
        old = report.parse_tsv(HERE / "runs-20270101.tsv")
        self.assertEqual(sum(row["completed"] for row in old), 9792)
        self.assertEqual(sum(row["retries"] for row in old), 3564)
        self.assertEqual(sum(row["file_opens"] for row in old), 28842)
        self.assertEqual(sum(row["opens"] - row["retries"] for row in old), 17136)
        matrix = report.slowdown_matrix(old)
        self.assertEqual(matrix["Selected48"], {"Queue": 0, "Detail": 0, "Reply": 9, "Worker": 9})
        self.assertEqual(matrix["Selected95"], {"Queue": 1, "Detail": 0, "Reply": 9, "Worker": 9})
        self.assertEqual(matrix["Busy"], {"Queue": 9, "Detail": 9, "Reply": 9, "Worker": 9})
        self.assertEqual(matrix["History"], {"Queue": 0, "Detail": 0, "Reply": 0, "Worker": 1})
        self.assertEqual(matrix["Attachments"], {"Queue": 0, "Detail": 0, "Reply": 4, "Worker": 7})

        rows = report.parse_tsv(HERE / "runs.tsv")
        self.assertEqual(sum(row["completed"] for row in rows), 9792)
        self.assertEqual(sum(row["retries"] for row in rows), 2463)
        self.assertEqual(sum(row["file_opens"] for row in rows), 27556)
        self.assertEqual(sum(row["opens"] - row["retries"] for row in rows), 17136)
        matrix = report.slowdown_matrix(rows)
        self.assertEqual(matrix["Selected48"], {"Queue": 0, "Detail": 0, "Reply": 0, "Worker": 5})
        self.assertEqual(matrix["Selected95"], {"Queue": 0, "Detail": 0, "Reply": 7, "Worker": 9})
        self.assertEqual(matrix["Busy"], {"Queue": 9, "Detail": 9, "Reply": 9, "Worker": 8})
        self.assertEqual(matrix["History"], {"Queue": 0, "Detail": 0, "Reply": 1, "Worker": 0})
        self.assertEqual(matrix["Attachments"], {"Queue": 0, "Detail": 0, "Reply": 1, "Worker": 2})
        self.assertEqual(matrix["Idle"], {"Queue": 0, "Detail": 0, "Reply": 0, "Worker": 0})

    def test_labeled_files_keep_their_run_labels(self):
        with tempfile.TemporaryDirectory() as directory:
            paths = {}
            for run in report.RUNS:
                path = Path(directory) / f"{run}.log"
                path.write_text("\n".join(sample_log((run,))), encoding="utf-8")
                paths[run] = path
            args = ["--labeled", f"A={paths['A']}", "--labeled", f"B={paths['B']}",
                    "--labeled", f"C={paths['C']}"]
            stream = io.StringIO()
            with contextlib.redirect_stdout(stream):
                code = report.main(args)
        self.assertEqual(code, 0)
        lines = stream.getvalue().splitlines()
        self.assertEqual(len(lines), 97)
        self.assertEqual([line.split("\t")[0] for line in lines[1::32]], ["A", "B", "C"])

    def test_cli_rejects_incomplete_input(self):
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream), contextlib.redirect_stderr(stream):
            code = report.main(["--check-tsv", str(HERE / "runs.tsv")])
        self.assertEqual(code, 0)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.tsv"
            path.write_text("bad\n", encoding="utf-8")
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                code = report.main(["--check-tsv", str(path)])
        self.assertEqual(code, 2)
        self.assertIn("rejected", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
