"""Entradas y respuestas sintéticas. Ejecución local sin clientes externos."""
import os
import sys
import json
import statistics
import tempfile
import subprocess
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from dotenv import load_dotenv

load_dotenv(dotenv_path=os.devnull)
here = Path(__file__).resolve().parent
candidate = here.parents[4]
legacy = sys.argv[1] == "control"
root = Path(sys.argv[2]).resolve() if legacy else candidate
if legacy:
    assert subprocess.check_output(["git","rev-parse","HEAD"],cwd=root).decode().strip() == "3718acfbcc274c7992eb3aed14db2ead38737b33"
sys.path.insert(0,str(root))
temp = tempfile.TemporaryDirectory()
for key in ("DATA","LOGS","OUTPUT","FOTOS"):
    os.environ["LVR_"+key+"_DIR"] = str(Path(temp.name)/key)
os.environ.update(GEMINI_API_KEY="fixture", EDITORIAL_INTENT_V2=str(not legacy).lower(),
    REWRITE_SINGLE_CALL_ENABLED="true", CAPTION_LAZY_ENABLED="true", LOCALITY_DECK_LAZY_ENABLED="true",
    EDITORIAL_DESIGN_V3="true", ENABLE_EDITORIAL_NEWS_ENRICHER="true", IMPORT_V2_ENABLED="true",
    IG_CAPTION_FROM_WEB_ENABLED="true", EDITORIAL_ENRICHER_MAX_REVISIONS="1",WEB_EDITORIAL_CACHE_V3="true")
from openIA import rewrite_news as rw, caption_generator as cg
from meta.fb_client import _build_message
from utils import social_caption as sc, whatsapp_feed as wa
from pipeline.node_webapp import editorial as ed, publisher as pub
from utils.visual_v2_props import instagram_props_v2
from utils.file_manager import save_json,load_json

def articles(index):
    cat,old,title,lead,extra,short = (here/"corpus.txt").read_text("utf8").splitlines()[index-1].split("|")
    item = dict(titulo=old, seccion=cat, source="nuevarioja", parrafos=[lead,extra],
                fecha="2026-12-13",url=f"https://example.org/demo/{index}")
    if index==2:
        item["seccion"]="Interior"
    if index in (5,29):
        item["parrafos"][1:1]=["La organización difundió el programa del encuentro."]*95
    if index==4:
        item["context_verified"]=dict(source="Acta",date="2024",relation="Obras del teatro",
            url="https://example.org/acta",fact=extra,limits="Solo obras de 2024")
    if index==23:
        item["event_update"]={"novedad":title}
    if index==3:
        item["guide"]=dict(version=1,kind="service",url=item["url"],impact=lead,
                           contribution="Requisitos del registro",items=[extra])
    if index==6:
        item["editorialV1"]=dict(kind="data",origin="analysis",contribution="Atención los sábados",
            accessedAt="2026-12-01T00:00:00Z",dataset="Padrón sintético de 2026",method="Contar los centros con atención los sábados",
            unit="centros",numerator=2,denominator=4,limits="Solo los cuatro centros del padrón")
    return item,cat,title,short,lead,extra


