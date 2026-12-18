"""Motor nuevo de los Reels de formato (utils/motion_reels.py) y placa nueva de IG."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from PIL import Image  # noqa: E402

from utils import format_reels as fr  # noqa: E402
from utils import motion_reels as mr  # noqa: E402
from utils import nightly_newscast as nn  # noqa: E402


class Tok:
    def __init__(self, text, s, e):
        self.text, self.start_ms, self.end_ms = text, s, e


def _plan(kind="um"):
    beats = [fr.Beat(layout="hook", cap="title", cap_y=900, text="¡Choque en Chilecito!"), fr.Beat(layout="outro", cap="none", cap_y=900, text="Seguí a La Voz Riojana.")]
    return fr.Plan(kind=kind, beats=beats, place="Chilecito")


def _cand():
    return nn.Candidate(id="n1", title="Choque en Chilecito", section="policiales", source="nuevarioja_policiales",
                        web_url="https://lavozriojana.com/noticias/choque", published_at=0.0, body="Un choque en Chilecito.",
                        photo_url="", video_url="", localities=["Chilecito"])


class EngineTest(unittest.TestCase):
    def test_default_es_la_plantilla_de_siempre(self):
        with mock.patch.dict(os.environ, {"FORMAT_REELS_ENGINE": ""}):
            self.assertEqual(mr.engine_for("um"), "format")

    def test_motion_sólo_para_um_y_du(self):
        with mock.patch.dict(os.environ, {"FORMAT_REELS_ENGINE": "motion"}):
            self.assertEqual(mr.engine_for("um"), "motion")
            self.assertEqual(mr.engine_for("du"), "motion")
            self.assertEqual(mr.engine_for("ef"), "format")


class InputTest(unittest.TestCase):
    def test_insumo_desde_piezas_de_producción(self):
        with tempfile.TemporaryDirectory() as work:
            Image.new("RGB", (1200, 800)).save(os.path.join(work, "foto.jpg"))
            gal = []
            for i in (1, 2):
                p = os.path.join(work, f"galeria_{i}.jpg")
                Image.new("RGB", (900, 600)).save(p)
                gal.append(p)
            media = {"type": "photo", "file": os.path.join(work, "foto.jpg"), "width": 1200, "height": 800, "gallery": gal}
            data = mr.build_input(_plan(), _cand(), media, work, rel="tmp/freel_um_1", tokens=[Tok("Choque", 0, 400)],
                                  beats=[{"from": 0}], total=300, place={"label": "Chilecito", "x": 0.4, "y": 0.3})
        self.assertEqual(data["rel"], "tmp/freel_um_1")
        self.assertEqual([p["file"] for p in data["media"]["photos"]], ["foto.jpg", "galeria_1.jpg", "galeria_2.jpg"])
        self.assertEqual(data["tokens"], [{"t": "Choque", "s": 0, "e": 400}])
        self.assertEqual(data["place"]["label"], "Chilecito")
        self.assertEqual(data["voice"], {"file": "voz.wav"})

    def test_video_lleva_también_la_foto_de_la_nota(self):
        with tempfile.TemporaryDirectory() as work:
            Image.new("RGB", (1200, 800)).save(os.path.join(work, "foto.jpg"))
            clip = os.path.join(work, "clip.mp4")
            Path(clip).write_bytes(b"x")
            media = {"type": "video", "file": clip, "width": 1920, "height": 1080}
            data = mr.build_input(_plan(), _cand(), media, work, rel="r", tokens=[], beats=[], total=60, place=None)
        self.assertEqual(data["media"]["video"]["file"], "clip.mp4")
        self.assertEqual(data["media"]["photos"][0]["file"], "foto.jpg")

    def test_sin_foto_falla_y_cae_a_la_plantilla(self):
        with tempfile.TemporaryDirectory() as work:
            with self.assertRaises(RuntimeError):
                mr.build_input(_plan(), _cand(), {"type": "photo", "file": os.path.join(work, "no.jpg"), "width": 1, "height": 1}, work,
                               rel="r", tokens=[], beats=[], total=60, place=None)


class IgCardTest(unittest.TestCase):
    def test_placa_nueva_desde_props_v2_sin_parrafos(self):
        from layout.image_generator import _ig_card_engine, _ig_lab_props

        with mock.patch.dict(os.environ, {"IG_CARD_ENGINE": ""}):
            self.assertEqual(_ig_card_engine(), "v2")
        article = {"titulo": "Sanagasta tiene el 80% de sus plazas reservadas", "seccion": "Cultura",
                   "texto_instagram": "El Festival Chayero ya tiene el 80% de las plazas.", "canonical_url": "https://x/1"}
        props = {"titulo": article["titulo"], "seccion": "Cultura", "assetFile": "", "assetFocusY": 50, "highlightTerms": [],
                 "locality": "Sanagasta", "deck": ""}
        lab = _ig_lab_props(article, props)
        self.assertEqual(lab["kind"], "dato")
        self.assertEqual(lab["figure"]["value"], "80%")
        self.assertEqual(lab["titulo"], article["titulo"])


class IgEngineRoutingTest(unittest.TestCase):
    def _render(self, article, engine):
        from layout import image_generator as ig

        calls = []

        def fake_still(comp, props, **kw):
            calls.append(comp)
            from io import BytesIO

            buf = BytesIO()
            Image.new("RGB", (10, 10)).save(buf, format="PNG")
            return buf.getvalue(), {}

        with mock.patch.dict(os.environ, {"IG_CARD_ENGINE": engine, "VISUAL_STYLE_VERSION": "v2", "AUTOMATIC_MANUAL_VISUAL_STYLE": "true"}), \
                mock.patch("utils.remotion_renderer.render_still", fake_still), \
                mock.patch.object(ig, "_materialize_image_for_remotion", lambda a, preloaded_img=None: (None, None, lambda: None)):
            ig._generate_instagram_remotion(article, render_meta={})
        return calls

    def test_automatica_usa_la_placa_nueva(self):
        self.assertEqual(self._render({"titulo": "Choque en Chilecito", "seccion": "Policiales"}, "lab"), ["IgCardLab"])

    def test_publicacion_manual_no_cambia(self):
        calls = self._render({"titulo": "Choque", "seccion": "Policiales", "source": "manual_custom_post"}, "lab")
        self.assertNotIn("IgCardLab", calls)

    def test_flag_apagado(self):
        self.assertNotIn("IgCardLab", self._render({"titulo": "Choque en Chilecito", "seccion": "Policiales"}, "v2"))


if __name__ == "__main__":
    unittest.main()
