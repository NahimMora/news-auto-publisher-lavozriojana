"""Cercanía de los videos automáticos con La Rioja (utils/video_scope.py)."""
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from utils import video_scope as vs  # noqa: E402


def item(titulo, source="", seccion="", **kw):
    return {"titulo": titulo, "source": source, "seccion": seccion, **kw}


class ClassifyTest(unittest.TestCase):
    def test_farandula_porteña_es_lejana(self):
        self.assertEqual(vs.classify_item(item("Mirtha Legrand anunció su retiro de la televisión", "paparazzi", "Espectaculos")).verdict, "lejana")
        self.assertEqual(vs.classify_item(item("Yanina Latorre cuestionó el embarazo de la China Suárez", "paparazzi")).verdict, "lejana")

    def test_policiales_salen_siempre(self):
        s = vs.classify_item(item("Desmantelan diez búnkeres de droga en Buenos Aires", "infobae_policiales", "Policiales"))
        self.assertEqual(s.verdict, "policial")
        self.assertTrue(s.allowed)

    def test_policiales_sólo_riojanas_si_se_pide(self):
        with mock.patch.dict(os.environ, {"VIDEO_SCOPE_POLICIALES": "riojanas"}):
            self.assertFalse(vs.classify_item(item("Asaltaron una metalera en Avellaneda", "infobae_policiales", "Policiales")).allowed)
            self.assertTrue(vs.classify_item(item("Motociclista chocó en Ruta 38 en Chilecito", "tiempopopular_policial", "Policiales")).allowed)

    def test_nota_riojana_de_medio_local(self):
        self.assertEqual(vs.classify_item(item("EDELAR recibió más de 1.500 reclamos tras el temporal", "tiempopopular_locales", "Sociedad")).verdict, "riojana")

    def test_localidad_riojana_en_medio_nacional(self):
        self.assertEqual(vs.classify(title="Inauguraron un nuevo hospital en Chilecito", source="infobae", section="salud").verdict, "riojana")

    def test_medio_local_con_tema_nacional_o_publicidad_es_ambiguo(self):
        self.assertFalse(vs.classify_item(item("Batakis cuestionó a Caputo por las reservas", "tiempopopular_locales", "Politica")).allowed)
        self.assertFalse(vs.classify_item(item("Yuhmak ofrece motos en 18 cuotas sin interés", "tiempopopular_locales", "Economia")).allowed)

    def test_otra_provincia_en_el_título(self):
        s = vs.classify_item(item("Más de 42.000 fieles llegaron a Catamarca para la Virgen del Valle", "nuevarioja_locales", "Sociedad"))
        self.assertEqual(s.verdict, "lejana")
        self.assertIn("catamarca", s.reason)

    def test_otra_provincia_pero_con_riojanos(self):
        self.assertTrue(vs.classify(title="Riojanos ganaron el torneo en Córdoba", source="nuevarioja_deportes").allowed)

    def test_nombre_ambiguo_no_alcanza(self):
        # "San Pedro" o "Santa Cruz" también son de otros lugares.
        self.assertEqual(vs.classify(title="Festejos en San Pedro por el aniversario", source="x_video").verdict, "lejana")

    def test_x_sin_sección_policial_por_palabras(self):
        self.assertEqual(vs.classify(title="Detuvieron a dos jóvenes tras un robo", source="x_video").verdict, "policial")

    def test_apagado_no_restringe(self):
        with mock.patch.dict(os.environ, {"VIDEO_SCOPE_ENABLED": "false"}):
            self.assertTrue(vs.video_allowed(item("Mirtha Legrand anunció su retiro", "paparazzi")))
        with mock.patch.dict(os.environ, {"VIDEO_SCOPE_ENABLED": "true"}):
            self.assertFalse(vs.video_allowed(item("Mirtha Legrand anunció su retiro", "paparazzi")))


class FormatReelsTest(unittest.TestCase):
    def test_hecho_de_otra_provincia_no_es_riojano(self):
        from utils import format_reels as fr
        from utils import nightly_newscast as nn

        cand = nn.Candidate(id="n1", title="Sergio Jalfin sufrió un grave accidente en Corrientes", section="espectaculos",
                            source="nuevarioja_locales", web_url="https://lavozriojana.com/x", published_at=0.0, body="Ruta 118.",
                            photo_url="", video_url="", localities=[])
        with mock.patch.dict(os.environ, {"VIDEO_SCOPE_ENABLED": "true"}):
            self.assertFalse(fr.is_riojan(cand))
        with mock.patch.dict(os.environ, {"VIDEO_SCOPE_ENABLED": "false"}):
            self.assertTrue(fr.is_riojan(cand))


if __name__ == "__main__":
    unittest.main()
