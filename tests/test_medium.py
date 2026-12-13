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

    def test_sdk_failed_attempt(self):
        from unittest.mock import patch
        from utils.ai_client import measured_sdk
        with patch("utils.ai_client._record_instrumentation") as event:
            with self.assertRaises(TimeoutError), measured_sdk("tts", "mock", attempt=2, text="privado"):
                raise TimeoutError
            event.assert_called_once()
            self.assertFalse(event.call_args.kwargs["success"])
            self.assertEqual(event.call_args.kwargs["attempt"], 2)
            self.assertNotIn("privado", str(event.call_args))

    def test_scrape_race_after_consumer(self):
        import tempfile
        from scraping.runner import _store_candidate
        from utils.file_manager import update_json, load_json
        with tempfile.TemporaryDirectory() as folder:
            queue, history = [str(Path(folder) / name) for name in ("q.json", "h.json")]
            record = {"url": "https://example.org/a"}
            _store_candidate(queue, history, record)
            update_json(queue, lambda rows: [], [], expected_type=list)
            _store_candidate(queue, history, record)
            self.assertEqual(load_json(queue, []), [])
            self.assertEqual(load_json(history, []), [record])

    def test_caption_concurrente(self):
        import subprocess
        import sys
        import tempfile
        snippet = """
import os,sys,time
from pathlib import Path
base = Path(sys.argv[1])
for key in ("DATA", "LOGS", "FOTOS", "OUTPUT"):
    os.environ["LVR_" + key + "_DIR"] = str(base / key)
from utils import cost_controls as cc
cc.caption_cache_path = lambda: str(base / "test.json")
def generate(_):
    with (base / "count").open("a") as out:
        out.write("1")
    time.sleep(0.3)
    return {"texto_instagram": "válido"}
item = cc.ensure_caption({"caption_deferred": True, "titulo": "Caso"}, generator=generate)
assert item["texto_instagram"] == "válido"
"""
        with tempfile.TemporaryDirectory() as folder:
            procs = [subprocess.Popen([sys.executable, "-c", snippet, folder],
                                      cwd=Path(__file__).resolve().parents[1]) for _ in range(2)]
            self.assertEqual([proc.wait(timeout=40) for proc in procs], [0, 0])
            self.assertEqual((Path(folder) / "count").read_text(), "1")
