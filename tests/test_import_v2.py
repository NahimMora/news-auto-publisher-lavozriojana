"""Pruebas sintéticas de confirmación independiente del estado del POST."""
import json
import os
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
from tempfile import TemporaryDirectory

from pipeline.node_webapp import publisher
from pipeline.node_webapp.import_v2 import envelope, piece_id

FIXTURE = json.loads(Path("docs/refactor/evidence/high-final/contract-v2.json").read_text("utf8"))["valid"]


class ImportTests(unittest.TestCase):
    def test_identity(self):
        self.assertEqual(envelope(dict(FIXTURE["article"], metadata={"externalId":"example:01"})), FIXTURE)
        self.assertNotEqual(piece_id("x",1,"ig","auto","news"), piece_id("x",1,"fb","auto","news"))

    def test_lost(self):
        proof = {k:FIXTURE[k] for k in ("version","externalId","revision","digest")}
        proof.update(id=1, slug="demo", url="https://example.org/noticias/demo", status="PUBLISHED",
                     decision="approved", publishedAt="2020-01-01T00:00:00Z")
        with TemporaryDirectory() as d, patch.dict(os.environ, IMPORT_V2_ENABLED="true",
                EDITORIAL_IMPORT_KEY="a"*32, EDITORIAL_CONFIRM_KEY="b"*32), patch.object(
                publisher, "_webapp_config", return_value=("https://example.org",)), patch(
                "utils.queue_events.events_path",return_value=Path(d)/"journal.json"), patch.object(
                publisher.requests, "post") as post:
            response = Mock(status_code=200)
            post.side_effect = [TimeoutError()] + [response]*8
            payload = dict(FIXTURE["article"], metadata={"externalId":"example:01"})
            for bad in [dict(status="DRAFT"),dict(url="https://bad.example"),dict(digest="a"*64),
                        dict(publishedAt="2200-01-01T00:00:00Z"),dict(id=None),{},dict(id=2),dict(revision=True)]:
                response.json.return_value = {"ok":True,"data":dict(proof,**bad)}
                got = publisher.post_payload_detailed(payload)
                self.assertEqual(bool(got.external_id), not bad)
            self.assertEqual(sum("article" in c.kwargs["json"] for c in post.call_args_list),1)
            self.assertTrue(all(c.kwargs["allow_redirects"] is False for c in post.call_args_list))