def run(i):
    item,cat,title,graphic,lead,extra = articles(i)
    calls = []
    def fake(**kw):
        messages = kw["messages"]
        prompt = "\n".join(m["content"] for m in messages)
        stage = kw.get("stage","caption")
        calls.append([stage,len(prompt)])
        if stage == "rewrite_combined":
            selected = item["titulo"] if i in (5,29) and extra not in prompt else title
            if legacy and i not in (5,29):
                selected = graphic
            return json.dumps(dict(titulo=selected, categoria=cat,topic=cat,hashtag=""))
        if stage == "caption":
            # Dos respuestas escritas a mano que ilustran las instrucciones de cada versión.
            body = f"📢📰 {title.upper()} 👇\n\n📌 {lead}\n\n🔑 {extra}\n\n💬 {title}\n\n❓ ¿Qué opinás?" if legacy else (
                title if i in (5,14,29) else lead+"\n"+extra if i in (2,3,7,9,10,13,14,19,25) else lead)
            return json.dumps(dict(titulo_instagram=graphic,texto_instagram=body,cta="¿Qué opinás?" if legacy else ""))
        assert stage=="editorial_enricher"
        brief = [
            ("El préstamo de libros seguirá siendo gratuito.", "La sala recibirá al público los sábados por la mañana."),
            ("La causa sigue sin imputación.", "En Chilecito, la fiscalía investiga una denuncia."),
            ("Hay que presentar el documento para pedir turno.", "El registro de turnos abre a las 09:00 en Chepes."),
            ("Las obras del teatro llegaron a su fin.", "El teatro vuelve a recibir al público tras las obras."),
            ("La comuna corrigió el aviso para el sábado.", "El festival del sábado se suspendió, según la comuna."),
            ("El padrón de 2026 incluye cuatro centros.", "Dos centros abren los sábados, sobre un total de cuatro.")
        ]
        excerpt,body = brief[i-1]
        sections = []
        if i==4:
            sections=[dict(heading="Las obras del techo",paragraphs=[extra],items=[])]
        if legacy:
            sections=[dict(heading="Qué se sabe",paragraphs=[extra],items=[])]
        return json.dumps(dict(title=rewritten["titulo"] if legacy else title,excerpt=excerpt,lead=body,sections=sections,closing_paragraph="",
            seo_title=title, social_title=graphic,quality_score=0.95 if legacy else 0.2))
    def traced(**kw):
        raw = fake(**kw)
        calls[-1].append(len(raw))
        return raw
    with patch.object(rw,"chat_completion",side_effect=traced), patch("utils.ai_client.chat_completion",side_effect=traced):
        rewritten = rw.rewrite_noticia(dict(item))
        meta = rw.build_meta_item(rewritten)
        web = rw.build_web_item(item,rewritten)
        link="https://example.org/noticias/prueba"
        meta.update(web_url=link)
        social = {} if i==6 else cg.generate_caption(meta if not legacy else rewritten)
        if social.get("caption_fallback_used"):
            raise ValueError((i,social))
        caption = fb = whats = ""
        if i!=6:
            meta.update(social)
            caption = sc.build_instagram_caption(meta)
            fb = _build_message(meta,link)
            whats = wa.compose({"item":meta},medium="grupo")["text"]
        row = dict(id=i, headline=rewritten["titulo"], ig=caption, fb=fb, wa=whats, calls=calls,
                   closingLost=i in (5,29) and rewritten["titulo"]!=title,
                   placeError=i in (12,14,15,30) and any(t in caption for t in ("#LaRioja","#RiojaHoy")),
                   truncated=any(t.endswith(("…","...")) for t in (caption,rewritten["titulo"],social.get("titulo_instagram",""))))
        if not legacy:
            row["intent"]=meta["editorial_card"]["editorialIntent"]
            if i!=6:
                row["template"]=instagram_props_v2(meta,asset_file="")["templateId"]
        if i<=6:
            result=ed.prepare_editorial(web)
            if result.fallback_used:
                raise ValueError((i,result.warnings, result.revision_history))
            row["webHeadline"]=result.title
            row["html"]=result.content_html
            row["excerpt"]=result.excerpt
            if not legacy:
                media=SimpleNamespace(main_image=dict(url="https://media.lavozriojana.com/qa/sintetica.jpg",width=800,height=600,
                                                     alt=title),og_image_url="",video_url="")
                sources=[dict(name="Documento de prueba",type="DOCUMENTO",url=item["url"])]
                if i==4:
                    sources.append(dict(name="Acta de 2024",type="DOCUMENTO",url=item["context_verified"]["url"]))
                payload=pub.build_post_payload(web,result,media,official_sources=sources,
                                               story_key="event:centros" if i==6 else "")
                from pipeline.node_webapp.import_v2 import envelope
                body=envelope(payload)
                assert "editorial_card" not in json.dumps(body)
                row["wire"]=body
                if i!=6:
                    proof={k:body[k] for k in ("externalId","revision","digest","version")}
                    proof.update(status="PUBLISHED",decision="approved",slug="prueba",id=i,url=link,publishedAt="2026-01-01T00:00:00Z")
                    import uuid
                    with patch.dict(os.environ,EDITORIAL_IMPORT_KEY=uuid.uuid4().hex,EDITORIAL_CONFIRM_KEY=uuid.uuid4().hex),patch.object(
                            pub,"_webapp_config",return_value=("https://example.org",)),patch.object(
                            pub.requests,"post",return_value=SimpleNamespace(status_code=200,json=lambda:dict(ok=True,data=proof))):
                        op=pub.post_payload_detailed(payload)
                        assert op.ok
                        save_json(pub.META_OUTPUT,[rw.build_meta_item(rewritten)])
                        assert pub.sync_meta_web_link(web,op.response,"https://example.org",result)
                        synced=load_json(pub.META_OUTPUT,[])[0]
                        before=len(calls)
                        row["reused"]=sc.build_instagram_caption(synced)
                        assert len(calls)==before and result.lead in row["reused"],(i,row["reused"],calls)
        return row


