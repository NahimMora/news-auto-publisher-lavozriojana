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

    def test_retry_paparazzi(self):
        import os
        import tempfile
        from unittest.mock import patch
        from utils import cost_controls as cc
        with tempfile.TemporaryDirectory() as folder, patch.object(cc, "state_path", return_value=str(Path(folder)/"state.json")), \
                patch.dict(os.environ, {"PAPARAZZI_RESERVE_ENABLED":"true","PAPARAZZI_DAILY_MAX":"1",
                                        "PAPARAZZI_PACING_HOURS":""}), patch.object(cc,"paparazzi_score",return_value=10):
            self.assertTrue(cc.paparazzi_gate({"url":"https://example.org/a"})[0])
            self.assertTrue(cc.paparazzi_gate({"url":"https://example.org/a"})[0])
            self.assertFalse(cc.paparazzi_gate({"url":"https://example.org/b"})[0])

    def test_cms_reserva_y_caida(self):
        import tempfile
        import os
        from unittest.mock import patch
        from concurrent.futures import ThreadPoolExecutor
        from pipeline.node_webapp import publisher as p
        from utils import queue_events as qe
        from utils.stage_result import StageStatus
        payload = {"status":"published", "sourceUrl":"https://example.org/1"}
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, {
                "LVR_QUEUE_EVENTS_PATH": str(Path(folder)/"events.json"), "QUEUE_EVENT_RETENTION_COUNT":"100",
                "WEB_PUBLICATION_GUARD_ENABLED":"true"}), patch.object(p, "_send_post") as post:
            post.return_value = p.OperationResult(StageStatus.SUCCESS, external_id="123")
            with ThreadPoolExecutor(max_workers=2) as pool:
                outcomes = list(pool.map(p.post_payload_detailed,[payload, payload]))
            self.assertEqual(sum(x.ok for x in outcomes), 1)
            self.assertEqual(post.call_count,1)
            qe.record_queue_events([dict(stage="qa",status="failed",reason="fixture") for _ in range(110)])
            self.assertEqual(p.post_payload_detailed(payload).error_type,"cms_reconciliation_required")
            qe.finish_web(next(x for x in outcomes if x.ok).details["reservation"],post_id="123")
            self.assertFalse(p.post_payload_detailed(payload).ok)
            payload["sourceUrl"] = "https://example.org/2"
            post.return_value = p.OperationResult(StageStatus.DEGRADED, error_type="rate_limit")
            p.post_payload_detailed(payload)
            post.side_effect = TimeoutError
            with self.assertRaises(TimeoutError):
                p.post_payload_detailed(payload)
            self.assertFalse(p.post_payload_detailed(payload).ok)
            self.assertEqual(post.call_count,3)

    def test_rectificacion_y_atribucion(self):
        from utils.editorial_card import excerpt, review, supported_tag
        text = "Anuncio. " + "x " * 1000 + "Rectificación final, queda suspendido."
        self.assertIn("suspendido", excerpt([text]))
        self.assertLessEqual(len(excerpt([text])),1500)
        self.assertIn("missing_correction", review(text,"Sigue vigente"))
        self.assertIn("unsupported_number",review("Dos barrios","Hay 50 barrios"))
        self.assertIn("judicial_escalation", review("Demora sin imputación","Fue condenado"))
        self.assertIn("uncertainty_lost", review("Sin sede confirmada","Será en la plaza"))
        self.assertFalse(supported_tag("#Chepes","Fue en Chilecito",["#Chepes"]))
        self.assertEqual(supported_tag("#VillaUnion","En Villa Unión",["#VillaUnion"]),"#VillaUnion")

    def test_titulo_guarda_optativa(self):
        import os
        from unittest.mock import patch
        from openIA.rewrite_news import _title_context
        paragraphs = ["Uno", "Dos", "Tres", "Queda suspendido"]
        with patch.dict(os.environ, {"EDITORIAL_TITLE_GUARD":"false"}):
            self.assertNotIn("suspendido", _title_context(paragraphs))
        with patch.dict(os.environ, {"EDITORIAL_TITLE_GUARD":"true"}):
            self.assertIn("suspendido", _title_context(paragraphs))
