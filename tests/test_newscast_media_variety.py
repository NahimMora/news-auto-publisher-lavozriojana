"""Noticiero: el mismo hecho no se cuenta dos veces, cada historia usa todo su
material antes de repetir una foto, y los textos ajenos no quedan cortados
(auditoría 16/12/2026 sobre la edición real del 15/12). Sin red, sin IA."""
from __future__ import annotations

import os
import tempfile
import unittest
from unittest import mock

from PIL import Image, ImageDraw

from tests.test_newscast_v3 import _asset, _block, _story
from utils import newscast_v3 as v3
from utils import newscast_v5 as v5
from utils import nightly_newscast as nn


def _cand(cid, title, body="Texto de la nota.", localities=None, video=""):
    return nn.Candidate(id=cid, title=title, section="policiales", source="nuevarioja_policiales", web_url=f"https://lvr/{cid}",
                        published_at=0, body=body, localities=list(localities or []), video_url=video)


def _photo(path, seed=0, size=(1400, 1050), quality=90):
    """Foto de prueba con contraste (rectángulos según la semilla)."""
    im = Image.new("RGB", size, (30, 30, 30))
    draw = ImageDraw.Draw(im)
    for k in range(6):
        x = (seed * 97 + k * 211) % (size[0] - 200)
        y = (seed * 53 + k * 157) % (size[1] - 200)
        draw.rectangle([x, y, x + 180 + k * 20, y + 120 + k * 15], fill=(200 - k * 20, 80 + k * 25, 60 + seed * 30 % 190))
    im.save(path, "JPEG", quality=quality)
    return path


class TwinTests(unittest.TestCase):
    def test_same_photo_reencoded_is_one_event_and_the_richer_note_stays(self):
        with tempfile.TemporaryDirectory() as tmp:
            a = _photo(os.path.join(tmp, "a.jpg"), seed=1)
            # La misma foto subida por otro medio: otro tamaño y otra compresión.
            with Image.open(a) as im:
                im.resize((1000, 750)).save(os.path.join(tmp, "b.jpg"), "JPEG", quality=60)
            c = _photo(os.path.join(tmp, "c.jpg"), seed=7)
            n3 = _cand("n3", "Cuatro heridos tras choque en barrio San Martín", body="corto")
            n8 = _cand("n8", "Auto chocó contra una vivienda en San Martín", body="mucho más texto " * 20)
            n2 = _cand("n2", "Detuvieron a un ladrón en el barrio Evita")
            for cand, path in ((n3, a), (n8, os.path.join(tmp, "b.jpg")), (n2, c)):
                cand.photo_dhash = v3.image_dhash(path)
            kept, merged = v3.merge_twins([n3, n8, n2])
        self.assertEqual([k.id for k in kept], ["n8", "n2"])
        self.assertEqual(merged[0]["kept"], "n8")
        self.assertEqual(merged[0]["dropped"], "n3")

    def test_video_of_the_dropped_twin_is_kept(self):
        a, b = _cand("a", "Choque", body="x" * 500), _cand("b", "Choque", body="y", video="https://v/1.mp4")
        a.photo_dhash = b.photo_dhash = "f0f0f0f0f0f0f0f0"
        kept, _ = v3.merge_twins([a, b])
        self.assertEqual(len(kept), 1)
        self.assertEqual(kept[0].video_url, "https://v/1.mp4")

    def test_flat_images_have_no_fingerprint(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "flat.jpg")
            Image.new("RGB", (1200, 800), (90, 60, 40)).save(path)
            self.assertEqual(v3.image_dhash(path), "")
        a, b = _cand("a", "Uno"), _cand("b", "Otro")
        kept, merged = v3.merge_twins([a, b])  # sin huella nunca se fusiona
        self.assertEqual(len(kept), 2)
        self.assertEqual(merged, [])

    def test_possible_same_event_hint_reaches_the_script_payload(self):
        n11 = _cand("n11", "Joven en estado crítico tras choque en Ruta 38")
        n15 = _cand("n15", "Motociclista internado tras choque en Ruta 38")
        n2 = _cand("n2", "Detuvieron a un ladrón en el barrio Evita")
        hints = v3.possible_same_event([n11, n15, n2])
        self.assertEqual(hints, {"n11": ["n15"], "n15": ["n11"]})
        self.assertIn('"posible_mismo_hecho_que": ["n15"]', v3._payload([n11, n15, n2]))
        # Localidades distintas: no es pista aunque compartan palabras.
        a = _cand("a", "Choque en ruta nacional con heridos", localities=["Chilecito"])
        b = _cand("b", "Choque en ruta nacional con heridos", localities=["Chepes"])
        self.assertEqual(v3.possible_same_event([a, b]), {})


