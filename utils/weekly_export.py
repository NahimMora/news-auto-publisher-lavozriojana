"""Exportación cerrada de semana local. Sin envío, cron, red ni IA."""
from datetime import date, datetime, time, timedelta
import json
from pathlib import Path
from statistics import median

from utils.editorial_memory import _freeze
from utils.social_time import AR_TZ

WINDOWS = (7, 30, 90)
SOURCES = {
    "ig_net": "kpi_daily", "ig_pieces": "inventory", "ig_likes": "graph",
    "ig_rioja": "graph", "ig_reels": "inventory", "ig_reach_7d": "insights",
    "fb_posts": "fb_posted", "web_posts": "cms_history", "wa_sent": "wa_state",
    "wa_joins": "unavailable", "page_views": "pageview", "ad_visible": "unavailable",
    "ai_calls": "ai_call_metrics", "scraper_requests": "source_metrics",
    "render_ms": "growth_render", "editorial_updates": "formats"
}


def _period(end, days, data):
    start = end - timedelta(days=days)
    lo, hi = start.timestamp(), end.timestamp()
    def inside(row, field="posted_at"):
        return lo <= float(row.get(field) or 0) < hi
    def followers(dt):
        entry = data.get("daily", {}).get(dt.date().isoformat()) or {}
        return (entry.get("followers") or {}).get("instagram")
    items = [r for r in data.get("inventory", []) if inside(r)]
    values = dict.fromkeys(SOURCES)
    a, b = followers(start), followers(end)
    if all(type(x) is int and x >= 10 for x in (a, b)):
        values["ig_net"] = b - a
    values.update(ig_pieces=len(items), ig_reels=sum(i.get("content_type") == "reel" for i in items),
                  fb_posts=sum(inside(r) for r in data.get("facebook", [])),
                  web_posts=sum(inside(r, "published_at_ts") for r in data.get("web", [])),
                  wa_sent=sum(inside(r, "sent_at") and r.get("status") == "sent" and bool(r.get("message_id"))
                              for r in data.get("messages", [])),
                  editorial_updates=sum(inside(r, "at") for r in data.get("updates", [])))
    renders = [(i.get("render") or {}).get("render_ms") for i in items]
    valid = [r for r in renders if type(r) is int and r >= 0]
    if len(valid) >= 10:
        values["render_ms"] = round(median(valid))
    # Cohorte completamente madura. Desplazar la publicación diez días.
    reaches = []
    for item in data.get("inventory", []):
        at = item.get("posted_at") or 0
        if not lo - 864000 <= at < hi - 864000 or item.get("time_basis") == "pre_send":
            continue
        record = data.get("media", {}).get(item["media_id"]) or {}
        sample = (record.get("cohorts") or {}).get("7d") or {}
        if 604800 <= (sample.get("at") or 0) - at < 864000 and type(sample.get("reach")) is int:
            reaches.append(sample["reach"])
    if len(reaches) >= 10:
        values["ig_reach_7d"] = round(median(reaches))
    for field in ("ai_calls", "scraper_requests", "page_views"):
        values[field] = data.get("windows", {}).get((start.date(),end.date()), {}).get(field)
    for key, value in values.items():
        if key != "ig_net" and (type(value) is not int or value < 10):
            values[key] = None
    if values["ig_reels"] and values["ig_pieces"] - values["ig_reels"] < 10:
        values["ig_reels"] = None
    return values


def weekly(monday, data):
    if type(monday) is not date or monday.weekday() != 0:
        raise ValueError("Se requiere el lunes de cierre")
    end = datetime.combine(monday, time(), tzinfo=AR_TZ)
    result = {"schema":"weekly.1", "week":(monday-timedelta(days=1)).strftime("%G-W%V"),
              "endAR":end.isoformat(), "windows":[]}
    for days in WINDOWS:
        current = _period(end, days, data)
        previous = _period(end - timedelta(days=days), days, data)
        result["windows"].append({"days":days, "current":current,"previous":previous})
    return result


def validate(row):
    if len(json.dumps(row, allow_nan=False).encode()) > 262144:
        raise ValueError("Archivo demasiado grande")
    monday = datetime.fromisoformat(row["endAR"]).date()
    expected = weekly(monday, {})
    if (set(row) != set(expected) or any(row[k] != expected[k] for k in ("schema","week","endAR"))
            or type(row["windows"]) is not list or len(row["windows"]) != 3):
        raise ValueError("Cabecera inválida")
    for days, window in zip(WINDOWS, row["windows"]):
        if set(window) != {"days","current","previous"} or window["days"] != days or type(window["days"]) is not int:
            raise ValueError("Ventana inválida")
        for period in ("current","previous"):
            values = window[period]
            if type(values) is not dict or set(values) != set(SOURCES):
                raise ValueError("Métrica ajena al catálogo")
            for key, value in values.items():
                if value is not None and (type(value) is not int or abs(value) > 10**10 or
                        (key != "ig_net" and value < 10) or key in ("ig_likes","ig_rioja","wa_joins","ad_visible")):
                    raise ValueError("Valor sin respaldo o no exportable")
            if values["ig_reels"] and (values["ig_pieces"] or 0) - values["ig_reels"] < 10:
                raise ValueError("Subtotal revelador")


