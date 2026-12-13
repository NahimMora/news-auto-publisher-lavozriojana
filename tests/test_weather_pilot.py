import json
import unittest
from datetime import date, datetime, timezone
from pathlib import Path
from utils.weather_pilot import draft


def example():
    start = date(2026, 12, 1)
    args = dict(station="DEMO", start=start, days=2, dataset="demo@1",
                source_url="https://example.org/serie", image={"url":"https://example.org/demo.png",
                "width":1200,"height":630,"alt":"Una máxima disponible en dos días simulados"},
                author_slug="qa", accessed_at=datetime(2026,12,10,tzinfo=timezone.utc))
    return [("DEMO", start, 22), ("DEMO", start, 22)], args


class PilotTest(unittest.TestCase):
    def test_paridad(self):
        rows, args = example()
        body, digest = draft(rows, **args)
        self.assertNotIn(digest, str(body))
        self.assertEqual(body["status"], "draft")
        self.assertNotIn("publishedAt", body)
        self.assertEqual(body["metadata"]["editorialV1"]["numerator"], 1)
        path = Path(__file__).resolve().parents[1] / "docs/refactor/evidence/pilot.synthetic.json"
        self.assertEqual(json.loads(path.read_text(encoding="utf8")), body)
        with self.assertRaises(ValueError):
            draft(rows + [("DEMO", args["start"], 33)], **args)
