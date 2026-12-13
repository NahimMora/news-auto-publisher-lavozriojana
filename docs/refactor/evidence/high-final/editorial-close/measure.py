"""Agregación offline sobre las dos salidas congeladas, sin estimar calidad humana."""
import json
import math
import statistics
from collections import Counter
from pathlib import Path
import sys
import os
from dotenv import load_dotenv

load_dotenv(dotenv_path=os.devnull)
sys.path.insert(0, str(Path(__file__).resolve().parents[5]))

here = Path(__file__).resolve().parent

def collect(name):
    rows = json.loads((here/f"{name}.json").read_text(encoding="utf8"))
    probes = json.loads((here/f"{name}-probes.json").read_text(encoding="utf8"))
    captions = [r["ig"] for r in rows if r["ig"]]
    calls = [call for row in rows for call in row["calls"]]
    tin, tout = [sum(math.ceil(call[i]/4) for call in calls) for i in (1,2)]
    def ratio(n,total):
        return dict(n=n, denominator=total, percent=round(100*n/total,2))
    return dict(n=len(rows),social=len(captions),web=sum("html" in r for r in rows),
        generic_question=ratio(sum("qué opinás" in s.lower() for s in captions),len(captions)),
        fixed_sequence=ratio(sum(all(mark in s for mark in ("📌","🔑","💬")) for s in captions),len(captions)),
        one_line=ratio(sum("\n" not in s for s in captions),len(captions)),
        geographic_tags=ratio(sum(r["placeError"] for r in rows),4),
        wrong_headline_after_correction=ratio(sum(r["closingLost"] for r in rows),2),
        ellipsis_signal=ratio(sum(r["truncated"] for r in rows if r["ig"]),len(captions)),
        median_headline_chars=statistics.median(len(r["headline"]) for r in rows),
        median_caption_chars=statistics.median(map(len,captions)),
        empty_title_rejected=not probes[14]["accepted"],
        rejected_bad=ratio(sum(not p["accepted"] for p in probes[:16]),16),
        rejected_common=ratio(sum(not p["accepted"] for p in probes[:15]),15),
        valid_controls=ratio(sum(p["accepted"] for p in probes[16:]),2),
        calls=dict(Counter(x[0] for x in calls)),calls_per_input=round(len(calls)/len(rows),4),
        input_tokens_proxy=tin,output_tokens_proxy=tout,
        scenario_usd=round((tin*.25+tout*1.5)/1e6,6),
        real_tokens=None,real_cost_usd=None,paid_calls=0,
        categories=dict(Counter(r["intent"] for r in rows if "intent" in r)),
        render=dict(Counter(r["template"] for r in rows if "template" in r)))

if __name__=="__main__":
    out=dict(date="2026-12-13",base="3718acfbcc274c7992eb3aed14db2ead38737b33",python="0c56e47210ef8f62ee6f132466561b78939fffef",web="5ef9ddf9963e342765b9fd0c09917e4f3aec3a56",control=collect("control"),candidate=collect("candidate"),
      method="30 entradas sintéticas. Las respuestas editoriales son manuales. 18 pruebas separadas con la misma salida para ambos parsers.",
      cost_method="Por llamada, techo de caracteres/4 por lado. JSON simulado escapado. Escenario USD por millón 0.25/1.50 de utils/ai_usage.py. No hay facturación ni medición de tokens del SDK.",
      scope="Un recorrido de laboratorio por variante. No representa mezcla ni frecuencia operativa.",
      human_blind_review=None, model_quality=None, savings=None,production=False,
      controls={"ENABLE_EDITORIAL_NEWS_ENRICHER":True,"REWRITE_SINGLE_CALL_ENABLED":True,
        "CAPTION_LAZY_ENABLED":True,"LOCALITY_DECK_LAZY_ENABLED":True,"IG_CAPTION_FROM_WEB_ENABLED":True,
        "EDITORIAL_DESIGN_V3":True,"WEB_EDITORIAL_CACHE_V3":True,"IMPORT_V2_ENABLED":True,
        "EDITORIAL_ENRICHER_MAX_REVISIONS":1,"EDITORIAL_INTENT_V2":[False,True]},
      tests=dict(python=1556,python_seconds=60.247,web=69,static=32,ssr_pairs=6,width=360,
        dry_run=17,doctor_core=0,compileall=0,paid_calls=0,external_publications=0,
        negative_title_probes=16,valid_title_controls=2,prior_rule_cases=30),
      journey=dict(standard=["rewrite_combined","editorial_enricher"],social_extra=0,
        social_only_extra=1,video_extra=1,cache_hit_extra=0,revision_extra=1,
        same_event_error_calls=0,expired_calls=0,template="v3/agenda"))
    (here/"RESULTS.json").write_text(json.dumps(out,indent=2,ensure_ascii=False)+"\n",encoding="utf8")
