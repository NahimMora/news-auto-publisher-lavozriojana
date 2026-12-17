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


if __name__ == "__main__":
    unittest.main()