def freeze(row, root):
    validate(row)
    target = Path(root) / row["week"][:4] / row["week"][5:]
    target.mkdir(parents=True, exist_ok=True)
    _freeze(target / "snapshot.json", (json.dumps(row, indent=2, sort_keys=True)+"\n").encode())
    for name, keys in (("EDITORIAL_REPORT",["web_posts","editorial_updates","ig_reels","scraper_requests","ai_calls","render_ms"]),
                       ("PERFORMANCE_REPORT",[k for k in SOURCES if k not in
                        ("web_posts","editorial_updates","ig_reels","scraper_requests","ai_calls","render_ms")])):
        lines = [f"# {name} · {row['week']}", "", "Días | Indicador | Fuente | Actual | Anterior", "---|---|---|---:|---:"]
        for window in row["windows"]:
            for key in keys:
                vals = [window[t][key] for t in ("current","previous")]
                lines.append(f"{window['days']} | {key} | {SOURCES[key]} | " + " | ".join("ND" if v is None else str(v) for v in vals))
        lines += ["", "ND indica ausencia de medición comparable o supresión. No sumar ventanas superpuestas.", ""]
        _freeze(target / (name+".md"), "\n".join(lines).encode())
    _freeze(target / "READY", b"weekly.1\n")
    return target


def collect_closed(monday, root, *, page_views=()):
    """Optativo, para carpeta privada. Sólo accede a registros locales."""
    import sqlite3
    from contextlib import closing
    from utils.ops_report import _load, data_dir, now_ar
    from utils.growth_measurement import load_inventory
    if monday > now_ar().date() or monday.weekday():
        raise ValueError("Se requiere una semana cerrada")
    end = datetime.combine(monday, time(), tzinfo=AR_TZ)
    windows = {}
    db = data_dir() / "derived" / "editorial_context.sqlite3"
    if db.is_file():
        with closing(sqlite3.connect(db.resolve().as_uri()+"?mode=ro", uri=True)) as connection:
            for length in WINDOWS:
                for offset in (0, length):
                    hi = end - timedelta(days=offset)
                    lo = hi - timedelta(days=length)
                    calls = connection.execute(
                        "SELECT COUNT(*) FROM ai_call_metrics WHERE julianday(created_at)>=julianday(?) "
                        "AND julianday(created_at)<julianday(?)", (lo.isoformat(), hi.isoformat())).fetchone()[0]
                    requests = connection.execute(
                        "SELECT SUM(requests) FROM source_metrics WHERE date>=? AND date<?",
                        (lo.date().isoformat(), hi.date().isoformat())).fetchone()[0]
                    windows[lo.date(),hi.date()] = {"ai_calls":calls, "scraper_requests":requests}
    for item in page_views:
        if (item.get("source") != "PageView" or item.get("method") != "rows_v1"
                or item.get("v") != 1 or item.get("zone") != "America/Argentina/La_Rioja"):
            raise ValueError("Método de vistas incompatible")
        hi = datetime.fromisoformat(item["to"])
        lo = hi - timedelta(days=7)
        if (hi not in (end, end-timedelta(days=7)) or hi.utcoffset() != timedelta(hours=-3)
                or item["from"] != lo.isoformat()):
            raise ValueError("Ventana de vistas inválida")
        windows.setdefault((lo.date(),hi.date()), {})["page_views"] = item.get("views")
    updates = _load("social_formats_state.json", {}, dict).get("updates", {})
    row = weekly(monday, {
        "inventory":load_inventory(), "windows":windows,
        "daily":_load("kpi_daily.json", {}, dict).get("days", {}),
        "media":_load("ig_media_insights.json", {}, dict).get("media", {}),
        "facebook":list(_load("fb_posted.json", {}, dict).get("posted", {}).values()),
        "web":_load("noticias_web_publicadas.json", [], list),
        "messages":list(_load("whatsapp_state.json", {}, dict).get("messages", {}).values()),
        "updates":[entry for group in updates.values() for entry in group.get("log", [])]})
    return freeze(row, root)


