"""Reproduce el comportamiento actual sin red. Invocar desde la raíz aislada."""
import json
import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path.cwd()))
from pipeline.node_webapp import publisher as p
from openIA.caption_generator import invented_riojan_reference

data = json.loads(Path(__file__).with_name("contract.json").read_text(encoding="utf-8-sig"))
assert not p.validate_post_payload(data)
assert p.validate_post_payload(dict(data, status="published"))
print("advertencias por 11 fuentes", p.validate_post_payload(dict(data, sources=data["sources"]*11)))
print("localidad sin respaldo detectada", bool(invented_riojan_reference("En Chilecito", "En Chepes")))
with patch.object(p, "_webapp_config", return_value=("https://example.org","simulado",1,3,0)), \
        patch.object(p.requests, "post", side_effect=p.requests.ReadTimeout()) as post:
    result = p.post_payload_detailed(data)
    print("POST ante pérdida de respuesta", post.call_count, result.error_type)
