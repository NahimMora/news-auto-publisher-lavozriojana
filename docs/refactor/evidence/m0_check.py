"""Reproducciones de M0. Solo con directorios temporales y fuera del host operativo."""
import logging
import os
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace as Obj
from unittest.mock import patch

sys.path.insert(0, str(Path.cwd()))
with tempfile.TemporaryDirectory() as work:
    for key in ("DATA", "LOGS", "FOTOS", "OUTPUT"):
        os.environ["LVR_" + key + "_DIR"] = str(Path(work) / key)
    from utils import cost_controls as cc, format_reels as fr, r2_storage, deployment
    from meta import fb_client, ig_client, run_format_reels as runner

    def nota(titulo):
        return dict(canonical_url="https://example.org/demo", titulo=titulo, caption_deferred=True)

    with patch.object(cc, "caption_cache_path", return_value=str(Path(work) / "caps.json")):
        with patch.object(cc.time, "time", return_value=1):
            cc.ensure_caption(nota("Original"), generator=lambda x: {"texto_instagram": "Anterior"})
        revised = cc.ensure_caption(nota("Corrección"), generator=lambda x: {"texto_instagram": "Corregido"})
        assert revised["texto_instagram"] == "Corregido"
        print("A09 texto tras corrección y vencimiento simulado", revised["texto_instagram"])

    flags = dict(PIPELINE_DEPLOYMENT_MODE="web_instagram", WEB_PUBLISH_TARGET="node_webapp",
                 IG_PUBLISH_ENABLED="true", FB_PUBLISH_ENABLED="false",
                 FORMAT_REELS_FACEBOOK="true", FORMAT_REELS_UM_ENABLED="true",
                 FORMAT_REELS_DU_ENABLED="false", FORMAT_REELS_EF_ENABLED="false")
    with patch.dict(os.environ, flags), patch.object(fr, "mark"), \
            patch.object(r2_storage, "upload_temp", return_value=("https://example.org/clip", None)), \
            patch.object(ig_client, "post_reel_video_to_instagram", return_value=Obj(ok=True, external_id="demo")), \
            patch.object(fb_client, "post_reel_video_to_facebook", return_value=Obj(ok=False, error_type="simulado")) as fb:
        plan = deployment.deployment_plan()
        assert not plan.errors and not plan.channel_enabled("facebook")
        outcome = fr.publish("um", "https://example.org/demo", Obj(video="fixture", cover=""),
                             "Simulación", title="Caso sintético", section="sociedad", locality="")
        assert not fb.called
        print("A16 intentos FB simulados con canal apagado", fb.call_count)
        flags.update(PIPELINE_DEPLOYMENT_MODE="all", FB_PUBLISH_ENABLED="true")
        with patch.dict(os.environ, flags), patch.object(fr, "load_state", return_value={}), \
                patch.object(fr, "_web_records", return_value=[]), patch.object(runner, "_in_window", return_value=True), \
                patch.object(runner.shutil, "which", return_value="simulado"), \
                patch.object(runner, "run_um", return_value=("success", {"um": outcome})):
            outcome = {"ig":"success","fb":"simulado"}
            runner.run_um.return_value = ("success", {"um": outcome})
            assert runner.main().status.value == "degraded"
    logging.shutdown()
