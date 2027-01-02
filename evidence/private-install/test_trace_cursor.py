"""No service or key is needed for the trace reader's closed-copy checks."""

import json
import os
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import traces

SNAPSHOT = "e" * 64
LAST = dict(tenant_id="acme", agent_execution_id="exercise", step_index=19)


class TraceCursor(unittest.TestCase):
    def setUp(self):
        self.addCleanup(os.umask, os.umask(0o077))
        lab = TemporaryDirectory()
        self.addCleanup(lab.cleanup)
        self.path = Path(lab.name).resolve() / "trace-resume.json"
        self.live = self.path.parent / "live" / "openmsp.db"
        self.live.parent.mkdir()
        self.live.write_bytes(b"synthetic closed copy")
        self.image = traces.lab.closed(self.live)

    def copy(self, last=LAST):
        return traces.copy_with_cursor(self.live, self.image, self.path, SNAPSHOT, last)

    def test_position_survives_a_stop_at_the_first_copy(self):
        with patch.object(traces.lab, "copy", side_effect=KeyboardInterrupt), self.assertRaises(KeyboardInterrupt):
            self.copy()
        traces.lab.private(self.path)
        self.assertEqual(json.loads(self.path.read_bytes()), dict(tenant_id="acme", agent_execution_id="exercise",
                         snapshot_id=SNAPSHOT, since_step_index=19))
        with self.assertRaises(FileExistsError):
            self.copy()
        self.assertEqual(traces.lab.closed(self.live), self.image)

    def test_directory_sync_failure_stops_before_copy(self):
        with patch.object(os, "fsync", side_effect=[None, OSError]), self.assertRaises(OSError):
            self.copy()
        self.assertFalse((self.path.parent / "backup").exists())

    def test_resume_must_match_the_original_record(self):
        copy, saved = self.copy()
        self.assertEqual(traces.lab.closed(copy), self.image)
        self.assertEqual(traces.checked_cursor(self.path, saved), dict(agent_execution_id="exercise", since_step_index=19))
        for field, wrong in [("tenant_id", "west"), ("agent_execution_id", "other"),
                             ("snapshot_id", "c" * 64), ("since_step_index", 32)]:
            changed = json.loads(saved)
            changed[field] = wrong
            self.path.write_text(json.dumps(changed, sort_keys=True) + "\n")
            with self.subTest(field=field), self.assertRaises(traces.lab.Stop):
                traces.checked_cursor(self.path, saved)

    def test_only_the_processed_position_can_be_checkpointed(self):
        for wrong in [dict(tenant_id="west"), dict(agent_execution_id=""), dict(step_index=19.0),
                      dict(step_index=32), dict(step_index=35)]:
            with self.subTest(wrong=wrong), self.assertRaises(traces.lab.Stop):
                self.copy(dict(LAST, **wrong))
        self.assertFalse(self.path.exists())


if __name__ == "__main__":
    unittest.main()
