"""Recorrido aislado. Solo Remotion local, datos sintéticos y transporte en memoria."""
import json
import logging
import os
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from datetime import date
from dotenv import load_dotenv

load_dotenv(dotenv_path=os.devnull)
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[4]))
scratch=tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
for key in ("DATA","LOGS","OUTPUT","FOTOS"):
    os.environ["LVR_"+key+"_DIR"]=str(Path(scratch.name)/key)
os.environ.update(EDITORIAL_INTENT_V2="true", REWRITE_SINGLE_CALL_ENABLED="true", IMPORT_V2_ENABLED="true",
    WEB_EDITORIAL_CACHE_V3="true", ENABLE_EDITORIAL_NEWS_ENRICHER="true", EDITORIAL_DESIGN_V3="true",
    IG_CAPTION_FROM_WEB_ENABLED="true", GEMINI_API_KEY="fixture", EDITORIAL_ROUTER_ENABLED="true",
    SAME_EVENT_CHECK_ENABLED="true", SCRAPE_TRANSFER_GUARD="true", PIPELINE_DEPLOYMENT_MODE="observe",
    FB_PUBLISH_ENABLED="false", IG_PUBLISH_ENABLED="false", WEB_PUBLISH_TARGET="none")
from tests.test_editorial_close import fixture
from openIA import rewrite_news as rw
from scraping.runner import _store_candidate
from utils.file_manager import save_json,load_json
from utils.visual_v2_props import instagram_props_v2
from utils.social_caption import build_instagram_caption
from utils.editorial_intent import version
from pipeline.node_webapp import editorial as ed, publisher as pub
from utils import remotion_renderer as rr
from meta.fb_client import _build_message
from utils.whatsapp_feed import compose
from uuid import uuid4

f=Path(scratch.name)
rw.INPUT_FILES=[str(f/"scraper.json")]
story,answer,short=fixture(3)
story["fecha"]=date.today().isoformat()
story["source"]="Simulación editorial"
_store_candidate(rw.INPUT_FILES[0],str(f/"history.json"),story)
calls=[]
def model(**kwargs):
    stage=kwargs.get("stage")
    calls.append(stage)
    if stage=="rewrite_combined":
        return json.dumps(answer)
    if stage=="caption":
        return json.dumps(dict(titulo_instagram=short,texto_instagram=story["parrafos"][0],cta=""))
    assert stage=="editorial_enricher"
    request=json.loads(kwargs["messages"][1]["content"])
    assert request.get("coincidencia_oficial")==story["parrafos"][1],request.keys()
    return json.dumps(dict(title=answer["titulo"],excerpt="Para pedir un turno se requiere el documento.",
        lead="El registro de turnos abre a las 09:00 en Chepes.",social_title=short, sections=[], quality_score=0))

def fake_post(url,**kwargs):
    data=kwargs["json"]
    result={k:data[k] for k in ("externalId","digest","revision")}
    result.update(version=2,id=1,slug="turnos",url="https://example.org/noticias/turnos",
                  status="PUBLISHED",decision="approved",publishedAt="2026-01-01T00:00:00Z")
    return SimpleNamespace(status_code=201 if "article" in data else 200,json=lambda:dict(ok=True,data=result))

with patch("requests.sessions.Session.request",side_effect=AssertionError("Red externa bloqueada")), \
     patch("utils.ai_client.chat_completion",side_effect=model),patch.object(rw,"chat_completion",side_effect=model):
    with patch.object(rw.same_event,"assess_same_event",return_value=SimpleNamespace(error_type=None,relation="new",related=None)):
        result=rw.run_rewrite_pipeline()
    assert result.succeeded==1 and calls==["rewrite_combined"],(result,calls)
    meta=load_json(rw.META_OUTPUT,[])[0]
    web=load_json(rw.WEB_OUTPUT,[])[0]
    assert version(meta["editorial_card"])==version(web["editorial_card"])
    assert "edition" not in meta and "editorial_card" not in story
    from editorial_context.bundle import ContextSnippet
    snippet=ContextSnippet(text=story["parrafos"][1],source_type="official_source",source_id="qa",
                           source_url="https://example.org/turnos",published_at=story["fecha"],evidence="turnos")
    with patch("editorial_context.bundle._gather_official_snippets",return_value=([snippet],1)):
        bundle=pub._build_editorial_context_bundle(web)
    assert bundle, "El contexto oficial debe llegar al redactor"
    if bundle:
        web["_editorial_context_bundle"]=bundle
    article=ed.prepare_editorial(web)
    assert not article.fallback_used, article.warnings
    assert article==ed.prepare_editorial(dict(web,web_queued_at=17))
    assert calls==["rewrite_combined","editorial_enricher"],calls
    media=SimpleNamespace(main_image={"url":"https://example.org/turnos.jpg","alt":"Registro","width":720,"height":540},
                          video_url="",og_image_url="")
    payload=pub.build_post_payload(web,article,media)
    with patch.dict(os.environ,EDITORIAL_IMPORT_KEY=uuid4().hex,EDITORIAL_CONFIRM_KEY=uuid4().hex),patch.object(
        pub,"_webapp_config",return_value=("https://example.org",)),patch.object(pub.requests,"post",side_effect=fake_post):
        op=pub.post_payload_detailed(payload)
        assert op.ok
        assert pub.sync_meta_web_link(web,op.response,"https://example.org",article)
    current=load_json(rw.META_OUTPUT,[])[0]
    assert article.lead in build_instagram_caption(current)
    assert "documento" in build_instagram_caption(current)
    assert current["web_url"] in _build_message(current,current["web_url"])
    message=compose({"item":current},medium="grupo")["text"]
    assert all(token in message for token in ("Chepes","09:00","documento",current["web_url"]))
    assert message.count("09:00")==1 and "#" not in message
    assert calls==["rewrite_combined","editorial_enricher"]
    props=instagram_props_v2(current,asset_file="")
    assert props["templateId"]=="v3/agenda" and "documento" in props["deck"]
    assert build_instagram_caption(dict(meta)) and calls[-1]=="caption"
    assert build_instagram_caption(dict(meta)) and calls.count("caption")==1
    video=rw.rewrite_noticia(dict(story,video_url="https://example.org/qa.mp4"))
    assert video["texto_instagram"] and calls.count("caption")==2
    revised=rw.rewrite_noticia(dict(story,revision=2,parrafos=story["parrafos"]+["Se mantiene la atención."]))
    assert build_instagram_caption(rw.build_meta_item(revised)) and calls.count("caption")==3
    for key,kind in [(8,"indeterminado"),(9,"vencido")]:
        other=fixture(key)[0]
        other["fecha"]=date.today().isoformat() if key==8 else "2000-01-01"
        save_json(rw.INPUT_FILES[0],[other])
        previous=len(calls)
        with patch.object(rw.same_event,"assess_same_event",return_value=SimpleNamespace(error_type="offline")):
            stage=rw.run_rewrite_pipeline()
        assert len(calls)==previous
        assert (stage.failed if key==8 else stage.expired),stage
    assert len(load_json(rw.META_OUTPUT,[]))==1
if "--render" in sys.argv:
    image,_=rr.render_still("AutomaticInstagramCardV2",props,asset_paths={},scale=1)
    (here/"agenda.png").write_bytes(image)
print("Recorrido OK",calls,props["templateId"],"contexto",bool(bundle))
logging.shutdown()
scratch.cleanup()
