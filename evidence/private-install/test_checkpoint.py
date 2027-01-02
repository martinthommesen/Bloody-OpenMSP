"""Exercise the disposable lab's checkpoint and verifier boundaries without a store."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rehearse as lab

POINT = "a" * 64
MISMATCH = "store does not match the expected snapshot"


class Checkpoint(unittest.TestCase):
    def setUp(self):
        self.addCleanup(os.umask, os.umask(0o077))
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()

    def test_record_is_private_exclusive_and_checked_again(self):
        lab.record_checkpoint(self.root, POINT)
        path = self.root / "checkpoint"
        self.assertEqual(path.read_bytes(), POINT.encode() + b"\n")
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        with self.assertRaises(FileExistsError):
            lab.record_checkpoint(self.root, "b" * 64)
        lab.check_checkpoint(self.root, POINT)
        path.write_text("b" * 64 + "\n")
        with self.assertRaises(lab.Stop):
            lab.check_checkpoint(self.root, POINT)

    def test_incomplete_record_stops_before_copy(self):
        with patch.object(os, "fsync", side_effect=OSError), self.assertRaises(OSError):
            lab.record_checkpoint(self.root, POINT)

    def refusal(self, message, *, status=409, code="aborted", exit_code=1, output=b""):
        build = lab.Release(self.root, "c" * 40, "d" * 64, "e" * 64)
        result = subprocess.CompletedProcess([], exit_code, output, json.dumps(
            dict(status=status, code=code, message=message)).encode())
        with patch.object(lab, "environment", return_value={"OPENMSP_DB": "synthetic"}), \
             patch.object(build, "command", return_value=["openmsp"]) as command, \
             patch.object(subprocess, "run", return_value=result):
            lab.require_mismatch(build, self.root / "store", self.root, POINT)
            command.assert_called_once_with("verify-store", "--expect", POINT)

    def test_exact_mismatch_with_optional_guidance(self):
        self.refusal(MISMATCH)
        self.refusal(MISMATCH.capitalize() + ". Preserve every copy and the trusted checkpoint.")

    def test_other_failures_do_not_prove_a_mismatch(self):
        for message in ["database busy, retry verification", "could not read a complete database snapshot",
                        MISMATCH + " or an unreadable store", None]:
            with self.subTest(message=message), self.assertRaises(lab.Stop):
                self.refusal(message)
        for overrides in [dict(exit_code=0), dict(status=400), dict(status=409.0),
                          dict(code="unavailable"), dict(output=b"unexpected")]:
            with self.subTest(overrides=overrides), self.assertRaises(lab.Stop):
                self.refusal(MISMATCH, **overrides)


if __name__ == "__main__":
    unittest.main()