class GalleryTests(unittest.TestCase):
    def test_gallery_adds_distinct_photos_and_skips_repeats_and_small_ones(self):
        with tempfile.TemporaryDirectory() as tmp:
            main = _photo(os.path.join(tmp, "main.jpg"), seed=2)
            sources = {
                "https://src/1.jpg": lambda d: _photo(d, seed=11),
                "https://src/2.jpg": lambda d: Image.open(main).save(d, "JPEG", quality=70),  # repite la principal
                "https://src/3.jpg": lambda d: _photo(d, seed=12, size=(500, 400)),          # chica
                "https://src/4.jpg": lambda d: _photo(d, seed=13),
            }

            def store(url, dest):
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                sources[url](dest)
                with Image.open(dest) as im:
                    return im.size

            c = _cand("n1", "Incendio en Sanagasta")
            c.photo_path, c.source_url = main, "https://medio/nota"
            providers = {"gallery": lambda url, limit: list(sources), "store_photo": store, "no_library": True}
            with mock.patch.dict(os.environ, {"NIGHTLY_NEWSCAST_GALLERY": "3"}):
                items = v3.gather_assets(c, tmp, {}, providers, video_budget=[0], gallery=True)
                plain = v3.gather_assets(c, tmp, {}, providers, video_budget=[0])
        self.assertEqual(len(items), 3)  # principal + 1 + 4
        self.assertEqual(len({a.sha for a in items}), 3)
        self.assertEqual(len(plain), 1)  # sin galería (prefiltro): sólo la principal
        self.assertTrue(c.photo_dhash)

    def test_gallery_can_be_turned_off(self):
        c = _cand("n1", "x")
        c.source_url = "https://medio/nota"
        with mock.patch.dict(os.environ, {"NIGHTLY_NEWSCAST_GALLERY": "0"}):
            self.assertEqual(v3.gallery_assets(c, tempfile.gettempdir(), {}, {"gallery": lambda *a, **k: 1 / 0}, known=[]), [])


LONG = ("Gendarmería incautó marihuana y pasta base en un colectivo de larga distancia en Chepes. "
        "Un pasajero quedó supeditado a la causa federal por el hallazgo. "
        "Una patrulla secuestró una escopeta sin documentación legal durante un control en el camino vecinal. "
        "El conductor del vehículo particular quedó a disposición de la Justicia.")


class ShotVarietyTests(unittest.TestCase):
    def _shots(self, assets):
        block = _block(["n1"], [(["n1"], LONG)], titulo="Gendarmería secuestró droga y armas")
        story = _story(block, assets)
        ledger: dict = {}
        shots, _map, _notes = v5.plan_story_v5(story, story.voice_ms + 600, 0, ledger, index=1)
        return [s for s in shots if s["kind"] in ("image", "video")]

    def test_a_single_photo_appears_at_most_wide_plus_one_detail(self):
        shots = self._shots([_asset("n1", w=2000, h=1500)])
        self.assertLessEqual(len(shots), 2)
        self.assertLessEqual(sum(1 for s in shots if s["framing"] == "detail"), 1)

    def test_every_photo_is_shown_before_any_repeat(self):
        assets = [_asset("n1", w=2000, h=1500, sha=f"{k}".ljust(64, "a")) for k in range(3)]
        shots = self._shots(assets)
        first_three = [s["media"]["id"] for s in shots[:3]]
        self.assertEqual(len(set(first_three)), 3, first_three)
        for prev, cur in zip(shots, shots[1:]):  # nunca la misma toma dos veces seguidas
            self.assertFalse(prev["media"]["id"] == cur["media"]["id"] and prev["framing"] == cur["framing"])

    def test_plan_with_scarce_material_stays_valid(self):
        block = _block(["n1"], [(["n1"], LONG)], titulo="Gendarmería secuestró droga y armas")
        plan = v5.build_plan_v5([_story(block, [_asset("n1", w=2000, h=1500)])], outro_voice="tmp/x/o.wav", outro_ms=3000,
                                outro_tokens=[], date_label="MARTES 15 DE DICIEMBRE")
        self.assertEqual(v5.validate_plan_v5(plan), [])


class FramingRulesTests(unittest.TestCase):
    def test_photos_with_foreign_text_are_shown_whole(self):
        for zone in ("arriba", "abajo"):
            a = _asset("n1", w=1400, h=787, check={"corresponde": "si", "tipo": "registro_del_hecho", "zona_texto": zone, "nitidez": 4})
            self.assertEqual(v5.base_mode(a), "card", zone)
        flyer = _asset("n1", w=1400, h=787, check={"corresponde": "si", "tipo": "placa_o_flyer", "zona_texto": "centro", "nitidez": 4})
        self.assertEqual(v5.base_mode(flyer), "card")

    def test_video_lower_third_is_cropped_out(self):
        video = _asset("n1", kind="video", w=1280, h=720, duration_ms=20000,
                       check={"corresponde": "si", "tipo": "registro_del_hecho", "zona_texto": "abajo", "nitidez": 4, "cuadros_utiles": [1, 2]})
        self.assertGreater(v5._media(video)["cropBottom"], 0)
        # 16:9 con zócalo: ampliar para taparlo pasaría el límite → franja (que lo recorta).
        self.assertEqual(v5.base_mode(video), "band")
        vertical = _asset("n1", kind="video", w=1080, h=1920, duration_ms=20000,
                          check={"corresponde": "si", "tipo": "registro_del_hecho", "zona_texto": "abajo", "nitidez": 4, "cuadros_utiles": [1]})
        self.assertEqual(v5.base_mode(vertical), "full")
        clean = _asset("n1", kind="video", w=1280, h=720, duration_ms=20000,
                       check={"corresponde": "si", "tipo": "registro_del_hecho", "zona_texto": "ninguna", "nitidez": 4, "cuadros_utiles": [1]})
        self.assertEqual(v5._media(clean)["cropBottom"], 0)


if __name__ == "__main__":
    unittest.main()
