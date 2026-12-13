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

    def test_comparacion_fechas_exactas(self):
        from datetime import datetime, timedelta
        from utils.editorial_memory import report
        end = datetime(2026, 12, 7)
        daily = {day: {"followers": {"instagram": count}} for day, count in
                 [("2026-12-07", 130), ("2026-11-30", 143), ("2026-11-23", 100)]}
        facts = [{"daily": daily, "period": {"days": n, "to": "2026-12-07 00:00",
                  "from": (end - timedelta(days=n)).strftime("%Y-%m-%d %H:%M")}} for n in (7, 30, 90)]
        with tempfile.TemporaryDirectory() as folder:
            paths = report(facts, folder)
            self.assertEqual(report(facts, folder), paths)
            self.assertIn("ig_net | -13 | ND | ND", paths[0].with_suffix(".md").read_text(encoding="utf8"))
            self.assertEqual(snapshot(facts[0])["metrics"]["ig_previous"], 43)
