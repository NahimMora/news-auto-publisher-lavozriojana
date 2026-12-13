"""Armar sobres en memoria solo con resultados aceptados. Sin red ni escritura en colas."""
import json
import os
from types import SimpleNamespace
from unittest.mock import patch
from prepare import FLAGS, example, here, rw, ed
from pipeline.node_webapp import publisher, import_v2

rows = json.loads((here/"gemini.json").read_text("utf8"))
answers = {r["id"]:r["answer"] for r in rows}
out = {}
with patch.dict(os.environ, **FLAGS, EDITORIAL_ENRICHER_MAX_REVISIONS="1",
                GEMINI_RETRY_COUNT="1", ENABLE_EDITORIAL_NEWS_ENRICHER="true"), patch(
                "requests.sessions.Session.request", side_effect=AssertionError("Red bloqueada")):
    for key, answer in answers.items():
        version, task, index = key.split("-")
        if version not in "DF" or task != "web":
            continue
        item, article = example(int(index))
        web = rw.build_web_item(item,article)
        with patch("utils.ai_client.chat_completion",side_effect=[answer,answers.get("G-web-"+index)]):
            post = ed._prepare_uncached(web)
        assert not post.fallback_used and not post.warnings
        media = SimpleNamespace(main_image=dict(url="https://example.org/test.jpg",alt="Simulación",
                                width=1080,height=1350),video_url="",og_image_url="")
        out[index] = import_v2.envelope(publisher.build_post_payload(web,post,media))
assert len(out)==11
(here/"contracts.json").write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
