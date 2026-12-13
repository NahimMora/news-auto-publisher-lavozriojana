"""Contrato real por transporte local en memoria, solo MySQL QA."""
import os
import sys
import json
import uuid
import subprocess
from pathlib import Path
from unittest.mock import patch, Mock
from dotenv import load_dotenv

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[3]))
load_dotenv(dotenv_path=os.devnull)
from pipeline.node_webapp import publisher

if __name__ == "__main__":
    assert os.getenv("LVR_MYSQL_QA") == "isolated"
    asset = json.loads((here/"contract-v2.json").read_text(encoding="utf8"))["valid"]
    uid = str(uuid.uuid4())
    payload = dict(asset["article"], sourceUrl="https://example.org/"+uid, metadata={"externalId":uid})
    sent = []

    def local(url, *, json, **kw):
        from json import dumps, loads
        output = subprocess.check_output(["node", "tests/import-v2.mjs", "request"],
            input=dumps(json).encode(), cwd=sys.argv[1], timeout=30)
        status, result = loads(output.splitlines()[-1])
        sent.append(status)
        if status == 201:
            raise TimeoutError()
        return Mock(status_code=status, json=lambda:result)

    with patch.dict(os.environ, IMPORT_V2_ENABLED="true", EDITORIAL_IMPORT_KEY=uuid.uuid4().hex,
                    EDITORIAL_CONFIRM_KEY=uuid.uuid4().hex), patch.object(publisher,"_webapp_config",
                    return_value=("https://example.org",)), patch.object(publisher.requests,"post",local):
        a = publisher.post_payload_detailed(payload)
        b = publisher.post_payload_detailed(payload)
        assert a.external_id and a.external_id == b.external_id and sent == [201,200,200], sent
        print("Una creación, pérdida simulada y dos lecturas confirmadas")

    from utils.weekly_export import read_week
    from datetime import date

    def weekly(url, *, params, **kw):
        output = subprocess.check_output(["node","tests/import-v2.mjs","c3"],input=json.dumps({"params":params}).encode(),
            cwd=sys.argv[1],timeout=30)
        status,record=json.loads(output.splitlines()[-1])
        return Mock(status_code=status,content=output,json=lambda:record)
    with patch.dict(os.environ, WEB_STATS_V1="true",WEB_STATS_READ_KEY=uuid.uuid4().hex):
        row=read_week(date(2026,12,7),"https://example.org",os.environ["WEB_STATS_READ_KEY"],request=weekly)
        assert row["views"]>=10
        print("C3.2 validado con semana de prueba de MySQL")
