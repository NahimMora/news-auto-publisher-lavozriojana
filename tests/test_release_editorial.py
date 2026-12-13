"""Regresiones de la comparación local y del ensayo con Gemini."""
import os
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from tests.test_editorial_close import FLAGS, ready, cg, core, ed, social_caption
from utils.visual_v2_props import instagram_props_v2


@patch.dict(os.environ, FLAGS)
class EditorialRelease(TestCase):
    def test_new_families_and_secondary_detail(self):
        with TemporaryDirectory() as folder, patch.dict(os.environ, LVR_DATA_DIR=folder):
            for i, family, value, detail in [
                    (1,"agenda","sábados","gratuito"), (2,"registro","","sin imputación"),
                    (9,"cifra","2 a 1","segundo tiempo"), (17,"registro","","inspección"),
                    (20,"documento","Voy a cantar","teatro"), (29,"registro","","11:00")]:
                with self.subTest(i=i):
                    props = instagram_props_v2(ready(i),asset_file="")
                    self.assertEqual(props["templateId"],"v3/"+family)
                    self.assertEqual(props["edition"]["value"],value)
                    self.assertIn(detail,props["deck"])
                    self.assertNotIn("08:00",props["deck"])

    def test_orientation_and_rights(self):
        rights = dict(credit="Prueba", license="propia", evidence="qa", scope=["ig"],
                      expires="2099-01-01T00:00:00Z", origin="QA", status="verified")
        with TemporaryDirectory() as folder, patch.dict(os.environ,LVR_DATA_DIR=folder):
            for i, size, family in [(8,(500,900),"cultura"),(11,(900,500),"territorio")]:
                item = dict(ready(i), rights=rights)
                props = instagram_props_v2(item,asset_file="",asset_size=size)
                self.assertEqual(props["templateId"],"v3/"+family)
                with self.assertRaises(ValueError):
                    instagram_props_v2(dict(item,rights={}),asset_file="",asset_size=size)
                with self.assertRaises(ValueError):
                    instagram_props_v2(item,asset_file="")

    def test_second_attempt_uses_feedback_and_keeps_limits(self):
        import json
        item = ready(3)
        ok = dict(titulo_instagram=item["titulo"],texto_instagram=item["parrafos"][1])
        bad = dict(ok,texto_instagram="El Registro Civil atiende en Chepes.")
        with patch("utils.ai_client.chat_completion",side_effect=[json.dumps(bad),json.dumps(ok)]) as model:
            result = cg.generate_caption(item)
        self.assertEqual(result["texto_instagram"],ok["texto_instagram"])
        self.assertEqual(model.call_count,2)
        payload = json.loads(model.call_args.kwargs["messages"][1]["content"])
        self.assertIn("denominaciones",payload["indicacion"])
        self.assertIn("precision_ajena",payload["correccion"])

    def test_long_closing_keeps_both_facts_and_validation(self):
        article = ready(1)
        first = "La sala abre los sábados por la mañana. " * 6
        second = "El préstamo de libros sigue siendo gratuito. " * 6
        row = dict(title=article["titulo"],excerpt=article["parrafos"][1],lead=article["parrafos"][0],
                   closing_paragraph=first+second)
        result = ed._result_from_ai_payload(row,article)
        self.assertEqual((" ".join(result.sections[-1].paragraphs+[result.closing_paragraph])),
                         row["closing_paragraph"].strip())
        self.assertNotIn("…",result.content_html)
        self.assertNotIn("sections",row)
        bad = dict(row,closing_paragraph="Llegaron 753 ejemplares. "+first+second)
        self.assertTrue(ed.validate_editorial_result(ed._result_from_ai_payload(bad,article),article))
        for text in ["x"*600, "<script>"+first+second,first+second+first+second]:
            with self.assertRaises(ValueError):
                ed._result_from_ai_payload(dict(row,closing_paragraph=text),article)

    def test_long_paragraph_and_correction(self):
        lead = "La biblioteca abre los sábados."
        detail = "El trámite requiere credencial."
        end = "Fe de erratas. La atención comienza a las 11:00."
        original = " ".join([lead,detail]+["La sala cuenta con un mostrador de informes."]*30+[end])
        rows = core.windows([original])
        self.assertLessEqual(len(rows[0]["text"]),860)
        self.assertIn(detail,rows[0]["text"])
        self.assertTrue(rows[0]["text"].endswith(end))
        self.assertEqual(rows[0]["sha"],core.digest(original))
        self.assertEqual(len(core.windows([lead]*95+[detail])),2)
        with self.assertRaises(ValueError):
            core.windows(["Rectificación " + "x"*950])

    def test_no_ambiguous_signal(self):
        for text in ("El lugar no abre los sábados.", "Abre el lunes y cierra el martes.",
                     "Abre de 09:00 a 13:00.", "La entrada sería el domingo.",
                     "El lugar abre a las 29:80."):
            card = ready(1)["editorial_card"]
            self.assertFalse(core._highlight(card,[dict(text=text)])[0])

    def test_source_attribution_is_not_an_event_actor(self):
        article = ready(9)
        self.assertFalse(core.warnings(article,"Según Nuevarioja, el equipo ganó la final"))
        for bad in ("Según Otrodiario, el equipo ganó", "El Nuevarioja ganó la final",
                    "Según Nuevarioja, el equipo ganó por 8 a 1"):
            self.assertTrue(core.warnings(article,bad))

    def test_no_unsupported_specificity(self):
        for i, bad in [(2,"La fiscalía investiga una denuncia en un local de Chilecito"),
                       (3,"El Registro Civil atiende en Chepes"), (9,"El equipo local ganó"),
                       (11,"Famatina organiza la feria"), (13,"Cortes de tránsito en Chepes")]:
            self.assertTrue(core.warnings(ready(i),bad))
        self.assertFalse(core.warnings(ready(3),"El registro abre en Chepes"))
        article = ready(3)
        duplicate = dict(titulo_instagram=article["titulo"], texto_instagram=article["titulo"])
        self.assertIn("falta_desarrollo",cg.caption_errors(article,duplicate))

    def test_reuse_includes_distinct_detail(self):
        article = ready(7)
        lead = article["parrafos"][0]
        excerpt = article["parrafos"][1]
        snap = dict(proof=core.version(article["editorial_card"]),validated=True,
                    title=article["titulo"],lead=lead,excerpt=excerpt)
        article.update(web_editorial=snap)
        with patch("utils.ai_client.chat_completion",side_effect=AssertionError):
            self.assertEqual(social_caption.body_for(article,"ig"),lead+"\n\n"+excerpt)
            snap["excerpt"] = lead
            self.assertEqual(social_caption.body_for(article,"ig"),lead)
        for text in ("El boleto vale 853 pesos.", "Texto incompleto…", 33):
            snap["excerpt"] = text
            self.assertIsNone(social_caption._verified_web(article))
