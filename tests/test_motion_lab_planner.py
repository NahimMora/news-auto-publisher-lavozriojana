"""Laboratorio audiovisual: el planificador es determinista y no depende de la noticia por ID."""
import copy
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from lab.motion import planner  # noqa: E402


def _input(case="du-x", url="https://lavozriojana.com/noticias/x"):
    words = lambda text, s0: [{"t": w, "s": s0 + i * 300, "e": s0 + i * 300 + 250} for i, w in enumerate(text.split())]  # noqa: E731
    beats = [
        {"from": 0, "to": 60, "layout": "hook", "card": "", "words": words("¿Cuánto cuesta la canasta?", 0), "keys": [], "items": [], "value": ""},
        {"from": 60, "to": 160, "layout": "card", "card": "monto", "words": words("Una familia necesitó $1.658.000 este mes.", 2000),
         "keys": ["$1.658.000"], "items": [{"text": "$1.658.000", "at": 90, "icon": ""}], "value": "$1.658.000", "label": "Para no ser pobre"},
        {"from": 160, "to": 260, "layout": "card", "card": "monto", "words": words("Para la indigencia hicieron falta $737.000 mensuales.", 5400),
         "keys": ["$737.000"], "items": [{"text": "$737.000", "at": 200, "icon": ""}], "value": "$737.000", "label": "Para no ser indigente"},
        {"from": 260, "to": 330, "layout": "card", "card": "texto", "words": words("Atienden todos los días de 8 a 18 horas.", 8700),
         "keys": [], "items": [{"text": "8 a 18", "at": 290, "icon": ""}], "value": "8 a 18", "label": "Horario"},
        {"from": 330, "to": 400, "layout": "outro", "card": "", "words": words("Compartilo y guardalo.", 11000), "keys": [], "items": [], "value": ""},
    ]
    return {
        "case": case, "kind": "du", "url": url, "totalFrames": 400, "place": None,
        "note": {"title": "Canasta básica", "body": "La canasta básica en La Rioja.", "source_name": "Nueva Rioja"},
        "plan": {"beats": [{"text": " ".join(w["t"] for w in b["words"])} for b in beats]},
        "media": {"photos": [{"file": "foto.jpg", "width": 900, "height": 600, "origin": "nota"},
                             {"file": "galeria_1.jpg", "width": 900, "height": 600, "origin": "galeria"}], "video": None},
        "voice": {"file": "voz.wav"}, "beats": beats,
    }


class MotionLabPlannerTests(unittest.TestCase):
    def setUp(self):
        from PIL import Image

        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        for name in ("foto.jpg", "galeria_1.jpg"):
            Image.new("RGB", (90, 60), (120, 80, 40)).save(self.dir / name)
        patcher = mock.patch("utils.newscast_v3.music_gain_db", return_value=-18.0)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.addCleanup(self.tmp.cleanup)

    def test_same_input_same_plan(self):
        a = planner.build(_input(), case_dir=self.dir, seed=7)
        b = planner.build(_input(), case_dir=self.dir, seed=7)
        self.assertEqual(a["meta"]["plan_hash"], b["meta"]["plan_hash"])

    def test_plan_does_not_depend_on_note_id(self):
        a = planner.build(_input(), case_dir=self.dir, seed=7)
        b = planner.build(_input(case="du-otro", url="https://lavozriojana.com/noticias/otro"), case_dir=self.dir, seed=7)
        strip = lambda p: [{k: v for k, v in s.items() if k != "media"} for s in p["scenes"]]  # noqa: E731
        self.assertEqual(strip(a), strip(b))

    def test_semantics_pick_resources(self):
        p = planner.build(_input(), case_dir=self.dir, seed=7)
        types = [[g["type"] for g in s["graphics"]] for s in p["scenes"]]
        self.assertIn("counter", types[1])        # primer monto: contador
        self.assertIn("coins3d", types[1])
        self.assertIn("tags", types[2])           # dos montos de cosas distintas: etiquetas, no barras
        rows = p["scenes"][2]["graphics"][0]["data"]["rows"]
        self.assertEqual([r["value"] for r in rows], [1658000.0, 737000.0])
        self.assertIn("clockrange", types[3])     # "de 8 a 18" con horario: reloj de franja
        self.assertEqual(p["scenes"][-1]["layout"], "cta")

    def test_temporal_amounts_use_bars(self):
        data = _input()
        data["beats"][2]["words"] = [{"t": w, "s": 5400 + i * 300, "e": 5650 + i * 300} for i, w in enumerate("Antes costaba $737.000 mensuales.".split())]
        p = planner.build(data, case_dir=self.dir, seed=7)
        self.assertIn("bars", [g["type"] for g in p["scenes"][2]["graphics"]])

    def test_section_identity_and_energy(self):
        sec = _input()
        sec["note"]["section"] = "policiales"
        hot = planner.build(sec, case_dir=self.dir, seed=7)
        calm = planner.build(_input(), case_dir=self.dir, seed=7)  # sin sección: sociedad
        self.assertNotEqual(hot["accent"], calm["accent"])
        self.assertGreater(hot["theme"]["energy"], calm["theme"]["energy"])
        punches = lambda p: sum(e["type"] == "punch" for e in p["kinetic"])  # noqa: E731
        self.assertGreaterEqual(punches(hot), punches(calm))

    def test_consecutive_scenes_do_not_repeat_transition(self):
        p = planner.build(_input(), case_dir=self.dir, seed=7)
        tr = [s["transition"] for s in p["scenes"][1:]]
        self.assertTrue(all(a != b for a, b in zip(tr, tr[1:])))

    def test_parse_number(self):
        self.assertEqual(planner.parse_number("$1.658.000"), (1658000.0, 0))
        self.assertEqual(planner.parse_number("27,6"), (27.6, 1))
        self.assertEqual(planner.parse_number("500 mil"), (500000.0, 0))
        self.assertIsNone(planner.parse_number("8 a 18"))

    def test_weekday_inside_a_proper_name_is_not_a_date(self):
        self.assertIsNone(planner.date_in("en el Polideportivo Juan Domingo Perón"))
        self.assertEqual(planner.date_in("abre el domingo 15 de febrero").group(1), "domingo")
        self.assertEqual(planner.date_in("Lunes 3 de marzo empiezan las clases").group(2), "3")

    def test_truncated_label_is_completed_from_the_note(self):
        body = "Las colonias funcionan en el Parque de la Ciudad y el Polideportivo Juan Domingo Perón."
        self.assertEqual(planner.complete_word("Parque de la Ciuda", body), "Parque de la Ciudad")
        self.assertEqual(planner.complete_word("Polideportivo Juan", body), "Polideportivo Juan")
        self.assertEqual(planner.complete_word("Modernización eléctric", "la modernización de tableros eléctricos"), "Modernización")
        self.assertNotIn("electric", planner.tags_of("tableros eléctricos"))
        self.assertEqual(planner.complete_word("Muebles y cubierta", "muebles, cubiertas y chatarra"), "Muebles y cubiertas")
        self.assertEqual(planner.complete_word("15 de febrero: doc", "el 15 de febrero, los docentes"), "15 de febrero")

    def test_icons_follow_meaning(self):
        self.assertNotIn("money", planner.tags_of("236 millones de años"))
        self.assertIn("money", planner.tags_of("2 millones de pesos"))
        self.assertEqual(planner._icon("Los heridos fueron al hospital"), "hospital")
        self.assertEqual(planner._icon("Prevención del dengue"), "bug")
        self.assertEqual(planner._icon("Miércoles"), "cal")


