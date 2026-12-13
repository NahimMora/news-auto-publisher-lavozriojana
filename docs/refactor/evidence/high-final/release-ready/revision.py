"""Reconstruir el segundo intento a partir de la respuesta del primero, siempre sin red."""
import json
import os
import sys
from pathlib import Path
from unittest.mock import patch
from prepare import FLAGS, example, here, rw, cg, ed

rows = json.loads((here/"gemini.json").read_text("utf8"))
answers = {r["id"]:r["answer"] for r in rows}
requests = {}
reviews = {}
with patch.dict(os.environ, **FLAGS, EDITORIAL_ENRICHER_MAX_REVISIONS="1",
                GEMINI_RETRY_COUNT="1", ENABLE_EDITORIAL_NEWS_ENRICHER="true"):
    for key, answer in answers.items():
        version, task, number = key.split("-")
        if version not in ("D", "F") or task == "title":
            continue
        item, article = example(int(number))
        tag = f"G-{task}-{number}"
        second = answers.get(tag, "{}")
        with patch("utils.ai_client.chat_completion",side_effect=[answer, second]) as client:
            if task == "web":
                result = ed._prepare_uncached(rw.build_web_item(item,article))
                ok = not result.fallback_used and not result.warnings
            else:
                result = cg.generate_caption(rw.build_meta_item(article))
                ok = not result.get("caption_fallback_used")
            if client.call_count == 2:
                args = client.call_args_list[1].kwargs
                requests[tag[2:]] = {k:args[k] for k in ("messages","temperature","max_tokens")}
            reviews[key] = dict(calls=client.call_count,accepted=ok)
if len(sys.argv)>1:
    Path(sys.argv[1]).write_text(json.dumps(requests,ensure_ascii=False),encoding="utf8")
else:
    assert len(requests) == sum(k.startswith("G-") for k in answers)
    (here/"review.json").write_text(json.dumps(reviews,indent=2)+"\n",encoding="utf8")
