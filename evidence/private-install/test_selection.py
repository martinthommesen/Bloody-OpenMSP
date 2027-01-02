"""Check selection against a simulated release receipt. No executable is run."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rehearse


class SourceSelection(unittest.TestCase):
    def check(self, selected, recorded):
        with tempfile.TemporaryDirectory() as directory:
            stage = Path(directory).resolve()
            metadata = stage / "RELEASE.json"
            metadata.write_text(json.dumps({"source_commit": recorded, "target": "linux-x86_64"}))
            manifest = stage / "SHA256SUMS"
            manifest.write_text(f"{rehearse.digest(metadata)}  RELEASE.json\n")
            metadata.chmod(0o600)
            manifest.chmod(0o600)
            pin = rehearse.digest(manifest)
            receipt = f'{{"ready":true,"release_sha256":"{pin}"}}\n'.encode()
            with patch.object(rehearse.Release, "run", return_value=receipt):
                rehearse.Release(stage, selected, "b" * 64, pin).check()

    def test_complete_ids(self):
        for revision in ["a" * 40, "c" * 64]:
            with self.subTest(length=len(revision)):
                self.check(revision, revision)

    def test_invalid_id_even_if_repeated_in_record(self):
        for revision in ["0" * 40, "0" * 64, "a" * 39, "a" * 41, "a" * 63, "a" * 65,
                         "A" * 64, "a" * 63 + "\n", "a" * 39 + "g"]:
            with self.subTest(revision=revision), self.assertRaises(rehearse.Stop):
                self.check(revision, revision)

    def test_exact_record_required(self):
        for selected, recorded in [("a" * 40, "a" * 64), ("a" * 64, "a" * 40), ("a" * 64, "b" * 64)]:
            with self.subTest(selected=selected, recorded=recorded), self.assertRaises(rehearse.Stop):
                self.check(selected, recorded)


if __name__ == "__main__":
    unittest.main()
