"""Corpus de control. Ninguna prueba requiere proveedores."""
import json
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
from utils.editorial_card import review
from utils.ai_usage import budget
from utils.edition import permitted
from utils.safe_http import safe_get, UnsafeURLError


class EditorialTests(TestCase):
    def test_golden(self):
        rows = json.loads(Path("docs/refactor/evidence/high-final/golden30.json").read_text("utf8"))
        self.assertEqual(len(rows),30)
        for case in rows:
            with self.subTest(category=case["category"]):
                self.assertEqual(bool(review(case["source"],case["output"])), case["hold"])

    def test_unknown(self):
        self.assertFalse(permitted(None,"ig"))
        with patch("utils.ai_usage.summary",return_value={"by_stage":[] }):
            self.assertIsNone(budget()["combined"])

    def test_auth_redirect(self):
        from unittest.mock import Mock
        req = Mock(return_value=Mock(status_code=302,headers={"Location":"/next"}))
        with self.assertRaises(UnsafeURLError):
            safe_get("https://8.8.8.8/",requester=req,headers={"Authorization":"mock"})
        req.assert_called_once()
