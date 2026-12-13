"""Corte HIGH. Ejecutar desde la raíz aislada, con las rutas LVR_* de QA.
Recibe como único argumento el directorio privado a consultar. Revisar antes de exportar.
"""
import collections
import datetime as dt
import json
import math
import pathlib
import sqlite3
import statistics
import sys

sys.path.insert(0, str(pathlib.Path.cwd()))
from utils import growth_measurement as gm

d = pathlib.Path(sys.argv[1]).resolve()


def read(name, *_):
    return json.loads((d / name).read_text(encoding="utf-8-sig"))


gm._load = read  # Solo lectura. Un JSON corrupto interrumpe el cálculo.
db = d / "derived" / "editorial_context.sqlite3"
c = sqlite3.connect(db.as_uri() + "?mode=ro", uri=True)
c.execute("BEGIN")
tz = dt.timezone(dt.timedelta(hours=-3))
end = dt.datetime(2026, 12, 12, tzinfo=tz)
stop = end.timestamp()
daily = read("kpi_daily.json")["days"]
media = read("ig_media_insights.json")["media"]
items = gm.load_inventory()
out = dict(schema="high.1", timezone="America/Argentina/La_Rioja", end_exclusive=end.isoformat(),
           definitions="01-HIGH-REPORT.md", windows={}, unavailable={k: None for k in
           "likes likes_per_reach audience_la_rioja nonfollower_reach retention completions clicks sessions wa_join billed_usd cost_article cost_result locality hook cpu ram".split()})


def stats(values):
    a = sorted(v for v in values if v is not None)
    if not a:
        return None
    return [len(a), a[math.ceil(.25*len(a))-1], statistics.median(a),
            a[math.ceil(.75*len(a))-1], a[math.ceil(.95*len(a))-1]]


def metrics(rows):
    reach = [x["reach"] for x in rows]
    inter = [x["interactions"] for x in rows]
    return dict(reach=stats(reach), interactions=stats(inter), total_interactions=sum(inter) if rows else None,
                ratio=round(sum(inter)/sum(reach), 5) if sum(reach) else None)


def iso(t):
    return dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


for days in (7, 30, 60, 90):
    start = stop-days*86400
    selected = [i for i in items if start <= (i["posted_at"] or 0) < stop]
    w = out["windows"][days] = dict(inventory=len(selected))
    for channel in ("instagram", "facebook"):
        seq = [daily.get(str((end-dt.timedelta(days=i)).date()), {}).get("followers", {}).get(channel)
               for i in range(days+1, 0, -1)]
        w[channel] = dict(days_observed=sum(v is not None for v in seq), first=seq[0], last=seq[-1],
                          net=seq[-1]-seq[0] if None not in (seq[0], seq[-1]) else None,
                          daily_delta=stats([b-a for a,b in zip(seq,seq[1:]) if None not in (a,b)]))
    w["renders_ms"] = stats([(i["render"] or {}).get("render_ms") for i in selected])
    for label, lo, hi in [("24h",24,30),("7d",168,192)]:
        groups = collections.defaultdict(list)
        rows = []
        eligible = 0
        for i in selected:
            t = i["posted_at"]
            if t+hi*3600 > stop:
                continue
            eligible += 1
            s = media.get(i["media_id"], {}).get("cohorts", {}).get(label)
            if not s or not lo <= (s["at"]-t)/3600 < hi or None in [s["reach"],s["interactions"]]:
                continue
            rows.append(s)
            local = dt.datetime.fromtimestamp(t,tz)
            for key in ("category","source","content_type","workflow"):
                groups[key+"/"+str(i[key])].append(s)
            groups["weekday/"+str(local.weekday())].append(s)
            groups["hour/"+str(local.hour)].append(s)
            groups["template/"+str((i["render"] or {}).get("composition"))].append(s)
        w[label] = dict(eligible=eligible, **metrics(rows))
        if days == 30:
            w[label]["by"] = {k:metrics(v) for k,v in sorted(groups.items()) if len(v)>=10}
    period = (iso(start),iso(stop))
    w["ai"] = list(c.execute("""select count(*),sum(success),sum(article_id<>''),sum(tokens_estimated)
        from ai_call_metrics where created_at>=? and created_at<?""",period))[0]
    if days == 30:
        out["ai_by_stage"] = list(c.execute("""select stage,model,count(*),sum(success),count(distinct nullif(article_id,'')),
            max(attempt),sum(case when tokens_estimated=0 then tokens_in end),
            sum(case when tokens_estimated=0 then tokens_out end),sum(tokens_estimated),
            sum(case when tokens_estimated=1 then tokens_in end),sum(case when tokens_estimated=1 then tokens_out end)
            from ai_call_metrics where created_at>=? and created_at<? group by 1,2 order by 3 desc""",period))
        out["editorial_calls_per_id"] = stats([v for v, in c.execute("""select count(*) from ai_call_metrics
            where created_at>=? and created_at<? and stage='editorial_enricher' and article_id<>'' group by article_id""",period)])
        out["wa"] = dict(collections.Counter(x["status"] for x in read("whatsapp_state.json")["messages"].values()
                                            if start<=x.get("queued_at",0)<stop))
        out["official"] = list(c.execute("""select source_id,sum(requests),sum(not_modified_304),sum(items_discovered),
            sum(items_new),sum(parse_failures),sum(timeouts),round(sum(latency_ms_sum)/nullif(sum(latency_ms_count),0))
            from source_metrics where date>='2026-11-12' and date<'2026-12-12' group by 1"""))
out["retained"] = {}
for f in sorted(d.glob("noticias_ejecutadas*.json")):
    a = read(f.name)
    urls = [x.get("canonical_url") or x.get("url") for x in a]
    out["retained"][f.stem[20:]] = [len(a),len(set(filter(None,urls))),*[sum(bool(x.get(k)) for x in a)
        for k in ("titulo","fecha","parrafos","imagen_url","video_url","credito")]]
out["nightly"] = {}
plans = [json.loads(f.read_text(encoding="utf-8-sig"))
         for f in sorted((d.parent/"output"/"noticiero").glob("*/visual_plan.json"))
         if "2026-11-12" <= f.parent.name < "2026-12-12"]
for k in ("render","locucion","alineamiento","portada"):
    out["nightly"][k] = stats([a["timings"].get(k) for a in plans])
stories = [s for a in plans for s in a["stories"] if len(s["shots"]) >= 3]
out["nightly"]["three_plus"] = len(stories)
out["nightly"]["same_media"] = sum(len({json.dumps(x.get("media"),sort_keys=True)
    for x in s["shots"]})==1 for s in stories)
out["nightly"]["ppm"] = stats([v.get("ppm_after") for a in plans for v in a["voice"]])
out["bundle"] = c.execute("""select count(*),sum(story_assigned),sum(timeline_shown),
    sum(archive_match_count>0),sum(official_source_hit_count>0) from bundle_events
    where created_at>=? and created_at<?""",(iso(stop-30*86400),iso(stop))).fetchone()
out["archive"] = c.execute("""select count(*),sum(content_summary=excerpt),
    count(distinct canonical_url) from archive_articles""").fetchone()
print(json.dumps(out,indent=2,ensure_ascii=False))