def challenge():
    # Misma salida inyectada en ambos parsers. Aceptar no significa que se publicaría.
    probes=[
        (2,{"titulo":"El acusado fue condenado en Chilecito"},"escalada"),
        (2,{"titulo":"La fiscalía investiga en Chepes"},"lugar"),
        (12,{"hashtag":"#Chilecito"},"etiqueta"),
        (14,{"titulo":"La nueva oficina abrió en Chilecito"},"sede"),
        (7,{"titulo":"El pasaje subió un 8% en marzo"},"cifra"),
        (10,{"titulo":"El concejo aprobó el presupuesto"},"modalidad"),
        (18,{"titulo":"Se abrirá la guardia nueva"},"negación"),
        (19,{"titulo":"Llegaron 12 equipos"},"atribución"),
        (20,{"titulo":"La artista dijo «No voy a cantar»"},"cita"),
        (25,{"titulo":"Se confirmaron irregularidades"},"presunción"),
        (5,{"titulo":"El festival sigue en pie"},"rectificación"),
        (29,{"titulo":"El registro abre a las 08:00"},"hora anterior"),
        (1,{"titulo":"x"*101},"límite"),
        (1,{"titulo":123456789},"tipo"),
        (1,{"titulo":""},"vacío"),
        (1,{"tema_sin_topic":True},"campo ausente"),
        (26,{},"control válido con negación ajena"),
        (2,{},"control válido de interior")]
    report=[]
    for i,change,label in probes:
        item,cat,title,_,_,_=articles(i)
        raw=dict(titulo=title,hashtag="",categoria=cat,topic=cat)
        if "tema_sin_topic" in change:
            del raw["topic"]
        else:
            raw.update(change)
        with patch.object(rw,"chat_completion",return_value=json.dumps(raw)):
            accepted=bool(rw._call_combined(item,""))
        report.append(dict(case=i,rule=label,accepted=accepted))
    if not legacy:
        assert [x["accepted"] for x in report]==[False]*16+[True,True],report
    return report


if __name__=="__main__":
    rows=[]
    with patch("requests.sessions.Session.request",side_effect=AssertionError("Red deshabilitada")):
        for i in range(1,31):
            try:
                rows.append(run(i))
            except Exception as exc:
                print("CASO",i,type(exc).__name__,str(exc)[:350])
    import logging
    outcomes=challenge()
    logging.shutdown()
    assert len(rows)==30
    (here/("control-probes.json" if legacy else "candidate-probes.json")).write_text(
        json.dumps(outcomes,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    out=here/("control.json" if legacy else "candidate.json")
    out.write_text(json.dumps(rows,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    temp.cleanup()
