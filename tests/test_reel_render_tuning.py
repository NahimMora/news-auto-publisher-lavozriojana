import os
import subprocess
import unittest
from unittest import mock

from utils import video_renderer as vr


class ReelRenderTuningTests(unittest.TestCase):
    """Recursos del render de reels (2026-12-11): concurrencia 2, cache de 1 GB y prioridad baja por defecto."""

    def test_defaults(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            for name in ("REMOTION_REEL_CONCURRENCY", "REMOTION_REEL_OFFTHREAD_CACHE_MB", "REMOTION_REEL_PRIORITY"):
                os.environ.pop(name, None)
            args, flags = vr._reel_render_tuning()
        self.assertEqual(args, ["--concurrency=2", f"--offthreadvideo-cache-size-in-bytes={1024 ** 3}"])
        self.assertEqual(flags, getattr(subprocess, "IDLE_PRIORITY_CLASS", 0))

    def test_below_normal_is_the_rollback(self):
        with mock.patch.dict(os.environ, {"REMOTION_REEL_PRIORITY": "below_normal"}):
            self.assertEqual(vr._reel_render_tuning()[1], getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0))

    def test_zero_and_normal_restore_the_previous_command(self):
        env = {"REMOTION_REEL_CONCURRENCY": "0", "REMOTION_REEL_OFFTHREAD_CACHE_MB": "0", "REMOTION_REEL_PRIORITY": "normal"}
        with mock.patch.dict(os.environ, env):
            self.assertEqual(vr._reel_render_tuning(), ([], 0))

    def test_the_render_command_carries_the_tuning(self):
        seen = {}

        def fake_run(cmd, **kwargs):
            seen["cmd"], seen["flags"] = cmd, kwargs.get("creationflags")
            return subprocess.CompletedProcess(cmd, 1, "", "falla simulada")

        env = {"REMOTION_REEL_CONCURRENCY": "3", "REMOTION_REEL_OFFTHREAD_CACHE_MB": "512", "REMOTION_REEL_PRIORITY": "normal"}
        with mock.patch.dict(os.environ, env), mock.patch.object(vr.subprocess, "run", fake_run), \
                mock.patch.object(vr.os.path, "isdir", return_value=True):
            self.assertIsNone(vr._render_remotion_main({"titulo": "Prueba"}, "t1", 3, None, "none", 0))
        self.assertIn("--concurrency=3", seen["cmd"])
        self.assertIn(f"--offthreadvideo-cache-size-in-bytes={512 * 1024 * 1024}", seen["cmd"])
        self.assertEqual(seen["flags"], 0)


if __name__ == "__main__":
    unittest.main()