if __name__ == "__main__":
    unittest.main()


class NewComponentRulesTest(MotionLabPlannerTests):
    """motion-lab/5: un dato con forma propia elige su componente, no un contador ni una ficha."""

    def _with_beat(self, text, card="cifra", value="", label="", items=None):
        data = _input()
        b = data["beats"][1]
        words = [{"t": w, "s": 2000 + i * 300, "e": 2000 + i * 300 + 250} for i, w in enumerate(text.split())]
        b.update(words=words, card=card, value=value, label=label, items=items or [], keys=[])
        data["plan"]["beats"][1]["text"] = text
        return planner.build(data, case_dir=self.dir, seed=7)

    def _types(self, plan):
        return [g["type"] for g in plan["scenes"][1]["graphics"]]

    def test_percent_change_is_delta_not_ring(self):
        plan = self._with_beat("El consumo de carne cayó 10,9 % en noviembre.", value="10,9 %", label="Consumo")
        self.assertIn("delta", self._types(plan))
        self.assertNotIn("ring", self._types(plan))

    def test_phone_and_caption_yields(self):
        plan = self._with_beat("Ante cualquier emergencia llamar al 107.", card="texto", items=[{"text": "107", "at": 80, "icon": ""}])
        sc = plan["scenes"][1]
        self.assertIn("phone", self._types(plan))
        self.assertIn("until", sc["captions"])  # el número en pantalla no se repite en el subtítulo
        # …pero la voz sigue en pantalla: subtítulo eco en la franja baja segura.
        self.assertIn("eco", sc["captions"])
        self.assertTrue(1300 <= sc["captions"]["eco"] <= 1400)

    def test_other_province_never_draws_la_rioja(self):
        plan = self._with_beat("El accidente fue en la provincia de Corrientes.", card="texto", items=[{"text": "Corrientes", "at": 80, "icon": "pin"}])
        self.assertNotIn("map3d", self._types(plan))

    def test_one_data_component_per_video(self):
        data_types = [g["type"] for s in self._with_beat("Cerrado durante cuatro días.", card="texto")["scenes"] for g in s["graphics"]]
        self.assertLessEqual(data_types.count("duration"), 1)

    def test_proper_name_is_not_a_sticker(self):
        from lab.motion import style
        words = [{"t": t, "f": i * 10} for i, t in enumerate("Sol Alzú advirtió sobre las brechas".split())]
        self.assertFalse([s for s in style.stickers_in(words) if s["name"].lower().startswith("sol")])

    def test_truncated_value_completed_from_voice(self):
        plan = self._with_beat("Exigen subir el pago de 2.700 a 4.500 por paciente.", card="", value="2.700 a 4.", label="pago por paciente",
                               items=[{"text": "pago por paciente", "at": 80, "icon": ""}])
        vals = [str(g["data"].get("value", "")) for s in plan["scenes"] for g in s["graphics"]]
        self.assertFalse(any(v.endswith("4.") for v in vals))

    def test_requirements_are_checklist_not_steps(self):
        items = [{"text": "DNI", "at": 80, "icon": ""}, {"text": "Certificado", "at": 100, "icon": ""}, {"text": "Foto carnet", "at": 120, "icon": ""}]
        plan = self._with_beat("Los requisitos son DNI certificado y foto carnet.", card="lista", items=items)
        self.assertIn("checklist", self._types(plan))
        self.assertNotIn("steps", self._types(plan))

    def test_new_components_listed(self):
        plan = self._with_beat("Se esperan ráfagas de 80 km/h en la Capital.", card="texto")
        self.assertIn("Velocímetro (viento)", [c["name"] for c in plan["meta"]["components"]])