def media_kit(monday, data):
    """Privado. Una pieza por ID y cohorte, sin confundir resultados de edades distintas."""
    if monday.weekday():
        raise ValueError("Cierre inválido")
    cutoff = datetime.combine(monday,time(),tzinfo=AR_TZ).timestamp()
    pieces = {str(r["media_id"]):r for r in data.get("inventory",[]) if r.get("media_id")}
    rows = []
    for label, age, stop in [("24h",24,72),("7d",168,240)]:
        valid = []
        eligible = 0
        for uid,row in pieces.items():
            stamp = row.get("posted_at") or 0
            if row.get("time_basis")=="pre_send" or not (cutoff-stop*3600-604800<=stamp<cutoff-stop*3600):
                continue
            eligible += 1
            obs = data.get("media",{}).get(uid,{}).get("cohorts",{}).get(label,{})
            if age*3600 <= (obs.get("at") or 0)-stamp < stop*3600:
                valid.append(obs)
        stats = {}
        for key in ("likes","reach","saved","shares"):
            numbers = sorted(o[key] for o in valid if type(o.get(key)) is int and o[key]>=0)
            stats[key] = dict(n=len(numbers),median=median(numbers) if len(numbers)>=10 else None,
                              p75=numbers[(len(numbers)*3-1)//4] if len(numbers)>=10 else None)
        rows.append(dict(cohort=label, eligible=eligible, observed=len(valid), stats=stats))
    return dict(schema="kit.private.1",end=monday.isoformat(),rows=rows,
                geography=None, geographyReason="no_verified_export", attribution=None)


def read_week(monday, origin, key, *, request=None):
    """Una consulta por semana, sin redirecciones ni reintentos ocultos."""
    from urllib.parse import urlsplit
    from utils.safe_http import safe_get
    from utils.social_time import now_ar
    parts=urlsplit(origin)
    if (parts.scheme!="https" or not parts.hostname or parts.username or parts.path.strip("/") or
            parts.query or parts.fragment or monday.weekday() or monday>now_ar().date() or len(key)<32):
        raise ValueError("Revisá configuración y fecha")
    end=datetime.combine(monday,time(),tzinfo=AR_TZ)
    dates={"from":(end-timedelta(days=7)).isoformat(),"to":end.isoformat()}
    response=(request or safe_get)(origin.rstrip("/")+"/api/private/stats/posts",
        params={"aggregate":"week2",**dates}, headers={"x-api-key":key},timeout=10,max_redirects=0)
    if response.status_code==429:
        raise TimeoutError("Cuota agotada, diferir al próximo corte")
    if response.status_code!=200 or len(response.content)>16384:
        raise ValueError("Corte no confirmado")
    body=response.json()
    record=body.get("data") or {}
    fixed={"contract":"C3.2","unit":"rows","interval":"[from,to)","coverage":"unknown",
           "denominator":"observed_rows","missing":{"sessions":"unavailable","waClicks":"unavailable"},
           "source":"PageView","method":"rows_v1","zone":"America/Argentina/La_Rioja",
           "quality":"partial","eligible":None,"observed":None,"sessions":None,"waClicks":None,
           "rows":[],"v":1,**dates}
    count=record.get("views")
    if (body.get("ok") is not True or set(record)!=set(fixed)|{"views","generatedAt","reason"} or
            any(record[k]!=value for k,value in fixed.items()) or type(record["v"]) is not int or
            (count is not None and (type(count) is not int or not 10<=count<=10**10)) or
            record["reason"]!=("insufficient" if count is None else None)):
        raise ValueError("Agregado fuera del contrato")
    generated=datetime.fromisoformat(record["generatedAt"].replace("Z","+00:00"))
    if generated<end or generated>now_ar()+timedelta(minutes=5):
        raise ValueError("Corte incompleto")
    return {k:record[k] for k in ("v","source","method","zone","from","to","views")}


def archive(row, root, *, revision=1):
    """Una versión se hace visible solamente tras READY. Índice reconstruible."""
    from utils.file_manager import FileLock,save_json,load_json
    from hashlib import sha256
    validate(row)
    root=Path(root)
    root.mkdir(parents=True,exist_ok=True)
    if type(revision) is not int or revision<1:
        raise ValueError("Revisión inválida")
    with FileLock(str(root/"archive.lock")):
        week=row["week"]
        registry=root/"index.json"
        index=load_json(str(registry),{},expected_type=dict)
        current=index.get(week,{}).get("revision",0)
        if revision not in (current,current+1):
            raise ValueError("Secuencia inválida")
        digest=sha256((json.dumps(row,indent=2,sort_keys=True)+"\n").encode()).hexdigest()
        if revision>current and index.get(week,{}).get("digest")==digest:
            raise ValueError("Sin cambios")
        target=freeze(row,root/f"v{revision}")
        info=dict(revision=revision,week=week,digest=digest,path=target.relative_to(root).as_posix(),
                  supersedes=revision-1 if revision>1 else None)
        _freeze(target/"manifest.json",json.dumps(info,sort_keys=True).encode())
        index[week]=info
        save_json(str(registry),index)
        save_json(str(root/"latest.json"),index[max(index)])
        return target


def reconcile_push(commit, remote, send):
    """Transporte inyectado. Un resultado perdido obliga a leer el SHA remoto."""
    import re
    if not re.fullmatch("[0-9a-f]{40}",commit):
        raise ValueError("SHA inválido")
    previous=remote()
    if previous==commit:
        return "confirmed"
    try:
        send(commit,previous)
    except (OSError,TimeoutError):
        pass
    actual=remote()
    return "confirmed" if actual==commit else "hold" if actual==previous else "conflict"
