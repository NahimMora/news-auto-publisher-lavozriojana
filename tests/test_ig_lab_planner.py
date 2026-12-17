"""Reglas generales del planificador de placas IG del laboratorio (lab/ig/planner.py)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from lab.ig.planner import emoji_for, figure_in  # noqa: E402


class FigureTest(unittest.TestCase):
    def test_un_una_son_articulos(self):
        f = figure_in("Una camioneta chocó a tres motos estacionadas en Ruta 38")
        self.assertEqual((f["value"], f["unit"]), ("3", "motos estacionadas"))

    def test_adjetivo_no_es_la_unidad_sola(self):
        self.assertEqual(figure_in("Habilitan tres nuevos centros para desechar escombros")["unit"], "nuevos centros")

    def test_participio_tras_verbo_auxiliar(self):
        self.assertEqual(figure_in("Tres personas resultaron heridas tras un choque")["unit"], "personas heridas")

    def test_pesos_es_monto(self):
        self.assertEqual(figure_in("Cuotas llegan a 500 mil pesos")["type"], "money")

    def test_ruta_y_anio_no_son_cifras(self):
        self.assertIsNone(figure_in("Corte en la Ruta 38 por obras"))
        self.assertIsNone(figure_in("Balance del 2026 en el municipio"))

    def test_fecha_y_porcentaje(self):
        self.assertEqual(figure_in("Las clases comenzarán el 2 de marzo")["type"], "date")
        self.assertEqual(figure_in("La venta cayó 10,9% en noviembre")["trend"], "down")


class EmojiTest(unittest.TestCase):
    def test_clima_pasado_no_es_el_tema(self):
        e = emoji_for("Reparan sistemas de agua potable en el interior tras las tormentas")
        self.assertFalse(e and "tormenta" in e["name"])


class NoRepeatTest(unittest.TestCase):
    def test_la_cifra_parte_el_titular(self):
        t = "Canasta básica: una familia necesitó $1.658.000 para no ser pobre"
        f = figure_in(t)
        self.assertEqual(t[f["span"][0]:f["span"][1]], "$1.658.000")
        t = "Cuotas de colegios privados llegan a 500 mil pesos en La Rioja"
        f = figure_in(t)
        self.assertEqual((f["value"], t[f["span"][1]:].strip()), ("$500 mil", "en La Rioja"))


class RegisterTest(unittest.TestCase):
    def test_informativo_no_es_tinta_policial(self):
        from lab.motion import style
        info = style.theme_for("cultura", "neutral", None, False, urgent=False)
        pol = style.theme_for("policiales", "neutral", None, False, urgent=True)
        self.assertEqual(info["register"], "informativo")
        self.assertFalse(info["glitch"])
        self.assertLessEqual(info["energy"], 0.5)
        self.assertNotEqual(info["base"], style.THEMES["cultura"]["base"])
        self.assertEqual(pol["register"], "urgente")

    def test_tema_agua_manda_sobre_seccion(self):
        from lab.motion import style
        self.assertEqual(style.topic_theme("Reparan sistemas de agua potable en el interior")["accent"], "#1E7FD8")
        self.assertIsNone(style.topic_theme("Inauguraron un campamento vial"))

    def test_toma_nota_un_solo_emoji(self):
        from lab.motion import style
        self.assertEqual(len(style.split_hook("¿Buscás colonias? Tomá nota.")[1]["emoji"]), 1)


if __name__ == "__main__":
    unittest.main()
