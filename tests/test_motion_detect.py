"""Detectores de casos gráficos (lab/motion/detect.py): reglas generales, datos tal cual."""
import unittest

from lab.motion import detect


def first(text: str):
    return detect.detect(text)


class DetectTest(unittest.TestCase):
    def test_fraction(self):
        self.assertEqual(first("Tres de cada diez riojanos no se vacunaron.")[0], "fraction")
        self.assertEqual(first("Tres de cada diez riojanos no se vacunaron.")[1]["num"], 3)

    def test_delta_beats_ring_and_keeps_decimals(self):
        name, d = first("El consumo de carne cayó 10,9 % en noviembre.")
        self.assertEqual((name, d["dir"], d["value"], d["decimals"]), ("delta", "down", 10.9, 1))

    def test_progress_is_not_delta(self):
        self.assertEqual(first("La obra tiene un 70 % de avance.")[0], "progress")

    def test_score_needs_sport_context_and_not_hours(self):
        self.assertEqual(first("Independiente venció a Andino por 2 a 1.")[1]["home"], "Independiente")
        self.assertIsNone(detect.score("Atención de 8 a 13.", detect.fold1("Atención de 8 a 13.")))

    def test_phone_known_service(self):
        self.assertEqual(first("Ante una emergencia, llamar al 107.")[1]["label"], "EMERGENCIAS MÉDICAS")
        t = "El acto será el 25 de mayo a las 100 personas."
        self.assertIsNone(detect.phone(t, detect.fold1(t)))

    def test_weekdays_lowercase_only(self):
        self.assertEqual(first("Atienden de lunes a viernes.")[1]["days"], [0, 1, 2, 3, 4])
        t = "Llegó al Polideportivo Juan Domingo Perón y al barrio Lunes Santo."
        self.assertIsNone(detect.weekdays(t, detect.fold1(t)))

    def test_minmax_requires_both(self):
        self.assertEqual(first("Máxima de 38 grados y mínima de 22.")[1], {"min": 22, "max": 38})
        t = "Se espera una máxima de 38 grados."
        self.assertIsNone(detect.minmax(t, detect.fold1(t)))

    def test_weather_units(self):
        self.assertEqual(first("Ráfagas de 80 km/h.")[0], "gauge")
        self.assertEqual(first("Cayeron 45 milímetros de lluvia.")[0], "raingauge")

    def test_receipt_labels_are_nouns(self):
        t = "La nafta súper alcanzó $2.243, la V-Power $2.561 y el diésel común se ubicó en $2.509."
        rows = detect.receipt(t, detect.fold1(t))["rows"]
        self.assertEqual([r["label"] for r in rows], ["NAFTA SÚPER", "V POWER", "DIÉSEL COMÚN"])
        t2 = "Pasó de $1.000 a $1.000 y luego $1.000."
        self.assertIsNone(detect.receipt(t2, detect.fold1(t2)))

    def test_web_rejects_betting_and_malformed(self):
        for t in ("Entrá a larioja.stake.bet.ar", "Ver bbb-.ar"):
            self.assertIsNone(detect.web(t, detect.fold1(t)))
        self.assertEqual(first("Turnos en www.larioja.gob.ar/turnos.")[1]["url"], "www.larioja.gob.ar/turnos")

    def test_quote_needs_speech_verb(self):
        t = "Se estrenó \u201cPuentes para el bien común de todos\u201d en el teatro."
        self.assertIsNone(detect.quote(t, detect.fold1(t)))
        t2 = "\u201cVamos a seguir trabajando por el agua\u201d, afirmó el ministro Juan Pérez."
        self.assertEqual(detect.quote(t2, detect.fold1(t2))["who"], "Juan Pérez")

    def test_checklist(self):
        d = first("Los requisitos son: DNI, certificado de domicilio y constancia de CUIL.")[1]
        self.assertEqual(d["items"], ["DNI", "Certificado de domicilio", "Constancia de CUIL"])

    def test_natural_phrasings(self):
        # porcentaje de una población = proporción (con la forma dicha), no variación
        d = first("Solo el 19% de los alumnos llega a tiempo.")
        self.assertEqual((d[0], d[1]["num"], d[1]["den"], d[1]["head"]), ("fraction", 19, 100, "19%"))
        self.assertEqual(first("La inflación subió el 19% de los precios.")[0], "delta")
        # número en letras y "jornadas"
        self.assertEqual(first("Cerradas durante cuatro jornadas en noviembre.")[1], {"value": 4, "unit": "JORNADAS"})
        # títulos y campeonatos
        for t in ("¡Yankelevich campeón del TC 2000!", "Lograron el título en la categoría", "Triunfó en la octava edición del Campeonato Nacional"):
            self.assertEqual(first(t)[0], "rank", t)

    def test_weekday_range_with_dates(self):
        d = first("Paro desde el martes 13 hasta el viernes 16 de octubre.")[1]
        self.assertEqual((d["days"], d["range"], d["label"]), ([1, 2, 3, 4], True, "DE MARTES A VIERNES"))

    def test_nothing_invented(self):
        self.assertIsNone(first("El intendente recorrió la obra junto a vecinos del barrio."))


if __name__ == "__main__":
    unittest.main()
