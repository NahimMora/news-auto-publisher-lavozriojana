import json
import unittest
from pathlib import Path
from utils.editorial_card import derive
from sources.strategies.rss import parse_rss


class MediumTests(unittest.TestCase):
    def test_feed_prefix(self):
        feed = '  \n <?xml version="1.0"?><rss><channel><item><title>Prueba local</title><link>https://example.org/1</link></item></channel></rss>'
        self.assertEqual(len(parse_rss(feed, source_id="crilar")), 1)
        self.assertFalse(parse_rss("<rss>", source_id="crilar"))

    def test_golden_provenance(self):
        path = Path(__file__).resolve().parents[1] / "docs/refactor/evidence/golden.json"
        for case in json.loads(path.read_text(encoding="utf-8-sig")):
            text = case["input"].replace("{relleno_2000}", "x" * 2000)
            item = dict(url=case["id"], parrafos=[text])
            card = derive(item, dict(seccion=case["legacyExample"]))
            self.assertFalse(card["places"])
            self.assertEqual(card["articleId"], derive(item, {})["articleId"])
            self.assertEqual(len(card["evidence"]), 1)
