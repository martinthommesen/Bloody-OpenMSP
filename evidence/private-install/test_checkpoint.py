"""Exercise the disposable lab's checkpoint and verifier boundaries without a store."""

import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rehearse as lab

POINT = "a" * 64
MISMATCH = "store does not match the expected snapshot"
INCOMPATIBLE = ("unsupported store format. Preserve the file and protect its original key separately. "
                "Check a copy with the matching build. Do not run init-store.")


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

    def incompatible_refusal(self, message=INCOMPATIBLE, *, status=409, code="aborted",
                             exit_code=1, output=b"",
                             init_message="store already exists, check status with the original key"):
        build = lab.Release(self.root, "c" * 40, "d" * 64, "e" * 64)
        db = self.root / "incompatible" / "openmsp.db"
        db.parent.mkdir(mode=0o700, exist_ok=True)
        db.write_bytes(b"synthetic")
        db.chmod(0o600)
        calls = []

        def run(command, **kwargs):
            name = command[1]
            calls.append(name)
            payload = dict(status=status, code=code,
                           message=init_message if name == "init-store" else message)
            return subprocess.CompletedProcess(command, exit_code, output, json.dumps(payload).encode())

        with patch.object(lab, "environment", return_value={"OPENMSP_DB": "synthetic"}), \
             patch.object(build, "command", side_effect=lambda *args: ["openmsp", *args]), \
             patch.object(subprocess, "run", side_effect=run):
            lab.require_incompatible(build, db, self.root)
            self.assertEqual(calls, ["status", "verify-store", "init-store"])

    def test_incompatible_store_refuses_status_verify_and_init(self):
        self.incompatible_refusal()
        self.incompatible_refusal(INCOMPATIBLE + " Check the mount.")

    def test_incompatible_store_requires_guidance_and_preserved_bytes(self):
        for message in ["unsupported store format, select a new OPENMSP_DB",
                        "unsupported store format. Preserve the file.", INCOMPATIBLE.replace("Do not run init-store", ""),
                        "store is busy", None]:
            with self.subTest(message=message), self.assertRaises(lab.Stop):
                self.incompatible_refusal(message)
        for overrides in [dict(exit_code=0), dict(status=400), dict(status=409.0),
                          dict(code="unavailable"), dict(output=b"unexpected"),
                          dict(init_message="store already exists")]:
            with self.subTest(overrides=overrides), self.assertRaises(lab.Stop):
                self.incompatible_refusal(**overrides)

    def test_create_incompatible_store_is_private_and_marked(self):
        directory = self.root / "incompatible"
        directory.mkdir(mode=0o700)
        db = directory / "openmsp.db"
        lab.create_incompatible(db)
        self.assertEqual(db.stat().st_mode & 0o777, 0o600)
        connection = sqlite3.connect(db)
        try:
            rows = connection.execute("SELECT id, state FROM tenants").fetchall()
        finally:
            connection.close()
        self.assertEqual(rows, [("_provider", "{}")])
        self.assertEqual(list(directory.iterdir()), [db])

    def test_mount_type_prefers_longest_mount_and_unescapes(self):
        table = self.root / "mountinfo"
        table.write_text(
            "1 0 8:1 / / rw - ext4 /dev/sda1 rw\n"
            "2 1 0:2 / /data rw - tmpfs tmpfs rw\n"
            "3 2 0:3 / /data/lab\\040volume rw - nfs4 server:/export rw\n"
        )
        self.assertEqual(lab.mount_type("/data/other", table), "tmpfs")
        self.assertEqual(lab.mount_type("/data/lab volume/db", table), "nfs4")
        self.assertEqual(lab.mount_type("/elsewhere", table), "ext4")

    def test_local_storage_refuses_network_filesystem(self):
        with patch.object(lab, "mount_type", return_value="nfs4"), self.assertRaises(lab.Stop):
            lab.local_storage(self.root)
        with patch.object(lab, "mount_type", return_value="ext4"):
            lab.local_storage(self.root)
        with patch.object(lab, "mount_type", side_effect=OSError), self.assertRaises(lab.Stop):
            lab.local_storage(self.root)


if __name__ == "__main__":
    unittest.main()
