import json
import tempfile
import unittest
from utils.editorial_memory import save, snapshot


class MemoryTests(unittest.TestCase):
    def test_privacy_and_replay(self):
        facts = {"period": {"days": 7, "from": "2026-11-30 00:00", "to": "2026-12-07 00:00"},
                 "publications": {"web": 20, "facebook": 9, "instagram": {"token": "private"}},
                 "logs": "private"}
        with tempfile.TemporaryDirectory() as folder:
            path = save(facts, folder)
            self.assertEqual(path, save(facts, folder))
            self.assertNotIn("private", path.read_text())
            self.assertIsNone(json.loads(path.read_text())["metrics"]["facebook"])
            facts["publications"]["web"] += 1
            with self.assertRaises(FileExistsError):
                save(facts, folder)
            facts["period"]["days"] = 90
            with self.assertRaises(ValueError):
                snapshot(facts)
