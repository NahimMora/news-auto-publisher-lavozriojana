"""Aviso de token de Meta vencido y script de renovación (sin red: Graph simulado)."""

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from utils import meta_token_watch as mtw  # noqa: E402
from utils.stage_result import StageStatus  # noqa: E402

NOW = 1_797_400_000.0


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def json(self):
        return self.payload


def graph(debug: dict, calls: list | None = None):
    def get(url, params=None, timeout=None):
        if calls is not None:
            calls.append((url, dict(params or {})))
        return FakeResponse({"data": debug})

    return get


class Sent:
    def __init__(self, status=StageStatus.SUCCESS):
        self.status = status
        self.error_type = None


class WatchTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.env = mock.patch.dict(os.environ, {
            "LVR_DATA_DIR": tmp.name,
            "FB_APP_ID": "app", "FB_APP_SECRET": "secret",
            "FB_PAGE_ACCESS_TOKEN": "tok-1", "IG_ACCESS_TOKEN": "tok-1",
            "META_TOKEN_WATCH_ENABLED": "true",
        })
        self.env.start()
        self.addCleanup(self.env.stop)
        self.mails = []

    def send(self, subject, html, text):
        self.mails.append((subject, text))
        return Sent()

    def test_expired_token_sends_one_urgent_mail_per_day(self):
        expired = {"is_valid": False, "type": "PAGE", "expires_at": int(NOW - 3600),
                   "error": {"message": "Error validating access token: Session has expired"}}
        calls = []
        summary = mtw.check(now=NOW, get=graph(expired, calls), send=self.send)
        self.assertTrue(summary["notified"])
        self.assertEqual(1, len(calls), "FB e IG comparten token: una sola consulta")
        self.assertIn("URGENTE", self.mails[0][0])
        self.assertIn("renew_meta_token.py", self.mails[0][1])
        self.assertNotIn("tok-1", self.mails[0][1], "el correo nunca lleva el token")
        # Seis horas después vuelve a revisar, pero no repite el correo el mismo día.
        mtw.check(now=NOW + 6 * 3600 + 1, get=graph(expired), send=self.send)
        self.assertEqual(1, len(self.mails))
        mtw.check(now=NOW + 25 * 3600, get=graph(expired), send=self.send)
        self.assertEqual(2, len(self.mails))

    def test_checks_only_every_interval(self):
        ok = {"is_valid": True, "type": "PAGE", "expires_at": 0}
        calls = []
        mtw.check(now=NOW, get=graph(ok, calls), send=self.send)
        self.assertEqual({"skipped": "interval"}, mtw.check(now=NOW + 60, get=graph(ok, calls), send=self.send))
        self.assertEqual(1, len(calls))
        self.assertEqual([], self.mails)

    def test_expiring_soon_warns(self):
        soon = {"is_valid": True, "type": "PAGE", "expires_at": int(NOW + 3 * 86400)}
        summary = mtw.check(now=NOW, get=graph(soon), send=self.send)
        self.assertEqual(["expiring:FB_PAGE_ACCESS_TOKEN", "expiring:IG_ACCESS_TOKEN"], summary["problems"])
        self.assertIn("vence pronto", self.mails[0][0])

    def test_never_expiring_token_is_fine(self):
        ok = {"is_valid": True, "type": "PAGE", "expires_at": 0}
        summary = mtw.check(now=NOW, get=graph(ok), send=self.send)
        self.assertEqual([], summary["problems"])
        self.assertEqual([], self.mails)

    def test_network_error_concludes_nothing(self):
        def broken(*_a, **_k):
            raise ConnectionError("sin red")

        summary = mtw.check(now=NOW, get=broken, send=self.send)
        self.assertEqual([], summary["problems"])
        self.assertEqual([], self.mails)

    def test_failed_mail_is_retried_next_check(self):
        expired = {"is_valid": False, "type": "PAGE", "expires_at": 1}
        mtw.check(now=NOW, get=graph(expired), send=lambda *a: Sent(StageStatus.FAILED))
        state = json.loads(Path(mtw.state_path()).read_text(encoding="utf-8"))
        self.assertEqual({}, state.get("notified") or {})
        mtw.check(now=NOW + 6 * 3600 + 1, get=graph(expired), send=self.send)
        self.assertEqual(1, len(self.mails))

    def test_disabled_flag(self):
        with mock.patch.dict(os.environ, {"META_TOKEN_WATCH_ENABLED": "false"}):
            self.assertEqual({"skipped": "disabled"}, mtw.check(now=NOW, get=graph({}), send=self.send))


class RenewTests(unittest.TestCase):
    def setUp(self):
        import renew_meta_token

        self.rmt = renew_meta_token
        env = mock.patch.dict(os.environ, {"FB_APP_ID": "app", "FB_APP_SECRET": "secret",
                                           "FB_PAGE_ID": "123", "IG_ACCOUNT_ID": "999"})
        env.start()
        self.addCleanup(env.stop)

    def fake_graph(self, *, user_type="USER", page_listed=True):
        def get(url, params=None, timeout=None):
            params = params or {}
            if url.endswith("/debug_token"):
                token = params["input_token"]
                if token == "short":
                    return FakeResponse({"data": {"is_valid": True, "type": user_type, "expires_at": int(NOW + 3600)}})
                return FakeResponse({"data": {"is_valid": True, "type": "PAGE", "expires_at": 0,
                                              "scopes": ["pages_manage_posts", "instagram_content_publish"]}})
            if url.endswith("/oauth/access_token"):
                self.assertEqual("fb_exchange_token", params["grant_type"])
                return FakeResponse({"access_token": "long-user"})
            if url.endswith("/me/accounts"):
                pages = [{"id": "123", "name": "LVR", "access_token": "page-forever"}] if page_listed else []
                return FakeResponse({"data": pages})
            if url.endswith("/999"):
                return FakeResponse({"id": "999", "username": "lavozriojana.ok"})
            raise AssertionError(url)

        return get

    def test_renew_returns_a_never_expiring_page_token(self):
        token, info = self.rmt.renew("short", get=self.fake_graph())
        self.assertEqual("page-forever", token)
        self.assertEqual((0, "lavozriojana.ok"), (info["expires_at"], info["ig_username"]))

    def test_rejects_a_page_token_pasted_by_mistake(self):
        with self.assertRaises(self.rmt.RenewError):
            self.rmt.renew("short", get=self.fake_graph(user_type="PAGE"))

    def test_rejects_user_without_the_page(self):
        with self.assertRaises(self.rmt.RenewError):
            self.rmt.renew("short", get=self.fake_graph(page_listed=False))

    def test_write_env_backs_up_and_replaces_both_variables(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = Path(tmp) / ".env"
            env.write_text("A=1\nFB_PAGE_ACCESS_TOKEN=viejo\nB=2\n", encoding="utf-8")
            backup = self.rmt.write_env("nuevo", path=str(env))
            lines = env.read_text(encoding="utf-8").splitlines()
            self.assertEqual(["A=1", "FB_PAGE_ACCESS_TOKEN=nuevo", "B=2", "IG_ACCESS_TOKEN=nuevo"], lines)
            self.assertIn("FB_PAGE_ACCESS_TOKEN=viejo", Path(backup).read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
